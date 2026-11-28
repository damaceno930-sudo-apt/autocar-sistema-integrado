"""Operações de agenda, entrega e pós-venda do AutoCar."""
from __future__ import annotations

import sqlite3
import uuid
from datetime import date
from typing import Any, Mapping

from backend.work_order_service import WorkOrderError, WorkOrderService


class OperationsService:
    def __init__(self, connection: sqlite3.Connection):
        self.conn = connection
        self.conn.row_factory = sqlite3.Row

    def _actor(self, actor_id: Any) -> int:
        row = self.conn.execute("SELECT id FROM users WHERE id=?", (actor_id,)).fetchone()
        if not row:
            raise WorkOrderError("Usuário responsável não encontrado.")
        return int(actor_id)

    def _audit(self, actor_id: int, action: str, entity: str, detail: str) -> None:
        self.conn.execute("INSERT INTO audit_logs(user_id, action, entity, detail, created_at) VALUES (?, ?, ?, ?, ?)", (actor_id, action, entity, detail, WorkOrderService.now()))

    def schedule_list(self, start: str | None = None, end: str | None = None) -> list[dict]:
        sql = "SELECT a.*, u.name AS mechanic_name, c.name AS client_name, v.plate FROM appointments a LEFT JOIN users u ON u.id=a.mechanic_id LEFT JOIN clients c ON c.id=a.client_id LEFT JOIN vehicles v ON v.id=a.vehicle_id WHERE 1=1"
        params: list[Any] = []
        if start: sql += " AND a.starts_at >= ?"; params.append(start)
        if end: sql += " AND a.starts_at < ?"; params.append(end)
        sql += " ORDER BY a.starts_at"
        return [dict(row) for row in self.conn.execute(sql, params)]

    def create_appointment(self, actor_id: Any, data: Mapping[str, Any]) -> dict:
        actor_id = self._actor(actor_id)
        starts = str(data.get("starts_at") or "").strip(); ends = str(data.get("ends_at") or "").strip()
        if not starts or not ends or starts >= ends:
            raise WorkOrderError("Informe um intervalo de agenda válido.")
        mechanic_id = data.get("mechanic_id"); bay = str(data.get("bay") or "").strip() or None
        if mechanic_id:
            columns = {row[1] for row in self.conn.execute("PRAGMA table_info(users)")}
            predicate = "is_mechanic=1"
            if "admin" in columns:
                predicate += " OR admin=1"
            if not self.conn.execute(f"SELECT 1 FROM users WHERE id=? AND ({predicate})", (mechanic_id,)).fetchone():
                raise WorkOrderError("O responsável não está habilitado como mecânico.")
        conflict = self.conn.execute("""SELECT id FROM appointments WHERE status NOT IN ('cancelled','no_show')
            AND starts_at < ? AND ends_at > ? AND ((mechanic_id IS NOT NULL AND mechanic_id=?) OR (bay IS NOT NULL AND bay=?)) LIMIT 1""", (ends, starts, mechanic_id, bay)).fetchone()
        if conflict:
            raise WorkOrderError(f"Conflito de capacidade com o agendamento {conflict['id']}.")
        appointment_id = f"AG-{uuid.uuid4().hex[:10].upper()}"; stamp = WorkOrderService.now()
        with self.conn:
            self.conn.execute("""INSERT INTO appointments(id, work_order_id, client_id, vehicle_id, mechanic_id, bay, starts_at, ends_at, status, priority, notes, created_by, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'scheduled', ?, ?, ?, ?, ?)""", (appointment_id, data.get("work_order_id"), data.get("client_id"), data.get("vehicle_id"), mechanic_id, bay, starts, ends, str(data.get("priority") or "normal"), data.get("notes"), actor_id, stamp, stamp))
            self._audit(actor_id, "appointment.created", "appointment", appointment_id)
        return self.get_appointment(appointment_id)

    def get_appointment(self, appointment_id: str) -> dict:
        row = self.conn.execute("SELECT a.*, u.name AS mechanic_name, c.name AS client_name, v.plate FROM appointments a LEFT JOIN users u ON u.id=a.mechanic_id LEFT JOIN clients c ON c.id=a.client_id LEFT JOIN vehicles v ON v.id=a.vehicle_id WHERE a.id=?", (appointment_id,)).fetchone()
        if not row: raise WorkOrderError("Agendamento não encontrado.")
        return dict(row)

    def transition_appointment(self, appointment_id: str, actor_id: Any, status: str, data: Mapping[str, Any]) -> dict:
        actor_id = self._actor(actor_id); allowed = {"confirmed", "rescheduled", "no_show", "cancelled", "scheduled"}
        if status not in allowed: raise WorkOrderError("Status de agendamento inválido.")
        current = self.get_appointment(appointment_id); stamp = WorkOrderService.now()
        with self.conn:
            self.conn.execute("UPDATE appointments SET status=?, starts_at=COALESCE(?, starts_at), ends_at=COALESCE(?, ends_at), notes=COALESCE(?, notes), updated_at=? WHERE id=?", (status, data.get("starts_at"), data.get("ends_at"), data.get("notes"), stamp, appointment_id))
            self._audit(actor_id, f"appointment.{status}", "appointment", appointment_id)
        return self.get_appointment(current["id"])

    def convert_appointment(self, appointment_id: str, actor_id: Any) -> dict:
        actor_id = self._actor(actor_id); item = self.get_appointment(appointment_id)
        if item.get("work_order_id"): return {"work_order_id": item["work_order_id"], "appointment": item}
        if not item.get("client_id") or not item.get("vehicle_id"): raise WorkOrderError("Agendamento precisa de cliente e veículo para virar atendimento.")
        service = WorkOrderService(self.conn)
        order = service.create(client_id=item["client_id"], vehicle_id=item["vehicle_id"], mechanic_id=item.get("mechanic_id"), actor_id=actor_id, status="draft", customer_complaint=item.get("notes"), items=[{"item_type": "service", "description": "Atendimento da agenda", "quantity": 1, "unit_price": 0}])
        order = service.transition(order["id"], to_status="approved", actor_id=actor_id, notes="Agendamento convertido em atendimento")
        order = service.transition(order["id"], to_status="received", actor_id=actor_id, notes="Veículo recebido")
        with self.conn:
            self.conn.execute("UPDATE appointments SET work_order_id=?, status='converted', updated_at=? WHERE id=?", (order["id"], WorkOrderService.now(), appointment_id)); self._audit(actor_id, "appointment.converted", "appointment", appointment_id)
        return {"work_order_id": order["id"], "appointment": self.get_appointment(appointment_id), "work_order": order}

    def deliver(self, order_id: str, actor_id: Any, data: Mapping[str, Any]) -> dict:
        actor_id = self._actor(actor_id); stamp = WorkOrderService.now(); payment_status = str(data.get("payment_status") or "paid").lower()
        if payment_status not in {"paid", "pending", "partial"}: raise WorkOrderError("Status financeiro da entrega inválido.")
        receivable_id = None
        with self.conn:
            order = self.conn.execute("SELECT client_id, total FROM work_orders WHERE id=?", (order_id,)).fetchone()
            if not order: raise WorkOrderError("Ordem de Serviço não encontrada.")
            if self.conn.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='accounts_receivable'").fetchone():
                receivable_id = f"rec-os-{order_id}"
                amount = float(order["total"] or 0)
                status = "paid" if payment_status == "paid" else "pending"
                self.conn.execute("""INSERT OR IGNORE INTO accounts_receivable
                    (id, origin, customer, client_id, description, amount, due_date, payment_method, status, paid_amount, paid_at, order_id, created_by, created_at)
                    VALUES (?, 'Ordem de Serviço', ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""", (receivable_id, data.get("customer_name"), order["client_id"], f"Entrega da OS {order_id}", amount, data.get("due_date") or date.today().isoformat(), data.get("payment_method"), status, amount if status == "paid" else 0, stamp if status == "paid" else None, order_id, actor_id, stamp))
            self.conn.execute("""INSERT INTO work_order_deliveries(work_order_id, delivered_at, customer_name, mileage, fuel_level, notes, signed_by, payment_status, created_by)
                VALUES (?, COALESCE(?, ?), ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(work_order_id) DO UPDATE SET delivered_at=excluded.delivered_at, customer_name=excluded.customer_name, mileage=excluded.mileage, fuel_level=excluded.fuel_level, notes=excluded.notes, signed_by=excluded.signed_by, payment_status=excluded.payment_status""", (order_id, data.get("delivered_at"), stamp, data.get("customer_name"), data.get("mileage"), data.get("fuel_level"), data.get("notes"), data.get("signed_by"), payment_status, actor_id))
            self.conn.execute("UPDATE work_order_deliveries SET receivable_id=? WHERE work_order_id=?", (receivable_id, order_id))
            self.conn.execute("UPDATE work_orders SET status='delivered', updated_at=? WHERE id=?", (stamp, order_id))
            self._audit(actor_id, "work_order.delivered", "work_order", order_id)
        return self.delivery(order_id)

    def delivery(self, order_id: str) -> dict:
        row = self.conn.execute("SELECT * FROM work_order_deliveries WHERE work_order_id=?", (order_id,)).fetchone()
        if not row: raise WorkOrderError("Termo de entrega não encontrado.")
        return dict(row)

    def create_warranty(self, actor_id: Any, order_id: str, data: Mapping[str, Any]) -> dict:
        actor_id = self._actor(actor_id); warranty_id = f"GAR-{uuid.uuid4().hex[:10].upper()}"; stamp = WorkOrderService.now()
        with self.conn:
            self.conn.execute("INSERT INTO warranties(id, work_order_id, item_type, description, starts_at, ends_at, status, created_by, created_at) VALUES (?, ?, ?, ?, ?, ?, 'active', ?, ?)", (warranty_id, order_id, data.get("item_type") or "service", data.get("description") or "Garantia da OS", data.get("starts_at") or stamp, data.get("ends_at"), actor_id, stamp)); self._audit(actor_id, "warranty.created", "warranty", warranty_id)
        return dict(self.conn.execute("SELECT * FROM warranties WHERE id=?", (warranty_id,)).fetchone())

    def create_reminder(self, actor_id: Any, data: Mapping[str, Any]) -> dict:
        actor_id = self._actor(actor_id); reminder_id = f"REM-{uuid.uuid4().hex[:10].upper()}"; stamp = WorkOrderService.now()
        with self.conn:
            self.conn.execute("INSERT INTO maintenance_reminders(id, client_id, vehicle_id, due_date, due_mileage, description, status, created_by, created_at) VALUES (?, ?, ?, ?, ?, ?, 'pending', ?, ?)", (reminder_id, data.get("client_id"), data.get("vehicle_id"), data.get("due_date"), data.get("due_mileage"), data.get("description") or "Revisão programada", actor_id, stamp)); self._audit(actor_id, "reminder.created", "maintenance_reminder", reminder_id)
        return dict(self.conn.execute("SELECT * FROM maintenance_reminders WHERE id=?", (reminder_id,)).fetchone())

    def vehicle_history(self, vehicle_id: Any) -> dict:
        orders = [dict(row) for row in self.conn.execute("SELECT id, status, total, created_at, updated_at FROM work_orders WHERE vehicle_id=? ORDER BY created_at DESC", (vehicle_id,))]
        reminders = [dict(row) for row in self.conn.execute("SELECT * FROM maintenance_reminders WHERE vehicle_id=? ORDER BY due_date", (vehicle_id,))]
        return {"vehicle_id": vehicle_id, "orders": orders, "reminders": reminders}

    def metrics(self) -> dict:
        row = self.conn.execute("SELECT COUNT(*) AS total, COALESCE(SUM(total),0) AS revenue, COALESCE(AVG(total),0) AS ticket FROM work_orders WHERE status NOT IN ('cancelled','draft')").fetchone()
        cycle = self.conn.execute("SELECT COALESCE(AVG((julianday(updated_at)-julianday(created_at))*24),0) AS hours FROM work_orders WHERE status IN ('delivered','ready')").fetchone()
        margin = self.conn.execute("SELECT COALESCE(SUM(margin_total),0) AS value FROM work_orders WHERE status NOT IN ('cancelled','draft')").fetchone()[0]
        quotes = self.conn.execute("SELECT COUNT(*) AS total, SUM(CASE WHEN status IN ('approved','partially_approved','converted') THEN 1 ELSE 0 END) AS approved FROM quotes").fetchone()
        minutes = self.conn.execute("SELECT COALESCE(SUM(minutes),0) FROM work_order_time_entries").fetchone()[0]
        productivity = [dict(item) for item in self.conn.execute("SELECT mechanic_id, COUNT(*) AS entries, COALESCE(SUM(minutes),0) AS minutes FROM work_order_time_entries GROUP BY mechanic_id ORDER BY minutes DESC")]
        return {"work_orders": int(row["total"]), "revenue": round(float(row["revenue"]), 2), "margin": round(float(margin), 2), "average_ticket": round(float(row["ticket"]), 2), "average_cycle_hours": round(float(cycle["hours"]), 2), "quote_conversion_rate": round((float(quotes["approved"] or 0) / int(quotes["total"]) * 100) if quotes["total"] else 0, 2), "recorded_minutes": int(minutes), "productivity": productivity, "appointments": int(self.conn.execute("SELECT COUNT(*) FROM appointments WHERE status NOT IN ('cancelled','no_show')").fetchone()[0]), "no_shows": int(self.conn.execute("SELECT COUNT(*) FROM appointments WHERE status='no_show'").fetchone()[0]), "active_warranties": int(self.conn.execute("SELECT COUNT(*) FROM warranties WHERE status='active'").fetchone()[0])}


