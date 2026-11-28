"""Serviço de domínio para o ciclo de vida da Ordem de Serviço.

O módulo não depende do servidor HTTP. Ele recebe uma conexão SQLite já aberta,
usa transações locais e pode ser chamado pelos handlers da API ou por testes.
A criação da OS não baixa estoque: apenas registra os itens planejados. O
consumo/reserva de estoque deve ocorrer em uma operação explícita posterior.
"""
from __future__ import annotations

from datetime import datetime, timezone
import json
import secrets
import sqlite3
from typing import Any, Iterable, Mapping


class WorkOrderError(Exception):
    """Erro de regra de negócio da Ordem de Serviço."""


class WorkOrderNotFound(WorkOrderError):
    """A OS solicitada não existe."""


class InvalidWorkOrderTransition(WorkOrderError):
    """A transição solicitada não é permitida."""


class WorkOrderService:
    """Gerencia criação e transição de status de Ordens de Serviço."""

    STATUSES = {
        "draft",
        "waiting_approval",
        "approved",
        "scheduled",
        "received",
        "diagnosis",
        "in_progress",
        "waiting_parts",
        "waiting_customer",
        "quality_check",
        "ready",
        "delivered",
        "cancelled",
    }

    TRANSITIONS: dict[str, frozenset[str]] = {
        "draft": frozenset({"waiting_approval", "approved", "cancelled"}),
        "waiting_approval": frozenset({"approved", "draft", "cancelled"}),
        "approved": frozenset({"scheduled", "received", "cancelled"}),
        "scheduled": frozenset({"received", "cancelled"}),
        "received": frozenset({"diagnosis", "cancelled"}),
        "diagnosis": frozenset({"in_progress", "waiting_parts", "waiting_customer", "cancelled"}),
        "in_progress": frozenset({"waiting_parts", "waiting_customer", "quality_check", "cancelled"}),
        "waiting_parts": frozenset({"in_progress", "cancelled"}),
        "waiting_customer": frozenset({"in_progress", "cancelled"}),
        "quality_check": frozenset({"in_progress", "ready", "cancelled"}),
        "ready": frozenset({"delivered", "in_progress", "cancelled"}),
        "delivered": frozenset(),
        "cancelled": frozenset(),
    }

    def __init__(self, connection: sqlite3.Connection):
        self.conn = connection
        self.conn.row_factory = sqlite3.Row

    @staticmethod
    def now() -> str:
        return datetime.now(timezone.utc).isoformat()

    @staticmethod
    def _new_id(prefix: str = "OS") -> str:
        stamp = datetime.now(timezone.utc).strftime("%Y%m%d%H%M%S")
        return f"{prefix}-{stamp}-{secrets.token_hex(3).upper()}"

    @staticmethod
    def _money(value: Any) -> float:
        try:
            amount = round(float(value or 0), 2)
        except (TypeError, ValueError) as exc:
            raise WorkOrderError("Valor monetário inválido.") from exc
        if amount < 0:
            raise WorkOrderError("Valor monetário não pode ser negativo.")
        return amount

    @staticmethod
    def _quantity(value: Any) -> float:
        try:
            quantity = float(value)
        except (TypeError, ValueError) as exc:
            raise WorkOrderError("Quantidade inválida.") from exc
        if quantity <= 0:
            raise WorkOrderError("A quantidade deve ser maior que zero.")
        return quantity

    def _required_id(self, value: Any, field: str) -> int:
        try:
            parsed = int(value)
        except (TypeError, ValueError) as exc:
            raise WorkOrderError(f"{field} inválido.") from exc
        if parsed <= 0:
            raise WorkOrderError(f"{field} inválido.")
        return parsed

    def _validate_client_vehicle(self, client_id: Any, vehicle_id: Any) -> tuple[sqlite3.Row, sqlite3.Row]:
        client_id = self._required_id(client_id, "Cliente")
        vehicle_id = self._required_id(vehicle_id, "Veículo")
        client = self.conn.execute("SELECT * FROM clients WHERE id = ?", (client_id,)).fetchone()
        if client is None:
            raise WorkOrderError("Cliente não encontrado.")
        vehicle = self.conn.execute(
            "SELECT * FROM vehicles WHERE id = ? AND client_id = ?",
            (vehicle_id, client_id),
        ).fetchone()
        if vehicle is None:
            raise WorkOrderError("Veículo não encontrado ou não pertence ao cliente informado.")
        return client, vehicle

    def _validate_actor(self, actor_id: Any) -> int:
        actor_id = self._required_id(actor_id, "Usuário")
        if self.conn.execute("SELECT 1 FROM users WHERE id = ?", (actor_id,)).fetchone() is None:
            raise WorkOrderError("Usuário responsável não encontrado.")
        return actor_id

    def _validate_mechanic(self, mechanic_id: Any | None) -> int | None:
        if mechanic_id in (None, "", 0, "0"):
            return None
        mechanic_id = self._required_id(mechanic_id, "Mecânico")
        row = self.conn.execute(
            "SELECT is_mechanic FROM users WHERE id = ?", (mechanic_id,)
        ).fetchone()
        if row is None:
            raise WorkOrderError("Mecânico não encontrado.")
        if not bool(row["is_mechanic"]):
            raise WorkOrderError("O usuário selecionado não está habilitado como mecânico.")
        return mechanic_id

    def _normalize_items(self, items: Iterable[Mapping[str, Any]]) -> list[dict[str, Any]]:
        normalized: list[dict[str, Any]] = []
        for index, raw in enumerate(items or [], start=1):
            if not isinstance(raw, Mapping):
                raise WorkOrderError(f"Item {index} inválido.")
            item_type = str(raw.get("item_type", raw.get("type", ""))).strip().lower()
            if item_type not in {"service", "product", "labor"}:
                raise WorkOrderError(f"Tipo inválido no item {index}.")
            description = str(raw.get("description", raw.get("name", ""))).strip()
            if not description:
                raise WorkOrderError(f"Descrição obrigatória no item {index}.")
            quantity = self._quantity(raw.get("quantity", 1))
            unit_price = self._money(raw.get("unit_price", raw.get("price", 0)))
            unit_cost = self._money(raw.get("unit_cost", raw.get("cost", 0)))
            discount = self._money(raw.get("discount", 0))
            gross = round(quantity * unit_price, 2)
            if discount > gross:
                raise WorkOrderError(f"Desconto maior que o total bruto no item {index}.")

            service_id = raw.get("catalog_service_id")
            stock_code = raw.get("stock_item_code", raw.get("code"))
            if item_type == "service":
                if service_id:
                    exists = self.conn.execute(
                        "SELECT 1 FROM service_catalog WHERE id = ?", (str(service_id),)
                    ).fetchone()
                    if exists is None:
                        raise WorkOrderError(f"Serviço do item {index} não encontrado.")
                stock_code = None
            elif item_type == "product":
                if not stock_code:
                    raise WorkOrderError(f"Código do produto obrigatório no item {index}.")
                exists = self.conn.execute(
                    "SELECT 1 FROM stock_items WHERE code = ?", (str(stock_code),)
                ).fetchone()
                if exists is None:
                    raise WorkOrderError(f"Produto do item {index} não encontrado.")
                service_id = None
            else:
                service_id = None
                stock_code = None

            normalized.append({
                "item_type": item_type,
                "catalog_service_id": str(service_id) if service_id else None,
                "stock_item_code": str(stock_code) if stock_code else None,
                "description": description,
                "quantity": quantity,
                "unit": str(raw.get("unit") or "un."),
                "unit_cost": unit_cost,
                "unit_price": unit_price,
                "discount": discount,
                "total": round(gross - discount, 2),
            })
        if not normalized:
            raise WorkOrderError("A Ordem de Serviço precisa ter pelo menos um item.")
        return normalized

    def create(
        self,
        *,
        client_id: Any,
        vehicle_id: Any,
        actor_id: Any,
        items: Iterable[Mapping[str, Any]],
        mechanic_id: Any | None = None,
        status: str = "draft",
        priority: str = "normal",
        expected_delivery_at: str | None = None,
        customer_complaint: str | None = None,
        initial_observation: str | None = None,
        odometer_in: Any | None = None,
        bay: str | None = None,
        requires_approval: bool = False,
        legacy_source_id: str | None = None,
    ) -> dict[str, Any]:
        """Cria uma OS e seu histórico inicial em uma única transação."""
        status = str(status).strip().lower()
        if status not in {"draft", "waiting_approval"}:
            raise WorkOrderError("Uma nova OS deve iniciar como rascunho ou aguardando aprovação.")
        if priority not in {"low", "normal", "high", "urgent"}:
            raise WorkOrderError("Prioridade inválida.")
        client, vehicle = self._validate_client_vehicle(client_id, vehicle_id)
        actor_id = self._validate_actor(actor_id)
        mechanic_id = self._validate_mechanic(mechanic_id)
        normalized_items = self._normalize_items(items)
        if odometer_in is not None and float(odometer_in) < 0:
            raise WorkOrderError("Quilometragem de entrada inválida.")

        order_id = self._new_id()
        stamp = self.now()
        subtotal = round(sum(item["total"] for item in normalized_items), 2)
        try:
            with self.conn:
                self.conn.execute(
                    """INSERT INTO work_orders (
                        id, client_id, vehicle_id, status, priority, opened_at,
                        expected_delivery_at, odometer_in, customer_complaint,
                        initial_observation, assigned_mechanic_id, bay, subtotal,
                        total, requires_approval, legacy_source_id, created_by, updated_by, created_at, updated_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                    (
                        order_id, int(client["id"]), int(vehicle["id"]), status,
                        priority, stamp, expected_delivery_at,
                        float(odometer_in) if odometer_in is not None else None,
                        (customer_complaint or "").strip() or None,
                        (initial_observation or "").strip() or None,
                        mechanic_id, (bay or "").strip() or None,
                        subtotal, subtotal, 1 if requires_approval else 0, legacy_source_id,
                        actor_id, actor_id, stamp, stamp,
                    ),
                )
                for item in normalized_items:
                    self.conn.execute(
                        """INSERT INTO work_order_items (
                            work_order_id, item_type, catalog_service_id,
                            stock_item_code, description, quantity, unit,
                            unit_cost, unit_price, discount, total, status,
                            created_by, created_at
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'planned', ?, ?)""",
                        (
                            order_id, item["item_type"], item["catalog_service_id"],
                            item["stock_item_code"], item["description"],
                            item["quantity"], item["unit"], item["unit_cost"],
                            item["unit_price"], item["discount"], item["total"],
                            actor_id, stamp,
                        ),
                    )
                self._write_status_history(order_id, None, status, actor_id, "OS criada", stamp)
                self._write_audit(actor_id, "work_order.created", "work_order", order_id, stamp)
        except sqlite3.IntegrityError as exc:
            raise WorkOrderError("Não foi possível criar a Ordem de Serviço.") from exc
        return self.get(order_id)

    def transition(
        self,
        order_id: str,
        *,
        to_status: str,
        actor_id: Any,
        reason: str | None = None,
        notes: str | None = None,
    ) -> dict[str, Any]:
        """Executa uma transição permitida e registra histórico/auditoria."""
        order_id = str(order_id or "").strip()
        to_status = str(to_status or "").strip().lower()
        if to_status not in self.STATUSES:
            raise InvalidWorkOrderTransition("Status de destino inválido.")
        actor_id = self._validate_actor(actor_id)
        order = self.conn.execute(
            "SELECT id, status, requires_approval, customer_authorized_at FROM work_orders WHERE id = ?", (order_id,)
        ).fetchone()
        if order is None:
            raise WorkOrderNotFound("Ordem de Serviço não encontrada.")
        from_status = str(order["status"])
        if to_status not in self.TRANSITIONS.get(from_status, frozenset()):
            raise InvalidWorkOrderTransition(
                f"Transição não permitida: {from_status} → {to_status}."
            )
        if to_status == "approved" and bool(order["requires_approval"]) and not order["customer_authorized_at"]:
            raise InvalidWorkOrderTransition("A OS exige aprovação do cliente antes de ser liberada.")
        if to_status == "in_progress":
            pending = self.conn.execute("SELECT COUNT(*) FROM work_order_item_authorizations WHERE work_order_id=? AND decision!='approved'", (order_id,)).fetchone()[0]
            if pending:
                raise InvalidWorkOrderTransition("Existem serviços adicionais sem autorização do cliente.")
        if to_status == "cancelled" and not (reason or notes):
            raise InvalidWorkOrderTransition("O cancelamento exige motivo ou observação.")

        stamp = self.now()
        with self.conn:
            if to_status == "in_progress":
                self._consume_planned_parts(order_id, actor_id, stamp)
            self.conn.execute(
                """UPDATE work_orders
                   SET status = ?, updated_by = ?, updated_at = ?,
                       cancelled_at = CASE WHEN ? = 'cancelled' THEN ? ELSE cancelled_at END,
                       completed_at = CASE WHEN ? = 'ready' THEN ? ELSE completed_at END,
                       delivered_at = CASE WHEN ? = 'delivered' THEN ? ELSE delivered_at END
                 WHERE id = ?""",
                (
                    to_status, actor_id, stamp, to_status, stamp,
                    to_status, stamp, to_status, stamp, order_id,
                ),
            )
            self._write_status_history(order_id, from_status, to_status, actor_id, reason or notes, stamp)
            self._write_audit(actor_id, "work_order.status_changed", "work_order", order_id, stamp, {
                "from": from_status, "to": to_status, "reason": reason, "notes": notes,
            })
        return self.get(order_id)

    def reverse(self, order_id: str, actor_id: Any, reversal_type: str, reason: str, payment_method: str | None = None) -> dict[str, Any]:
        """Reverte pagamento ou cancela a OS com devolução de estoque atomically."""
        actor_id = self._validate_actor(actor_id)
        reversal_type = str(reversal_type or "").lower()
        reason = str(reason or "").strip()[:500]
        if reversal_type not in {"payment", "full_cancellation"}:
            raise WorkOrderError("Tipo de reversão inválido.")
        if not reason:
            raise WorkOrderError("A reversão exige um motivo.")
        order = self.get(order_id)
        actor = self.conn.execute("SELECT * FROM users WHERE id=?", (actor_id,)).fetchone()
        if actor is None:
            raise WorkOrderError("Usuário autorizador não encontrado.")
        actor_data = dict(actor)
        authorization_snapshot = {
            "user_id": actor_id,
            "name": actor_data.get("name") or "Não informado",
            "login": actor_data.get("login") or "Não informado",
            "role": actor_data.get("role") or "Não informado",
            "authorized_at": self.now(),
        }
        existing = self.conn.execute("SELECT * FROM work_order_reversals WHERE work_order_id=? AND reversal_type=?", (order_id, reversal_type)).fetchone()
        if existing:
            result = dict(existing)
            result["already_completed"] = result["status"] == "completed"
            result["work_order"] = self.get(order_id)
            return result
        stamp = self.now()
        reversal_id = self._new_id("REV")
        reversed_amount = 0.0
        stock_quantity = 0.0
        stock_items = []
        try:
            self.conn.execute("BEGIN IMMEDIATE")
            self.conn.execute("INSERT INTO work_order_reversals(id,work_order_id,reversal_type,reason,status,reversed_amount,stock_quantity,authorized_by,authorized_by_name,authorized_by_login,authorized_by_role,created_by,created_at) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)", (reversal_id, order_id, reversal_type, reason, "processing", 0, 0, actor_id, authorization_snapshot["name"], authorization_snapshot["login"], authorization_snapshot["role"], actor_id, stamp))
            finance_exists = self.conn.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='accounts_receivable'").fetchone() is not None
            if finance_exists:
                receivables = self.conn.execute("SELECT * FROM accounts_receivable WHERE order_id=? AND status!='cancelled'", (order_id,)).fetchall()
                reversed_amount = round(sum(float(row["paid_amount"] or 0) for row in receivables), 2)
                if reversed_amount > 0:
                    register = self.conn.execute("SELECT * FROM cash_registers WHERE status='open' ORDER BY id DESC LIMIT 1").fetchone()
                    if not register:
                        raise WorkOrderError("Abra o caixa para registrar o estorno financeiro.")
                    for row in receivables:
                        paid = float(row["paid_amount"] or 0)
                        if paid <= 0:
                            continue
                        self.conn.execute("UPDATE accounts_receivable SET paid_amount=0, paid_at=NULL, status='pending' WHERE id=?", (row["id"],))
                        self.conn.execute("INSERT INTO cash_movements(id,register_id,kind,description,amount,payment_method,reference_type,reference_id,created_by,created_at) VALUES(?,?,?,?,?,?,?,?,?,?)", (self._new_id("MOV"), register["id"], "expense", f"Estorno do pagamento da OS {order_id}", paid, payment_method or row["payment_method"] or "Estorno", "work_order_payment_reversal", row["id"], actor_id, stamp))
                if reversal_type == "full_cancellation":
                    self.conn.execute("UPDATE accounts_receivable SET status='cancelled' WHERE order_id=? AND paid_amount=0 AND status!='cancelled'", (order_id,))
            if reversal_type == "full_cancellation":
                stock_items = self.conn.execute("SELECT * FROM work_order_stock_movements WHERE work_order_id=? AND movement_type='consume' AND reversed_at IS NULL ORDER BY id", (order_id,)).fetchall()
                for movement in stock_items:
                    stock = self.conn.execute("SELECT code,stock,cost FROM stock_items WHERE code=?", (movement["stock_item_code"],)).fetchone()
                    if not stock:
                        raise WorkOrderError(f"Produto {movement['stock_item_code']} não encontrado no estoque.")
                    quantity = float(movement["quantity"] or 0)
                    previous = float(stock["stock"] or 0)
                    resulting = round(previous + quantity, 4)
                    self.conn.execute("UPDATE stock_items SET stock=? WHERE code=?", (resulting, stock["code"]))
                    stock_movement_id = self._new_id("MOV")
                    self.conn.execute("INSERT INTO stock_movements(id,item_code,kind,quantity,previous_stock,resulting_stock,unit_cost,reason,reference_type,reference_id,created_by,created_at) VALUES(?,?, 'entry', ?, ?, ?, ?, ?, 'work_order_reversal', ?, ?, ?)", (stock_movement_id, stock["code"], quantity, previous, resulting, float(movement["unit_cost"] or stock["cost"] or 0), f"Estorno da Ordem de Serviço {order_id}", order_id, actor_id, stamp))
                    self.conn.execute("UPDATE work_order_stock_movements SET reversed_at=? WHERE id=?", (stamp, movement["id"]))
                    self.conn.execute("UPDATE work_order_items SET status='reversed', cancelled_at=? WHERE id=?", (stamp, movement["work_order_item_id"]))
                    stock_quantity += quantity
                self.conn.execute("UPDATE work_order_items SET status='cancelled', cancelled_at=? WHERE work_order_id=? AND status NOT IN ('reversed','cancelled')", (stamp, order_id))
                self.conn.execute("UPDATE work_orders SET status='cancelled', cancelled_at=?, updated_by=?, updated_at=? WHERE id=?", (stamp, actor_id, stamp, order_id))
                self._write_status_history(order_id, order.get("status"), "cancelled", actor_id, reason, stamp)
            elif finance_exists and self.conn.execute("SELECT 1 FROM work_order_deliveries WHERE work_order_id=?", (order_id,)).fetchone():
                self.conn.execute("UPDATE work_order_deliveries SET payment_status='pending' WHERE work_order_id=?", (order_id,))
            self.conn.execute("UPDATE work_order_reversals SET status='completed', reversed_amount=?, stock_quantity=? WHERE id=?", (reversed_amount, stock_quantity, reversal_id))
            audit_detail = {"work_order_id": order_id, "reversal_id": reversal_id, "type": reversal_type, "amount": reversed_amount, "stock_quantity": stock_quantity, "reason": reason, "authorized_by": authorization_snapshot, "order_status_before": order.get("status"), "order_status_after": "cancelled" if reversal_type == "full_cancellation" else order.get("status")}
            self._write_audit(actor_id, "work_order.reversed", "work_order", order_id, stamp, json.dumps(audit_detail, ensure_ascii=False, sort_keys=True))
            self.conn.commit()
        except Exception:
            self.conn.rollback()
            raise
        result = dict(self.conn.execute("SELECT * FROM work_order_reversals WHERE id=?", (reversal_id,)).fetchone())
        result.update({"already_completed": False, "work_order": self.get(order_id), "stock_items_reversed": len(stock_items)})
        return result

    def _consume_planned_parts(self, order_id: str, actor_id: int, stamp: str) -> None:
        """Baixa, em uma transação, os produtos planejados da OS.

        A função é chamada somente ao entrar em ``in_progress``. Itens já
        consumidos são ignorados, evitando baixa duplicada em uma reentrada
        futura. Se um único item não tiver saldo suficiente, uma exceção
        interrompe a transação inteira: nenhum produto nem status é alterado.
        """
        items = self.conn.execute(
            """SELECT id, stock_item_code, description, quantity, unit_cost
               FROM work_order_items
               WHERE work_order_id = ? AND item_type = 'product' AND status = 'planned'
               ORDER BY id""",
            (order_id,),
        ).fetchall()
        for item in items:
            stock = self.conn.execute(
                "SELECT code, stock, unit, cost FROM stock_items WHERE code = ?",
                (item["stock_item_code"],),
            ).fetchone()
            if stock is None:
                raise WorkOrderError(
                    f"Produto {item['stock_item_code']} não encontrado no estoque."
                )
            quantity = float(item["quantity"])
            previous = float(stock["stock"] or 0)
            if previous < quantity:
                raise WorkOrderError(
                    f"Estoque insuficiente para {item['description']}: "
                    f"disponível {previous:g}, necessário {quantity:g}."
                )
            resulting = round(previous - quantity, 4)
            movement_id = self._new_id("MOV")
            unit_cost = float(item["unit_cost"] or stock["cost"] or 0)
            self.conn.execute(
                "UPDATE stock_items SET stock = ? WHERE code = ?",
                (resulting, stock["code"]),
            )
            self.conn.execute(
                """INSERT INTO stock_movements (
                    id, item_code, kind, quantity, previous_stock, resulting_stock,
                    unit_cost, reason, reference_type, reference_id, created_by, created_at
                ) VALUES (?, ?, 'exit', ?, ?, ?, ?, ?, 'work_order', ?, ?, ?)""",
                (
                    movement_id, stock["code"], -quantity, previous, resulting,
                    unit_cost, f"Consumo na Ordem de Serviço {order_id}",
                    order_id, actor_id, stamp,
                ),
            )
            self.conn.execute(
                """INSERT INTO work_order_stock_movements (
                    id, work_order_id, work_order_item_id, stock_item_code,
                    movement_type, quantity, unit_cost, stock_movement_id,
                    created_by, created_at
                ) VALUES (?, ?, ?, ?, 'consume', ?, ?, ?, ?, ?)""",
                (
                    self._new_id("WOM"), order_id, item["id"], stock["code"],
                    quantity, unit_cost, movement_id, actor_id, stamp,
                ),
            )
            self.conn.execute(
                """UPDATE work_order_items
                   SET status = 'consumed', consumed_at = ?
                 WHERE id = ? AND status = 'planned'""",
                (stamp, item["id"]),
            )

    def add_additional_item(self, order_id: str, actor_id: Any, item: Mapping[str, Any]) -> dict[str, Any]:
        order = self.get(order_id)
        actor_id = self._validate_actor(actor_id)
        normalized = self._normalize_items([item])[0]
        stamp = self.now()
        with self.conn:
            cursor = self.conn.execute(
                """INSERT INTO work_order_items(work_order_id,item_type,catalog_service_id,stock_item_code,description,quantity,unit,unit_cost,unit_price,discount,total,status,created_by,created_at)
                   VALUES(?,?,?,?,?,?,?,?,?,?,?,'planned',?,?)""",
                (order_id, normalized["item_type"], normalized["catalog_service_id"], normalized["stock_item_code"], normalized["description"], normalized["quantity"], normalized["unit"], normalized["unit_cost"], normalized["unit_price"], normalized["discount"], normalized["total"], actor_id, stamp),
            )
            item_id = cursor.lastrowid
            self._write_audit(actor_id, "work_order.additional_item_created", "work_order", order_id, stamp, {"item_id": item_id})
        return self.get(order_id)

    def authorize_item(self, order_id: str, item_id: Any, actor_id: Any, decision: str, reason: str | None = None) -> dict[str, Any]:
        self.get(order_id); actor_id = self._validate_actor(actor_id)
        decision = str(decision or "").lower()
        if decision not in {"approved", "rejected"}: raise WorkOrderError("Decisão de item inválida.")
        item = self.conn.execute("SELECT id FROM work_order_items WHERE id=? AND work_order_id=?", (item_id, order_id)).fetchone()
        if not item: raise WorkOrderError("Item adicional não encontrado.")
        with self.conn:
            self.conn.execute("INSERT INTO work_order_item_authorizations(work_order_id,work_order_item_id,decision,reason,authorized_by,authorized_at) VALUES(?,?,?,?,?,?) ON CONFLICT(work_order_item_id) DO UPDATE SET decision=excluded.decision,reason=excluded.reason,authorized_by=excluded.authorized_by,authorized_at=excluded.authorized_at", (order_id, item_id, decision, reason, actor_id, self.now()))
            self._write_audit(actor_id, "work_order.additional_item_decided", "work_order", order_id, self.now(), {"item_id": item_id, "decision": decision})
        return self.get(order_id)

    def add_time_entry(self, order_id: str, actor_id: Any, data: Mapping[str, Any]) -> dict[str, Any]:
        self.get(order_id); actor_id = self._validate_actor(actor_id)
        started = str(data.get("started_at") or self.now()); ended = data.get("ended_at")
        minutes = int(data.get("minutes") or 0)
        if minutes < 0: raise WorkOrderError("Tempo informado inválido.")
        with self.conn:
            cursor = self.conn.execute("INSERT INTO work_order_time_entries(work_order_id,mechanic_id,started_at,ended_at,minutes,notes,created_by) VALUES(?,?,?,?,?,?,?)", (order_id, data.get("mechanic_id"), started, ended, minutes, data.get("notes"), actor_id))
            self._write_audit(actor_id, "work_order.time_recorded", "work_order", order_id, self.now(), {"entry_id": cursor.lastrowid})
        return self.get(order_id)

    def get(self, order_id: str) -> dict[str, Any]:
        row = self.conn.execute("SELECT * FROM work_orders WHERE id = ?", (order_id,)).fetchone()
        if row is None:
            raise WorkOrderNotFound("Ordem de Serviço não encontrada.")
        result = dict(row)
        result["items"] = [
            dict(item) for item in self.conn.execute(
                "SELECT * FROM work_order_items WHERE work_order_id = ? ORDER BY id",
                (order_id,),
            )
        ]
        result["status_history"] = [
            dict(item) for item in self.conn.execute(
                """SELECT * FROM work_order_status_history
                   WHERE work_order_id = ? ORDER BY id""",
                (order_id,),
            )
        ]
        result["item_authorizations"] = [dict(item) for item in self.conn.execute("SELECT * FROM work_order_item_authorizations WHERE work_order_id=? ORDER BY id", (order_id,))]
        result["time_entries"] = [dict(item) for item in self.conn.execute("SELECT * FROM work_order_time_entries WHERE work_order_id=? ORDER BY id", (order_id,))]
        return result

    def _write_status_history(
        self, order_id: str, from_status: str | None, to_status: str,
        actor_id: int, notes: str | None, stamp: str,
    ) -> None:
        self.conn.execute(
            """INSERT INTO work_order_status_history
               (work_order_id, from_status, to_status, reason, changed_by, changed_at)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (order_id, from_status, to_status, notes, actor_id, stamp),
        )

    def _write_audit(
        self, actor_id: int, action: str, entity: str, entity_id: str,
        stamp: str, detail: Mapping[str, Any] | None = None,
    ) -> None:
        self.conn.execute(
            """INSERT INTO audit_logs(user_id, action, entity, detail, created_at)
               VALUES (?, ?, ?, ?, ?)""",
            (actor_id, action, entity, entity_id if detail is None else str(detail), stamp),
        )


