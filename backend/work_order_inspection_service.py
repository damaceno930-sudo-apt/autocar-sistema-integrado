"""Serviços de inspeção, diagnóstico e anexos locais da Ordem de Serviço."""
from __future__ import annotations

import base64
import binascii
import mimetypes
import re
import sqlite3
import uuid
from pathlib import Path
from typing import Any, Mapping

from backend.work_order_service import WorkOrderError, WorkOrderService


class WorkOrderInspectionService:
    CHECKLIST_RESULTS = {"ok", "attention", "damaged", "not_checked", "not_applicable"}
    MAX_ATTACHMENT_BYTES = 10 * 1024 * 1024

    def __init__(self, connection: sqlite3.Connection, storage_root: Path):
        self.conn = connection
        self.conn.row_factory = sqlite3.Row
        self.storage_root = Path(storage_root)
        self.work_orders = WorkOrderService(connection)

    def _actor(self, actor_id: Any) -> int:
        return self.work_orders._validate_actor(actor_id)

    def _ensure_order(self, order_id: str) -> str:
        order_id = str(order_id or "").strip()
        if not order_id or self.conn.execute("SELECT 1 FROM work_orders WHERE id=?", (order_id,)).fetchone() is None:
            raise WorkOrderError("Ordem de Serviço não encontrada.")
        return order_id

    def save_checklist(self, order_id: str, actor_id: Any, checklist_type: str, items: list[Mapping[str, Any]]) -> dict[str, Any]:
        order_id = self._ensure_order(order_id)
        actor_id = self._actor(actor_id)
        checklist_type = str(checklist_type or "intake").strip().lower()
        if checklist_type not in {"intake", "delivery", "inspection"}:
            raise WorkOrderError("Tipo de checklist inválido.")
        if not items:
            raise WorkOrderError("Informe pelo menos um item no checklist.")
        stamp = WorkOrderService.now()
        with self.conn:
            for raw in items:
                code = str(raw.get("item_code", "")).strip()
                label = str(raw.get("item_label", "")).strip()
                result = str(raw.get("result", "not_checked")).strip().lower()
                if not code or not label or result not in self.CHECKLIST_RESULTS:
                    raise WorkOrderError("Item de checklist inválido.")
                self.conn.execute(
                    """INSERT INTO work_order_checklists
                       (work_order_id, checklist_type, item_code, item_label, result,
                        notes, photo_required, checked_by, checked_at)
                       VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                       ON CONFLICT(work_order_id, checklist_type, item_code) DO UPDATE SET
                         item_label=excluded.item_label, result=excluded.result,
                         notes=excluded.notes, photo_required=excluded.photo_required,
                         checked_by=excluded.checked_by, checked_at=excluded.checked_at""",
                    (order_id, checklist_type, code, label, result,
                     str(raw.get("notes") or "").strip() or None,
                     1 if raw.get("photo_required") else 0, actor_id, stamp),
                )
            self._audit(actor_id, "work_order.checklist_saved", order_id, stamp)
        return self.get(order_id)

    def save_diagnosis(self, order_id: str, actor_id: Any, data: Mapping[str, Any]) -> dict[str, Any]:
        order_id = self._ensure_order(order_id)
        actor_id = self._actor(actor_id)
        status = str(data.get("diagnostic_status", "completed")).strip().lower()
        if status not in {"open", "confirmed", "inconclusive", "completed"}:
            raise WorkOrderError("Status do diagnóstico inválido.")
        stamp = WorkOrderService.now()
        with self.conn:
            self.conn.execute(
                """INSERT INTO work_order_diagnostics
                   (work_order_id, complaint, findings, cause, solution, recommendations,
                    diagnostic_status, performed_by, performed_at)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (order_id, str(data.get("complaint") or "").strip() or None,
                 str(data.get("findings") or "").strip() or None,
                 str(data.get("cause") or "").strip() or None,
                 str(data.get("solution") or "").strip() or None,
                 str(data.get("recommendations") or "").strip() or None,
                 status, actor_id, stamp),
            )
            self._audit(actor_id, "work_order.diagnosis_saved", order_id, stamp)
        return self.get(order_id)

    def save_vehicle_condition(self, order_id: str, actor_id: Any, data: Mapping[str, Any]) -> dict[str, Any]:
        order_id = self._ensure_order(order_id)
        actor_id = self._actor(actor_id)
        phase = str(data.get("phase") or "intake").lower()
        if phase not in {"intake", "delivery"}:
            raise WorkOrderError("Fase da inspeção inválida.")
        mileage = data.get("mileage")
        if mileage is not None and float(mileage) < 0:
            raise WorkOrderError("Quilometragem inválida.")
        suffix = "in" if phase == "intake" else "out"
        observation = "initial_observation" if phase == "intake" else "final_observation"
        stamp = WorkOrderService.now()
        with self.conn:
            self.conn.execute(f"UPDATE work_orders SET odometer_{suffix}=?, fuel_level_{suffix}=?, {observation}=?, updated_by=?, updated_at=? WHERE id=?", (mileage, data.get("fuel_level"), data.get("damages"), actor_id, stamp, order_id))
            self._audit(actor_id, "work_order.vehicle_condition_saved", order_id, stamp)
        return self.work_orders.get(order_id)

    def save_attachment(self, order_id: str, actor_id: Any, data: Mapping[str, Any]) -> dict[str, Any]:
        order_id = self._ensure_order(order_id)
        actor_id = self._actor(actor_id)
        original_name = Path(str(data.get("original_name") or "anexo")).name
        if not original_name or original_name in {".", ".."}:
            raise WorkOrderError("Nome de anexo inválido.")
        encoded = str(data.get("content_base64") or "")
        if "," in encoded and encoded.lower().startswith("data:"):
            encoded = encoded.split(",", 1)[1]
        try:
            content = base64.b64decode(encoded, validate=True)
        except (ValueError, binascii.Error) as exc:
            raise WorkOrderError("Conteúdo do anexo não é Base64 válido.") from exc
        if not content:
            raise WorkOrderError("O anexo está vazio.")
        if len(content) > self.MAX_ATTACHMENT_BYTES:
            raise WorkOrderError("O anexo excede o limite de 10 MB.")
        attachment_type = str(data.get("attachment_type") or "other").strip().lower()
        if attachment_type not in {"damage_photo", "diagnostic_photo", "document", "signature", "other"}:
            raise WorkOrderError("Tipo de anexo inválido.")
        suffix = Path(original_name).suffix.lower()[:10]
        safe_id = uuid.uuid4().hex
        relative = Path("work-orders") / order_id / f"{safe_id}{suffix}"
        target = self.storage_root / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(content)
        stamp = WorkOrderService.now()
        try:
            with self.conn:
                self.conn.execute(
                    """INSERT INTO work_order_attachments
                       (work_order_id, attachment_type, original_name, storage_path,
                        mime_type, file_size, description, uploaded_by, created_at)
                       VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                    (order_id, attachment_type, original_name, relative.as_posix(),
                     str(data.get("mime_type") or mimetypes.guess_type(original_name)[0] or "application/octet-stream"),
                     len(content), str(data.get("description") or "").strip() or None,
                     actor_id, stamp),
                )
                self._audit(actor_id, "work_order.attachment_saved", order_id, stamp)
        except Exception:
            target.unlink(missing_ok=True)
            raise
        return self.get(order_id)

    def get(self, order_id: str) -> dict[str, Any]:
        order_id = self._ensure_order(order_id)
        return {
            "checklists": [dict(row) for row in self.conn.execute(
                "SELECT * FROM work_order_checklists WHERE work_order_id=? ORDER BY checklist_type, id", (order_id,)
            )],
            "diagnostics": [dict(row) for row in self.conn.execute(
                "SELECT * FROM work_order_diagnostics WHERE work_order_id=? ORDER BY id DESC", (order_id,)
            )],
            "attachments": [dict(row) for row in self.conn.execute(
                "SELECT id, work_order_id, attachment_type, original_name, storage_path, mime_type, file_size, description, uploaded_by, created_at FROM work_order_attachments WHERE work_order_id=? ORDER BY id DESC", (order_id,)
            )],
        }

    def _audit(self, actor_id: int, action: str, order_id: str, stamp: str) -> None:
        self.conn.execute(
            "INSERT INTO audit_logs(user_id, action, entity, detail, created_at) VALUES (?, ?, ?, ?, ?)",
            (actor_id, action, "work_order", order_id, stamp),
        )