def ensure_operations_schema(connection: sqlite3.Connection) -> None:
    connection.executescript("""
    CREATE TABLE IF NOT EXISTS appointments (id TEXT PRIMARY KEY, work_order_id TEXT, client_id INTEGER, vehicle_id INTEGER, mechanic_id INTEGER, bay TEXT, starts_at TEXT NOT NULL, ends_at TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'scheduled', priority TEXT NOT NULL DEFAULT 'normal', notes TEXT, created_by INTEGER NOT NULL, created_at TEXT NOT NULL, updated_at TEXT NOT NULL, FOREIGN KEY(work_order_id) REFERENCES work_orders(id) ON DELETE SET NULL, FOREIGN KEY(client_id) REFERENCES clients(id) ON DELETE SET NULL, FOREIGN KEY(vehicle_id) REFERENCES vehicles(id) ON DELETE SET NULL, FOREIGN KEY(mechanic_id) REFERENCES users(id) ON DELETE SET NULL, FOREIGN KEY(created_by) REFERENCES users(id)) STRICT;
    CREATE INDEX IF NOT EXISTS idx_appointments_window ON appointments(starts_at, ends_at, status);
    CREATE TABLE IF NOT EXISTS work_order_deliveries (work_order_id TEXT PRIMARY KEY, delivered_at TEXT NOT NULL, customer_name TEXT, mileage REAL, fuel_level TEXT, notes TEXT, signed_by TEXT, payment_status TEXT NOT NULL, receivable_id TEXT, created_by INTEGER NOT NULL, FOREIGN KEY(work_order_id) REFERENCES work_orders(id) ON DELETE CASCADE, FOREIGN KEY(created_by) REFERENCES users(id));
    CREATE TABLE IF NOT EXISTS warranties (id TEXT PRIMARY KEY, work_order_id TEXT NOT NULL, item_type TEXT NOT NULL, description TEXT NOT NULL, starts_at TEXT NOT NULL, ends_at TEXT, status TEXT NOT NULL DEFAULT 'active', created_by INTEGER NOT NULL, created_at TEXT NOT NULL, FOREIGN KEY(work_order_id) REFERENCES work_orders(id) ON DELETE CASCADE, FOREIGN KEY(created_by) REFERENCES users(id));
    CREATE TABLE IF NOT EXISTS maintenance_reminders (id TEXT PRIMARY KEY, client_id INTEGER, vehicle_id INTEGER NOT NULL, due_date TEXT, due_mileage REAL, description TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'pending', created_by INTEGER NOT NULL, created_at TEXT NOT NULL, FOREIGN KEY(client_id) REFERENCES clients(id) ON DELETE SET NULL, FOREIGN KEY(vehicle_id) REFERENCES vehicles(id) ON DELETE CASCADE, FOREIGN KEY(created_by) REFERENCES users(id));
    """)
    columns = {row[1] for row in connection.execute("PRAGMA table_info(work_order_deliveries)")}
    if "receivable_id" not in columns:
        connection.execute("ALTER TABLE work_order_deliveries ADD COLUMN receivable_id TEXT")