def ensure_work_order_schema(connection: sqlite3.Connection) -> None:
    """Cria somente as tabelas necessárias pelo serviço.

    A função é útil durante a migração e nos testes. Em produção, recomenda-se
    chamá-la dentro de uma migração versionada do Database.initialize().
    """
    connection.executescript(
        """
        CREATE TABLE IF NOT EXISTS work_orders (
            id TEXT PRIMARY KEY, client_id INTEGER NOT NULL, vehicle_id INTEGER NOT NULL,
            status TEXT NOT NULL DEFAULT 'draft', priority TEXT NOT NULL DEFAULT 'normal',
            opened_at TEXT NOT NULL, received_at TEXT, started_at TEXT, completed_at TEXT,
            delivered_at TEXT, cancelled_at TEXT, expected_delivery_at TEXT,
            odometer_in REAL, odometer_out REAL, fuel_level_in TEXT, fuel_level_out TEXT,
            customer_complaint TEXT, initial_observation TEXT, diagnosis TEXT,
            technical_solution TEXT, final_observation TEXT, assigned_mechanic_id INTEGER,
            bay TEXT, subtotal REAL NOT NULL DEFAULT 0, discount_total REAL NOT NULL DEFAULT 0,
            surcharge_total REAL NOT NULL DEFAULT 0, total REAL NOT NULL DEFAULT 0,
            cost_total REAL NOT NULL DEFAULT 0, margin_total REAL NOT NULL DEFAULT 0,
            customer_authorized_at TEXT, customer_authorized_by TEXT,
            created_by INTEGER NOT NULL, updated_by INTEGER, created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL,
            FOREIGN KEY(client_id) REFERENCES clients(id),
            FOREIGN KEY(vehicle_id) REFERENCES vehicles(id),
            FOREIGN KEY(assigned_mechanic_id) REFERENCES users(id),
            FOREIGN KEY(created_by) REFERENCES users(id),
            FOREIGN KEY(updated_by) REFERENCES users(id)
        );
        CREATE TABLE IF NOT EXISTS work_order_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT, work_order_id TEXT NOT NULL,
            item_type TEXT NOT NULL, catalog_service_id TEXT, stock_item_code TEXT,
            description TEXT NOT NULL, quantity REAL NOT NULL, unit TEXT NOT NULL,
            unit_cost REAL NOT NULL DEFAULT 0, unit_price REAL NOT NULL DEFAULT 0,
            discount REAL NOT NULL DEFAULT 0, total REAL NOT NULL DEFAULT 0,
            status TEXT NOT NULL DEFAULT 'planned', approved_at TEXT, consumed_at TEXT,
            cancelled_at TEXT, created_by INTEGER NOT NULL, created_at TEXT NOT NULL,
            FOREIGN KEY(work_order_id) REFERENCES work_orders(id) ON DELETE CASCADE,
            FOREIGN KEY(catalog_service_id) REFERENCES service_catalog(id),
            FOREIGN KEY(stock_item_code) REFERENCES stock_items(code),
            FOREIGN KEY(created_by) REFERENCES users(id)
        );
        CREATE TABLE IF NOT EXISTS work_order_status_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT, work_order_id TEXT NOT NULL,
            from_status TEXT, to_status TEXT NOT NULL, reason TEXT,
            changed_by INTEGER NOT NULL, changed_at TEXT NOT NULL,
            FOREIGN KEY(work_order_id) REFERENCES work_orders(id) ON DELETE CASCADE,
            FOREIGN KEY(changed_by) REFERENCES users(id)
        );
        CREATE TABLE IF NOT EXISTS stock_movements (
            id TEXT PRIMARY KEY, item_code TEXT NOT NULL, kind TEXT NOT NULL,
            quantity REAL NOT NULL, previous_stock REAL NOT NULL,
            resulting_stock REAL NOT NULL, unit_cost REAL NOT NULL DEFAULT 0,
            reason TEXT, reference_type TEXT, reference_id TEXT,
            created_by INTEGER NOT NULL, created_at TEXT NOT NULL,
            FOREIGN KEY(created_by) REFERENCES users(id)
        );
        CREATE TABLE IF NOT EXISTS work_order_stock_movements (
            id TEXT PRIMARY KEY, work_order_id TEXT NOT NULL,
            work_order_item_id INTEGER NOT NULL, stock_item_code TEXT NOT NULL,
            movement_type TEXT NOT NULL, quantity REAL NOT NULL,
            unit_cost REAL NOT NULL DEFAULT 0, stock_movement_id TEXT,
            created_by INTEGER NOT NULL, created_at TEXT NOT NULL,
            FOREIGN KEY(work_order_id) REFERENCES work_orders(id) ON DELETE CASCADE,
            FOREIGN KEY(work_order_item_id) REFERENCES work_order_items(id),
            FOREIGN KEY(stock_movement_id) REFERENCES stock_movements(id),
            FOREIGN KEY(created_by) REFERENCES users(id)
        );
        CREATE TABLE IF NOT EXISTS work_order_reversals (
            id TEXT PRIMARY KEY, work_order_id TEXT NOT NULL, reversal_type TEXT NOT NULL,
            reason TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'processing',
            reversed_amount REAL NOT NULL DEFAULT 0, stock_quantity REAL NOT NULL DEFAULT 0,
            authorized_by INTEGER, authorized_by_name TEXT, authorized_by_login TEXT,
            authorized_by_role TEXT,
            created_by INTEGER NOT NULL, created_at TEXT NOT NULL,
            UNIQUE(work_order_id, reversal_type),
            FOREIGN KEY(work_order_id) REFERENCES work_orders(id) ON DELETE CASCADE,
            FOREIGN KEY(created_by) REFERENCES users(id)
        );
        CREATE TABLE IF NOT EXISTS work_order_item_authorizations (
            id INTEGER PRIMARY KEY AUTOINCREMENT, work_order_id TEXT NOT NULL,
            work_order_item_id INTEGER NOT NULL, decision TEXT NOT NULL,
            reason TEXT, authorized_by INTEGER NOT NULL, authorized_at TEXT NOT NULL,
            UNIQUE(work_order_item_id),
            FOREIGN KEY(work_order_id) REFERENCES work_orders(id) ON DELETE CASCADE,
            FOREIGN KEY(work_order_item_id) REFERENCES work_order_items(id) ON DELETE CASCADE,
            FOREIGN KEY(authorized_by) REFERENCES users(id)
        );
        CREATE TABLE IF NOT EXISTS work_order_time_entries (
            id INTEGER PRIMARY KEY AUTOINCREMENT, work_order_id TEXT NOT NULL,
            mechanic_id INTEGER, started_at TEXT NOT NULL, ended_at TEXT,
            minutes INTEGER NOT NULL DEFAULT 0, notes TEXT, created_by INTEGER NOT NULL,
            FOREIGN KEY(work_order_id) REFERENCES work_orders(id) ON DELETE CASCADE,
            FOREIGN KEY(mechanic_id) REFERENCES users(id), FOREIGN KEY(created_by) REFERENCES users(id)
        );
        """
    )
    for column, definition in (
        ("requires_approval", "INTEGER NOT NULL DEFAULT 0"),
        ("legacy_source_id", "TEXT"),
    ):
        try:
            connection.execute(f"ALTER TABLE work_orders ADD COLUMN {column} {definition}")
        except sqlite3.OperationalError:
            pass
    try:
        connection.execute("ALTER TABLE work_order_stock_movements ADD COLUMN reversed_at TEXT")
    except sqlite3.OperationalError:
        pass
    for column, definition in (
        ("authorized_by", "INTEGER"),
        ("authorized_by_name", "TEXT"),
        ("authorized_by_login", "TEXT"),
        ("authorized_by_role", "TEXT"),
    ):
        try:
            connection.execute(f"ALTER TABLE work_order_reversals ADD COLUMN {column} {definition}")
        except sqlite3.OperationalError:
            pass
    connection.execute("CREATE UNIQUE INDEX IF NOT EXISTS idx_work_orders_legacy_source ON work_orders(legacy_source_id) WHERE legacy_source_id IS NOT NULL")




