import sqlite3
import unittest
import base64
import tempfile
from pathlib import Path

from backend.work_order_service import (
    InvalidWorkOrderTransition,
    WorkOrderError,
    WorkOrderService,
    ensure_work_order_schema,
)
from backend.quote_service import QuoteService, ensure_quote_schema
from backend.work_order_inspection_service import WorkOrderInspectionService, ensure_inspection_schema
from backend.operations_service import OperationsService, ensure_operations_schema


class WorkOrderServiceTests(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(":memory:")
        self.db.row_factory = sqlite3.Row
        self.db.execute("PRAGMA foreign_keys = ON")
        self.db.executescript(
            """
            CREATE TABLE users (
                id INTEGER PRIMARY KEY, name TEXT NOT NULL,
                is_mechanic INTEGER NOT NULL DEFAULT 0
            );
            CREATE TABLE clients (id INTEGER PRIMARY KEY, name TEXT NOT NULL);
            CREATE TABLE vehicles (
                id INTEGER PRIMARY KEY, client_id INTEGER NOT NULL,
                plate TEXT NOT NULL UNIQUE,
                FOREIGN KEY(client_id) REFERENCES clients(id)
            );
            CREATE TABLE service_catalog (
                id TEXT PRIMARY KEY, name TEXT NOT NULL
            );
            CREATE TABLE stock_items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                code TEXT NOT NULL UNIQUE, name TEXT NOT NULL,
                stock REAL NOT NULL DEFAULT 0, unit TEXT,
                price REAL NOT NULL DEFAULT 0, cost REAL NOT NULL DEFAULT 0
            );
            CREATE TABLE audit_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER,
                action TEXT NOT NULL, entity TEXT, detail TEXT, created_at TEXT NOT NULL
            );
            INSERT INTO users(id, name, is_mechanic) VALUES
                (1, 'Administrador', 0), (2, 'João Mecânico', 1);
            INSERT INTO clients(id, name) VALUES (10, 'Cliente Teste'), (11, 'Outro Cliente');
            INSERT INTO vehicles(id, client_id, plate) VALUES (20, 10, 'ABC1D23');
            INSERT INTO service_catalog(id, name) VALUES ('srv-1', 'Troca de óleo');
            INSERT INTO stock_items(code, name, stock, unit, price, cost)
                VALUES ('oil-1', 'Óleo 5W30', 4, 'l', 35, 20);
            """
        )
        ensure_work_order_schema(self.db)
        ensure_quote_schema(self.db)
        ensure_inspection_schema(self.db)
        ensure_operations_schema(self.db)
        self.files = Path(tempfile.mkdtemp())
        self.service = WorkOrderService(self.db)
        self.quotes = QuoteService(self.db)
        self.inspection = WorkOrderInspectionService(self.db, self.files)
        self.operations = OperationsService(self.db)

    def tearDown(self):
        self.db.close()

    def payload(self):
        return [
            {
                "item_type": "service",
                "catalog_service_id": "srv-1",
                "description": "Troca de óleo",
                "quantity": 1,
                "unit_price": 120,
            },
            {
                "item_type": "product",
                "stock_item_code": "oil-1",
                "description": "Óleo 5W30",
                "quantity": 4,
                "unit": "l",
                "unit_cost": 20,
                "unit_price": 35,
            },
        ]

    def test_create_validates_relations_and_writes_history(self):
        order = self.service.create(
            client_id=10,
            vehicle_id=20,
            actor_id=1,
            mechanic_id=2,
            status="waiting_approval",
            customer_complaint="Luz de revisão acesa",
            items=self.payload(),
        )

        self.assertTrue(order["id"].startswith("OS-"))
        self.assertEqual(order["status"], "waiting_approval")
        self.assertEqual(order["total"], 260.0)
        self.assertEqual(len(order["items"]), 2)
        self.assertEqual(order["status_history"][0]["to_status"], "waiting_approval")
        self.assertEqual(self.db.execute("SELECT COUNT(*) FROM audit_logs").fetchone()[0], 1)

    def test_transition_records_from_and_to_status(self):
        order = self.service.create(
            client_id=10, vehicle_id=20, actor_id=1,
            items=self.payload(), status="draft",
        )

        approved = self.service.transition(
            order["id"], to_status="waiting_approval", actor_id=1,
        )
        self.assertEqual(approved["status"], "waiting_approval")
        self.service.transition(order["id"], to_status="approved", actor_id=1)
        current = self.service.get(order["id"])
        self.assertEqual(current["status"], "approved")
        self.assertEqual(current["status_history"][-1]["from_status"], "waiting_approval")
        self.assertEqual(current["status_history"][-1]["to_status"], "approved")

    def test_invalid_transition_and_cancel_without_reason_are_rejected(self):
        order = self.service.create(
            client_id=10, vehicle_id=20, actor_id=1,
            items=self.payload(), status="draft",
        )
        with self.assertRaises(InvalidWorkOrderTransition):
            self.service.transition(order["id"], to_status="delivered", actor_id=1)
        with self.assertRaises(InvalidWorkOrderTransition):
            self.service.transition(order["id"], to_status="cancelled", actor_id=1)
        self.assertEqual(self.service.get(order["id"])["status"], "draft")

    def test_vehicle_must_belong_to_client_and_mechanic_must_be_enabled(self):
        with self.assertRaisesRegex(WorkOrderError, "não pertence"):
            self.service.create(
                client_id=11, vehicle_id=20, actor_id=1,
                items=self.payload(),
            )
        with self.assertRaisesRegex(WorkOrderError, "habilitado"):
            self.service.create(
                client_id=10, vehicle_id=20, actor_id=1,
                mechanic_id=1, items=self.payload(),
            )

    def _move_to_execution(self, order_id):
        for status in ("waiting_approval", "approved", "received", "diagnosis", "in_progress"):
            self.service.transition(order_id, to_status=status, actor_id=1)

    def test_entering_execution_consumes_products_and_records_stock_history(self):
        order = self.service.create(
            client_id=10, vehicle_id=20, actor_id=1,
            items=self.payload(), status="draft",
        )

        executing = None
        for status in ("waiting_approval", "approved", "received", "diagnosis"):
            executing = self.service.transition(order["id"], to_status=status, actor_id=1)
        executing = self.service.transition(order["id"], to_status="in_progress", actor_id=1)

        self.assertEqual(executing["status"], "in_progress")
        self.assertEqual(self.db.execute("SELECT stock FROM stock_items WHERE code='oil-1'").fetchone()[0], 0)
        item = self.db.execute(
            "SELECT status, consumed_at FROM work_order_items WHERE stock_item_code='oil-1'"
        ).fetchone()
        self.assertEqual(item["status"], "consumed")
        self.assertIsNotNone(item["consumed_at"])
        movement = self.db.execute(
            "SELECT kind, quantity, previous_stock, resulting_stock, reference_id "
            "FROM stock_movements WHERE reference_id = ?",
            (order["id"],),
        ).fetchone()
        self.assertEqual(tuple(movement), ("exit", -4.0, 4.0, 0.0, order["id"]))
        self.assertEqual(
            self.db.execute(
                "SELECT movement_type FROM work_order_stock_movements WHERE work_order_id=?",
                (order["id"],),
            ).fetchone()[0],
            "consume",
        )

    def test_insufficient_stock_rolls_back_consumption_and_status_transition(self):
        order = self.service.create(
            client_id=10, vehicle_id=20, actor_id=1,
            items=self.payload(), status="draft",
        )
        self.db.execute("UPDATE stock_items SET stock = 2 WHERE code='oil-1'")
        self.db.commit()
        for status in ("waiting_approval", "approved", "received", "diagnosis"):
            self.service.transition(order["id"], to_status=status, actor_id=1)

        with self.assertRaisesRegex(WorkOrderError, "Estoque insuficiente"):
            self.service.transition(order["id"], to_status="in_progress", actor_id=1)

        self.assertEqual(self.service.get(order["id"])["status"], "diagnosis")
        self.assertEqual(self.db.execute("SELECT stock FROM stock_items WHERE code='oil-1'").fetchone()[0], 2)
        self.assertEqual(
            self.db.execute("SELECT COUNT(*) FROM stock_movements").fetchone()[0], 0
        )
        self.assertEqual(
            self.db.execute("SELECT status FROM work_order_items WHERE stock_item_code='oil-1'").fetchone()[0],
            "planned",
        )

    def test_quote_can_be_sent_approved_and_converted_to_work_order(self):
        quote = self.quotes.create(
            client_id=10, vehicle_id=20, actor_id=1, items=self.payload(),
            valid_until="2026-12-31",
        )
        self.assertEqual(quote["status"], "draft")
        self.quotes.send(quote["id"], 1)
        approved = self.quotes.decide(quote["id"], actor_id=1, approved=True)
        self.assertEqual(approved["status"], "approved")
        order = self.quotes.convert(quote["id"], actor_id=1, mechanic_id=2)
        self.assertEqual(order["status"], "approved")
        self.assertEqual(self.quotes.get(quote["id"])["status"], "converted")
        self.assertEqual(self.quotes.get(quote["id"])["converted_work_order_id"], order["id"])

    def test_quote_supports_partial_approval(self):
        quote = self.quotes.create(
            client_id=10, vehicle_id=20, actor_id=1, items=self.payload(),
        )
        self.quotes.send(quote["id"], 1)
        item = self.db.execute(
            "SELECT id FROM quote_items WHERE quote_id=? AND item_type='product'",
            (quote["id"],),
        ).fetchone()
        partial = self.quotes.decide(
            quote["id"], actor_id=1, approved=True,
            item_decisions={str(item["id"]): "rejected"},
            reason="Cliente não aprovou a peça nesta etapa",
        )
        self.assertEqual(partial["status"], "partially_approved")
        order = self.quotes.convert(quote["id"], actor_id=1)
        self.assertEqual(len(order["items"]), 1)
        self.assertEqual(order["items"][0]["item_type"], "service")

    def test_checklist_is_upserted_and_diagnosis_is_audited(self):
        order = self.service.create(client_id=10, vehicle_id=20, actor_id=1, items=self.payload())
        result = self.inspection.save_checklist(order["id"], 1, "intake", [
            {"item_code": "body", "item_label": "Avarias externas", "result": "attention", "notes": "Risco na porta"},
        ])
        self.assertEqual(result["checklists"][0]["result"], "attention")
        self.inspection.save_checklist(order["id"], 1, "intake", [
            {"item_code": "body", "item_label": "Avarias externas", "result": "ok"},
        ])
        self.assertEqual(len(self.inspection.get(order["id"])["checklists"]), 1)
        current = self.inspection.save_diagnosis(order["id"], 1, {
            "complaint": "Ruído", "findings": "Desgaste", "cause": "Uso", "solution": "Substituir peça",
            "diagnostic_status": "completed",
        })
        self.assertEqual(current["diagnostics"][0]["solution"], "Substituir peça")
        self.assertGreaterEqual(self.db.execute("SELECT COUNT(*) FROM audit_logs WHERE action LIKE 'work_order.%'").fetchone()[0], 2)

    def test_attachment_is_written_under_order_directory_and_metadata_saved(self):
        order = self.service.create(client_id=10, vehicle_id=20, actor_id=1, items=self.payload())
        result = self.inspection.save_attachment(order["id"], 1, {
            "attachment_type": "damage_photo", "original_name": "../entrada.jpg",
            "mime_type": "image/jpeg", "content_base64": base64.b64encode(b"fake-image").decode(),
            "description": "Avaria registrada na entrada",
        })
        attachment = result["attachments"][0]
        self.assertEqual(attachment["original_name"], "entrada.jpg")
        self.assertTrue((self.files / attachment["storage_path"]).is_file())
        self.assertTrue(attachment["storage_path"].startswith(f"work-orders/{order['id']}/"))

    def test_schedule_prevents_conflicts_and_converts_to_received_order(self):
        first = self.operations.create_appointment(1, {"client_id": 10, "vehicle_id": 20, "mechanic_id": 2, "bay": "01", "starts_at": "2026-12-01T08:00:00", "ends_at": "2026-12-01T10:00:00", "notes": "Revisão"})
        with self.assertRaisesRegex(WorkOrderError, "Conflito"):
            self.operations.create_appointment(1, {"client_id": 10, "vehicle_id": 20, "mechanic_id": 2, "bay": "02", "starts_at": "2026-12-01T09:00:00", "ends_at": "2026-12-01T11:00:00"})
        converted = self.operations.convert_appointment(first["id"], 1)
        self.assertEqual(converted["appointment"]["status"], "converted")
        self.assertTrue(converted["work_order_id"].startswith("OS-"))

    def test_delivery_warranty_reminder_and_metrics_are_persisted(self):
        order = self.service.create(client_id=10, vehicle_id=20, actor_id=1, items=self.payload(), status="draft")
        for status in ("approved", "received", "diagnosis", "in_progress", "quality_check", "ready"):
            order = self.service.transition(order["id"], to_status=status, actor_id=1, notes="teste")
        delivery = self.operations.deliver(order["id"], 1, {"customer_name": "Cliente Teste", "mileage": 1000, "fuel_level": "1/2", "signed_by": "Cliente Teste", "payment_status": "paid"})
        self.assertEqual(delivery["payment_status"], "paid")
        warranty = self.operations.create_warranty(1, order["id"], {"item_type": "service", "description": "Garantia de 90 dias", "ends_at": "2027-03-01"})
        self.assertEqual(warranty["status"], "active")
        reminder = self.operations.create_reminder(1, {"client_id": 10, "vehicle_id": 20, "due_date": "2027-01-01", "due_mileage": 5000, "description": "Retorno"})
        self.assertEqual(reminder["status"], "pending")
        self.assertEqual(self.operations.metrics()["active_warranties"], 1)

    def test_required_approval_and_additional_item_authorization(self):
        order = self.service.create(client_id=10, vehicle_id=20, actor_id=1, items=self.payload(), requires_approval=True)
        with self.assertRaisesRegex(InvalidWorkOrderTransition, "aprovação"):
            self.service.transition(order["id"], to_status="approved", actor_id=1)
        self.db.execute("UPDATE work_orders SET customer_authorized_at=?, customer_authorized_by=? WHERE id=?", (WorkOrderService.now(), "cliente", order["id"]))
        order = self.service.transition(order["id"], to_status="approved", actor_id=1)
        self.assertEqual(order["status"], "approved")
        order = self.service.add_additional_item(order["id"], 1, {"item_type": "service", "description": "Serviço extra", "quantity": 1, "unit_price": 50})
        item_id = order["items"][-1]["id"]
        order = self.service.authorize_item(order["id"], item_id, 1, "approved", "Cliente confirmou")
        self.assertEqual(order["item_authorizations"][0]["decision"], "approved")

    def test_vehicle_condition_and_time_entry_are_persisted(self):
        order = self.service.create(client_id=10, vehicle_id=20, actor_id=1, items=self.payload())
        result = self.inspection.save_vehicle_condition(order["id"], 1, {"phase": "intake", "mileage": 12345, "fuel_level": "1/2", "damages": "Risco na porta"})
        self.assertEqual(result["odometer_in"], 12345.0)
        result = self.service.add_time_entry(order["id"], 2, {"mechanic_id": 2, "minutes": 90, "notes": "Diagnóstico"})
        self.assertEqual(result["time_entries"][0]["minutes"], 90)

    def test_full_reversal_returns_consumed_stock_and_is_idempotent(self):
        order = self.service.create(client_id=10, vehicle_id=20, actor_id=1, items=self.payload())
        for status in ("approved", "received", "diagnosis", "in_progress"):
            order = self.service.transition(order["id"], to_status=status, actor_id=1, notes="teste")
        self.assertEqual(self.db.execute("SELECT stock FROM stock_items WHERE code='oil-1'").fetchone()[0], 0)
        reversal = self.service.reverse(order["id"], 1, "full_cancellation", "Cliente cancelou o serviço")
        self.assertEqual(reversal["status"], "completed")
        self.assertEqual(reversal["authorized_by"], 1)
        self.assertEqual(reversal["authorized_by_name"], "Administrador")
        audit = self.db.execute("SELECT detail FROM audit_logs WHERE action='work_order.reversed' ORDER BY id DESC LIMIT 1").fetchone()[0]
        self.assertIn('"authorized_by"', audit)
        self.assertIn('"user_id": 1', audit)
        self.assertIn('"name": "Administrador"', audit)
        self.assertEqual(reversal["stock_items_reversed"], 1)
        self.assertEqual(self.db.execute("SELECT stock FROM stock_items WHERE code='oil-1'").fetchone()[0], 4)
        self.assertEqual(self.db.execute("SELECT status FROM work_orders WHERE id=?", (order["id"],)).fetchone()[0], "cancelled")
        again = self.service.reverse(order["id"], 1, "full_cancellation", "Cliente cancelou o serviço")
        self.assertTrue(again["already_completed"])
        self.assertEqual(self.db.execute("SELECT COUNT(*) FROM stock_movements WHERE reference_type='work_order_reversal'").fetchone()[0], 1)


if __name__ == "__main__":
    unittest.main()
