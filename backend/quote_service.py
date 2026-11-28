"""Regras de negócio para orçamento e aprovação de serviços automotivos."""
from __future__ import annotations

import sqlite3
from typing import Any, Iterable, Mapping

from backend.work_order_service import WorkOrderError, WorkOrderService


class QuoteService:
    STATUSES = {"draft", "sent", "partially_approved", "approved", "rejected", "expired", "converted"}

    def __init__(self, connection: sqlite3.Connection):
        self.conn = connection
        self.conn.row_factory = sqlite3.Row
        self.work_orders = WorkOrderService(connection)

    @staticmethod
    def _now() -> str:
        return WorkOrderService.now()

    @staticmethod
    def _id() -> str:
        return WorkOrderService._new_id("ORC")

    def _actor(self, actor_id: Any) -> int:
        return self.work_orders._validate_actor(actor_id)

    def create(
        self,
        *,
        client_id: Any,
        vehicle_id: Any,
        actor_id: Any,
        items: Iterable[Mapping[str, Any]],
        valid_until: str | None = None,
        customer_notes: str | None = None,
        internal_notes: str | None = None,
    ) -> dict[str, Any]:
        self.work_orders._validate_client_vehicle(client_id, vehicle_id)
        actor_id = self._actor(actor_id)
        normalized = self.work_orders._normalize_items(items)
        quote_id = self._id()
        stamp = self._now()
        total = round(sum(item["total"] for item in normalized), 2)
        with self.conn:
            self.conn.execute(
                """INSERT INTO quotes (
                    id, client_id, vehicle_id, status, version, valid_until,
                    subtotal, discount_total, total, customer_notes, internal_notes,
                    created_by, created_at, updated_at
                ) VALUES (?, ?, ?, 'draft', 1, ?, ?, 0, ?, ?, ?, ?, ?, ?)""",
                (
                    quote_id, int(client_id), int(vehicle_id), valid_until,
                    total, total, customer_notes, internal_notes, actor_id, stamp, stamp,
                ),
            )
            for item in normalized:
                self.conn.execute(
                    """INSERT INTO quote_items (
                        quote_id, item_type, catalog_service_id, stock_item_code,
                        description, quantity, unit, unit_cost, unit_price,
                        discount, total, approval_status
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'pending')""",
                    (
                        quote_id, item["item_type"], item["catalog_service_id"],
                        item["stock_item_code"], item["description"], item["quantity"],
                        item["unit"], item["unit_cost"], item["unit_price"],
                        item["discount"], item["total"],
                    ),
                )
            self.conn.execute(
                "INSERT INTO audit_logs(user_id, action, entity, detail, created_at) VALUES (?, ?, ?, ?, ?)",
                (actor_id, "quote.created", "quote", quote_id, stamp),
            )
        return self.get(quote_id)

    def send(self, quote_id: str, actor_id: Any) -> dict[str, Any]:
        actor_id = self._actor(actor_id)
        quote = self._row(quote_id)
        if quote["status"] != "draft":
            raise WorkOrderError("Somente orçamentos em rascunho podem ser enviados.")
        with self.conn:
            self.conn.execute(
                "UPDATE quotes SET status='sent', updated_at=? WHERE id=?",
                (self._now(), quote_id),
            )
            self.conn.execute(
                "INSERT INTO audit_logs(user_id, action, entity, detail, created_at) VALUES (?, ?, ?, ?, ?)",
                (actor_id, "quote.sent", "quote", quote_id, self._now()),
            )
        return self.get(quote_id)

    def decide(
        self,
        quote_id: str,
        *,
        actor_id: Any,
        approved: bool,
        item_decisions: Mapping[str, str] | None = None,
        reason: str | None = None,
    ) -> dict[str, Any]:
        actor_id = self._actor(actor_id)
        quote = self._row(quote_id)
        if quote["status"] not in {"sent", "draft"}:
            raise WorkOrderError("Este orçamento não pode mais receber aprovação.")
        items = self.conn.execute(
            "SELECT * FROM quote_items WHERE quote_id=? ORDER BY id", (quote_id,)
        ).fetchall()
        if not items:
            raise WorkOrderError("O orçamento não possui itens.")
        decisions = item_decisions or {}
        with self.conn:
            for item in items:
                decision = str(decisions.get(str(item["id"]), "approved" if approved else "rejected"))
                if decision not in {"approved", "rejected"}:
                    raise WorkOrderError("Decisão de item inválida.")
                self.conn.execute(
                    "UPDATE quote_items SET approval_status=?, rejection_reason=? WHERE id=?",
                    (decision, None if decision == "approved" else reason, item["id"]),
                )
            approved_count = self.conn.execute(
                "SELECT COUNT(*) FROM quote_items WHERE quote_id=? AND approval_status='approved'",
                (quote_id,),
            ).fetchone()[0]
            rejected_count = self.conn.execute(
                "SELECT COUNT(*) FROM quote_items WHERE quote_id=? AND approval_status='rejected'",
                (quote_id,),
            ).fetchone()[0]
            status = "approved" if approved_count and not rejected_count else "partially_approved" if approved_count else "rejected"
            stamp = self._now()
            self.conn.execute(
                """UPDATE quotes SET status=?, approved_at=?, approved_by=?,
                   rejected_at=CASE WHEN ?='rejected' THEN ? ELSE rejected_at END,
                   rejection_reason=CASE WHEN ?='rejected' THEN ? ELSE rejection_reason END,
                   updated_at=? WHERE id=?""",
                (status, stamp if approved_count else None, str(actor_id) if approved_count else None,
                 status, stamp, status, reason, stamp, quote_id),
            )
            self.conn.execute(
                "INSERT INTO audit_logs(user_id, action, entity, detail, created_at) VALUES (?, ?, ?, ?, ?)",
                (actor_id, "quote.decided", "quote", quote_id, stamp),
            )
        return self.get(quote_id)

    def convert(self, quote_id: str, *, actor_id: Any, mechanic_id: Any | None = None) -> dict[str, Any]:
        actor_id = self._actor(actor_id)
        quote = self._row(quote_id)
        if quote["status"] not in {"approved", "partially_approved"}:
            raise WorkOrderError("Somente orçamento aprovado pode virar OS.")
        if quote["converted_work_order_id"]:
            return self.work_orders.get(quote["converted_work_order_id"])
        rows = self.conn.execute(
            """SELECT * FROM quote_items WHERE quote_id=? AND approval_status='approved' ORDER BY id""",
            (quote_id,),
        ).fetchall()
        items = [
            {
                "item_type": row["item_type"],
                "catalog_service_id": row["catalog_service_id"],
                "stock_item_code": row["stock_item_code"],
                "description": row["description"],
                "quantity": row["quantity"],
                "unit": row["unit"],
                "unit_cost": row["unit_cost"],
                "unit_price": row["unit_price"],
                "discount": row["discount"],
            }
            for row in rows
        ]
        order = self.work_orders.create(
            client_id=quote["client_id"], vehicle_id=quote["vehicle_id"],
            actor_id=actor_id, mechanic_id=mechanic_id,
            status="waiting_approval", items=items, requires_approval=True,
        )
        with self.conn:
            self.conn.execute(
                "UPDATE work_orders SET customer_authorized_at=?, customer_authorized_by=? WHERE id=?",
                (self._now(), str(actor_id), order["id"]),
            )
        order = self.work_orders.transition(
            order["id"], to_status="approved", actor_id=actor_id,
            reason=f"Convertida do orçamento {quote_id}",
        )
        with self.conn:
            self.conn.execute(
                "UPDATE quotes SET status='converted', converted_work_order_id=?, updated_at=? WHERE id=?",
                (order["id"], self._now(), quote_id),
            )
            self.conn.execute(
                "INSERT INTO audit_logs(user_id, action, entity, detail, created_at) VALUES (?, ?, ?, ?, ?)",
                (actor_id, "quote.converted", "quote", quote_id, self._now()),
            )
        return order

    def _row(self, quote_id: str) -> sqlite3.Row:
        row = self.conn.execute("SELECT * FROM quotes WHERE id=?", (quote_id,)).fetchone()
        if row is None:
            raise WorkOrderError("Orçamento não encontrado.")
        return row

    def get(self, quote_id: str) -> dict[str, Any]:
        quote = dict(self._row(quote_id))
        quote["items"] = [
            dict(row) for row in self.conn.execute(
                "SELECT * FROM quote_items WHERE quote_id=? ORDER BY id", (quote_id,)
            )
        ]
        return quote