def migrate_legacy_service_orders(connection: sqlite3.Connection) -> int:
    """Converte service_orders sem apagar a tabela legada e sem duplicar registros."""
    if not connection.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='service_orders'").fetchone():
        return 0
    actor = connection.execute("SELECT id FROM users ORDER BY admin DESC, id LIMIT 1").fetchone()
    if not actor:
        return 0
    service = WorkOrderService(connection)
    migrated = 0
    for row in connection.execute("SELECT * FROM service_orders ORDER BY created_at, id").fetchall():
        source_id = str(row["id"] or "").strip()
        if not source_id or connection.execute("SELECT 1 FROM work_orders WHERE legacy_source_id=?", (source_id,)).fetchone():
            continue
        client_id = row["client_id"]
        if not client_id or not connection.execute("SELECT 1 FROM clients WHERE id=?", (client_id,)).fetchone():
            client_id = connection.execute("SELECT COALESCE(MAX(id),0)+1 FROM clients").fetchone()[0]
            connection.execute("INSERT INTO clients(id, type, name) VALUES (?, 'PF', ?)", (client_id, row["customer"] or "Cliente legado"))
        plate = str(row["plate"] or f"LEG-{source_id[-8:]}")[:20]
        vehicle = connection.execute("SELECT id FROM vehicles WHERE client_id=? AND plate=?", (client_id, plate)).fetchone()
        if vehicle:
            vehicle_id = vehicle[0]
        else:
            if connection.execute("SELECT 1 FROM vehicles WHERE plate=?", (plate,)).fetchone():
                plate = f"LEG-{source_id[-12:]}"[:20]
            vehicle_id = connection.execute("SELECT COALESCE(MAX(id),0)+1 FROM vehicles").fetchone()[0]
            connection.execute("INSERT INTO vehicles(id, client_id, plate, brand, model) VALUES (?, ?, ?, ?, ?)", (vehicle_id, client_id, plate, row["vehicle"], row["vehicle"]))
        item = {"item_type": "service", "description": row["service"] or "Serviço legado", "quantity": 1, "unit_price": float(row["total"] or 0)}
        order = service.create(client_id=client_id, vehicle_id=vehicle_id, actor_id=actor[0], items=[item], status="draft", legacy_source_id=source_id)
        connection.execute("INSERT INTO audit_logs(user_id, action, entity, detail, created_at) VALUES (?, ?, ?, ?, ?)", (actor[0], "legacy.migrated", "work_order", f"{source_id} -> {order['id']}", service.now()))
        migrated += 1
    connection.commit()
    return migrated