def ensure_inspection_schema(connection: sqlite3.Connection) -> None:
    connection.executescript(
        """
        CREATE TABLE IF NOT EXISTS work_order_checklists (
            id INTEGER PRIMARY KEY AUTOINCREMENT, work_order_id TEXT NOT NULL,
            checklist_type TEXT NOT NULL, item_code TEXT NOT NULL, item_label TEXT NOT NULL,
            result TEXT NOT NULL DEFAULT 'not_checked', notes TEXT,
            photo_required INTEGER NOT NULL DEFAULT 0, checked_by INTEGER, checked_at TEXT,
            UNIQUE(work_order_id, checklist_type, item_code),
            FOREIGN KEY(work_order_id) REFERENCES work_orders(id) ON DELETE CASCADE,
            FOREIGN KEY(checked_by) REFERENCES users(id)
        );
        CREATE TABLE IF NOT EXISTS work_order_diagnostics (
            id INTEGER PRIMARY KEY AUTOINCREMENT, work_order_id TEXT NOT NULL,
            complaint TEXT, findings TEXT, cause TEXT, solution TEXT,
            recommendations TEXT, diagnostic_status TEXT NOT NULL DEFAULT 'open',
            performed_by INTEGER, performed_at TEXT,
            FOREIGN KEY(work_order_id) REFERENCES work_orders(id) ON DELETE CASCADE,
            FOREIGN KEY(performed_by) REFERENCES users(id)
        );
        CREATE TABLE IF NOT EXISTS work_order_attachments (
            id INTEGER PRIMARY KEY AUTOINCREMENT, work_order_id TEXT NOT NULL,
            attachment_type TEXT NOT NULL, original_name TEXT NOT NULL,
            storage_path TEXT NOT NULL, mime_type TEXT, file_size INTEGER,
            description TEXT, uploaded_by INTEGER NOT NULL, created_at TEXT NOT NULL,
            FOREIGN KEY(work_order_id) REFERENCES work_orders(id) ON DELETE CASCADE,
            FOREIGN KEY(uploaded_by) REFERENCES users(id)
        );
        """
    )
