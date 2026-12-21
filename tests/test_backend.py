import base64
import json
import os
import sys
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TEST_HOME = tempfile.TemporaryDirectory(prefix="autocar-tests-")
os.environ["AUTOCAR_DATA_DIR"] = TEST_HOME.name
os.environ["AUTOCAR_ENV"] = "test"
os.environ["AUTOCAR_QUIET"] = "1"
sys.path.insert(0, str(ROOT))
from backend import server as backend  # noqa: E402


class BackendApiTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.httpd = ThreadingHTTPServer(("127.0.0.1", 0), backend.Handler)
        cls.thread = threading.Thread(target=cls.httpd.serve_forever, daemon=True)
        cls.thread.start()
        cls.base = f"http://127.0.0.1:{cls.httpd.server_address[1]}"

    @classmethod
    def tearDownClass(cls):
        cls.httpd.shutdown()
        cls.httpd.server_close()
        cls.thread.join(timeout=3)
        TEST_HOME.cleanup()

    def setUp(self):
        path = Path(TEST_HOME.name) / f"{self._testMethodName}.db"
        path.unlink(missing_ok=True)
        Path(str(path) + "-wal").unlink(missing_ok=True)
        Path(str(path) + "-shm").unlink(missing_ok=True)
        backend.DB = backend.Database(path)
        with backend.DB.conn:
            backend.DB.conn.execute("INSERT INTO stock_items(name,code,category,stock,unit,price,cost) VALUES(?,?,?,?,?,?,?)", ("Filtro de óleo Tecfil", "FO-153", "Filtros", 18, "pc", 28.50, 16.90))
        backend.TOKENS.clear()
        backend.LOGIN_FAILURES.clear()
        self.token = self.login()

    def request(self, path, method="GET", data=None, token=None, origin="null", extra_headers=None):
        payload = None if data is None else json.dumps(data).encode("utf-8")
        headers = {"Origin": origin}
        headers.update(extra_headers or {})
        if payload is not None:
            headers["Content-Type"] = "application/json"
        if token:
            headers["X-AutoCar-Token"] = token
        request = urllib.request.Request(self.base + path, data=payload, headers=headers, method=method)
        try:
            with urllib.request.urlopen(request, timeout=5) as response:
                body = response.read()
                return response.status, json.loads(body) if body else None, response.headers
        except urllib.error.HTTPError as error:
            body = error.read()
            return error.code, json.loads(body) if body else None, error.headers

    def login(self):
        status, data, _ = self.request("/api/auth/login", "POST", {"login": "admin@autocar.local", "password": "admin123"})
        self.assertEqual(status, 200, data)
        return data["token"]

    def test_health_reports_current_schema_contract(self):
        status, body, _ = self.request("/api/health")
        self.assertEqual(status, 200)
        self.assertEqual(body["schema"], 18)

    def test_inventory_session_is_printable_and_retrievable(self):
        payload = {
            "reason": "Conferência trimestral",
            "items": [
                {"code": "LUB-5W30-1L", "count": 5},
                {"code": "FR-DI-482", "count": 1},
                {"code": "FO-153", "count": 18},
            ],
        }
        status, data, _ = self.request("/api/inventory/physical-count", "POST", payload, self.token)
        self.assertEqual(status, 201, data)
        session = data["result"]
        self.assertEqual(session["checked"], 3)
        self.assertEqual(session["adjusted"], 2)
        self.assertEqual(session["totalVariance"], 0.0)
        self.assertEqual(session["totalValueVariance"], -96.5)
        self.assertEqual(session["positiveVariance"], 1.0)
        self.assertEqual(session["negativeVariance"], 1.0)
        self.assertEqual(len(session["items"]), 3)
        self.assertEqual(session["items"][2]["variance"], 0.0)
        self.assertEqual(session["actorName"], "Administrador")
        self.assertEqual(session["status"], "draft")
        self.assertEqual(backend.DB.conn.execute("SELECT stock FROM stock_items WHERE code='FO-153'").fetchone()[0], 18)

        status, retrieved, _ = self.request(f"/api/inventory/physical-count/{session['sessionId']}", token=self.token)
        self.assertEqual(status, 200, retrieved)
        self.assertEqual(retrieved["session"]["sessionId"], session["sessionId"])
        self.assertEqual(retrieved["session"]["items"], session["items"])

    def test_product_and_supplier_edit_are_persisted(self):
        status, body, _ = self.request("/api/inventory/items/FO-153", "PUT", {"name": "Filtro Tecfil Premium", "category": "Filtros", "brand": "Tecfil", "price": 34.9, "cost": 18.2, "min": 4, "max": 30, "unit": "pc", "location": "Prateleira A", "supplier": "Fornecedor Atualizado"}, self.token)
        self.assertEqual(status, 200, body)
        self.assertEqual(body["item"]["name"], "Filtro Tecfil Premium")
        self.assertEqual(tuple(backend.DB.conn.execute("SELECT name,stock,min_stock,max_stock FROM stock_items WHERE code='FO-153'").fetchone()), ("Filtro Tecfil Premium", 18.0, 4.0, 30.0))

        status, created, _ = self.request("/api/suppliers", "POST", {"name": "Distribuidora Norte", "document": "12.345.678/0001-90", "phone": "(11) 99999-0000", "category": "Peças"}, self.token)
        self.assertEqual(status, 201, created)
        supplier_id = created["item"]["id"]
        status, updated, _ = self.request(f"/api/suppliers/{supplier_id}", "PUT", {"name": "Distribuidora Norte Atualizada", "document": "12.345.678/0001-90", "phone": "(11) 98888-0000", "category": "Lubrificantes"}, self.token)
        self.assertEqual(status, 200, updated)
        self.assertEqual(tuple(backend.DB.conn.execute("SELECT name,phone,category FROM suppliers WHERE id=?", (supplier_id,)).fetchone()), ("Distribuidora Norte Atualizada", "(11) 98888-0000", "Lubrificantes"))

    def test_invalid_inventory_count_rolls_back_prior_updates(self):
        before = backend.DB.conn.execute("SELECT stock FROM stock_items WHERE code='LUB-5W30-1L'").fetchone()[0]
        status, _, _ = self.request("/api/inventory/physical-count", "POST", {"items": [{"code": "LUB-5W30-1L", "count": 9}, {"code": "NOT-REAL", "count": 1}]}, self.token)
        self.assertEqual(status, 400)
        after = backend.DB.conn.execute("SELECT stock FROM stock_items WHERE code='LUB-5W30-1L'").fetchone()[0]
        self.assertEqual(after, before)
        self.assertEqual(backend.DB.conn.execute("SELECT COUNT(*) FROM inventory_count_sessions").fetchone()[0], 0)

    def test_sale_receipt_uses_persisted_sale_id_and_survives_snapshot(self):
        payload = {
            "saleType": "direct", "clientId": 1, "customer": "Marcos Almeida",
            "total": 153.00, "received": 160.00, "sellerId": 1, "paymentMethod": "PIX",
            "items": [
                {"kind": "product", "code": "FO-153", "name": "Filtro de óleo Tecfil", "quantity": 2, "price": 28.50, "discount": 2.00, "unit": "pc"},
                {"kind": "service", "code": "SRV-TEST", "name": "Mão de obra", "quantity": 1, "price": 100.00, "discount": 0, "unit": "serviço"},
            ],
        }
        status, created, _ = self.request("/api/finance/sales", "POST", payload, self.token)
        self.assertEqual(status, 201, created)
        sale_id = created["item"]["id"]
        self.assertTrue(sale_id.startswith("sale-"))
        receipt = created["receipt"]
        self.assertEqual(receipt["sale"]["id"], sale_id)
        self.assertEqual(receipt["sale"]["status"], "paid")
        self.assertEqual(receipt["sale"]["payment_method"], "PIX")
        self.assertEqual(receipt["sale"]["customer_name"], "Marcos Almeida")
        self.assertEqual(receipt["subtotal"], 157.0)
        self.assertEqual(receipt["discount"], 4.0)
        self.assertEqual(receipt["total"], 153.0)
        self.assertEqual(receipt["received"], 160.0)
        self.assertEqual(receipt["change"], 7.0)
        self.assertEqual(len(receipt["items"]), 2)

        status, retrieved, _ = self.request(f"/api/finance/sales/{sale_id}", token=self.token)
        self.assertEqual(status, 200, retrieved)
        self.assertEqual(retrieved["receipt"]["sale"]["id"], sale_id)
        actor_row = backend.DB.conn.execute("SELECT * FROM users WHERE id=1").fetchone()
        actor = backend.DB.user(actor_row)
        backend.DB.save_snapshot({"sales": [], "financeEntries": []}, actor)
        self.assertIsNotNone(backend.DB.conn.execute("SELECT id FROM sales WHERE id=?", (sale_id,)).fetchone())

    def test_production_seed_has_no_demo_data_and_requires_a_secret(self):
        old_env = {key: os.environ.get(key) for key in ("AUTOCAR_ENV", "AUTOCAR_ADMIN_LOGIN", "AUTOCAR_ADMIN_PASSWORD")}
        try:
            os.environ["AUTOCAR_ENV"] = "production"
            os.environ["AUTOCAR_ADMIN_LOGIN"] = "owner@example.test"
            os.environ["AUTOCAR_ADMIN_PASSWORD"] = "A-unique-test-secret-2026"
            prod_db = backend.Database(Path(TEST_HOME.name) / "fresh-production.db")
            user = prod_db.authenticate("owner@example.test", "A-unique-test-secret-2026")
            self.assertTrue(user["admin"])
            snapshot = prod_db.snapshot(user)
            for key in ("clients", "orders", "inventory", "services", "suppliers"):
                self.assertEqual(snapshot[key], [])
            self.assertEqual(prod_db.conn.execute("SELECT COUNT(*) FROM users").fetchone()[0], 1)
            prod_db.conn.close()

            for unsafe in ("short", "REPLACE_WITH_A_UNIQUE_RANDOM_SECRET_OF_AT_LEAST_12_CHARACTERS", "admin123"):
                os.environ["AUTOCAR_ADMIN_PASSWORD"] = unsafe
                with self.assertRaisesRegex(RuntimeError, "exclusivo"):
                    backend.Database(Path(TEST_HOME.name) / f"unsafe-{len(unsafe)}.db")
        finally:
            for key, value in old_env.items():
                if value is None: os.environ.pop(key, None)
                else: os.environ[key] = value

    def test_unknown_origin_is_rejected_for_preflight(self):
        status, body, headers = self.request("/api/health", "OPTIONS", origin="https://evil.example")
        self.assertEqual(status, 403)
        self.assertEqual(body["error"], "origin_not_allowed")
        self.assertIsNone(headers.get("Access-Control-Allow-Origin"))

    def test_login_limit_uses_last_ip_from_trusted_proxy_chain(self):
        backend.LOGIN_FAILURES.clear()
        bad_credentials = {"login": "admin@autocar.local", "password": "wrong"}
        for spoofed in range(5):
            status, _, _ = self.request(
                "/api/auth/login", "POST", bad_credentials,
                extra_headers={"X-Forwarded-For": f"203.0.113.{spoofed + 1}, 198.51.100.42"},
            )
            self.assertEqual(status, 401)
        status, body, _ = self.request(
            "/api/auth/login", "POST", bad_credentials,
            extra_headers={"X-Forwarded-For": "192.0.2.123, 198.51.100.42"},
        )
        self.assertEqual(status, 429)
        self.assertEqual(body["error"], "rate_limited")

    def test_dedicated_user_api_never_exposes_credentials(self):
        payload = {"name": "Oficina API", "login": "api.user", "password": "senha-segura-123", "role": "Gestor", "admin": False, "isMechanic": True, "permissions": ["dashboard", "orders"]}
        status, body, _ = self.request("/api/users", "POST", payload, self.token)
        self.assertEqual(status, 201, body)
        self.assertNotIn("password", body["item"])
        self.assertNotIn("password_hash", body["item"])
        self.assertNotIn("password_salt", body["item"])
        status, listed, _ = self.request("/api/users", token=self.token)
        self.assertEqual(status, 200)
        created = next(item for item in listed["items"] if item["login"] == "api.user")
        self.assertEqual(created["permissions"], ["dashboard", "orders"])
        self.assertTrue(created["isMechanic"])
        status, updated, _ = self.request(f"/api/users/{created['id']}", "PUT", {"permissions": ["finance"], "password": "senha-nova-456"}, self.token)
        self.assertEqual(status, 200, updated)
        self.assertEqual(updated["item"]["permissions"], ["finance"])
        self.assertNotIn("password_hash", updated["item"])
        status, login, _ = self.request("/api/auth/login", "POST", {"login": "api.user", "password": "senha-nova-456"})
        self.assertEqual(status, 200, login)
        status, disabled, _ = self.request(f"/api/users/{created['id']}", "DELETE", token=self.token)
        self.assertEqual(status, 200, disabled)
        self.assertEqual(disabled["mode"], "deactivated")
        self.assertFalse(disabled["item"]["active"])
        status, snapshot_response, _ = self.request("/api/state", token=self.token)
        self.assertEqual(status, 200, snapshot_response)
        status, _, _ = self.request("/api/state", "PUT", snapshot_response["state"], self.token)
        self.assertEqual(status, 200)
        status, listed_after_snapshot, _ = self.request("/api/users", token=self.token)
        self.assertEqual(status, 200)
        self.assertFalse(next(item for item in listed_after_snapshot["items"] if item["id"] == created["id"])["active"])
        status, blocked, _ = self.request("/api/auth/login", "POST", {"login": "api.user", "password": "senha-nova-456"})
        self.assertEqual(status, 401)
        self.assertEqual(blocked["error"], "invalid_credentials")
        status, reactivated, _ = self.request(f"/api/users/{created['id']}/reactivate", "POST", token=self.token)
        self.assertEqual(status, 200, reactivated)
        self.assertEqual(reactivated["mode"], "reactivated")
        self.assertTrue(reactivated["item"]["active"])
        status, restored, _ = self.request("/api/auth/login", "POST", {"login": "api.user", "password": "senha-nova-456"})
        self.assertEqual(status, 200, restored)

    def test_dedicated_user_api_rejects_non_admin(self):
        status, login, _ = self.request("/api/auth/login", "POST", {"login": "joao.mendes", "password": "oficina123"})
        self.assertEqual(status, 200)
        status, body, _ = self.request("/api/users", "POST", {"name": "Não permitido", "login": "blocked", "password": "senha-123456", "permissions": []}, login["token"])
        self.assertEqual(status, 403)
        self.assertEqual(body["error"], "forbidden")

    def test_password_change_and_admin_reset_are_audited_and_safe(self):
        status, created, _ = self.request("/api/users", "POST", {"name": "Senha", "login": "senha.user", "password": "senha-inicial-123"}, self.token)
        self.assertEqual(status, 201, created)
        user_id = created["item"]["id"]
        status, login, _ = self.request("/api/auth/login", "POST", {"login": "senha.user", "password": "senha-inicial-123"})
        self.assertEqual(status, 200, login)
        status, changed, _ = self.request("/api/auth/change-password", "POST", {"currentPassword": "senha-inicial-123", "newPassword": "senha-nova-123"}, login["token"])
        self.assertEqual(status, 200, changed)
        self.assertFalse(changed["user"]["mustChangePassword"])
        status, reset, _ = self.request(f"/api/users/{user_id}/password-reset", "POST", {"newPassword": "senha-reset-123"}, self.token)
        self.assertEqual(status, 200, reset)
        self.assertTrue(reset["item"]["mustChangePassword"])
        status, _, _ = self.request("/api/auth/change-password", "POST", {"currentPassword": "senha-reset-123", "newPassword": "senha-final-123"}, login["token"])
        self.assertEqual(status, 401)
        status, fresh, _ = self.request("/api/auth/login", "POST", {"login": "senha.user", "password": "senha-reset-123"})
        self.assertEqual(status, 200, fresh)
        self.assertTrue(fresh["user"]["mustChangePassword"])
        status, blocked_route, _ = self.request("/api/state", token=fresh["token"])
        self.assertEqual(status, 403)
        self.assertEqual(blocked_route["error"], "password_change_required")
        status, changed_again, _ = self.request("/api/auth/change-password", "POST", {"currentPassword": "senha-reset-123", "newPassword": "senha-final-123"}, fresh["token"])
        self.assertEqual(status, 200, changed_again)

    def test_administrative_password_update_invalidates_session_and_requires_change(self):
        status, created, _ = self.request("/api/users", "POST", {"name": "PUT Seguro", "login": "put.seguro", "password": "senha-inicial-123"}, self.token)
        self.assertEqual(status, 201, created)
        user_id = created["item"]["id"]
        status, login, _ = self.request("/api/auth/login", "POST", {"login": "put.seguro", "password": "senha-inicial-123"})
        self.assertEqual(status, 200, login)
        old_token = login["token"]
        status, updated, _ = self.request(f"/api/users/{user_id}", "PUT", {"password": "senha-administrada-123"}, self.token)
        self.assertEqual(status, 200, updated)
        self.assertTrue(updated["item"]["mustChangePassword"])
        status, blocked, _ = self.request("/api/state", token=old_token)
        self.assertEqual(status, 401, blocked)
        status, fresh, _ = self.request("/api/auth/login", "POST", {"login": "put.seguro", "password": "senha-administrada-123"})
        self.assertEqual(status, 200, fresh)
        status, blocked_route, _ = self.request("/api/state", token=fresh["token"])
        self.assertEqual(status, 403)
        self.assertEqual(blocked_route["error"], "password_change_required")

    def test_snapshot_cannot_remove_last_active_administrator(self):
        status, state, _ = self.request("/api/state", token=self.token)
        self.assertEqual(status, 200, state)
        users = state["state"]["users"]
        for item in users:
            item["admin"] = False
        status, body, _ = self.request("/api/state", "PUT", {**state["state"], "users": users}, self.token)
        self.assertEqual(status, 400, body)
        self.assertIn("último administrador", body["message"])

    def test_administrator_can_list_and_revoke_persistent_session(self):
        status, sessions, _ = self.request("/api/auth/sessions", token=self.token)
        self.assertEqual(status, 200, sessions)
        current = next(item for item in sessions["items"] if item["user_id"] == 1 and item["revoked_at"] is None)
        status, revoked, _ = self.request(f"/api/auth/sessions/{current['id']}", "DELETE", token=self.token)
        self.assertEqual(status, 200, revoked)
        self.assertIsNotNone(revoked["item"]["revoked_at"])
        status, body, _ = self.request("/api/state", token=self.token)
        self.assertEqual(status, 401, body)

    def test_stock_lot_location_and_material_request_flow(self):
        status, locations, _ = self.request("/api/inventory/locations", token=self.token)
        self.assertEqual(status, 200, locations)
        main_location = locations["items"][0]["id"]
        purchase = {"supplier": "Fornecedor de teste", "documentNumber": "NF-LOT-001", "invoiceTotal": 169, "items": [{"code": "FO-153", "name": "Filtro de óleo Tecfil", "quantity": 10, "unitCost": 16.90, "unit": "pc", "lotNumber": "LOTE-001", "expiryDate": "2099-12-31", "locationId": main_location}]}
        status, _, _ = self.request("/api/inventory/purchase", "POST", purchase, self.token)
        self.assertEqual(status, 201)
        status, lots, _ = self.request("/api/inventory/lots?code=FO-153", token=self.token)
        self.assertEqual(status, 200, lots)
        lot = next(item for item in lots["items"] if item["lot_number"] == "LOTE-001")
        status, request, _ = self.request("/api/inventory/material-requests", "POST", {"items": [{"code": "FO-153", "quantity": 2, "lotId": lot["id"]}]}, self.token)
        self.assertEqual(status, 201, request)
        request_id = request["item"]["id"]
        for action in ("separate", "deliver", "consume"):
            status, request, _ = self.request(f"/api/inventory/material-requests/{request_id}/transition", "POST", {"action": action}, self.token)
            self.assertEqual(status, 200, request)
        self.assertEqual(request["item"]["status"], "consumed")

    def test_inventory_session_requires_authentication(self):
        status, body, _ = self.request("/api/inventory/physical-count/inv-not-real")
        self.assertEqual(status, 401)
        self.assertEqual(body["error"], "unauthorized")

    def test_inventory_counter_cannot_approve_own_session(self):
        payload = {"reason": "Conferência segregada", "items": [{"code": "FO-153", "count": 18}]}
        status, draft, _ = self.request("/api/inventory/physical-count/draft", "POST", payload, self.token)
        self.assertEqual(status, 201, draft)
        session_id = draft["result"]["sessionId"]
        status, submitted, _ = self.request(f"/api/inventory/physical-count/{session_id}/submit", "POST", {}, self.token)
        self.assertEqual(status, 200, submitted)
        status, rejected, _ = self.request(f"/api/inventory/physical-count/{session_id}/approve", "POST", {"approved": True}, self.token)
        self.assertEqual(status, 400, rejected)
        self.assertIn("conferente", rejected["message"])

    def test_work_order_api_creates_transitions_and_consumes_parts(self):
        payload = {
            "client_id": 1,
            "vehicle_id": 101,
            "mechanic_id": 2,
            "status": "waiting_approval",
            "customer_complaint": "Revisão preventiva",
            "items": [
                {
                    "item_type": "service",
                    "catalog_service_id": "svc-1",
                    "description": "Revisão preventiva",
                    "quantity": 1,
                    "unit_price": 480,
                },
                {
                    "item_type": "product",
                    "stock_item_code": "FO-153",
                    "description": "Filtro de óleo Tecfil",
                    "quantity": 2,
                    "unit": "pc",
                    "unit_cost": 16.90,
                    "unit_price": 28.50,
                },
            ],
        }
        status, created, _ = self.request("/api/work-orders", "POST", payload, self.token)
        self.assertEqual(status, 201, created)
        order_id = created["item"]["id"]
        self.assertEqual(created["item"]["status"], "waiting_approval")
        self.assertEqual(created["item"]["total"], 537.0)

        for next_status in ("approved", "received", "diagnosis", "in_progress"):
            status, response, _ = self.request(
                f"/api/work-orders/{order_id}/transition",
                "POST",
                {"to_status": next_status},
                self.token,
            )
            self.assertEqual(status, 200, response)
        self.assertEqual(response["item"]["status"], "in_progress")
        self.assertEqual(
            backend.DB.conn.execute("SELECT stock FROM stock_items WHERE code='FO-153'").fetchone()[0],
            16,
        )

        status, retrieved, _ = self.request(f"/api/work-orders/{order_id}", token=self.token)
        self.assertEqual(status, 200, retrieved)
        self.assertEqual(retrieved["item"]["status_history"][-1]["to_status"], "in_progress")
        self.assertEqual(
            retrieved["item"]["items"][1]["status"],
            "consumed",
        )

    def test_work_order_api_insufficient_stock_does_not_create_partial_order(self):
        payload = {
            "client_id": 1,
            "vehicle_id": 101,
            "mechanic_id": 2,
            "status": "waiting_approval",
            "items": [{"item_type": "product", "stock_item_code": "FO-153", "description": "Filtro", "quantity": 99, "unit": "pc", "unit_price": 28.5}],
        }
        before_stock = backend.DB.conn.execute("SELECT stock FROM stock_items WHERE code='FO-153'").fetchone()[0]
        status, created, _ = self.request("/api/work-orders", "POST", payload, self.token)
        self.assertEqual(status, 201, created)
        order_id = created["item"]["id"]
        for next_status in ("approved", "received", "diagnosis"):
            status, response, _ = self.request(f"/api/work-orders/{order_id}/transition", "POST", {"to_status": next_status}, self.token)
            self.assertEqual(status, 200, response)
        status, response, _ = self.request(f"/api/work-orders/{order_id}/transition", "POST", {"to_status": "in_progress"}, self.token)
        self.assertEqual(status, 400, response)
        self.assertIn("estoque", response["message"].lower())
        status, retrieved, _ = self.request(f"/api/work-orders/{order_id}", token=self.token)
        self.assertEqual(status, 200, retrieved)
        self.assertEqual(retrieved["item"]["status"], "diagnosis")
        self.assertEqual(backend.DB.conn.execute("SELECT stock FROM stock_items WHERE code='FO-153'").fetchone()[0], before_stock)

    def test_quote_api_approves_and_converts_to_work_order(self):
        payload = {
            "client_id": 1,
            "vehicle_id": 101,
            "items": [
                {
                    "item_type": "service",
                    "catalog_service_id": "svc-1",
                    "description": "Revisão preventiva",
                    "quantity": 1,
                    "unit_price": 480,
                }
            ],
        }
        status, created, _ = self.request("/api/quotes", "POST", payload, self.token)
        self.assertEqual(status, 201, created)
        quote_id = created["item"]["id"]
        status, sent, _ = self.request(f"/api/quotes/{quote_id}/send", "POST", {}, self.token)
        self.assertEqual(status, 200, sent)
        status, decided, _ = self.request(
            f"/api/quotes/{quote_id}/decide", "POST", {"approved": True}, self.token
        )
        self.assertEqual(status, 200, decided)
        self.assertEqual(decided["item"]["status"], "approved")
        status, converted, _ = self.request(
            f"/api/quotes/{quote_id}/convert", "POST", {"mechanic_id": 2}, self.token
        )
        self.assertEqual(status, 200, converted)
        self.assertEqual(converted["item"]["status"], "approved")
        status, retrieved, _ = self.request(f"/api/quotes/{quote_id}", token=self.token)
        self.assertEqual(status, 200, retrieved)
        self.assertEqual(retrieved["item"]["status"], "converted")

    def test_work_order_inspection_endpoints_persist_checklist_diagnosis_and_attachment(self):
        payload = {"client_id": 1, "vehicle_id": 101, "mechanic_id": 2, "status": "draft", "items": [{"item_type": "service", "catalog_service_id": "svc-1", "description": "Revisão preventiva", "quantity": 1, "unit_price": 480}]}
        status, created, _ = self.request("/api/work-orders", "POST", payload, self.token)
        self.assertEqual(status, 201, created)
        order_id = created["item"]["id"]
        status, result, _ = self.request(f"/api/work-orders/{order_id}/checklist", "POST", {"checklist_type": "intake", "items": [{"item_code": "fuel", "item_label": "Nível de combustível", "result": "attention", "notes": "Meio tanque"}]}, self.token)
        self.assertEqual(status, 200, result)
        status, result, _ = self.request(f"/api/work-orders/{order_id}/diagnosis", "POST", {"complaint": "Revisão", "findings": "Itens dentro do plano", "solution": "Executar manutenção", "diagnostic_status": "completed"}, self.token)
        self.assertEqual(status, 200, result)
        status, result, _ = self.request(f"/api/work-orders/{order_id}/attachments", "POST", {"attachment_type": "document", "original_name": "check.txt", "mime_type": "text/plain", "content_base64": base64.b64encode(b"check").decode()}, self.token)
        self.assertEqual(status, 201, result)
        status, inspection, _ = self.request(f"/api/work-orders/{order_id}/inspection", token=self.token)
        self.assertEqual(status, 200, inspection)
        self.assertEqual(len(inspection["inspection"]["checklists"]), 1)
        self.assertEqual(len(inspection["inspection"]["diagnostics"]), 1)
        self.assertEqual(len(inspection["inspection"]["attachments"]), 1)


if __name__ == "__main__":
    unittest.main()