def ensure_quote_schema(connection: sqlite3.Connection) -> None:
    connection.executescript(
        """
        CREATE TABLE IF NOT EXISTS quotes (
            id TEXT PRIMARY KEY, client_id INTEGER NOT NULL, vehicle_id INTEGER NOT NULL,
            status TEXT NOT NULL DEFAULT 'draft', version INTEGER NOT NULL DEFAULT 1,
            valid_until TEXT, subtotal REAL NOT NULL DEFAULT 0,
            discount_total REAL NOT NULL DEFAULT 0, total REAL NOT NULL DEFAULT 0,
            customer_notes TEXT, internal_notes TEXT, approved_at TEXT,
            approved_by TEXT, rejected_at TEXT, rejection_reason TEXT,
            converted_work_order_id TEXT, created_by INTEGER NOT NULL,
            created_at TEXT NOT NULL, updated_at TEXT NOT NULL,
            FOREIGN KEY(client_id) REFERENCES clients(id),
            FOREIGN KEY(vehicle_id) REFERENCES vehicles(id),
            FOREIGN KEY(created_by) REFERENCES users(id)
        );
        CREATE TABLE IF NOT EXISTS quote_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT, quote_id TEXT NOT NULL,
            item_type TEXT NOT NULL, catalog_service_id TEXT, stock_item_code TEXT,
            description TEXT NOT NULL, quantity REAL NOT NULL, unit TEXT NOT NULL,
            unit_cost REAL NOT NULL DEFAULT 0, unit_price REAL NOT NULL DEFAULT 0,
            discount REAL NOT NULL DEFAULT 0, total REAL NOT NULL DEFAULT 0,
            approval_status TEXT NOT NULL DEFAULT 'pending', rejection_reason TEXT,
            FOREIGN KEY(quote_id) REFERENCES quotes(id) ON DELETE CASCADE,
            FOREIGN KEY(catalog_service_id) REFERENCES service_catalog(id),
            FOREIGN KEY(stock_item_code) REFERENCES stock_items(code)
        );
        """
    )
