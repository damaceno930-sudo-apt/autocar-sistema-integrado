#!/usr/bin/env python3
"""Backend local do AutoCar Sistema Integrado.

Sem dependências externas: apenas biblioteca padrão do Python e SQLite.
O frontend Electron/HTML usa esta API somente em localhost.
"""
from __future__ import annotations

import base64
import hashlib
import ipaddress
import json
import math
import mimetypes
import os
import secrets
import shutil
import sqlite3
import tempfile
import threading
import time
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from backend.work_order_service import WorkOrderService, ensure_work_order_schema, migrate_legacy_service_orders
from backend.quote_service import QuoteService, ensure_quote_schema
from backend.work_order_inspection_service import WorkOrderInspectionService, ensure_inspection_schema
from backend.operations_service import OperationsService, ensure_operations_schema

APP_NAME = "AutoCar Sistema Integrado"
HOST = os.environ.get("AUTOCAR_HOST", "127.0.0.1")
PORT = int(os.environ.get("AUTOCAR_PORT", "8765"))
DATA_HOME = Path(os.environ.get("AUTOCAR_DATA_DIR", Path.home() / ".autocar-sistema"))
DB_PATH = Path(os.environ.get("AUTOCAR_DB", DATA_HOME / "autocar.db"))
BACKUP_DIR = DATA_HOME / "backups"
TOKENS: dict[str, tuple[int, float]] = {}
LOCK = threading.RLock()
TOKEN_TTL_SECONDS = 12 * 60 * 60
ALLOWED_ORIGINS = {value.strip() for value in os.environ.get("AUTOCAR_ALLOWED_ORIGINS", "null,http://127.0.0.1:3000,http://localhost:3000").split(",") if value.strip()}
LOGIN_FAILURES: dict[str, list[float]] = {}
LOGIN_LIMIT = 5
LOGIN_WINDOW_SECONDS = 300

DEFAULT_UNITS = ["un.", "pc", "jogo", "par", "kit", "cx", "m", "cm", "mm", "ml", "l", "g", "kg", "rolo"]
DEFAULT_COMPANY = {
    "legalName": "Auto Service Prime Serviços Automotivos Ltda.",
    "tradeName": "Auto Service Prime",
    "document": "12.345.678/0001-90",
    "phone": "(11) 3333-9090",
    "email": "contato@autoserviceprime.local",
    "address": "Av. das Oficinas, 500 • Vila Mariana • São Paulo/SP",
    "city": "São Paulo",
    "state": "SP",
    "zip": "04100-000",
    "taxRegime": "Simples Nacional",
}
DEFAULT_STATE = {
    "company": DEFAULT_COMPANY,
    "clients": [
        {"id": 1, "type": "PF", "name": "Marcos Almeida", "cpf": "248.913.760-12", "email": "marcos.almeida@email.com", "phone": "(11) 99842-1200", "birth": "18/04/1987", "address": "Rua das Flores, 120 • São Paulo/SP", "vehicles": [{"id": 101, "plate": "RZD-4H81", "brand": "Toyota", "model": "Corolla XEi", "year": "2020", "color": "Prata", "vin": "9BRBD3HE5L4012345", "mileage": 68420}], "visits": 8, "last": "Hoje"},
        {"id": 2, "type": "PF", "name": "Camila Rocha", "cpf": "327.541.880-05", "email": "camila.rocha@email.com", "phone": "(11) 99102-3771", "birth": "02/09/1991", "address": "Av. Central, 845 • Santo André/SP", "vehicles": [{"id": 102, "plate": "GKA-9B62", "brand": "Honda", "model": "HR-V EXL", "year": "2022", "color": "Cinza", "vin": "93HRV3F58NY501234", "mileage": 39210}], "visits": 4, "last": "Hoje"},
    ],
    "orders": [
        {"id": "OS-0248", "customer": "Marcos Almeida", "plate": "RZD-4H81", "vehicle": "Toyota Corolla 2020", "service": "Revisão preventiva", "technician": "João Mendes", "status": "progress", "statusLabel": "Em serviço", "delivery": "Hoje, 16:30", "total": 1280.5},
        {"id": "OS-0247", "customer": "Camila Rocha", "plate": "GKA-9B62", "vehicle": "Honda HR-V 2022", "service": "Freios e suspensão", "technician": "Lucas Ferreira", "status": "waiting", "statusLabel": "Aguardando peça", "delivery": "Hoje, 18:00", "total": 845.0},
    ],
    "inventory": [
        {"name": "Óleo 5W30 sintético", "code": "LUB-5W30-1L", "category": "Lubrificantes", "brand": "LubriMax", "stock": 4, "min": 10, "max": 40, "unit": "un.", "price": 42.9, "cost": 28.5, "location": "Prateleira A1", "supplier": "LubriMax"},
        {"name": "Pastilha de freio dianteira", "code": "FR-DI-482", "category": "Freios", "brand": "AutoParts", "stock": 2, "min": 6, "max": 20, "unit": "jogo", "price": 189.9, "cost": 125.0, "location": "Gaveta B3", "supplier": "AutoParts Brasil"},
    ],
    "services": [
        {"id": "svc-1", "kind": "service", "name": "Revisão preventiva", "code": "SRV-001", "category": "Serviço", "price": 480, "duration": "2h"},
        {"id": "svc-2", "kind": "service", "name": "Troca de óleo e filtros", "code": "SRV-002", "category": "Serviço", "price": 249, "duration": "1h"},
        {"id": "svc-3", "kind": "service", "name": "Freios e suspensão", "code": "SRV-003", "category": "Serviço", "price": 320, "duration": "3h"},
    ],
    "units": DEFAULT_UNITS,
    "suppliers": [{"id": 1, "name": "AutoParts Brasil", "document": "45.210.908/0001-20", "phone": "(11) 3322-1190", "category": "Peças"}],
    "sales": [],
    "financeEntries": [],
}


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def password_hash(password: str, salt: bytes | None = None) -> tuple[str, str]:
    salt = salt or secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 240_000)
    return base64.b64encode(salt).decode(), base64.b64encode(digest).decode()


def password_ok(password: str, salt_text: str, digest_text: str) -> bool:
    salt = base64.b64decode(salt_text.encode())
    _, digest = password_hash(password, salt)
    return secrets.compare_digest(digest, digest_text)


def json_text(value) -> str:
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"))


class Database:
    def __init__(self, path: Path):
        DATA_HOME.mkdir(parents=True, exist_ok=True)
        BACKUP_DIR.mkdir(parents=True, exist_ok=True)
        self.path = path
        self.conn = sqlite3.connect(path, check_same_thread=False)
        self.conn.row_factory = sqlite3.Row
        self.conn.execute("PRAGMA foreign_keys = ON")
        self.conn.execute("PRAGMA journal_mode = WAL")
        self.initialize()

    def initialize(self):
        with self.conn:
            self.conn.executescript("""
                CREATE TABLE IF NOT EXISTS app_state (key TEXT PRIMARY KEY, value TEXT NOT NULL, updated_at TEXT NOT NULL);
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY, name TEXT NOT NULL, login TEXT NOT NULL UNIQUE,
                    password_salt TEXT NOT NULL, password_hash TEXT NOT NULL, role TEXT NOT NULL,
                    admin INTEGER NOT NULL DEFAULT 0, is_mechanic INTEGER NOT NULL DEFAULT 0,
                    permissions_json TEXT NOT NULL DEFAULT '[]', active INTEGER NOT NULL DEFAULT 1,
                    password_change_required INTEGER NOT NULL DEFAULT 0,
                    created_at TEXT NOT NULL, updated_at TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS audit_logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER, action TEXT NOT NULL,
                    entity TEXT, detail TEXT, created_at TEXT NOT NULL,
                    FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE SET NULL
                );
                CREATE TABLE IF NOT EXISTS clients (
                    id INTEGER PRIMARY KEY, type TEXT, name TEXT NOT NULL, cpf TEXT, email TEXT,
                    phone TEXT, birth TEXT, address TEXT, visits INTEGER DEFAULT 0, last_visit TEXT
                );
                CREATE TABLE IF NOT EXISTS vehicles (
                    id INTEGER PRIMARY KEY, client_id INTEGER NOT NULL, plate TEXT NOT NULL UNIQUE,
                    brand TEXT, model TEXT, year TEXT, color TEXT, vin TEXT, mileage REAL DEFAULT 0,
                    FOREIGN KEY(client_id) REFERENCES clients(id) ON DELETE CASCADE
                );
                CREATE TABLE IF NOT EXISTS stock_items (
                    id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL, code TEXT NOT NULL UNIQUE,
                    category TEXT, brand TEXT, stock REAL DEFAULT 0, min_stock REAL DEFAULT 0,
                    max_stock REAL DEFAULT 0, unit TEXT, price REAL DEFAULT 0, cost REAL DEFAULT 0,
                    location TEXT, supplier TEXT, photo TEXT
                );
                CREATE TABLE IF NOT EXISTS service_catalog (
                    id TEXT PRIMARY KEY, kind TEXT, name TEXT NOT NULL, code TEXT UNIQUE,
                    category TEXT, price REAL DEFAULT 0, duration TEXT, description TEXT
                );
                CREATE TABLE IF NOT EXISTS service_orders (
                    id TEXT PRIMARY KEY, customer TEXT, client_id INTEGER, plate TEXT, vehicle TEXT,
                    service TEXT, technician TEXT, mechanic_id INTEGER, status TEXT, status_label TEXT,
                    delivery TEXT, total REAL DEFAULT 0, created_at TEXT
                );
                CREATE TABLE IF NOT EXISTS suppliers (
                    id INTEGER PRIMARY KEY, name TEXT NOT NULL, document TEXT, phone TEXT, category TEXT
                );
                CREATE TABLE IF NOT EXISTS sales (
                    id TEXT PRIMARY KEY, sale_type TEXT, client_id INTEGER, total REAL DEFAULT 0,
                    discount REAL DEFAULT 0, received REAL DEFAULT 0, change_value REAL DEFAULT 0,
                    seller_id INTEGER, mechanic_id INTEGER, status TEXT NOT NULL DEFAULT 'pending', cancelled_at TEXT, cancel_reason TEXT, created_at TEXT,
                    customer_name TEXT, seller_name TEXT, payment_method TEXT
                );
                CREATE TABLE IF NOT EXISTS sale_items (
                    id INTEGER PRIMARY KEY AUTOINCREMENT, sale_id TEXT NOT NULL, item_kind TEXT NOT NULL,
                    item_code TEXT, description TEXT NOT NULL, quantity REAL NOT NULL, unit_price REAL NOT NULL,
                    unit_cost REAL DEFAULT 0, total REAL NOT NULL, reversed_at TEXT,
                    FOREIGN KEY(sale_id) REFERENCES sales(id) ON DELETE CASCADE
                );
                CREATE TABLE IF NOT EXISTS finance_transactions (
                    id TEXT PRIMARY KEY, kind TEXT, category TEXT, description TEXT, amount REAL DEFAULT 0,
                    status TEXT, due_date TEXT, paid_date TEXT, sale_id TEXT, created_at TEXT
                );
                CREATE TABLE IF NOT EXISTS cash_registers (
                    id INTEGER PRIMARY KEY AUTOINCREMENT, opened_by INTEGER NOT NULL, opened_at TEXT NOT NULL,
                    opening_balance REAL NOT NULL DEFAULT 0, closed_by INTEGER, closed_at TEXT,
                    closing_balance REAL, status TEXT NOT NULL DEFAULT 'open', notes TEXT
                );
                CREATE TABLE IF NOT EXISTS cash_movements (
                    id TEXT PRIMARY KEY, register_id INTEGER NOT NULL, kind TEXT NOT NULL,
                    description TEXT NOT NULL, amount REAL NOT NULL, payment_method TEXT,
                    reference_type TEXT, reference_id TEXT, created_by INTEGER NOT NULL, created_at TEXT NOT NULL,
                    FOREIGN KEY(register_id) REFERENCES cash_registers(id),
                    FOREIGN KEY(created_by) REFERENCES users(id)
                );
                CREATE TABLE IF NOT EXISTS accounts_receivable (
                    id TEXT PRIMARY KEY, origin TEXT, customer TEXT, client_id INTEGER, description TEXT NOT NULL,
                    amount REAL NOT NULL, due_date TEXT NOT NULL, payment_method TEXT, status TEXT NOT NULL DEFAULT 'pending',
                    paid_amount REAL DEFAULT 0, paid_at TEXT, sale_id TEXT, order_id TEXT, created_by INTEGER, created_at TEXT NOT NULL,
                    installment_number INTEGER DEFAULT 1, total_installments INTEGER DEFAULT 1
                );
                CREATE TABLE IF NOT EXISTS accounts_payable (
                    id TEXT PRIMARY KEY, supplier TEXT, supplier_id INTEGER, description TEXT NOT NULL,
                    amount REAL NOT NULL, due_date TEXT NOT NULL, payment_method TEXT, status TEXT NOT NULL DEFAULT 'pending',
                    paid_amount REAL DEFAULT 0, paid_at TEXT, created_by INTEGER, created_at TEXT NOT NULL, purchase_id TEXT
                );
                CREATE TABLE IF NOT EXISTS commissions (
                    id TEXT PRIMARY KEY, sale_id TEXT, seller_id INTEGER NOT NULL, base_amount REAL NOT NULL,
                    rate REAL NOT NULL DEFAULT 3, amount REAL NOT NULL, status TEXT NOT NULL DEFAULT 'pending',
                    paid_at TEXT, created_at TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS finance_categories (
                    id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL UNIQUE, kind TEXT NOT NULL,
                    active INTEGER NOT NULL DEFAULT 1, created_at TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS stock_purchases (
                    id TEXT PRIMARY KEY, document_number TEXT UNIQUE, supplier TEXT, total REAL NOT NULL,
                    due_date TEXT, payment_method TEXT, payable_id TEXT, created_by INTEGER NOT NULL, created_at TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS stock_movements (
                    id TEXT PRIMARY KEY, item_code TEXT NOT NULL, kind TEXT NOT NULL, quantity REAL NOT NULL,
                    previous_stock REAL NOT NULL, resulting_stock REAL NOT NULL, unit_cost REAL DEFAULT 0,
                    reason TEXT, reference_type TEXT, reference_id TEXT, created_by INTEGER NOT NULL, created_at TEXT NOT NULL,
                    FOREIGN KEY(created_by) REFERENCES users(id)
                );
                CREATE TABLE IF NOT EXISTS inventory_count_sessions (
                    session_id TEXT PRIMARY KEY, reason TEXT NOT NULL, actor_id INTEGER, actor_name TEXT NOT NULL,
                    created_at TEXT NOT NULL, checked INTEGER NOT NULL, adjusted INTEGER NOT NULL,
                    total_variance REAL NOT NULL, total_value_variance REAL NOT NULL,
                    positive_variance REAL NOT NULL, negative_variance REAL NOT NULL,
                    positive_value REAL NOT NULL, negative_value REAL NOT NULL,
                    FOREIGN KEY(actor_id) REFERENCES users(id) ON DELETE SET NULL
                );
                CREATE TABLE IF NOT EXISTS inventory_count_items (
                    id INTEGER PRIMARY KEY AUTOINCREMENT, session_id TEXT NOT NULL, item_code TEXT NOT NULL,
                    item_name TEXT NOT NULL, unit TEXT, previous_stock REAL NOT NULL, counted REAL NOT NULL,
                    variance REAL NOT NULL, unit_cost REAL NOT NULL, value_variance REAL NOT NULL,
                    movement_id TEXT,
                    FOREIGN KEY(session_id) REFERENCES inventory_count_sessions(session_id) ON DELETE CASCADE
                );
                CREATE TABLE IF NOT EXISTS migrations (version INTEGER PRIMARY KEY, applied_at TEXT NOT NULL);
            """)
            for column, definition in (("customer_name", "TEXT"), ("seller_name", "TEXT"), ("payment_method", "TEXT")):
                try:
                    self.conn.execute(f"ALTER TABLE sales ADD COLUMN {column} {definition}")
                except sqlite3.OperationalError:
                    pass
            for column, definition in (("unit", "TEXT"),):
                try:
                    self.conn.execute(f"ALTER TABLE sale_items ADD COLUMN {column} {definition}")
                except sqlite3.OperationalError:
                    pass
            for column, definition in (("installment_number", "INTEGER DEFAULT 1"), ("total_installments", "INTEGER DEFAULT 1")):
                try:
                    self.conn.execute(f"ALTER TABLE accounts_receivable ADD COLUMN {column} {definition}")
                except sqlite3.OperationalError:
                    pass
            try:
                self.conn.execute("ALTER TABLE accounts_payable ADD COLUMN purchase_id TEXT")
            except sqlite3.OperationalError:
                pass
            for column, definition in (("status", "TEXT NOT NULL DEFAULT 'completed'"), ("cancelled_at", "TEXT"), ("cancel_reason", "TEXT")):
                try:
                    self.conn.execute(f"ALTER TABLE sales ADD COLUMN {column} {definition}")
                except sqlite3.OperationalError:
                    pass
            if not self.conn.execute("SELECT 1 FROM migrations WHERE version=1").fetchone():
                self.conn.execute("INSERT INTO migrations(version, applied_at) VALUES(1, ?)", (now_iso(),))
                self.seed()
            if not self.conn.execute("SELECT 1 FROM migrations WHERE version=2").fetchone():
                current = {row["key"]: json.loads(row["value"]) for row in self.conn.execute("SELECT key,value FROM app_state")}
                self.sync_relational(current)
                self.conn.execute("INSERT INTO migrations(version, applied_at) VALUES(2, ?)", (now_iso(),))
            if not self.conn.execute("SELECT 1 FROM migrations WHERE version=3").fetchone():
                self.conn.execute("INSERT INTO migrations(version, applied_at) VALUES(3, ?)", (now_iso(),))
            if not self.conn.execute("SELECT 1 FROM migrations WHERE version=4").fetchone():
                for name, kind in (("Venda", "income"), ("Serviços", "income"), ("Peças", "income"), ("Compras", "expense"), ("Despesas fixas", "expense"), ("Impostos", "expense"), ("Folha", "expense")):
                    self.conn.execute("INSERT OR IGNORE INTO finance_categories(name,kind,created_at) VALUES(?,?,?)", (name, kind, now_iso()))
                self.conn.execute("INSERT INTO migrations(version, applied_at) VALUES(4, ?)", (now_iso(),))
            if not self.conn.execute("SELECT 1 FROM migrations WHERE version=5").fetchone():
                self.conn.execute("INSERT INTO migrations(version, applied_at) VALUES(5, ?)", (now_iso(),))
            if not self.conn.execute("SELECT 1 FROM migrations WHERE version=6").fetchone():
                self.conn.execute("INSERT INTO migrations(version, applied_at) VALUES(6, ?)", (now_iso(),))
            if not self.conn.execute("SELECT 1 FROM migrations WHERE version=7").fetchone():
                self.conn.execute("INSERT INTO migrations(version, applied_at) VALUES(7, ?)", (now_iso(),))
            if not self.conn.execute("SELECT 1 FROM migrations WHERE version=8").fetchone():
                self.conn.execute("INSERT INTO migrations(version, applied_at) VALUES(8, ?)", (now_iso(),))
            if not self.conn.execute("SELECT 1 FROM migrations WHERE version=9").fetchone():
                ensure_work_order_schema(self.conn)
                self.conn.execute("INSERT INTO migrations(version, applied_at) VALUES(9, ?)", (now_iso(),))
            if not self.conn.execute("SELECT 1 FROM migrations WHERE version=10").fetchone():
                ensure_quote_schema(self.conn)
                self.conn.execute("INSERT INTO migrations(version, applied_at) VALUES(10, ?)", (now_iso(),))
            if not self.conn.execute("SELECT 1 FROM migrations WHERE version=11").fetchone():
                ensure_inspection_schema(self.conn)
                self.conn.execute("INSERT INTO migrations(version, applied_at) VALUES(11, ?)", (now_iso(),))
            if not self.conn.execute("SELECT 1 FROM migrations WHERE version=12").fetchone():
                ensure_operations_schema(self.conn)
                self.conn.execute("INSERT INTO migrations(version, applied_at) VALUES(12, ?)", (now_iso(),))
            if not self.conn.execute("SELECT 1 FROM migrations WHERE version=13").fetchone():
                ensure_work_order_schema(self.conn)
                migrate_legacy_service_orders(self.conn)
                self.conn.execute("INSERT INTO migrations(version, applied_at) VALUES(13, ?)", (now_iso(),))
            if not self.conn.execute("SELECT 1 FROM migrations WHERE version=14").fetchone():
                ensure_work_order_schema(self.conn)
                self.conn.execute("INSERT INTO migrations(version, applied_at) VALUES(14, ?)", (now_iso(),))
            if not self.conn.execute("SELECT 1 FROM migrations WHERE version=15").fetchone():
                ensure_work_order_schema(self.conn)
                self.conn.execute("INSERT INTO migrations(version, applied_at) VALUES(15, ?)", (now_iso(),))
            if not self.conn.execute("SELECT 1 FROM migrations WHERE version=16").fetchone():
                ensure_work_order_schema(self.conn)
                self.conn.execute("INSERT INTO migrations(version, applied_at) VALUES(16, ?)", (now_iso(),))
            if not self.conn.execute("SELECT 1 FROM migrations WHERE version=17").fetchone():
                try:
                    self.conn.execute("ALTER TABLE users ADD COLUMN active INTEGER NOT NULL DEFAULT 1")
                except sqlite3.OperationalError:
                    pass
                self.conn.execute("INSERT INTO migrations(version, applied_at) VALUES(17, ?)", (now_iso(),))
            if not self.conn.execute("SELECT 1 FROM migrations WHERE version=18").fetchone():
                try:
                    self.conn.execute("ALTER TABLE users ADD COLUMN password_change_required INTEGER NOT NULL DEFAULT 0")
                except sqlite3.OperationalError:
                    pass
                self.conn.execute("INSERT INTO migrations(version, applied_at) VALUES(18, ?)", (now_iso(),))
            if not self.conn.execute("SELECT 1 FROM migrations WHERE version=19").fetchone():
                for column, definition in (("status", "TEXT NOT NULL DEFAULT 'approved'"), ("submitted_at", "TEXT"), ("approved_by", "INTEGER"), ("approved_name", "TEXT"), ("approved_at", "TEXT"), ("rejection_reason", "TEXT")):
                    try:
                        self.conn.execute(f"ALTER TABLE inventory_count_sessions ADD COLUMN {column} {definition}")
                    except sqlite3.OperationalError:
                        pass
                self.conn.execute("UPDATE inventory_count_sessions SET status='approved' WHERE status IS NULL OR status=''")
                self.conn.execute("INSERT INTO migrations(version, applied_at) VALUES(19, ?)", (now_iso(),))

            if not self.conn.execute("SELECT 1 FROM migrations WHERE version=20").fetchone():
                self.conn.executescript("""
                    CREATE TABLE IF NOT EXISTS stock_locations (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL UNIQUE, kind TEXT NOT NULL DEFAULT 'warehouse', active INTEGER NOT NULL DEFAULT 1, created_at TEXT NOT NULL);
                    CREATE TABLE IF NOT EXISTS stock_item_locations (item_code TEXT NOT NULL, location_id INTEGER NOT NULL, quantity REAL NOT NULL DEFAULT 0, updated_at TEXT NOT NULL, PRIMARY KEY(item_code, location_id), FOREIGN KEY(location_id) REFERENCES stock_locations(id));
                    CREATE TABLE IF NOT EXISTS stock_lots (id TEXT PRIMARY KEY, item_code TEXT NOT NULL, lot_number TEXT NOT NULL, quantity REAL NOT NULL DEFAULT 0, expiry_date TEXT, warranty_until TEXT, unit_cost REAL NOT NULL DEFAULT 0, location_id INTEGER, received_at TEXT NOT NULL, created_by INTEGER, UNIQUE(item_code, lot_number), FOREIGN KEY(location_id) REFERENCES stock_locations(id));
                    CREATE TABLE IF NOT EXISTS material_requests (id TEXT PRIMARY KEY, order_id TEXT, requested_by INTEGER NOT NULL, requester_name TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'requested', notes TEXT, created_at TEXT NOT NULL, separated_at TEXT, separated_by INTEGER, delivered_at TEXT, delivered_by INTEGER, consumed_at TEXT, cancelled_at TEXT, cancel_reason TEXT);
                    CREATE TABLE IF NOT EXISTS material_request_items (id INTEGER PRIMARY KEY AUTOINCREMENT, request_id TEXT NOT NULL, item_code TEXT NOT NULL, description TEXT NOT NULL, requested_qty REAL NOT NULL, separated_qty REAL NOT NULL DEFAULT 0, delivered_qty REAL NOT NULL DEFAULT 0, consumed_qty REAL NOT NULL DEFAULT 0, lot_id TEXT, FOREIGN KEY(request_id) REFERENCES material_requests(id) ON DELETE CASCADE);
                """)
                self.conn.execute("INSERT OR IGNORE INTO stock_locations(name,kind,created_at) VALUES('Almoxarifado principal','warehouse',?)", (now_iso(),))
                default_location = self.conn.execute("SELECT id FROM stock_locations ORDER BY id LIMIT 1").fetchone()[0]
                for item in self.conn.execute("SELECT code,stock FROM stock_items").fetchall():
                    self.conn.execute("INSERT OR IGNORE INTO stock_item_locations(item_code,location_id,quantity,updated_at) VALUES(?,?,?,?)", (item["code"], default_location, float(item["stock"] or 0), now_iso()))
                self.conn.execute("INSERT INTO migrations(version, applied_at) VALUES(20, ?)", (now_iso(),))

            if not self.conn.execute("SELECT 1 FROM migrations WHERE version=21").fetchone():
                self.conn.execute("""CREATE TABLE IF NOT EXISTS auth_sessions (
                    id TEXT PRIMARY KEY, user_id INTEGER NOT NULL, token_hash TEXT NOT NULL UNIQUE,
                    ip_address TEXT, user_agent TEXT, created_at TEXT NOT NULL, last_seen_at TEXT NOT NULL,
                    expires_at REAL NOT NULL, revoked_at TEXT, revoke_reason TEXT,
                    FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE
                )""")
                self.conn.execute("CREATE INDEX IF NOT EXISTS idx_auth_sessions_user ON auth_sessions(user_id, revoked_at, expires_at)")
                self.conn.execute("INSERT INTO migrations(version, applied_at) VALUES(21, ?)", (now_iso(),))

    def seed(self):
        stamp = now_iso()
        production = os.environ.get("AUTOCAR_ENV", "development").lower() == "production"
        admin_login = os.environ.get("AUTOCAR_ADMIN_LOGIN", "admin@autocar.local").strip()
        admin_password = os.environ.get("AUTOCAR_ADMIN_PASSWORD", "admin123")
        if production and (len(admin_password) < 12 or admin_password.startswith("REPLACE_WITH_") or admin_password == "admin123"):
            raise RuntimeError("Em produção, defina AUTOCAR_ADMIN_PASSWORD com pelo menos 12 caracteres, exclusivo e diferente do valor-modelo.")
        users = [(1, "Administrador", admin_login, admin_password, "Administrador", 1, 0, ["all"])]
        if not production:
            users.extend([
                (2, "João Mendes", "joao.mendes", "oficina123", "Técnico", 0, 1, ["dashboard", "orders", "customers", "diagnostics"]),
                (3, "Camila Prado", "camila.prado", "oficina123", "Recepção", 0, 0, ["dashboard", "orders", "customers", "sales", "schedule"]),
            ])
        for user_id, name, login, password, role, admin, mechanic, permissions in users:
            salt, digest = password_hash(password)
            self.conn.execute("INSERT INTO users(id,name,login,password_salt,password_hash,role,admin,is_mechanic,permissions_json,active,created_at,updated_at) VALUES(?,?,?,?,?,?,?,?,?,?,?,?)", (user_id, name, login, salt, digest, role, admin, mechanic, json_text(permissions), 1, stamp, stamp))
        initial_state = dict(DEFAULT_STATE)
        if production:
            initial_state = {**DEFAULT_STATE, "company": {field: "" for field in DEFAULT_COMPANY}, "clients": [], "orders": [], "inventory": [], "services": [], "suppliers": [], "sales": [], "financeEntries": []}
        for key, value in initial_state.items():
            self.conn.execute("INSERT OR REPLACE INTO app_state(key,value,updated_at) VALUES(?,?,?)", (key, json_text(value), stamp))
        self.sync_relational(initial_state, stamp)

    def user(self, row) -> dict:
        return {"id": row["id"], "name": row["name"], "login": row["login"], "role": row["role"], "admin": bool(row["admin"]), "isMechanic": bool(row["is_mechanic"]), "active": bool(row["active"]), "mustChangePassword": bool(row["password_change_required"]), "permissions": json.loads(row["permissions_json"] or "[]")}

    def authenticate(self, login: str, password: str):
        row = self.conn.execute("SELECT * FROM users WHERE lower(login)=lower(?)", (login.strip(),)).fetchone()
        if not row or not row["active"] or not password_ok(password, row["password_salt"], row["password_hash"]):
            return None
        user = self.user(row)
        self.audit(user["id"], "login", "auth", user["login"])
        return user

    def audit(self, user_id, action: str, entity: str | None = None, detail: str | None = None):
        with self.conn:
            self.conn.execute("INSERT INTO audit_logs(user_id,action,entity,detail,created_at) VALUES(?,?,?,?,?)", (user_id, action, entity, detail, now_iso()))

    def all_users(self):
        return [self.user(row) for row in self.conn.execute("SELECT * FROM users ORDER BY id")]

    def client(self, client_id: int) -> dict:
        row = self.conn.execute("SELECT * FROM clients WHERE id=?", (client_id,)).fetchone()
        if not row:
            raise ValueError("Cliente não encontrado.")
        item = self.row_dict(row)
        item["vehicles"] = [self.row_dict(vehicle) for vehicle in self.conn.execute("SELECT * FROM vehicles WHERE client_id=? ORDER BY id", (client_id,)).fetchall()]
        return item

    def all_clients(self):
        return [self.client(row["id"]) for row in self.conn.execute("SELECT id FROM clients ORDER BY name, id").fetchall()]

    @staticmethod
    def validate_client(data: dict):
        name = str(data.get("name") or "").strip()
        if not name:
            raise ValueError("Nome do cliente é obrigatório.")
        return name

    @staticmethod
    def validate_vehicle(data: dict):
        plate = str(data.get("plate") or "").strip().upper()
        if not plate:
            raise ValueError("Placa do veículo é obrigatória.")
        return plate

    def create_client(self, data: dict, actor: dict) -> dict:
        name = self.validate_client(data)
        vehicle = data.get("vehicle") or {}
        plate = self.validate_vehicle(vehicle)
        if self.conn.execute("SELECT 1 FROM vehicles WHERE upper(plate)=upper(?)", (plate,)).fetchone():
            raise ValueError("Esta placa já está vinculada a outro cadastro.")
        stamp = now_iso()
        with self.conn:
            cursor = self.conn.execute("INSERT INTO clients(type,name,cpf,email,phone,birth,address,visits,last_visit) VALUES(?,?,?,?,?,?,?,?,?)", (data.get("type") or "PF", name, data.get("cpf"), data.get("email"), data.get("phone"), data.get("birth"), data.get("address"), 0, "Novo cadastro"))
            client_id = cursor.lastrowid
            vehicle_id = self.conn.execute("SELECT COALESCE(MAX(id),100)+1 FROM vehicles").fetchone()[0]
            self.conn.execute("INSERT INTO vehicles(id,client_id,plate,brand,model,year,color,vin,mileage) VALUES(?,?,?,?,?,?,?,?,?)", (vehicle_id, client_id, plate, vehicle.get("brand"), vehicle.get("model"), vehicle.get("year"), vehicle.get("color"), vehicle.get("vin"), float(vehicle.get("mileage") or 0)))
            self.audit(actor["id"], "create", "client", str(client_id))
        return self.client(client_id)

    def update_client(self, client_id: int, data: dict, actor: dict) -> dict:
        self.client(client_id)
        name = self.validate_client(data)
        with self.conn:
            self.conn.execute("UPDATE clients SET type=?,name=?,cpf=?,email=?,phone=?,birth=?,address=? WHERE id=?", (data.get("type") or "PF", name, data.get("cpf"), data.get("email"), data.get("phone"), data.get("birth"), data.get("address"), client_id))
            self.audit(actor["id"], "update", "client", str(client_id))
        return self.client(client_id)

    def add_vehicle(self, client_id: int, data: dict, actor: dict) -> dict:
        self.client(client_id)
        plate = self.validate_vehicle(data)
        if self.conn.execute("SELECT 1 FROM vehicles WHERE upper(plate)=upper(?)", (plate,)).fetchone():
            raise ValueError("Esta placa já está vinculada a outro cadastro.")
        with self.conn:
            vehicle_id = self.conn.execute("SELECT COALESCE(MAX(id),100)+1 FROM vehicles").fetchone()[0]
            self.conn.execute("INSERT INTO vehicles(id,client_id,plate,brand,model,year,color,vin,mileage) VALUES(?,?,?,?,?,?,?,?,?)", (vehicle_id, client_id, plate, data.get("brand"), data.get("model"), data.get("year"), data.get("color"), data.get("vin"), float(data.get("mileage") or 0)))
            self.audit(actor["id"], "create", "vehicle", str(vehicle_id))
        return self.client(client_id)

    def delete_client(self, client_id: int, actor: dict) -> dict:
        self.client(client_id)
        references = self.conn.execute("SELECT (SELECT COUNT(*) FROM work_orders WHERE client_id=?) + (SELECT COUNT(*) FROM service_orders WHERE client_id=?) + (SELECT COUNT(*) FROM sales WHERE client_id=?)", (client_id, client_id, client_id)).fetchone()[0]
        if references:
            raise ValueError("O cliente possui histórico operacional e deve ser arquivado, não apagado.")
        with self.conn:
            self.conn.execute("DELETE FROM vehicles WHERE client_id=?", (client_id,))
            self.conn.execute("DELETE FROM clients WHERE id=?", (client_id,))
            self.audit(actor["id"], "delete", "client", str(client_id))
        return {"id": client_id, "deleted": True}

    @staticmethod
    def token_hash(token: str) -> str:
        return hashlib.sha256(token.encode("utf-8")).hexdigest()

    def create_session(self, user_id, token, ip_address, user_agent, expires_at):
        session_id = f"ses-{secrets.token_hex(10)}"; stamp = now_iso()
        with self.conn:
            self.conn.execute("INSERT INTO auth_sessions(id,user_id,token_hash,ip_address,user_agent,created_at,last_seen_at,expires_at) VALUES(?,?,?,?,?,?,?,?)", (session_id, user_id, self.token_hash(token), ip_address, user_agent[:300], stamp, stamp, expires_at))
        return session_id

    def revoke_session_token(self, token, reason="logout"):
        with self.conn:
            self.conn.execute("UPDATE auth_sessions SET revoked_at=COALESCE(revoked_at,?),revoke_reason=COALESCE(revoke_reason,?) WHERE token_hash=?", (now_iso(), reason, self.token_hash(token)))

    def revoke_user_sessions(self, user_id, reason="security"):
        with self.conn:
            self.conn.execute("UPDATE auth_sessions SET revoked_at=COALESCE(revoked_at,?),revoke_reason=COALESCE(revoke_reason,?) WHERE user_id=? AND revoked_at IS NULL", (now_iso(), reason, user_id))
        for token, entry in list(TOKENS.items()):
            if entry[0] == int(user_id): TOKENS.pop(token, None)

    def list_sessions(self, user_id=None):
        query = "SELECT s.id,s.user_id,s.ip_address,s.user_agent,s.created_at,s.last_seen_at,s.expires_at,s.revoked_at,s.revoke_reason,u.name,u.login FROM auth_sessions s JOIN users u ON u.id=s.user_id"
        args=[]
        if user_id is not None: query += " WHERE s.user_id=?"; args.append(user_id)
        rows=self.conn.execute(query+" ORDER BY s.created_at DESC LIMIT 500",args).fetchall()
        return [self.row_dict(row) for row in rows]

    def audit_logs(self, actor, filters=None):
        if not actor.get("admin") and "audit" not in actor.get("permissions", []):
            raise PermissionError("Apenas administradores ou usuários com auditoria podem consultar eventos.")
        filters = filters or {}; clauses=[]; args=[]
        if filters.get("userId"):
            clauses.append("a.user_id=?"); args.append(int(filters["userId"]))
        if filters.get("action"):
            clauses.append("a.action=?"); args.append(str(filters["action"]))
        if filters.get("entity"):
            clauses.append("a.entity=?"); args.append(str(filters["entity"]))
        if filters.get("startDate"):
            clauses.append("date(a.created_at)>=date(?)"); args.append(str(filters["startDate"]))
        if filters.get("endDate"):
            clauses.append("date(a.created_at)<=date(?)"); args.append(str(filters["endDate"]))
        where = (" WHERE " + " AND ".join(clauses)) if clauses else ""
        rows=self.conn.execute("SELECT a.id,a.user_id,COALESCE(u.name,'Usuário removido') AS user_name,a.action,a.entity,a.detail,a.created_at FROM audit_logs a LEFT JOIN users u ON u.id=a.user_id"+where+" ORDER BY a.created_at DESC,a.id DESC LIMIT 500",args).fetchall()
        return [self.row_dict(row) for row in rows]

    def revoke_session(self, session_id, actor):
        row=self.conn.execute("SELECT * FROM auth_sessions WHERE id=?",(session_id,)).fetchone()
        if not row: raise ValueError("sessão não encontrada")
        if not actor.get("admin") and int(row["user_id"]) != int(actor["id"]): raise PermissionError("Você só pode revogar suas próprias sessões.")
        with self.conn:
            self.conn.execute("UPDATE auth_sessions SET revoked_at=COALESCE(revoked_at,?),revoke_reason=COALESCE(revoke_reason,?) WHERE id=?",(now_iso(),"admin_revoke" if actor.get("admin") else "self_revoke",session_id))
        for token, entry in list(TOKENS.items()):
            if entry[0] == int(row["user_id"]):
                # The selected session is revoked in the database; memory entries are removed only when they match its hash.
                if self.token_hash(token) == row["token_hash"]: TOKENS.pop(token, None)
        self.audit(actor["id"], "revoke_session", "auth_session", session_id)
        return self.row_dict(self.conn.execute("SELECT id,user_id,ip_address,user_agent,created_at,last_seen_at,expires_at,revoked_at,revoke_reason FROM auth_sessions WHERE id=?",(session_id,)).fetchone())

    @staticmethod
    def validate_user_password(password: str) -> str:
        password = str(password or "")
        if len(password) < 8:
            raise ValueError("A senha deve possuir pelo menos 8 caracteres.")
        return password

    def create_user(self, data: dict, actor: dict) -> dict:
        if not actor.get("admin"):
            raise PermissionError("Apenas administradores podem criar usuários.")
        name = str(data.get("name") or "").strip()
        login = str(data.get("login") or "").strip().lower()
        role = str(data.get("role") or "Usuário").strip()[:80]
        password = self.validate_user_password(data.get("password"))
        if not name or not login:
            raise ValueError("Nome e login são obrigatórios.")
        if self.conn.execute("SELECT 1 FROM users WHERE lower(login)=lower(?)", (login,)).fetchone():
            raise ValueError("Este login já está em uso.")
        admin = int(bool(data.get("admin")))
        permissions = [str(item) for item in (data.get("permissions") or []) if str(item).strip()]
        if admin:
            permissions = ["all"]
        salt, digest = password_hash(password)
        stamp = now_iso()
        try:
            with self.conn:
                cursor = self.conn.execute("INSERT INTO users(name,login,password_salt,password_hash,role,admin,is_mechanic,permissions_json,created_at,updated_at) VALUES(?,?,?,?,?,?,?,?,?,?)", (name, login, salt, digest, role, admin, int(bool(data.get("isMechanic"))), json_text(permissions), stamp, stamp))
                user_id = cursor.lastrowid
                self.audit(actor["id"], "create", "user", str(user_id))
        except sqlite3.IntegrityError as exc:
            raise ValueError("Não foi possível criar o usuário.") from exc
        return self.user(self.conn.execute("SELECT * FROM users WHERE id=?", (user_id,)).fetchone())

    def update_user(self, user_id: int, data: dict, actor: dict) -> dict:
        if not actor.get("admin"):
            raise PermissionError("Apenas administradores podem alterar usuários.")
        row = self.conn.execute("SELECT * FROM users WHERE id=?", (user_id,)).fetchone()
        if not row:
            raise ValueError("Usuário não encontrado.")
        name = str(data.get("name", row["name"]) or "").strip()
        login = str(data.get("login", row["login"]) or "").strip().lower()
        role = str(data.get("role", row["role"]) or "Usuário").strip()[:80]
        admin = int(bool(data.get("admin", row["admin"])))
        is_mechanic = int(bool(data.get("isMechanic", row["is_mechanic"])))
        permissions = [str(item) for item in (data.get("permissions", json.loads(row["permissions_json"] or "[]")) or []) if str(item).strip()]
        if admin:
            permissions = ["all"]
        if not name or not login:
            raise ValueError("Nome e login são obrigatórios.")
        duplicate = self.conn.execute("SELECT 1 FROM users WHERE lower(login)=lower(?) AND id!=?", (login, user_id)).fetchone()
        if duplicate:
            raise ValueError("Este login já está em uso.")
        if row["admin"] and not admin and self.conn.execute("SELECT COUNT(*) FROM users WHERE admin=1").fetchone()[0] <= 1:
            raise ValueError("O último administrador não pode perder o acesso administrativo.")
        password_fields = ""
        password_changed = False
        values = [name, login, role, admin, is_mechanic, json_text(permissions), now_iso()]
        if data.get("password") is not None and str(data.get("password")) != "":
            salt, digest = password_hash(self.validate_user_password(data.get("password")))
            password_fields = ", password_salt=?, password_hash=?"
            values.extend([salt, digest])
            password_changed = True
        values.append(user_id)
        with self.conn:
            self.conn.execute(f"UPDATE users SET name=?,login=?,role=?,admin=?,is_mechanic=?,permissions_json=?,updated_at=?{password_fields} WHERE id=?", values)
            if password_changed:
                self.conn.execute("UPDATE users SET password_change_required=1 WHERE id=?", (user_id,))
                self.revoke_user_sessions(user_id, "password_reset")
                self.audit(actor["id"], "reset_password", "user", str(user_id))
            else:
                self.audit(actor["id"], "update", "user", str(user_id))
        return self.user(self.conn.execute("SELECT * FROM users WHERE id=?", (user_id,)).fetchone())

    def change_password(self, user_id: int, current_password: str, new_password: str) -> dict:
        row = self.conn.execute("SELECT * FROM users WHERE id=?", (user_id,)).fetchone()
        if not row or not row["active"] or not password_ok(current_password, row["password_salt"], row["password_hash"]):
            raise PermissionError("A senha atual é inválida.")
        password = self.validate_user_password(new_password)
        salt, digest = password_hash(password)
        with self.conn:
            self.conn.execute("UPDATE users SET password_salt=?, password_hash=?, password_change_required=0, updated_at=? WHERE id=?", (salt, digest, now_iso(), user_id))
            self.audit(user_id, "change_password", "user", str(user_id))
        return self.user(self.conn.execute("SELECT * FROM users WHERE id=?", (user_id,)).fetchone())

    def reset_password(self, user_id: int, new_password: str, actor: dict) -> dict:
        if not actor.get("admin"):
            raise PermissionError("Apenas administradores podem redefinir senhas.")
        row = self.conn.execute("SELECT * FROM users WHERE id=?", (user_id,)).fetchone()
        if not row:
            raise ValueError("Usuário não encontrado.")
        password = self.validate_user_password(new_password)
        salt, digest = password_hash(password)
        with self.conn:
            self.conn.execute("UPDATE users SET password_salt=?, password_hash=?, password_change_required=1, updated_at=? WHERE id=?", (salt, digest, now_iso(), user_id))
            self.revoke_user_sessions(user_id, "password_reset")
            self.audit(actor["id"], "reset_password", "user", str(user_id))
        return self.user(self.conn.execute("SELECT * FROM users WHERE id=?", (user_id,)).fetchone())

    def deactivate_user(self, user_id: int, actor: dict) -> dict:
        if not actor.get("admin"):
            raise PermissionError("Apenas administradores podem desativar usuários.")
        if int(user_id) == int(actor["id"]):
            raise ValueError("Não é permitido desativar o próprio usuário.")
        row = self.conn.execute("SELECT * FROM users WHERE id=?", (user_id,)).fetchone()
        if not row:
            raise ValueError("Usuário não encontrado.")
        if not row["active"]:
            raise ValueError("O usuário já está desativado.")
        if row["admin"] and self.conn.execute("SELECT COUNT(*) FROM users WHERE admin=1 AND active=1").fetchone()[0] <= 1:
            raise ValueError("O último administrador ativo não pode ser desativado.")
        stamp = now_iso()
        with self.conn:
            self.conn.execute("UPDATE users SET active=0, updated_at=? WHERE id=?", (stamp, user_id))
            self.revoke_user_sessions(user_id, "user_deactivated")
            self.audit(actor["id"], "deactivate", "user", str(user_id))
        return self.user(self.conn.execute("SELECT * FROM users WHERE id=?", (user_id,)).fetchone())

    def reactivate_user(self, user_id: int, actor: dict) -> dict:
        if not actor.get("admin"):
            raise PermissionError("Apenas administradores podem reativar usuários.")
        row = self.conn.execute("SELECT * FROM users WHERE id=?", (user_id,)).fetchone()
        if not row:
            raise ValueError("Usuário não encontrado.")
        if row["active"]:
            raise ValueError("O usuário já está ativo.")
        with self.conn:
            self.conn.execute("UPDATE users SET active=1, updated_at=? WHERE id=?", (now_iso(), user_id))
            self.audit(actor["id"], "reactivate", "user", str(user_id))
        return self.user(self.conn.execute("SELECT * FROM users WHERE id=?", (user_id,)).fetchone())

    def snapshot(self, current_user=None) -> dict:
        result = {row["key"]: json.loads(row["value"]) for row in self.conn.execute("SELECT key,value FROM app_state")}
        result["users"] = self.all_users()
        if current_user:
            result["currentUser"] = current_user
        return result

    @staticmethod
    def row_dict(row):
        return dict(row) if row else None

    def finance_summary(self):
        register = self.conn.execute("SELECT * FROM cash_registers WHERE status='open' ORDER BY id DESC LIMIT 1").fetchone()
        register_data = self.row_dict(register)
        if register_data:
            movements = self.conn.execute("SELECT COALESCE(SUM(CASE WHEN kind IN ('entry','supply') THEN amount ELSE 0 END),0) AS entries, COALESCE(SUM(CASE WHEN kind IN ('withdrawal','bleed','expense') THEN amount ELSE 0 END),0) AS exits FROM cash_movements WHERE register_id=?", (register["id"],)).fetchone()
            register_data["current_balance"] = round(register["opening_balance"] + movements["entries"] - movements["exits"], 2)
        receivable = self.conn.execute("SELECT COALESCE(SUM(amount-paid_amount),0) AS total, COUNT(*) AS count FROM accounts_receivable WHERE status IN ('pending','partial','late')").fetchone()
        payable = self.conn.execute("SELECT COALESCE(SUM(amount-paid_amount),0) AS total, COUNT(*) AS count FROM accounts_payable WHERE status IN ('pending','partial','late')").fetchone()
        entries = self.conn.execute("SELECT COALESCE(SUM(amount),0) FROM cash_movements WHERE kind IN ('entry','supply') AND date(created_at)=date('now')").fetchone()[0]
        exits = self.conn.execute("SELECT COALESCE(SUM(amount),0) FROM cash_movements WHERE kind IN ('withdrawal','bleed','expense') AND date(created_at)=date('now')").fetchone()[0]
        return {"register": register_data, "receivable_total": round(receivable["total"], 2), "receivable_count": receivable["count"], "payable_total": round(payable["total"], 2), "payable_count": payable["count"], "today_entries": round(entries, 2), "today_exits": round(exits, 2), "today_result": round(entries - exits, 2)}

    def finance_report(self, start_date=None, end_date=None):
        today = datetime.now().date()
        start = start_date or today.replace(day=1).isoformat()
        end = end_date or today.isoformat()
        try:
            datetime.strptime(start, "%Y-%m-%d"); datetime.strptime(end, "%Y-%m-%d")
        except ValueError: raise ValueError("período inválido; use AAAA-MM-DD")
        if start > end: raise ValueError("a data inicial não pode ser posterior à data final")
        movements = [self.row_dict(row) for row in self.conn.execute("SELECT m.*, r.opened_at FROM cash_movements m JOIN cash_registers r ON r.id=m.register_id WHERE date(m.created_at) BETWEEN date(?) AND date(?) ORDER BY m.created_at", (start, end))]
        transactions = [self.row_dict(row) for row in self.conn.execute("SELECT * FROM finance_transactions WHERE status != 'cancelled' AND date(COALESCE(paid_date,created_at)) BETWEEN date(?) AND date(?) ORDER BY created_at", (start, end))]
        entries = round(sum(float(row["amount"]) for row in movements if row["kind"] in ("entry", "supply")), 2)
        exits = round(sum(float(row["amount"]) for row in movements if row["kind"] in ("withdrawal", "bleed", "expense")), 2)
        revenue = round(sum(float(row["amount"]) for row in transactions if row["kind"] == "income"), 2)
        expense = round(sum(float(row["amount"]) for row in transactions if row["kind"] == "expense"), 2)
        by_category = {}
        for row in transactions:
            key = (row["kind"], row["category"] or "Geral")
            by_category[key] = by_category.get(key, 0) + float(row["amount"])
        daily = {}
        for row in movements:
            day = str(row["created_at"])[:10]; bucket = daily.setdefault(day, {"date": day, "entries": 0, "exits": 0, "result": 0})
            if row["kind"] in ("entry", "supply"): bucket["entries"] += float(row["amount"])
            else: bucket["exits"] += float(row["amount"])
        for row in transactions:
            day = str(row["paid_date"] or row["created_at"])[:10]; bucket = daily.setdefault(day, {"date": day, "entries": 0, "exits": 0, "result": 0})
            bucket["revenue"] = bucket.get("revenue", 0) + (float(row["amount"]) if row["kind"] == "income" else 0)
            bucket["expense"] = bucket.get("expense", 0) + (float(row["amount"]) if row["kind"] == "expense" else 0)
        for bucket in daily.values():
            bucket.setdefault("revenue", 0); bucket.setdefault("expense", 0)
            for key in ("entries", "exits", "revenue", "expense"): bucket[key] = round(bucket[key], 2)
            bucket["result"] = round(bucket["entries"] - bucket["exits"], 2)
        pending = self.conn.execute("SELECT COALESCE(SUM(amount-paid_amount),0) AS total, COUNT(*) AS count FROM accounts_receivable WHERE status IN ('pending','partial','late') AND due_date BETWEEN ? AND ?", (start, end)).fetchone()
        pending_payable = self.conn.execute("SELECT COALESCE(SUM(amount-paid_amount),0) AS total, COUNT(*) AS count FROM accounts_payable WHERE status IN ('pending','partial','late') AND due_date BETWEEN ? AND ?", (start, end)).fetchone()
        return {"period": {"start": start, "end": end}, "cash": {"entries": entries, "exits": exits, "result": round(entries - exits, 2)}, "accrual": {"revenue": revenue, "expense": expense, "result": round(revenue - expense, 2)}, "categories": [{"kind": kind, "category": category, "amount": round(amount, 2)} for (kind, category), amount in sorted(by_category.items())], "daily": [daily[key] for key in sorted(daily)], "pending": {"receivable": {"total": round(pending["total"], 2), "count": pending["count"]}, "payable": {"total": round(pending_payable["total"], 2), "count": pending_payable["count"]}}, "transactions": transactions, "movements": movements}

    def finance_lists(self, limit=100):
        return {
            "transactions": [self.row_dict(row) for row in self.conn.execute("SELECT * FROM finance_transactions ORDER BY created_at DESC LIMIT ?", (limit,))],
            "receivables": [self.row_dict(row) for row in self.conn.execute("SELECT * FROM accounts_receivable ORDER BY due_date, created_at DESC LIMIT ?", (limit,))],
            "payables": [self.row_dict(row) for row in self.conn.execute("SELECT * FROM accounts_payable ORDER BY due_date, created_at DESC LIMIT ?", (limit,))],
            "movements": [self.row_dict(row) for row in self.conn.execute("SELECT m.*, r.opened_at FROM cash_movements m JOIN cash_registers r ON r.id=m.register_id ORDER BY m.created_at DESC LIMIT ?", (limit,))],
            "commissions": [self.row_dict(row) for row in self.conn.execute("SELECT c.*, u.name AS seller_name FROM commissions c LEFT JOIN users u ON u.id=c.seller_id ORDER BY c.created_at DESC LIMIT ?", (limit,))],
            "categories": [self.row_dict(row) for row in self.conn.execute("SELECT * FROM finance_categories WHERE active=1 ORDER BY kind,name")]
        }

    def stock_movements(self, limit=100):
        return [self.row_dict(row) for row in self.conn.execute("SELECT m.*, s.name AS item_name, s.unit FROM stock_movements m LEFT JOIN stock_items s ON s.code=m.item_code ORDER BY m.created_at DESC LIMIT ?", (limit,))]

    def stock_report(self, start_date=None, end_date=None):
        today = datetime.now().date(); start = start_date or today.replace(day=1).isoformat(); end = end_date or today.isoformat()
        try:
            datetime.strptime(start, "%Y-%m-%d"); datetime.strptime(end, "%Y-%m-%d")
        except ValueError: raise ValueError("período inválido; use AAAA-MM-DD")
        if start > end: raise ValueError("a data inicial não pode ser posterior à data final")
        period_days = max(1, (datetime.strptime(end, "%Y-%m-%d").date() - datetime.strptime(start, "%Y-%m-%d").date()).days + 1)
        rows = self.conn.execute("SELECT m.*, s.name AS item_name, s.category, s.brand, s.unit, s.stock AS current_stock, s.cost FROM stock_movements m JOIN stock_items s ON s.code=m.item_code WHERE date(m.created_at) BETWEEN date(?) AND date(?) ORDER BY m.created_at", (start, end)).fetchall()
        items = {row["code"]: {"code": row["code"], "name": row["name"], "category": row["category"] or "Sem categoria", "brand": row["brand"] or "", "unit": row["unit"] or "un.", "current_stock": float(row["current_stock"] or 0), "cost": float(row["cost"] or 0), "entries": 0, "exits": 0, "adjustments": 0, "consumption_value": 0, "first_stock": None} for row in self.conn.execute("SELECT code,name,category,brand,unit,stock AS current_stock,cost FROM stock_items")}
        daily = {}
        for row in rows:
            item = items[row["item_code"]]; quantity = float(row["quantity"] or 0); item["first_stock"] = float(row["previous_stock"]) if item["first_stock"] is None else item["first_stock"]
            if row["kind"] == "exit": item["exits"] += abs(quantity); item["consumption_value"] += abs(quantity) * float(row["unit_cost"] or item["cost"] or 0)
            elif row["kind"] == "entry": item["entries"] += abs(quantity)
            else: item["adjustments"] += quantity
            day = str(row["created_at"])[:10]; bucket = daily.setdefault(day, {"date": day, "entries": 0, "exits": 0, "adjustments": 0})
            if row["kind"] == "entry": bucket["entries"] += abs(quantity)
            elif row["kind"] == "exit": bucket["exits"] += abs(quantity)
            else: bucket["adjustments"] += quantity
        ordered = sorted(items.values(), key=lambda item: item["consumption_value"], reverse=True); total_consumption = sum(item["consumption_value"] for item in ordered); cumulative = 0
        for item in ordered:
            prior_percent = (cumulative / total_consumption) * 100 if total_consumption else 100; cumulative += item["consumption_value"]; avg_stock = ((item["first_stock"] if item["first_stock"] is not None else item["current_stock"]) + item["current_stock"]) / 2; item["average_stock"] = round(avg_stock, 2); item["turnover"] = round(item["exits"] / avg_stock, 2) if avg_stock > 0 else 0; item["daily_consumption"] = round(item["exits"] / period_days, 4); item["coverage_days"] = round(item["current_stock"] / item["daily_consumption"], 1) if item["daily_consumption"] > 0 else None; item["consumption_value"] = round(item["consumption_value"], 2); item["stock_value"] = round(item["current_stock"] * item["cost"], 2); item["cumulative_percent"] = round((cumulative / total_consumption) * 100, 2) if total_consumption else 0; item["abc"] = "A" if total_consumption and prior_percent < 80 else "B" if total_consumption and prior_percent < 95 else "C"
        for bucket in daily.values():
            for key in ("entries", "exits", "adjustments"): bucket[key] = round(bucket[key], 2)
        return {"period": {"start": start, "end": end, "days": period_days}, "summary": {"items": len(ordered), "stock_value": round(sum(item["stock_value"] for item in ordered), 2), "entries": round(sum(item["entries"] for item in ordered), 2), "exits": round(sum(item["exits"] for item in ordered), 2), "consumption_value": round(total_consumption, 2), "class_a": sum(1 for item in ordered if item["abc"] == "A"), "class_b": sum(1 for item in ordered if item["abc"] == "B"), "class_c": sum(1 for item in ordered if item["abc"] == "C")}, "items": ordered, "daily": [daily[key] for key in sorted(daily)]}

    def record_stock_movement(self, code, kind, quantity, previous, resulting, cost, reason, reference_type, reference_id, actor_id, stamp):
        movement_id = f"mov-{secrets.token_hex(8)}"
        self.conn.execute("INSERT INTO stock_movements(id,item_code,kind,quantity,previous_stock,resulting_stock,unit_cost,reason,reference_type,reference_id,created_by,created_at) VALUES(?,?,?,?,?,?,?,?,?,?,?,?)", (movement_id, code, kind, quantity, previous, resulting, cost or 0, reason, reference_type, reference_id, actor_id, stamp))
        return movement_id

    def stock_adjust(self, data, actor):
        code = str(data.get("code", "")).strip().upper()
        item = self.conn.execute("SELECT * FROM stock_items WHERE code=?", (code,)).fetchone()
        if not item: raise ValueError("item não encontrado")
        new_stock = float(data.get("newStock", -1))
        if new_stock < 0: raise ValueError("saldo inválido")
        previous = float(item["stock"] or 0); delta = round(new_stock - previous, 4)
        if abs(delta) < 0.0001: raise ValueError("o novo saldo é igual ao saldo atual")
        stamp = now_iso()
        with self.conn:
            self.conn.execute("UPDATE stock_items SET stock=? WHERE code=?", (new_stock, code))
            movement_id = self.record_stock_movement(code, "adjustment", delta, previous, new_stock, item["cost"], data.get("reason") or "Ajuste de inventário", "manual_adjustment", None, actor["id"], stamp)
            self.audit(actor["id"], "adjust", "stock_item", f"{code} • {previous} → {new_stock}")
        return self.row_dict(self.conn.execute("SELECT * FROM stock_movements WHERE id=?", (movement_id,)).fetchone())

    def stock_locations(self):
        return [self.row_dict(r) for r in self.conn.execute("SELECT * FROM stock_locations WHERE active=1 ORDER BY name")]

    def stock_transfer(self, data, actor):
        code = str(data.get("code", "")).strip().upper(); quantity = float(data.get("quantity", 0)); source = int(data.get("sourceLocationId")); target = int(data.get("targetLocationId")); reason = str(data.get("reason") or "Transferência interna")[:300]
        if not code or quantity <= 0 or source == target: raise ValueError("origem, destino e quantidade válidos são obrigatórios")
        stamp=now_iso(); transfer_id=f"trf-{secrets.token_hex(8)}"
        with self.conn:
            item=self.conn.execute("SELECT * FROM stock_items WHERE code=?",(code,)).fetchone()
            if not item: raise ValueError("item não encontrado")
            balance=self.conn.execute("SELECT quantity FROM stock_item_locations WHERE item_code=? AND location_id=?",(code,source)).fetchone()
            available=float(balance[0] if balance else 0)
            if available < quantity: raise ValueError("saldo insuficiente no local de origem")
            self.conn.execute("UPDATE stock_item_locations SET quantity=quantity-?,updated_at=? WHERE item_code=? AND location_id=?",(quantity,stamp,code,source))
            self.conn.execute("INSERT INTO stock_item_locations(item_code,location_id,quantity,updated_at) VALUES(?,?,?,?) ON CONFLICT(item_code,location_id) DO UPDATE SET quantity=quantity+excluded.quantity,updated_at=excluded.updated_at",(code,target,quantity,stamp))
            self.record_stock_movement(code,"transfer_out",-quantity,float(item["stock"]),float(item["stock"]),item["cost"],reason,"transfer",transfer_id,actor["id"],stamp)
            self.record_stock_movement(code,"transfer_in",quantity,float(item["stock"]),float(item["stock"]),item["cost"],reason,"transfer",transfer_id,actor["id"],stamp)
            self.audit(actor["id"],"stock_transfer","stock",f"{transfer_id} • {code}")
        return {"id":transfer_id,"code":code,"quantity":quantity,"sourceLocationId":source,"targetLocationId":target}

    def stock_lots(self, code=None):
        query="SELECT l.*,s.name AS item_name FROM stock_lots l LEFT JOIN stock_items s ON s.code=l.item_code"; args=[]
        if code: query += " WHERE l.item_code=?"; args.append(code)
        return [self.row_dict(r) for r in self.conn.execute(query+" ORDER BY l.expiry_date IS NULL,l.expiry_date",args)]

    def stock_lot_alerts(self, days=30):
        try: days=max(0,min(3650,int(days)))
        except (TypeError,ValueError): days=30
        today=datetime.now().date().isoformat(); horizon=(datetime.now().date()).fromordinal(datetime.now().date().toordinal()+days).isoformat()
        rows=self.conn.execute("SELECT l.*,s.name AS item_name FROM stock_lots l LEFT JOIN stock_items s ON s.code=l.item_code WHERE l.quantity>0 AND ((l.expiry_date IS NOT NULL AND l.expiry_date<=?) OR (l.warranty_until IS NOT NULL AND l.warranty_until<=?)) ORDER BY COALESCE(l.expiry_date,l.warranty_until)", (horizon,horizon)).fetchall()
        result=[]
        for row in rows:
            item=self.row_dict(row); item["expired"] = bool((row["expiry_date"] and row["expiry_date"] < today) or (row["warranty_until"] and row["warranty_until"] < today)); result.append(item)
        return result

    def create_material_request(self, data, actor):
        items=data.get("items") or []
        if not items: raise ValueError("informe pelo menos um material")
        request_id=f"req-{secrets.token_hex(8)}"; stamp=now_iso()
        with self.conn:
            self.conn.execute("INSERT INTO material_requests(id,order_id,requested_by,requester_name,status,notes,created_at) VALUES(?,?,?,?,?,?,?)",(request_id,data.get("orderId"),actor["id"],actor["name"],"requested",str(data.get("notes") or "")[:500],stamp))
            seen=set()
            for entry in items:
                code=str(entry.get("code") or "").strip().upper(); qty=float(entry.get("quantity",0))
                if not code or qty<=0 or code in seen: raise ValueError("item ou quantidade inválida na requisição")
                item=self.conn.execute("SELECT name FROM stock_items WHERE code=?",(code,)).fetchone()
                if not item: raise ValueError(f"item não encontrado: {code}")
                seen.add(code); lot_id = entry.get("lotId")
                if lot_id and not self.conn.execute("SELECT 1 FROM stock_lots WHERE id=? AND item_code=? AND quantity>=?", (lot_id, code, qty)).fetchone(): raise ValueError(f"lote indisponível: {lot_id}")
                self.conn.execute("INSERT INTO material_request_items(request_id,item_code,description,requested_qty,lot_id) VALUES(?,?,?,?,?)",(request_id,code,item[0],qty,lot_id))
            self.audit(actor["id"],"material_request_create","stock",request_id)
        return self.material_request(request_id)

    def material_request(self, request_id):
        row=self.conn.execute("SELECT * FROM material_requests WHERE id=?",(request_id,)).fetchone()
        if not row: raise ValueError("requisição não encontrada")
        result=self.row_dict(row); result["items"]=[self.row_dict(x) for x in self.conn.execute("SELECT * FROM material_request_items WHERE request_id=?",(request_id,))]; return result

    def transition_material_request(self, request_id, data, actor):
        action=str(data.get("action") or ""); stamp=now_iso()
        with self.conn:
            row=self.conn.execute("SELECT * FROM material_requests WHERE id=?",(request_id,)).fetchone()
            if not row: raise ValueError("requisição não encontrada")
            transitions={"separate":("requested","separated"),"deliver":("separated","delivered"),"consume":("delivered","consumed"),"cancel":(row["status"],"cancelled")}
            if action not in transitions or row["status"] != transitions[action][0]: raise ValueError("transição de requisição inválida")
            if action=="separate":
                for item in self.conn.execute("SELECT * FROM material_request_items WHERE request_id=?",(request_id,)):
                    self.conn.execute("UPDATE material_request_items SET separated_qty=requested_qty WHERE id=?",(item["id"],))
                self.conn.execute("UPDATE material_requests SET status='separated',separated_at=?,separated_by=? WHERE id=?",(stamp,actor["id"],request_id))
            elif action=="deliver":
                self.conn.execute("UPDATE material_request_items SET delivered_qty=separated_qty WHERE request_id=?",(request_id,)); self.conn.execute("UPDATE material_requests SET status='delivered',delivered_at=?,delivered_by=? WHERE id=?",(stamp,actor["id"],request_id))
            elif action=="consume":
                for item in self.conn.execute("SELECT * FROM material_request_items WHERE request_id=?",(request_id,)):
                    if item["delivered_qty"] <= 0: continue
                    stock=self.conn.execute("SELECT * FROM stock_items WHERE code=?",(item["item_code"],)).fetchone(); previous=float(stock["stock"] or 0); qty=float(item["delivered_qty"])
                    if previous < qty: raise ValueError(f"saldo insuficiente: {item['item_code']}")
                    if item["lot_id"]:
                        lot=self.conn.execute("SELECT * FROM stock_lots WHERE id=? AND quantity>=?",(item["lot_id"],qty)).fetchone()
                        if not lot: raise ValueError(f"saldo insuficiente no lote: {item['lot_id']}")
                        self.conn.execute("UPDATE stock_lots SET quantity=quantity-? WHERE id=?",(qty,item["lot_id"]))
                    self.conn.execute("UPDATE stock_items SET stock=stock-? WHERE code=?",(qty,item["item_code"]))
                    self.record_stock_movement(item["item_code"],"exit",-qty,previous,previous-qty,stock["cost"],"Consumo de requisição interna","material_request",request_id,actor["id"],stamp)
                    self.conn.execute("UPDATE material_request_items SET consumed_qty=delivered_qty WHERE id=?",(item["id"],))
                self.conn.execute("UPDATE material_requests SET status='consumed',consumed_at=? WHERE id=?",(stamp,request_id))
            else:
                self.conn.execute("UPDATE material_requests SET status='cancelled',cancelled_at=?,cancel_reason=? WHERE id=?",(stamp,str(data.get("reason") or "")[:500],request_id))
            self.audit(actor["id"],"material_request_"+action,"stock",request_id)
        return self.material_request(request_id)

    def stock_physical_count(self, data, actor):
        counts = data.get("items") or []
        reason = str(data.get("reason") or "Inventário físico").strip()[:300]
        session_id = f"inv-{secrets.token_hex(8)}"
        if not counts:
            raise ValueError("informe pelo menos um item para a conferência")
        stamp = now_iso()
        checked_items = []
        total_variance = total_value_variance = positive_variance = negative_variance = positive_value = negative_value = 0.0
        seen = set()
        with self.conn:
            self.conn.execute("INSERT INTO inventory_count_sessions(session_id,reason,actor_id,actor_name,created_at,checked,adjusted,total_variance,total_value_variance,positive_variance,negative_variance,positive_value,negative_value) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)", (session_id, reason, actor["id"], actor["name"], stamp, 0, 0, 0, 0, 0, 0, 0, 0))
            for entry in counts:
                code = str(entry.get("code", "")).strip().upper()
                try:
                    counted = float(entry.get("count", -1))
                except (TypeError, ValueError):
                    raise ValueError("contagem física inválida")
                if not code or not math.isfinite(counted) or counted < 0:
                    raise ValueError("contagem física inválida")
                if code in seen:
                    raise ValueError(f"item duplicado na contagem: {code}")
                seen.add(code)
                item = self.conn.execute("SELECT * FROM stock_items WHERE code=?", (code,)).fetchone()
                if not item:
                    raise ValueError(f"item não encontrado: {code}")
                previous = float(item["stock"] or 0)
                cost = float(item["cost"] or 0)
                variance = round(counted - previous, 4)
                value_variance = round(variance * cost, 2)
                movement_id = None
                if abs(variance) >= 0.0001:
                    self.conn.execute("UPDATE stock_items SET stock=? WHERE code=?", (counted, code))
                    movement_id = self.record_stock_movement(code, "adjustment", variance, previous, counted, cost, reason, "physical_count", session_id, actor["id"], stamp)
                self.conn.execute("INSERT INTO inventory_count_items(session_id,item_code,item_name,unit,previous_stock,counted,variance,unit_cost,value_variance,movement_id) VALUES(?,?,?,?,?,?,?,?,?,?)", (session_id, code, item["name"], item["unit"], previous, counted, variance, cost, value_variance, movement_id))
                checked_items.append({"movementId": movement_id, "code": code, "name": item["name"], "unit": item["unit"], "previous": previous, "counted": counted, "variance": variance, "unitCost": cost, "valueVariance": value_variance})
                total_variance += variance
                total_value_variance += value_variance
                if variance > 0:
                    positive_variance += variance
                    positive_value += value_variance
                elif variance < 0:
                    negative_variance += abs(variance)
                    negative_value += abs(value_variance)
            adjusted = sum(1 for item in checked_items if abs(item["variance"]) >= 0.0001)
            self.conn.execute("UPDATE inventory_count_sessions SET checked=?,adjusted=?,total_variance=?,total_value_variance=?,positive_variance=?,negative_variance=?,positive_value=?,negative_value=? WHERE session_id=?", (len(checked_items), adjusted, round(total_variance, 4), round(total_value_variance, 2), round(positive_variance, 4), round(negative_variance, 4), round(positive_value, 2), round(negative_value, 2), session_id))
            self.audit(actor["id"], "physical_count", "stock", f"{session_id} • {adjusted} ajustes")
        return self.stock_physical_count_details(session_id)

    def stock_physical_count_draft(self, data, actor):
        counts = data.get("items") or []
        reason = str(data.get("reason") or "Inventário físico").strip()[:300]
        if not counts:
            raise ValueError("informe pelo menos um item para a conferência")
        session_id = f"inv-{secrets.token_hex(8)}"; stamp = now_iso(); seen = set()
        totals = [0.0] * 6; checked_items = []
        with self.conn:
            self.conn.execute("INSERT INTO inventory_count_sessions(session_id,reason,actor_id,actor_name,created_at,checked,adjusted,total_variance,total_value_variance,positive_variance,negative_variance,positive_value,negative_value,status,submitted_at) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)", (session_id, reason, actor["id"], actor["name"], stamp, 0, 0, 0, 0, 0, 0, 0, 0, "draft", None))
            for entry in counts:
                code = str(entry.get("code", "")).strip().upper()
                try: counted = float(entry.get("count", -1))
                except (TypeError, ValueError): raise ValueError("contagem física inválida")
                if not code or not math.isfinite(counted) or counted < 0: raise ValueError("contagem física inválida")
                if code in seen: raise ValueError(f"item duplicado na contagem: {code}")
                seen.add(code); item = self.conn.execute("SELECT * FROM stock_items WHERE code=?", (code,)).fetchone()
                if not item: raise ValueError(f"item não encontrado: {code}")
                previous = float(item["stock"] or 0); cost = float(item["cost"] or 0); variance = round(counted-previous,4); value = round(variance*cost,2)
                self.conn.execute("INSERT INTO inventory_count_items(session_id,item_code,item_name,unit,previous_stock,counted,variance,unit_cost,value_variance,movement_id) VALUES(?,?,?,?,?,?,?,?,?,NULL)", (session_id, code, item["name"], item["unit"], previous, counted, variance, cost, value))
                checked_items.append({"code": code, "name": item["name"], "unit": item["unit"], "previous": previous, "counted": counted, "variance": variance, "unitCost": cost, "valueVariance": value})
                totals[0] += variance; totals[1] += value
                if variance > 0: totals[2] += variance; totals[4] += value
                elif variance < 0: totals[3] += abs(variance); totals[5] += abs(value)
            adjusted = sum(1 for x in checked_items if abs(x["variance"]) >= .0001)
            self.conn.execute("UPDATE inventory_count_sessions SET checked=?,adjusted=?,total_variance=?,total_value_variance=?,positive_variance=?,negative_variance=?,positive_value=?,negative_value=? WHERE session_id=?", (len(checked_items), adjusted, round(totals[0],4), round(totals[1],2), round(totals[2],4), round(totals[3],4), round(totals[4],2), round(totals[5],2), session_id))
            self.audit(actor["id"], "physical_count_draft", "stock", f"{session_id} • {adjusted} divergências")
        return self.stock_physical_count_details(session_id)

    def submit_inventory_count(self, session_id, actor):
        with self.conn:
            row = self.conn.execute("SELECT * FROM inventory_count_sessions WHERE session_id=?", (session_id,)).fetchone()
            if not row: raise ValueError("sessão de inventário não encontrada")
            if row["status"] != "draft": raise ValueError("somente rascunhos podem ser enviados para aprovação")
            stamp = now_iso(); self.conn.execute("UPDATE inventory_count_sessions SET status='pending_approval',submitted_at=? WHERE session_id=?", (stamp, session_id)); self.audit(actor["id"], "physical_count_submit", "stock", session_id)
        return self.stock_physical_count_details(session_id)

    def approve_inventory_count(self, session_id, actor, approved=True, reason=None):
        if not approved and not str(reason or '').strip(): raise ValueError("informe o motivo da rejeição")
        with self.conn:
            row = self.conn.execute("SELECT * FROM inventory_count_sessions WHERE session_id=?", (session_id,)).fetchone()
            if not row: raise ValueError("sessão de inventário não encontrada")
            if row["status"] != "pending_approval": raise ValueError("a sessão não está pendente de aprovação")
            if row["actor_id"] is not None and int(row["actor_id"]) == int(actor["id"]): raise PermissionError("o conferente não pode aprovar ou rejeitar a própria conferência")
            if approved:
                for item in self.conn.execute("SELECT * FROM inventory_count_items WHERE session_id=?", (session_id,)).fetchall():
                    if abs(float(item["variance"])) < .0001: continue
                    current = self.conn.execute("SELECT * FROM stock_items WHERE code=?", (item["item_code"],)).fetchone()
                    if not current: raise ValueError(f"item não encontrado: {item['item_code']}")
                    previous = float(current["stock"] or 0); counted = float(item["counted"]); delta = round(counted-previous,4)
                    movement_id = self.record_stock_movement(item["item_code"], "adjustment", delta, previous, counted, item["unit_cost"], row["reason"], "physical_count", session_id, actor["id"], now_iso())
                    self.conn.execute("UPDATE stock_items SET stock=? WHERE code=?", (counted, item["item_code"]))
                    self.conn.execute("UPDATE inventory_count_items SET movement_id=? WHERE id=?", (movement_id, item["id"]))
                status='approved'; rejection=None
            else: status='rejected'; rejection=str(reason).strip()[:500]
            self.conn.execute("UPDATE inventory_count_sessions SET status=?,approved_by=?,approved_name=?,approved_at=?,rejection_reason=? WHERE session_id=?", (status, actor["id"], actor["name"], now_iso(), rejection, session_id))
            self.audit(actor["id"], "physical_count_approve" if approved else "physical_count_reject", "stock", f"{session_id} • {status}")
        return self.stock_physical_count_details(session_id)

    def stock_physical_count_details(self, session_id):
        row = self.conn.execute("SELECT * FROM inventory_count_sessions WHERE session_id=?", (session_id,)).fetchone()
        if not row:
            raise ValueError("sessão de inventário não encontrada")
        result = self.row_dict(row)
        result["items"] = [self.row_dict(item) for item in self.conn.execute("SELECT * FROM inventory_count_items WHERE session_id=? ORDER BY id", (session_id,))]
        result["sessionId"] = result.pop("session_id")
        result["createdAt"] = result.pop("created_at")
        result["actorName"] = result.pop("actor_name")
        result["checked"] = result.pop("checked")
        result["adjusted"] = result.pop("adjusted")
        result["totalVariance"] = result.pop("total_variance")
        result["totalValueVariance"] = result.pop("total_value_variance")
        result["positiveVariance"] = result.pop("positive_variance")
        result["negativeVariance"] = result.pop("negative_variance")
        result["positiveValue"] = result.pop("positive_value")
        result["negativeValue"] = result.pop("negative_value")
        result["status"] = result.get("status") or "approved"
        result["submittedAt"] = result.pop("submitted_at", None)
        result["approvedBy"] = result.pop("approved_by", None)
        result["approvedName"] = result.pop("approved_name", None)
        result["approvedAt"] = result.pop("approved_at", None)
        result["rejectionReason"] = result.pop("rejection_reason", None)
        for item in result["items"]:
            item["movementId"] = item.pop("movement_id")
            item["code"] = item.pop("item_code")
            item["name"] = item.pop("item_name")
            item["previous"] = item.pop("previous_stock")
            item["unitCost"] = item.pop("unit_cost")
            item["valueVariance"] = item.pop("value_variance")
        return result

    def finance_create_category(self, data, actor):
        name = str(data.get("name", "")).strip()
        kind = str(data.get("kind", "expense"))
        if not name or kind not in ("income", "expense"): raise ValueError("categoria inválida")
        with self.conn:
            cur = self.conn.execute("INSERT INTO finance_categories(name,kind,created_at) VALUES(?,?,?)", (name, kind, now_iso()))
            self.audit(actor["id"], "create", "finance_category", str(cur.lastrowid))
        return self.row_dict(self.conn.execute("SELECT * FROM finance_categories WHERE id=?", (cur.lastrowid,)).fetchone())

    def finance_create_transaction(self, data, actor):
        kind = str(data.get("kind", "expense"))
        amount = float(data.get("amount", 0) or 0)
        if kind not in ("income", "expense"): raise ValueError("tipo de lançamento inválido")
        if amount <= 0: raise ValueError("o valor deve ser maior que zero")
        transaction_id = data.get("id") or f"fin-{secrets.token_hex(8)}"
        stamp = now_iso()
        status = str(data.get("status", "pending"))
        with self.conn:
            self.conn.execute("INSERT INTO finance_transactions(id,kind,category,description,amount,status,due_date,paid_date,sale_id,created_at) VALUES(?,?,?,?,?,?,?,?,?,?)", (transaction_id, kind, data.get("category", "Geral"), data.get("description", "Lançamento manual"), amount, status, data.get("dueDate"), data.get("paidDate"), data.get("saleId"), stamp))
            self.audit(actor["id"], "create", "finance_transaction", transaction_id)
        return self.row_dict(self.conn.execute("SELECT * FROM finance_transactions WHERE id=?", (transaction_id,)).fetchone())

    def finance_create_account(self, table, data, actor):
        amount = float(data.get("amount", 0) or 0)
        if amount <= 0: raise ValueError("o valor deve ser maior que zero")
        if not data.get("description") or not data.get("dueDate"): raise ValueError("descrição e vencimento são obrigatórios")
        account_id = data.get("id") or f"{table[:3]}-{secrets.token_hex(8)}"
        stamp = now_iso()
        if table == "accounts_receivable":
            values = (account_id, data.get("origin", "Manual"), data.get("customer"), data.get("clientId"), data["description"], amount, data["dueDate"], data.get("paymentMethod"), data.get("status", "pending"), 0, None, data.get("saleId"), data.get("orderId"), actor["id"], stamp)
            sql = "INSERT INTO accounts_receivable(id,origin,customer,client_id,description,amount,due_date,payment_method,status,paid_amount,paid_at,sale_id,order_id,created_by,created_at) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)"
        else:
            values = (account_id, data.get("supplier", "Fornecedor não informado"), data.get("supplierId"), data["description"], amount, data["dueDate"], data.get("paymentMethod"), data.get("status", "pending"), 0, None, actor["id"], stamp)
            sql = "INSERT INTO accounts_payable(id,supplier,supplier_id,description,amount,due_date,payment_method,status,paid_amount,paid_at,created_by,created_at) VALUES(?,?,?,?,?,?,?,?,?,?,?,?)"
        with self.conn:
            self.conn.execute(sql, values)
            self.audit(actor["id"], "create", table, account_id)
        return self.row_dict(self.conn.execute(f"SELECT * FROM {table} WHERE id=?", (account_id,)).fetchone())

    def stock_purchase(self, data, actor):
        items = data.get("items") or []
        supplier = str(data.get("supplier", "Fornecedor não informado")).strip()
        document = str(data.get("documentNumber", "")).strip() or None
        if not items: raise ValueError("a compra precisa conter pelo menos um item")
        if document and self.conn.execute("SELECT 1 FROM stock_purchases WHERE document_number=?", (document,)).fetchone(): raise ValueError(f"o documento {document} já foi importado")
        calculated_total = round(sum(float(item.get("quantity", 0) or 0) * float(item.get("unitCost", 0) or 0) for item in items), 2)
        invoice_total = float(data.get("invoiceTotal", 0) or 0)
        total = round(invoice_total if invoice_total > 0 else calculated_total, 2)
        if total <= 0: raise ValueError("o total da compra deve ser maior que zero")
        purchase_id = f"purchase-{secrets.token_hex(8)}"
        payable_id = f"pay-{purchase_id}"
        stamp = now_iso()
        due_date = data.get("dueDate") or stamp[:10]
        payment_method = data.get("paymentMethod") or "Boleto"
        with self.conn:
            for item in items:
                code = str(item.get("code", "")).strip().upper()
                name = str(item.get("name", "")).strip()
                quantity = float(item.get("quantity", 0) or 0)
                unit_cost = float(item.get("unitCost", 0) or 0)
                if not code or not name or quantity <= 0 or unit_cost < 0: raise ValueError("item de compra inválido")
                existing = self.conn.execute("SELECT id FROM stock_items WHERE code=?", (code,)).fetchone()
                if existing:
                    previous_stock = float(self.conn.execute("SELECT stock FROM stock_items WHERE code=?", (code,)).fetchone()[0] or 0)
                    self.conn.execute("UPDATE stock_items SET stock=stock+?,cost=?,supplier=COALESCE(?,supplier),name=?,category=COALESCE(?,category),brand=COALESCE(?,brand),unit=COALESCE(?,unit),price=COALESCE(?,price) WHERE code=?", (quantity, unit_cost, supplier, name, item.get("category"), item.get("brand"), item.get("unit"), item.get("price"), code))
                else:
                    previous_stock = 0
                    self.conn.execute("INSERT INTO stock_items(name,code,category,brand,stock,min_stock,max_stock,unit,price,cost,location,supplier,photo) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)", (name, code, item.get("category", "Importados"), item.get("brand", "Não informada"), quantity, item.get("min", 0), item.get("max", quantity), item.get("unit", "un."), item.get("price", unit_cost), unit_cost, item.get("location", "Entrada de compra"), supplier, item.get("photo")))
                location_id = item.get("locationId")
                if location_id is None:
                    default_location = self.conn.execute("SELECT id FROM stock_locations WHERE active=1 ORDER BY id LIMIT 1").fetchone()
                    location_id = default_location[0] if default_location else None
                if location_id is not None:
                    if not self.conn.execute("SELECT 1 FROM stock_locations WHERE id=? AND active=1", (location_id,)).fetchone(): raise ValueError("local de estoque inválido")
                    self.conn.execute("INSERT INTO stock_item_locations(item_code,location_id,quantity,updated_at) VALUES(?,?,?,?) ON CONFLICT(item_code,location_id) DO UPDATE SET quantity=quantity+excluded.quantity,updated_at=excluded.updated_at", (code, location_id, quantity, stamp))
                lot_number = str(item.get("lotNumber") or "").strip()
                if lot_number:
                    expiry = item.get("expiryDate"); warranty = item.get("warrantyUntil")
                    if expiry and expiry < stamp[:10]: raise ValueError(f"validade do lote expirada: {lot_number}")
                    lot = self.conn.execute("SELECT id FROM stock_lots WHERE item_code=? AND lot_number=?", (code, lot_number)).fetchone()
                    if lot:
                        self.conn.execute("UPDATE stock_lots SET quantity=quantity+?,expiry_date=COALESCE(?,expiry_date),warranty_until=COALESCE(?,warranty_until),unit_cost=?,location_id=? WHERE id=?", (quantity, expiry, warranty, unit_cost, location_id, lot[0]))
                    else:
                        self.conn.execute("INSERT INTO stock_lots(id,item_code,lot_number,quantity,expiry_date,warranty_until,unit_cost,location_id,received_at,created_by) VALUES(?,?,?,?,?,?,?,?,?,?)", (f"lot-{secrets.token_hex(8)}", code, lot_number, quantity, expiry, warranty, unit_cost, location_id, stamp, actor["id"]))
                self.record_stock_movement(code, "entry", quantity, previous_stock, previous_stock + quantity, unit_cost, f"Entrada de compra • {supplier}", "purchase", purchase_id, actor["id"], stamp)
            self.conn.execute("INSERT INTO stock_purchases(id,document_number,supplier,total,due_date,payment_method,payable_id,created_by,created_at) VALUES(?,?,?,?,?,?,?,?,?)", (purchase_id, document, supplier, total, due_date, payment_method, payable_id, actor["id"], stamp))
            self.conn.execute("INSERT INTO accounts_payable(id,supplier,description,amount,due_date,payment_method,status,paid_amount,created_by,created_at,purchase_id) VALUES(?,?,?,?,?,?,?,?,?,?,?)", (payable_id, supplier, f"Compra de estoque{f' • NF {document}' if document else ''}", total, due_date, payment_method, "pending", 0, actor["id"], stamp, purchase_id))
            self.conn.execute("INSERT INTO finance_transactions(id,kind,category,description,amount,status,due_date,created_at) VALUES(?,?,?,?,?,?,?,?)", (f"fin-{purchase_id}", "expense", "Compras", f"Compra de estoque • {supplier}", total, "pending", due_date, stamp))
            self.audit(actor["id"], "create", "stock_purchase", purchase_id)
        return {"purchase": self.row_dict(self.conn.execute("SELECT * FROM stock_purchases WHERE id=?", (purchase_id,)).fetchone()), "payable": self.row_dict(self.conn.execute("SELECT * FROM accounts_payable WHERE id=?", (payable_id,)).fetchone())}

    def update_stock_item(self, code, data, actor):
        code = str(code or "").strip().upper()
        row = self.conn.execute("SELECT * FROM stock_items WHERE code=?", (code,)).fetchone()
        if not row: raise ValueError("item de estoque não encontrado")
        name = str(data.get("name") or "").strip()
        if not name: raise ValueError("nome do item é obrigatório")
        minimum = float(data.get("min", row["min_stock"]) or 0); maximum = float(data.get("max", row["max_stock"]) or 0)
        price = float(data.get("price", row["price"]) or 0); cost = float(data.get("cost", row["cost"]) or 0)
        if min(minimum, maximum, price, cost) < 0 or maximum < minimum: raise ValueError("valores de estoque ou preço inválidos")
        with self.conn:
            self.conn.execute("UPDATE stock_items SET name=?,category=?,brand=?,min_stock=?,max_stock=?,unit=?,price=?,cost=?,location=?,supplier=?,photo=? WHERE code=?", (name, data.get("category"), data.get("brand"), minimum, maximum, data.get("unit"), price, cost, data.get("location"), data.get("supplier"), data.get("photo"), code))
            self.audit(actor["id"], "update", "stock_item", code)
        return self.row_dict(self.conn.execute("SELECT * FROM stock_items WHERE code=?", (code,)).fetchone())

    def create_supplier(self, data, actor):
        name = str(data.get("name") or "").strip()
        if not name: raise ValueError("nome do fornecedor é obrigatório")
        with self.conn:
            supplier_id = self.conn.execute("SELECT COALESCE(MAX(id),0)+1 FROM suppliers").fetchone()[0]
            self.conn.execute("INSERT INTO suppliers(id,name,document,phone,category) VALUES(?,?,?,?,?)", (supplier_id, name, data.get("document"), data.get("phone"), data.get("category") or "Geral"))
            self.audit(actor["id"], "create", "supplier", str(supplier_id))
        return self.row_dict(self.conn.execute("SELECT * FROM suppliers WHERE id=?", (supplier_id,)).fetchone())

    def update_supplier(self, supplier_id, data, actor):
        row = self.conn.execute("SELECT * FROM suppliers WHERE id=?", (supplier_id,)).fetchone()
        if not row: raise ValueError("fornecedor não encontrado")
        name = str(data.get("name") or "").strip()
        if not name: raise ValueError("nome do fornecedor é obrigatório")
        with self.conn:
            self.conn.execute("UPDATE suppliers SET name=?,document=?,phone=?,category=? WHERE id=?", (name, data.get("document"), data.get("phone"), data.get("category") or "Geral", supplier_id))
            self.audit(actor["id"], "update", "supplier", str(supplier_id))
        return self.row_dict(self.conn.execute("SELECT * FROM suppliers WHERE id=?", (supplier_id,)).fetchone())

    def finance_record_sale(self, data, actor):
        total = round(float(data.get("total", 0) or 0), 2)
        received = round(float(data.get("received", 0) or 0), 2)
        sale_items = data.get("items") or []
        if total <= 0 or not math.isfinite(total): raise ValueError("total da venda inválido")
        if received < 0 or not math.isfinite(received): raise ValueError("valor recebido inválido")
        if not sale_items: raise ValueError("a venda precisa conter pelo menos um item")
        sale_id = data.get("id") or f"sale-{secrets.token_hex(8)}"
        stamp = now_iso()
        commission_rate = float(data.get("commissionRate", 3) or 0)
        commission_amount = round(total * commission_rate / 100, 2)
        seller_id = data.get("sellerId", actor["id"])
        seller_row = self.conn.execute("SELECT name FROM users WHERE id=?", (seller_id,)).fetchone()
        seller_name = seller_row["name"] if seller_row else actor["name"]
        customer_name = str(data.get("customer", "")).strip()
        payment_method = str(data.get("paymentMethod") or "Não informado").strip()[:80]
        discount_total = round(sum(max(0.0, float(item.get("discount", 0) or 0)) * float(item.get("quantity", 0) or 0) for item in sale_items), 2)
        payment_status = "paid" if received >= total else ("partial" if received > 0 else "pending")
        with self.conn:
            self.conn.execute("INSERT INTO sales(id,sale_type,client_id,total,discount,received,change_value,seller_id,mechanic_id,status,created_at,customer_name,seller_name,payment_method) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?)", (sale_id, data.get("saleType", "direct"), data.get("clientId"), total, discount_total, received, max(0, received - total), seller_id, data.get("mechanicId"), payment_status, stamp, customer_name, seller_name, payment_method))
            for item in data.get("items", []):
                quantity = float(item.get("quantity", 0) or 0)
                unit_price = float(item.get("price", 0) or 0)
                discount = float(item.get("discount", 0) or 0)
                item_total = round(max(0, unit_price - discount) * quantity, 2)
                item_kind = str(item.get("kind", "service"))
                code = str(item.get("code", "")).strip().upper() or None
                unit_cost = 0
                if item_kind == "product":
                    stock = self.conn.execute("SELECT stock,cost FROM stock_items WHERE code=?", (code,)).fetchone()
                    if not stock: raise ValueError(f"produto {code} não encontrado no estoque")
                    if stock["stock"] < quantity: raise ValueError(f"estoque insuficiente para {code}")
                    unit_cost = stock["cost"] or 0
                    previous_stock = float(stock["stock"])
                    self.conn.execute("UPDATE stock_items SET stock=stock-? WHERE code=?", (quantity, code))
                    self.record_stock_movement(code, "exit", -quantity, previous_stock, previous_stock - quantity, unit_cost, "Saída por venda", "sale", sale_id, actor["id"], stamp)
                if quantity <= 0 or unit_price < 0 or discount < 0 or discount > unit_price:
                    raise ValueError("item da venda possui quantidade, preço ou desconto inválido")
                self.conn.execute("INSERT INTO sale_items(sale_id,item_kind,item_code,description,quantity,unit_price,unit_cost,total,unit) VALUES(?,?,?,?,?,?,?,?,?)", (sale_id, item_kind, code, item.get("name", "Item da venda"), quantity, unit_price, unit_cost, item_total, item.get("unit")))
            status = "paid" if received >= total else "pending"
            self.conn.execute("INSERT INTO finance_transactions(id,kind,category,description,amount,status,paid_date,sale_id,created_at) VALUES(?,?,?,?,?,?,?,?,?)", (f"fin-{sale_id}", "income", "Venda", data.get("description", "Venda de produtos e serviços"), total, status, stamp if status == "paid" else None, sale_id, stamp))
            if received < total:
                installments = max(1, int(data.get("installments", 1) or 1))
                balance = round(total - received, 2)
                installment_amount = round(balance / installments, 2)
                for installment in range(1, installments + 1):
                    amount = installment_amount if installment < installments else round(balance - installment_amount * (installments - 1), 2)
                    due_date = data.get("dueDate", stamp[:10])
                    self.conn.execute("INSERT INTO accounts_receivable(id,origin,customer,client_id,description,amount,due_date,payment_method,status,sale_id,created_by,created_at,installment_number,total_installments) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?)", (f"rec-{sale_id}-{installment}", "Venda", data.get("customer"), data.get("clientId"), f"{data.get('description', 'Venda parcelada')} • parcela {installment}/{installments}", amount, due_date, data.get("paymentMethod"), "pending", sale_id, actor["id"], stamp, installment, installments))
            if data.get("sellerId") and commission_amount > 0:
                self.conn.execute("INSERT INTO commissions(id,sale_id,seller_id,base_amount,rate,amount,status,created_at) VALUES(?,?,?,?,?,?,?,?)", (f"com-{sale_id}", sale_id, data["sellerId"], total, commission_rate, commission_amount, "pending", stamp))
            self.audit(actor["id"], "create", "sale", sale_id)
        return self.row_dict(self.conn.execute("SELECT * FROM sales WHERE id=?", (sale_id,)).fetchone())

    def finance_sale_receipt(self, sale_id):
        sale = self.conn.execute("SELECT * FROM sales WHERE id=?", (sale_id,)).fetchone()
        if not sale:
            raise ValueError("venda não encontrada")
        sale_data = self.row_dict(sale)
        items = [self.row_dict(row) for row in self.conn.execute("SELECT * FROM sale_items WHERE sale_id=? ORDER BY id", (sale_id,))]
        installments = [self.row_dict(row) for row in self.conn.execute("SELECT * FROM accounts_receivable WHERE sale_id=? ORDER BY installment_number", (sale_id,))]
        subtotal = round(sum(float(item["unit_price"]) * float(item["quantity"]) for item in items), 2)
        discount = round(sum(max(0.0, float(item["unit_price"]) - float(item["total"]) / max(float(item["quantity"]), 0.000001)) * float(item["quantity"]) for item in items), 2)
        customer = self.conn.execute("SELECT name,cpf,email,phone,address FROM clients WHERE id=?", (sale["client_id"],)).fetchone() if sale["client_id"] else None
        return {"sale": sale_data, "items": items, "installments": installments, "customer": self.row_dict(customer), "subtotal": subtotal, "discount": discount, "total": float(sale["total"] or 0), "received": float(sale["received"] or 0), "change": float(sale["change_value"] or 0), "balance": round(max(0.0, float(sale["total"] or 0) - float(sale["received"] or 0) - sum(float(item["paid_amount"] or 0) for item in installments)), 2)}

    def finance_open_cash(self, data, actor):
        if self.conn.execute("SELECT 1 FROM cash_registers WHERE status='open'").fetchone(): raise ValueError("já existe um caixa aberto")
        balance = float(data.get("openingBalance", 0) or 0)
        if balance < 0: raise ValueError("saldo inicial inválido")
        with self.conn:
            cur = self.conn.execute("INSERT INTO cash_registers(opened_by,opened_at,opening_balance,status,notes) VALUES(?,?,?,?,?)", (actor["id"], now_iso(), balance, "open", data.get("notes")))
            register_id = cur.lastrowid
            self.audit(actor["id"], "open", "cash_register", str(register_id))
        return self.row_dict(self.conn.execute("SELECT * FROM cash_registers WHERE id=?", (register_id,)).fetchone())

    def finance_cash_movement(self, data, actor):
        register = self.conn.execute("SELECT * FROM cash_registers WHERE status='open' ORDER BY id DESC LIMIT 1").fetchone()
        if not register: raise ValueError("abra o caixa antes de registrar movimentações")
        amount = float(data.get("amount", 0) or 0)
        kind = str(data.get("kind", "entry"))
        if amount <= 0 or kind not in ("entry", "withdrawal", "bleed", "supply", "expense"): raise ValueError("movimentação inválida")
        movement_id = data.get("id") or f"mov-{secrets.token_hex(8)}"
        with self.conn:
            self.conn.execute("INSERT INTO cash_movements(id,register_id,kind,description,amount,payment_method,reference_type,reference_id,created_by,created_at) VALUES(?,?,?,?,?,?,?,?,?,?)", (movement_id, register["id"], kind, data.get("description", "Movimentação manual"), amount, data.get("paymentMethod"), data.get("referenceType"), data.get("referenceId"), actor["id"], now_iso()))
            self.audit(actor["id"], "create", "cash_movement", movement_id)
        return self.row_dict(self.conn.execute("SELECT * FROM cash_movements WHERE id=?", (movement_id,)).fetchone())

    def finance_close_cash(self, data, actor):
        register = self.conn.execute("SELECT * FROM cash_registers WHERE status='open' ORDER BY id DESC LIMIT 1").fetchone()
        if not register: raise ValueError("não existe caixa aberto")
        summary = self.finance_summary()
        closing = float(data.get("closingBalance", summary["register"]["current_balance"]) or 0)
        with self.conn:
            self.conn.execute("UPDATE cash_registers SET closed_by=?,closed_at=?,closing_balance=?,status='closed',notes=COALESCE(?,notes) WHERE id=?", (actor["id"], now_iso(), closing, data.get("notes"), register["id"]))
            self.audit(actor["id"], "close", "cash_register", str(register["id"]))
        return self.row_dict(self.conn.execute("SELECT * FROM cash_registers WHERE id=?", (register["id"],)).fetchone())

    def finance_settle(self, table, account_id, data, actor):
        row = self.conn.execute(f"SELECT * FROM {table} WHERE id=?", (account_id,)).fetchone()
        if not row: raise ValueError("conta não encontrada")
        amount = float(data.get("paidAmount", row["amount"]) or 0)
        if amount <= 0 or amount > row["amount"]: raise ValueError("valor de baixa inválido")
        register = self.conn.execute("SELECT * FROM cash_registers WHERE status='open' ORDER BY id DESC LIMIT 1").fetchone()
        if not register: raise ValueError("abra o caixa antes de baixar uma conta")
        status = "paid" if amount >= row["amount"] else "partial"
        with self.conn:
            self.conn.execute(f"UPDATE {table} SET paid_amount=?,paid_at=?,status=? WHERE id=?", (amount, now_iso(), status, account_id))
            movement_kind = "entry" if table == "accounts_receivable" else "expense"
            self.conn.execute("INSERT INTO cash_movements(id,register_id,kind,description,amount,payment_method,reference_type,reference_id,created_by,created_at) VALUES(?,?,?,?,?,?,?,?,?,?)", (f"mov-{secrets.token_hex(8)}", register["id"], movement_kind, f"Baixa {account_id} • {row['description']}", amount, data.get("paymentMethod") or row["payment_method"], table, account_id, actor["id"], now_iso()))
            self.audit(actor["id"], "settle", table, account_id)
        return self.row_dict(self.conn.execute(f"SELECT * FROM {table} WHERE id=?", (account_id,)).fetchone())

    def finance_cancel_transaction(self, transaction_id, actor):
        row = self.conn.execute("SELECT * FROM finance_transactions WHERE id=?", (transaction_id,)).fetchone()
        if not row: raise ValueError("lançamento não encontrado")
        if row["status"] == "cancelled": return self.row_dict(row)
        with self.conn:
            self.conn.execute("UPDATE finance_transactions SET status='cancelled' WHERE id=?", (transaction_id,))
            self.audit(actor["id"], "cancel", "finance_transaction", transaction_id)
        return self.row_dict(self.conn.execute("SELECT * FROM finance_transactions WHERE id=?", (transaction_id,)).fetchone())

    def cancel_sale(self, sale_id, data, actor):
        sale = self.conn.execute("SELECT * FROM sales WHERE id=?", (sale_id,)).fetchone()
        if not sale: raise ValueError("venda não encontrada")
        if sale["status"] == "cancelled": return {"sale": self.row_dict(sale), "refund": 0, "alreadyCancelled": True}
        receivables = self.conn.execute("SELECT * FROM accounts_receivable WHERE sale_id=? AND status != 'cancelled'", (sale_id,)).fetchall()
        receivable_paid = sum(float(row["paid_amount"] or 0) for row in receivables)
        refund = round(float(sale["received"] or 0) + receivable_paid, 2)
        register = self.conn.execute("SELECT * FROM cash_registers WHERE status='open' ORDER BY id DESC LIMIT 1").fetchone()
        if refund > 0 and not register: raise ValueError("abra o caixa para registrar o estorno financeiro")
        reason = str(data.get("reason", "Cancelamento solicitado"))[:500]
        stamp = now_iso()
        items = self.conn.execute("SELECT * FROM sale_items WHERE sale_id=? AND reversed_at IS NULL", (sale_id,)).fetchall()
        with self.conn:
            for item in items:
                if item["item_kind"] == "product" and item["item_code"]:
                    current_stock = float(self.conn.execute("SELECT stock FROM stock_items WHERE code=?", (item["item_code"],)).fetchone()[0] or 0)
                    self.conn.execute("UPDATE stock_items SET stock=stock+? WHERE code=?", (item["quantity"], item["item_code"]))
                    self.record_stock_movement(item["item_code"], "entry", item["quantity"], current_stock, current_stock + item["quantity"], item["unit_cost"], f"Estorno da venda {sale_id}", "sale_reversal", sale_id, actor["id"], stamp)
                self.conn.execute("UPDATE sale_items SET reversed_at=? WHERE id=?", (stamp, item["id"]))
            self.conn.execute("UPDATE sales SET status='cancelled',cancelled_at=?,cancel_reason=? WHERE id=?", (stamp, reason, sale_id))
            self.conn.execute("UPDATE finance_transactions SET status='cancelled' WHERE sale_id=?", (sale_id,))
            self.conn.execute("UPDATE accounts_receivable SET status='cancelled',paid_at=COALESCE(paid_at,?) WHERE sale_id=? AND status != 'cancelled'", (stamp, sale_id))
            self.conn.execute("UPDATE commissions SET status='cancelled' WHERE sale_id=? AND status != 'paid'", (sale_id,))
            if refund > 0:
                self.conn.execute("INSERT INTO cash_movements(id,register_id,kind,description,amount,payment_method,reference_type,reference_id,created_by,created_at) VALUES(?,?,?,?,?,?,?,?,?,?)", (f"mov-{secrets.token_hex(8)}", register["id"], "expense", f"Estorno da venda {sale_id}", refund, data.get("paymentMethod") or "Estorno", "sale_reversal", sale_id, actor["id"], stamp))
            self.audit(actor["id"], "cancel", "sale", f"{sale_id} • {reason} • estorno {refund:.2f}")
        return {"sale": self.row_dict(self.conn.execute("SELECT * FROM sales WHERE id=?", (sale_id,)).fetchone()), "refund": refund, "restoredItems": len(items)}

    def sync_relational(self, snapshot: dict, stamp: str | None = None):
        stamp = stamp or now_iso()
        # Clientes e veículos possuem CRUD transacional próprio. Não os removemos
        # quando um snapshot parcial é salvo, pois isso apagaria cadastros criados
        # pela API que ainda não estivessem no estado em memória do frontend.
        self.conn.executescript("""
            DELETE FROM stock_items;
            DELETE FROM service_catalog;
            DELETE FROM service_orders;
            DELETE FROM suppliers;
        """)
        for client in snapshot.get("clients", []):
            client_id = client.get("id")
            if client_id is None: continue
            self.conn.execute("INSERT OR REPLACE INTO clients(id,type,name,cpf,email,phone,birth,address,visits,last_visit) VALUES(?,?,?,?,?,?,?,?,?,?)", (client_id, client.get("type"), client.get("name", ""), client.get("cpf"), client.get("email"), client.get("phone"), client.get("birth"), client.get("address"), client.get("visits", 0), client.get("last")))
            for vehicle in client.get("vehicles", []):
                if vehicle.get("id") is None: continue
                self.conn.execute("INSERT OR REPLACE INTO vehicles(id,client_id,plate,brand,model,year,color,vin,mileage) VALUES(?,?,?,?,?,?,?,?,?)", (vehicle["id"], client_id, vehicle.get("plate", ""), vehicle.get("brand"), vehicle.get("model"), vehicle.get("year"), vehicle.get("color"), vehicle.get("vin"), vehicle.get("mileage", 0)))
        for item in snapshot.get("inventory", []):
            self.conn.execute("INSERT OR REPLACE INTO stock_items(name,code,category,brand,stock,min_stock,max_stock,unit,price,cost,location,supplier,photo) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)", (item.get("name", ""), item.get("code", ""), item.get("category"), item.get("brand"), item.get("stock", 0), item.get("min", 0), item.get("max", 0), item.get("unit"), item.get("price", 0), item.get("cost", 0), item.get("location"), item.get("supplier"), item.get("photo")))
        for service in snapshot.get("services", []):
            self.conn.execute("INSERT OR REPLACE INTO service_catalog(id,kind,name,code,category,price,duration,description) VALUES(?,?,?,?,?,?,?,?)", (service.get("id", secrets.token_hex(8)), service.get("kind", "service"), service.get("name", ""), service.get("code"), service.get("category"), service.get("price", 0), service.get("duration"), service.get("description")))
        for order in snapshot.get("orders", []):
            self.conn.execute("INSERT OR REPLACE INTO service_orders(id,customer,client_id,plate,vehicle,service,technician,mechanic_id,status,status_label,delivery,total,created_at) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)", (order.get("id"), order.get("customer"), order.get("clientId"), order.get("plate"), order.get("vehicle"), order.get("service"), order.get("technician"), order.get("mechanicId"), order.get("status"), order.get("statusLabel"), order.get("delivery"), order.get("total", 0), order.get("createdAt", stamp)))
        for supplier in snapshot.get("suppliers", []):
            if supplier.get("id") is None: continue
            self.conn.execute("INSERT OR REPLACE INTO suppliers(id,name,document,phone,category) VALUES(?,?,?,?,?)", (supplier["id"], supplier.get("name", ""), supplier.get("document"), supplier.get("phone"), supplier.get("category")))
        for sale in snapshot.get("sales", []):
            self.conn.execute("INSERT OR REPLACE INTO sales(id,sale_type,client_id,total,discount,received,change_value,seller_id,mechanic_id,created_at) VALUES(?,?,?,?,?,?,?,?,?,?)", (sale.get("id", secrets.token_hex(8)), sale.get("saleType"), sale.get("clientId"), sale.get("total", 0), sale.get("discount", 0), sale.get("received", 0), sale.get("change", 0), sale.get("sellerId"), sale.get("mechanicId"), sale.get("createdAt", stamp)))
        for entry in snapshot.get("financeEntries", []):
            self.conn.execute("INSERT OR REPLACE INTO finance_transactions(id,kind,category,description,amount,status,due_date,paid_date,sale_id,created_at) VALUES(?,?,?,?,?,?,?,?,?,?)", (entry.get("id", secrets.token_hex(8)), entry.get("kind"), entry.get("category"), entry.get("description"), entry.get("amount", 0), entry.get("status"), entry.get("dueDate"), entry.get("paidDate"), entry.get("saleId"), entry.get("createdAt", stamp)))

    def save_snapshot(self, snapshot: dict, actor: dict | None):
        allowed = ("company", "clients", "orders", "inventory", "services", "units", "suppliers", "sales", "financeEntries")
        stamp = now_iso()
        if actor and actor.get("admin") and isinstance(snapshot.get("users"), list):
            proposed = {int(row["id"]): (bool(row["admin"]), bool(row["active"])) for row in self.conn.execute("SELECT id,admin,active FROM users")}
            for item in snapshot["users"]:
                if item.get("id") is not None and int(item["id"]) in proposed:
                    proposed[int(item["id"])] = (bool(item.get("admin")), proposed[int(item["id"])][1])
                elif item.get("login"):
                    proposed[int(item.get("id", -1))] = (bool(item.get("admin")), bool(item.get("active", True)))
            if not any(admin and active for admin, active in proposed.values()):
                raise ValueError("O snapshot não pode remover o último administrador ativo.")
        with self.conn:
            for key in allowed:
                if key in snapshot:
                    self.conn.execute("INSERT OR REPLACE INTO app_state(key,value,updated_at) VALUES(?,?,?)", (key, json_text(snapshot[key]), stamp))
            self.sync_relational(snapshot, stamp)
            if actor and actor.get("admin") and isinstance(snapshot.get("users"), list):
                for item in snapshot["users"]:
                    existing = self.conn.execute("SELECT * FROM users WHERE id=?", (item.get("id"),)).fetchone()
                    if existing:
                        is_admin = int(bool(item.get("admin")))
                        permissions = ["all"] if is_admin else item.get("permissions", [])
                        self.conn.execute("UPDATE users SET name=?, role=?, admin=?, is_mechanic=?, permissions_json=?, updated_at=? WHERE id=?", (item.get("name", existing["name"]), item.get("role", existing["role"]), is_admin, int(bool(item.get("isMechanic"))), json_text(permissions), stamp, item.get("id")))
                    elif item.get("login"):
                        salt, digest = password_hash(item.get("password") or secrets.token_urlsafe(12))
                        self.conn.execute("INSERT OR IGNORE INTO users(id,name,login,password_salt,password_hash,role,admin,is_mechanic,permissions_json,active,password_change_required,created_at,updated_at) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)", (item.get("id"), item.get("name", "Usuário"), item["login"], salt, digest, item.get("role", "Usuário"), int(bool(item.get("admin"))), int(bool(item.get("isMechanic"))), json_text(item.get("permissions", [])), int(bool(item.get("active", True))), 1, stamp, stamp))
            self.audit(actor.get("id") if actor else None, "save_state", "snapshot", "estado operacional atualizado")

    def clear_data(self, admin_id: int):
        stamp = now_iso()
        with self.conn:
            self.conn.execute("DELETE FROM app_state")
            for key, value in DEFAULT_STATE.items():
                empty = [] if key in ("clients", "orders", "inventory", "services", "suppliers", "sales", "financeEntries") else value
                if key == "units": empty = DEFAULT_UNITS
                if key == "company": empty = {field: "" for field in DEFAULT_COMPANY}
                self.conn.execute("INSERT INTO app_state(key,value,updated_at) VALUES(?,?,?)", (key, json_text(empty), stamp))
            self.sync_relational({"clients": [], "orders": [], "inventory": [], "services": [], "suppliers": []}, stamp)
            self.conn.execute("DELETE FROM sales")
            self.conn.execute("DELETE FROM finance_transactions")
            self.conn.execute("DELETE FROM cash_movements")
            self.conn.execute("DELETE FROM cash_registers")
            self.conn.execute("DELETE FROM accounts_receivable")
            self.conn.execute("DELETE FROM accounts_payable")
            self.conn.execute("DELETE FROM commissions")
            self.conn.execute("DELETE FROM stock_purchases")
            self.conn.execute("DELETE FROM stock_movements")
            self.conn.execute("DELETE FROM users WHERE id != ?", (admin_id,))
            self.audit(admin_id, "clear_data", "system", "limpeza completa mantendo administrador")

    def export_json(self, user):
        return json_text(self.snapshot(user)).encode("utf-8")

    def backup_sqlite(self) -> bytes:
        with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as tmp:
            temp_path = Path(tmp.name)
        try:
            target = sqlite3.connect(temp_path)
            with target:
                self.conn.backup(target)
            target.close()
            return temp_path.read_bytes()
        finally:
            temp_path.unlink(missing_ok=True)

    def import_sqlite(self, payload: bytes, actor: dict):
        if not payload.startswith(b"SQLite format 3"):
            raise ValueError("arquivo SQLite inválido")
        with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as tmp:
            tmp.write(payload)
            incoming = Path(tmp.name)
        try:
            check = sqlite3.connect(incoming)
            ok = check.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='app_state'").fetchone()
            check.close()
            if not ok:
                raise ValueError("banco incompatível: tabela app_state ausente")
            backup = self.path.with_suffix(".before-import.db")
            self.conn.close()
            shutil.copy2(self.path, backup)
            shutil.copy2(incoming, self.path)
            self.conn = sqlite3.connect(self.path, check_same_thread=False)
            self.conn.row_factory = sqlite3.Row
            self.conn.execute("PRAGMA foreign_keys = ON")
            self.conn.execute("PRAGMA journal_mode = WAL")
            self.initialize()
            if self.conn.execute("SELECT 1 FROM users WHERE id=?", (actor["id"],)).fetchone():
                self.audit(actor["id"], "import_sqlite", "database", incoming.name)
        finally:
            incoming.unlink(missing_ok=True)


DB = Database(DB_PATH)


def body_bytes(handler: BaseHTTPRequestHandler) -> bytes:
    length = int(handler.headers.get("Content-Length", "0"))
    return handler.rfile.read(length)


def serialized_request(method):
    def wrapped(self, *args, **kwargs):
        with LOCK:
            return method(self, *args, **kwargs)
    return wrapped


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    server_version = "AutoCarBackend/1.0"

    def log_message(self, fmt, *args):
        if os.environ.get("AUTOCAR_QUIET") != "1":
            print(f"[{datetime.now().isoformat(timespec='seconds')}] {fmt % args}")

    def send_payload(self, status: int, payload: bytes, content_type: str = "application/json; charset=utf-8", filename: str | None = None):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(payload)))
        self.send_header("Cache-Control", "no-store")
        origin = self.headers.get("Origin")
        if origin and origin in ALLOWED_ORIGINS:
            self.send_header("Access-Control-Allow-Origin", origin)
            self.send_header("Vary", "Origin")
        self.send_header("Access-Control-Allow-Headers", "Content-Type, X-AutoCar-Token")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, PUT, OPTIONS")
        if filename:
            self.send_header("Content-Disposition", f'attachment; filename="{filename}"')
        self.end_headers()
        self.wfile.write(payload)

    def send_json(self, status: int, data):
        self.send_payload(status, json_text(data).encode("utf-8"))

    def do_OPTIONS(self):
        origin = self.headers.get("Origin")
        if origin and origin not in ALLOWED_ORIGINS:
            self.send_json(403, {"error": "origin_not_allowed"})
            return
        self.send_payload(204, b"")

    def client_ip(self):
        peer = self.client_address[0]
        try:
            peer_address = ipaddress.ip_address(peer)
            if peer_address.is_loopback:
                forwarded = self.headers.get("X-Forwarded-For", "").split(",")[-1].strip()
                if forwarded:
                    return str(ipaddress.ip_address(forwarded))
        except ValueError:
            pass
        return peer

    def current_user(self):
        token = self.headers.get("X-AutoCar-Token", "")
        if not token: return None
        entry = TOKENS.get(token)
        row_session = DB.conn.execute("SELECT * FROM auth_sessions WHERE token_hash=? AND revoked_at IS NULL", (DB.token_hash(token),)).fetchone()
        if row_session:
            if time.time() >= float(row_session["expires_at"]):
                DB.revoke_session_token(token, "expired"); TOKENS.pop(token, None); return None
            user_id = row_session["user_id"]
            if not entry or entry[1] != float(row_session["expires_at"]): TOKENS[token] = (user_id, float(row_session["expires_at"]))
            with DB.conn: DB.conn.execute("UPDATE auth_sessions SET last_seen_at=? WHERE id=?", (now_iso(), row_session["id"]))
        else:
            TOKENS.pop(token, None)
            return None
        row = DB.conn.execute("SELECT * FROM users WHERE id=?", (user_id,)).fetchone()
        if not row or not row["active"]:
            DB.revoke_session_token(token, "user_inactive"); TOKENS.pop(token, None); return None
        return DB.user(row)

    def require_user(self, allow_password_change: bool = False):
        user = self.current_user()
        if not user:
            self.send_json(401, {"error": "unauthorized", "message": "Sessão inválida ou expirada."})
        elif user.get("mustChangePassword") and not allow_password_change:
            self.send_json(403, {"error": "password_change_required", "message": "Troque sua senha antes de continuar."})
            return None
        return user

    def require_finance(self):
        user = self.require_user()
        if user and not (user["admin"] or "finance" in user.get("permissions", [])):
            self.send_json(403, {"error": "forbidden", "message": "Seu usuário não possui acesso ao módulo financeiro."})
            return None
        return user

    def require_finance_or_sales(self):
        user = self.require_user()
        if user and not (user["admin"] or "finance" in user.get("permissions", []) or "sales" in user.get("permissions", [])):
            self.send_json(403, {"error": "forbidden", "message": "Seu usuário não possui permissão para registrar vendas."})
            return None
        return user

    def require_inventory(self):
        user = self.require_user()
        if user and not (user["admin"] or "inventory" in user.get("permissions", [])):
            self.send_json(403, {"error": "forbidden", "message": "Seu usuário não possui permissão para lançar entradas no estoque."})
            return None
        return user

    def require_inventory_operation(self, operation):
        user = self.require_user()
        if user and not (user["admin"] or "inventory" in user.get("permissions", []) or operation in user.get("permissions", [])):
            self.send_json(403, {"error": "forbidden", "message": "Seu usuário não possui permissão para esta operação de estoque."})
            return None
        return user

    def require_inventory_approval(self):
        user = self.require_user()
        if user and not (user["admin"] or "inventory_approve" in user.get("permissions", []) or "manager" in user.get("permissions", [])):
            self.send_json(403, {"error": "forbidden", "message": "Apenas administradores ou gerentes podem aprovar inventários."})
            return None
        return user

    def require_orders(self):
        user = self.require_user()
        if user and not (user["admin"] or "orders" in user.get("permissions", [])):
            self.send_json(403, {"error": "forbidden", "message": "Seu usuário não possui acesso às Ordens de Serviço."})
            return None
        return user

    @serialized_request
    def do_GET(self):
        parsed = urlparse(self.path)
        if parsed.path == "/api/health":
            self.send_json(200, {"ok": True, "app": APP_NAME, "schema": 18, "databaseSchema": 21})
            return
        if parsed.path == "/api/schedule":
            user = self.require_orders()
            if user:
                query = parse_qs(parsed.query)
                self.send_json(200, {"items": OperationsService(DB.conn).schedule_list((query.get("start") or [None])[0], (query.get("end") or [None])[0])})
            return
        if parsed.path == "/api/metrics":
            user = self.require_user()
            if user: self.send_json(200, {"metrics": OperationsService(DB.conn).metrics()})
            return
        if parsed.path.startswith("/api/vehicles/") and parsed.path.endswith("/history"):
            user = self.require_orders()
            if user:
                vehicle_id = parsed.path.rstrip("/").split("/")[-2]
                self.send_json(200, OperationsService(DB.conn).vehicle_history(vehicle_id))
            return
        if parsed.path.startswith("/api/appointments/"):
            user = self.require_orders()
            if user:
                try: self.send_json(200, {"item": OperationsService(DB.conn).get_appointment(parsed.path.rstrip("/").split("/")[-1])})
                except Exception as exc: self.send_json(404, {"error": "not_found", "message": str(exc)})
            return
        if parsed.path.startswith("/api/work-orders/") and parsed.path.endswith("/delivery"):
            user = self.require_orders()
            if user:
                try: self.send_json(200, {"item": OperationsService(DB.conn).delivery(parsed.path.rstrip("/").split("/")[-2])})
                except Exception as exc: self.send_json(404, {"error": "not_found", "message": str(exc)})
            return
        if parsed.path.startswith("/api/work-orders/") and parsed.path.endswith("/inspection"):
            user = self.require_orders()
            if user:
                try:
                    order_id = parsed.path.rstrip("/").split("/")[-2]
                    inspection = WorkOrderInspectionService(DB.conn, DATA_HOME / "files").get(order_id)
                    self.send_json(200, {"inspection": inspection})
                except Exception as exc:
                    self.send_json(404, {"error": "not_found", "message": str(exc)})
            return
        if parsed.path.startswith("/api/quotes/"):
            user = self.require_orders()
            if user:
                try:
                    quote_id = parsed.path.rstrip("/").split("/")[-1]
                    self.send_json(200, {"item": QuoteService(DB.conn).get(quote_id)})
                except Exception as exc:
                    self.send_json(404, {"error": "not_found", "message": str(exc)})
            return
        if parsed.path.startswith("/api/work-orders/"):
            user = self.require_orders()
            if user:
                try:
                    order_id = parsed.path.rstrip("/").split("/")[-1]
                    self.send_json(200, {"item": WorkOrderService(DB.conn).get(order_id)})
                except Exception as exc:
                    self.send_json(404, {"error": "not_found", "message": str(exc)})
            return
        if parsed.path.startswith("/api/inventory/physical-count/"):
            user = self.require_inventory()
            if user:
                try:
                    session_id = parsed.path.rsplit("/", 1)[-1]
                    self.send_json(200, {"session": DB.stock_physical_count_details(session_id)})
                except Exception as exc:
                    self.send_json(404, {"error": "not_found", "message": str(exc)})
            return
        if parsed.path.startswith("/api/finance/sales/") and not parsed.path.endswith("/cancel"):
            user = self.require_finance_or_sales()
            if user:
                try:
                    sale_id = parsed.path.rstrip("/").split("/")[-1]
                    self.send_json(200, {"receipt": DB.finance_sale_receipt(sale_id)})
                except Exception as exc:
                    self.send_json(404, {"error": "not_found", "message": str(exc)})
            return
        if parsed.path == "/api/auth/sessions":
            user = self.require_user()
            if user:
                if not user["admin"]:
                    self.send_json(403, {"error": "forbidden", "message": "Apenas administradores podem listar sessões."})
                else:
                    self.send_json(200, {"items": DB.list_sessions()})
            return
        if parsed.path == "/api/audit-logs":
            user = self.require_user()
            if user:
                try:
                    query=parse_qs(parsed.query)
                    filters={key:(query.get(key) or [None])[0] for key in ("userId","action","entity","startDate","endDate")}
                    self.send_json(200, {"items": DB.audit_logs(user, filters)})
                except PermissionError as exc: self.send_json(403, {"error":"forbidden","message":str(exc)})
                except Exception as exc: self.send_json(400, {"error":"bad_request","message":str(exc)})
            return
        if parsed.path == "/api/users":
            user = self.require_user()
            if user and user["admin"]:
                self.send_json(200, {"items": DB.all_users()})
            elif user:
                self.send_json(403, {"error": "forbidden", "message": "Apenas administradores podem gerenciar usuários."})
            return
        if parsed.path == "/api/clients":
            user = self.require_user()
            if user: self.send_json(200, {"items": DB.all_clients()})
            return
        if parsed.path.startswith("/api/clients/"):
            user = self.require_user()
            if user:
                try:
                    client_id = int(parsed.path.rstrip("/").split("/")[-1])
                    self.send_json(200, {"item": DB.client(client_id)})
                except Exception as exc:
                    self.send_json(404, {"error": "not_found", "message": str(exc)})
            return
        if parsed.path == "/api/state":
            user = self.require_user()
            if user: self.send_json(200, {"user": user, "state": DB.snapshot(user)})
            return
        if parsed.path == "/api/finance/summary":
            user = self.require_finance()
            if user: self.send_json(200, {"summary": DB.finance_summary(), **DB.finance_lists()})
            return
        if parsed.path == "/api/finance/report":
            user = self.require_finance()
            if user:
                try:
                    query = parse_qs(parsed.query)
                    self.send_json(200, DB.finance_report((query.get("startDate") or [None])[0], (query.get("endDate") or [None])[0]))
                except Exception as exc:
                    self.send_json(400, {"error": "bad_request", "message": str(exc)})
            return
        if parsed.path == "/api/inventory/locations":
            user = self.require_inventory_operation("inventory_transfer")
            if user: self.send_json(200, {"items": DB.stock_locations()})
            return
        if parsed.path == "/api/inventory/lots/alerts":
            user = self.require_inventory_operation("inventory_lots")
            if user:
                query=parse_qs(parsed.query); self.send_json(200, {"items": DB.stock_lot_alerts((query.get("days") or [30])[0])})
            return
        if parsed.path == "/api/inventory/lots":
            user = self.require_inventory_operation("inventory_lots")
            if user:
                query=parse_qs(parsed.query); self.send_json(200, {"items": DB.stock_lots((query.get("code") or [None])[0])})
            return
        if parsed.path == "/api/inventory/material-requests":
            user = self.require_inventory_operation("material_requests")
            if user:
                rows=DB.conn.execute("SELECT * FROM material_requests ORDER BY created_at DESC LIMIT 200").fetchall(); self.send_json(200, {"items":[DB.row_dict(x) for x in rows]})
            return
        if parsed.path.startswith("/api/inventory/material-requests/"):
            user=self.require_inventory()
            if user:
                try: self.send_json(200, {"item": DB.material_request(parsed.path.rstrip("/").split("/")[-1])})
                except Exception as exc: self.send_json(404,{"error":"not_found","message":str(exc)})
            return
        if parsed.path == "/api/inventory/movements":
            user = self.require_inventory()
            if user:
                query = parse_qs(parsed.query); limit = min(500, max(1, int((query.get("limit") or [100])[0])))
                self.send_json(200, {"items": DB.stock_movements(limit)})
            return
        if parsed.path == "/api/inventory/physical-counts":
            user = self.require_inventory()
            if user:
                rows = DB.conn.execute("SELECT session_id,reason,actor_name,created_at,status,submitted_at,approved_name,approved_at,rejection_reason,checked,adjusted,total_value_variance FROM inventory_count_sessions ORDER BY created_at DESC LIMIT 200").fetchall()
                self.send_json(200, {"items": [DB.row_dict(row) for row in rows]})
            return
        if parsed.path == "/api/inventory/report":
            user = self.require_inventory()
            if user:
                try:
                    query = parse_qs(parsed.query)
                    self.send_json(200, DB.stock_report((query.get("startDate") or [None])[0], (query.get("endDate") or [None])[0]))
                except Exception as exc:
                    self.send_json(400, {"error": "bad_request", "message": str(exc)})
            return
        if parsed.path == "/api/finance/transactions":
            user = self.require_finance()
            if user: self.send_json(200, {"items": DB.finance_lists()["transactions"]})
            return
        if parsed.path == "/api/finance/receivables":
            user = self.require_finance()
            if user: self.send_json(200, {"items": DB.finance_lists()["receivables"]})
            return
        if parsed.path == "/api/finance/payables":
            user = self.require_finance()
            if user: self.send_json(200, {"items": DB.finance_lists()["payables"]})
            return
        if parsed.path == "/api/finance/cash":
            user = self.require_finance()
            if user: self.send_json(200, {"summary": DB.finance_summary(), "items": DB.finance_lists()["movements"]})
            return
        if parsed.path == "/api/finance/commissions":
            user = self.require_finance()
            if user: self.send_json(200, {"items": DB.finance_lists()["commissions"]})
            return
        if parsed.path == "/api/finance/categories":
            user = self.require_finance()
            if user: self.send_json(200, {"items": DB.finance_lists()["categories"]})
            return
        if parsed.path == "/api/backup/sqlite":
            user = self.require_user()
            if user and user["admin"]:
                self.send_payload(200, DB.backup_sqlite(), "application/vnd.sqlite3", "autocar-backup.db")
            elif user: self.send_json(403, {"error": "forbidden"})
            return
        if parsed.path == "/api/backup/json":
            user = self.require_user()
            if user and user["admin"]:
                self.send_payload(200, DB.export_json(user), "application/json; charset=utf-8", "autocar-backup.json")
            elif user: self.send_json(403, {"error": "forbidden"})
            return
        self.send_json(404, {"error": "not_found"})

    @serialized_request
    def do_POST(self):
        parsed = urlparse(self.path)
        try:
            payload = body_bytes(self)
            is_sqlite = self.headers.get("Content-Type", "").startswith("application/vnd.sqlite3") or payload.startswith(b"SQLite format 3")
            data = {} if is_sqlite else (json.loads(payload.decode("utf-8")) if payload else {})
            if parsed.path == "/api/auth/login":
                ip = self.client_ip()
                attempts = [stamp for stamp in LOGIN_FAILURES.get(ip, []) if time.time() - stamp < LOGIN_WINDOW_SECONDS]
                if len(attempts) >= LOGIN_LIMIT:
                    LOGIN_FAILURES[ip] = attempts
                    self.send_json(429, {"error": "rate_limited", "message": "Muitas tentativas. Aguarde alguns minutos e tente novamente."})
                    return
                user = DB.authenticate(str(data.get("login", "")), str(data.get("password", "")))
                if not user:
                    attempts.append(time.time())
                    LOGIN_FAILURES[ip] = attempts
                    self.send_json(401, {"error": "invalid_credentials", "message": "Login ou senha inválidos."})
                    return
                token = secrets.token_urlsafe(32)
                expires_at = time.time() + TOKEN_TTL_SECONDS
                TOKENS[token] = (user["id"], expires_at)
                DB.create_session(user["id"], token, self.client_ip(), self.headers.get("User-Agent", ""), expires_at)
                LOGIN_FAILURES.pop(self.client_ip(), None)
                self.send_json(200, {"token": token, "expiresIn": TOKEN_TTL_SECONDS, "user": user, "state": DB.snapshot(user)})
                return
            if parsed.path == "/api/auth/logout":
                token = self.headers.get("X-AutoCar-Token", "")
                DB.revoke_session_token(token, "logout")
                TOKENS.pop(token, None)
                self.send_json(200, {"ok": True})
                return
            if parsed.path == "/api/auth/change-password":
                user = self.require_user(allow_password_change=True)
                if not user: return
                self.send_json(200, {"user": DB.change_password(user["id"], str(data.get("currentPassword") or ""), str(data.get("newPassword") or ""))})
                return
            user = self.require_user()
            if not user: return
            if parsed.path.startswith("/api/users/") and parsed.path.endswith("/password-reset"):
                if not user["admin"]:
                    self.send_json(403, {"error": "forbidden", "message": "Apenas administradores podem redefinir senhas."})
                    return
                user_id = int(parsed.path.rstrip("/").split("/")[-2])
                self.send_json(200, {"item": DB.reset_password(user_id, str(data.get("newPassword") or ""), user)})
                return
            if parsed.path.startswith("/api/users/") and parsed.path.endswith("/reactivate"):
                if not user["admin"]:
                    self.send_json(403, {"error": "forbidden", "message": "Apenas administradores podem reativar usuários."})
                    return
                user_id = int(parsed.path.rstrip("/").split("/")[-2])
                self.send_json(200, {"item": DB.reactivate_user(user_id, user), "mode": "reactivated"})
                return
            if parsed.path == "/api/users":
                if not user["admin"]:
                    self.send_json(403, {"error": "forbidden", "message": "Apenas administradores podem criar usuários."})
                    return
                self.send_json(201, {"item": DB.create_user(data, user)})
                return
            if parsed.path == "/api/schedule":
                user = self.require_orders()
                if user: self.send_json(201, {"item": OperationsService(DB.conn).create_appointment(user["id"], data)})
                return
            if parsed.path == "/api/appointments":
                user = self.require_orders()
                if user: self.send_json(201, {"item": OperationsService(DB.conn).create_appointment(user["id"], data)})
                return
            if parsed.path.startswith("/api/appointments/") and parsed.path.endswith("/transition"):
                user = self.require_orders()
                if user:
                    appointment_id = parsed.path.rstrip("/").split("/")[-2]
                    self.send_json(200, {"item": OperationsService(DB.conn).transition_appointment(appointment_id, user["id"], str(data.get("status") or "scheduled"), data)})
                return
            if parsed.path.startswith("/api/appointments/") and parsed.path.endswith("/convert"):
                user = self.require_orders()
                if user:
                    appointment_id = parsed.path.rstrip("/").split("/")[-2]
                    self.send_json(200, OperationsService(DB.conn).convert_appointment(appointment_id, user["id"]))
                return
            if parsed.path.startswith("/api/work-orders/") and parsed.path.endswith("/delivery"):
                user = self.require_orders()
                if user:
                    order_id = parsed.path.rstrip("/").split("/")[-2]
                    self.send_json(200, {"item": OperationsService(DB.conn).deliver(order_id, user["id"], data)})
                return
            if parsed.path.startswith("/api/work-orders/") and parsed.path.endswith("/reverse"):
                user = self.require_orders()
                if user:
                    order_id = parsed.path.rstrip("/").split("/")[-2]
                    result = WorkOrderService(DB.conn).reverse(order_id, user["id"], data.get("type"), data.get("reason"), data.get("payment_method"))
                    self.send_json(200, {"item": result})
                return
            if parsed.path.startswith("/api/work-orders/") and parsed.path.endswith("/warranties"):
                user = self.require_orders()
                if user:
                    order_id = parsed.path.rstrip("/").split("/")[-2]
                    self.send_json(201, {"item": OperationsService(DB.conn).create_warranty(user["id"], order_id, data)})
                return
            if parsed.path == "/api/maintenance-reminders":
                user = self.require_orders()
                if user: self.send_json(201, {"item": OperationsService(DB.conn).create_reminder(user["id"], data)})
                return
            if parsed.path.startswith("/api/work-orders/") and parsed.path.endswith("/checklist"):
                user = self.require_orders()
                if user:
                    order_id = parsed.path.rstrip("/").split("/")[-2]
                    result = WorkOrderInspectionService(DB.conn, DATA_HOME / "files").save_checklist(
                        order_id, user["id"], data.get("checklist_type", "intake"), data.get("items") or []
                    )
                    self.send_json(200, {"inspection": result})
                return
            if parsed.path.startswith("/api/work-orders/") and parsed.path.endswith("/vehicle-condition"):
                user = self.require_orders()
                if user:
                    order_id = parsed.path.rstrip("/").split("/")[-2]
                    result = WorkOrderInspectionService(DB.conn, DATA_HOME / "files").save_vehicle_condition(order_id, user["id"], data)
                    self.send_json(200, {"item": result})
                return
            if parsed.path.startswith("/api/work-orders/") and parsed.path.endswith("/additional-items"):
                user = self.require_orders()
                if user:
                    order_id = parsed.path.rstrip("/").split("/")[-2]
                    result = WorkOrderService(DB.conn).add_additional_item(order_id, user["id"], data)
                    self.send_json(201, {"item": result})
                return
            if parsed.path.startswith("/api/work-orders/") and parsed.path.endswith("/authorize-item"):
                user = self.require_orders()
                if user:
                    order_id = parsed.path.rstrip("/").split("/")[-2]
                    result = WorkOrderService(DB.conn).authorize_item(order_id, data.get("item_id"), user["id"], data.get("decision"), data.get("reason"))
                    self.send_json(200, {"item": result})
                return
            if parsed.path.startswith("/api/work-orders/") and parsed.path.endswith("/time-entries"):
                user = self.require_orders()
                if user:
                    order_id = parsed.path.rstrip("/").split("/")[-2]
                    result = WorkOrderService(DB.conn).add_time_entry(order_id, user["id"], data)
                    self.send_json(201, {"item": result})
                return
            if parsed.path.startswith("/api/work-orders/") and parsed.path.endswith("/diagnosis"):
                user = self.require_orders()
                if user:
                    order_id = parsed.path.rstrip("/").split("/")[-2]
                    result = WorkOrderInspectionService(DB.conn, DATA_HOME / "files").save_diagnosis(order_id, user["id"], data)
                    self.send_json(200, {"inspection": result})
                return
            if parsed.path.startswith("/api/work-orders/") and parsed.path.endswith("/attachments"):
                user = self.require_orders()
                if user:
                    order_id = parsed.path.rstrip("/").split("/")[-2]
                    result = WorkOrderInspectionService(DB.conn, DATA_HOME / "files").save_attachment(order_id, user["id"], data)
                    self.send_json(201, {"inspection": result})
                return
            if parsed.path == "/api/quotes":
                user = self.require_orders()
                if user:
                    payload_data = dict(data)
                    item = QuoteService(DB.conn).create(**payload_data, actor_id=user["id"])
                    self.send_json(201, {"item": item})
                return
            if parsed.path.startswith("/api/quotes/"):
                user = self.require_orders()
                if user:
                    parts = parsed.path.rstrip("/").split("/")
                    quote_id = parts[-2]
                    quote_service = QuoteService(DB.conn)
                    if parts[-1] == "send":
                        item = quote_service.send(quote_id, user["id"])
                    elif parts[-1] == "decide":
                        item = quote_service.decide(
                            quote_id, actor_id=user["id"],
                            approved=bool(data.get("approved", False)),
                            item_decisions=data.get("item_decisions"),
                            reason=data.get("reason"),
                        )
                    elif parts[-1] == "convert":
                        item = quote_service.convert(
                            quote_id, actor_id=user["id"],
                            mechanic_id=data.get("mechanic_id"),
                        )
                    else:
                        self.send_json(404, {"error": "not_found"})
                        return
                    self.send_json(200, {"item": item})
                return
            if parsed.path == "/api/work-orders":
                user = self.require_orders()
                if user:
                    item = WorkOrderService(DB.conn).create(**data, actor_id=user["id"])
                    self.send_json(201, {"item": item})
                return
            if parsed.path == "/api/clients":
                user = self.require_user()
                if user: self.send_json(201, {"item": DB.create_client(data, user)})
                return
            if parsed.path.startswith("/api/clients/") and parsed.path.endswith("/vehicles"):
                user = self.require_user()
                if user:
                    client_id = int(parsed.path.rstrip("/").split("/")[-2])
                    self.send_json(201, {"item": DB.add_vehicle(client_id, data, user)})
                return
            if parsed.path.startswith("/api/work-orders/") and parsed.path.endswith("/transition"):
                user = self.require_orders()
                if user:
                    order_id = parsed.path.rstrip("/").split("/")[-2]
                    item = WorkOrderService(DB.conn).transition(
                        order_id,
                        to_status=data.get("to_status", data.get("status")),
                        actor_id=user["id"],
                        reason=data.get("reason"),
                        notes=data.get("notes"),
                    )
                    self.send_json(200, {"item": item})
                return
            if parsed.path == "/api/finance/transactions":
                user = self.require_finance()
                if user: self.send_json(201, {"item": DB.finance_create_transaction(data, user), "summary": DB.finance_summary()})
                return
            if parsed.path.startswith("/api/finance/sales/") and parsed.path.endswith("/cancel"):
                user = self.require_finance()
                if user:
                    sale_id = parsed.path.rstrip("/").split("/")[-2]
                    self.send_json(200, {**DB.cancel_sale(sale_id, data, user), "summary": DB.finance_summary()})
                return
            if parsed.path == "/api/finance/sales":
                user = self.require_finance_or_sales()
                if user:
                    sale = DB.finance_record_sale(data, user)
                    self.send_json(201, {"item": sale, "receipt": DB.finance_sale_receipt(sale["id"]), "summary": DB.finance_summary()})
                return
            if parsed.path == "/api/finance/categories":
                user = self.require_finance()
                if user: self.send_json(201, {"item": DB.finance_create_category(data, user), "categories": DB.finance_lists()["categories"]})
                return
            if parsed.path == "/api/inventory/locations":
                user=self.require_inventory_operation("inventory_transfer")
                if user:
                    name=str(data.get("name") or "").strip()
                    if not name: raise ValueError("nome do local é obrigatório")
                    with DB.conn: DB.conn.execute("INSERT INTO stock_locations(name,kind,created_at) VALUES(?,?,?)",(name,str(data.get("kind") or "warehouse"),now_iso()))
                    self.send_json(201,{"items":DB.stock_locations()})
                return
            if parsed.path == "/api/inventory/transfer":
                user=self.require_inventory_operation("inventory_transfer")
                if user: self.send_json(200,{"item":DB.stock_transfer(data,user)})
                return
            if parsed.path == "/api/inventory/lots":
                user=self.require_inventory_operation("inventory_lots")
                if user:
                    code=str(data.get("itemCode") or "").strip().upper(); lot=str(data.get("lotNumber") or "").strip(); qty=float(data.get("quantity",0))
                    if not code or not lot or qty<=0: raise ValueError("item, lote e quantidade são obrigatórios")
                    with DB.conn:
                        DB.conn.execute("INSERT INTO stock_lots(id,item_code,lot_number,quantity,expiry_date,warranty_until,unit_cost,location_id,received_at,created_by) VALUES(?,?,?,?,?,?,?,?,?,?)",(f"lot-{secrets.token_hex(8)}",code,lot,qty,data.get("expiryDate"),data.get("warrantyUntil"),float(data.get("unitCost",0)),data.get("locationId"),now_iso(),user["id"]))
                    self.send_json(201,{"items":DB.stock_lots(code)})
                return
            if parsed.path == "/api/inventory/material-requests":
                user=self.require_inventory_operation("material_requests")
                if user: self.send_json(201,{"item":DB.create_material_request(data,user)})
                return
            if parsed.path.startswith("/api/inventory/material-requests/") and parsed.path.endswith("/transition"):
                user=self.require_inventory_operation("material_requests")
                if user:
                    request_id=parsed.path.rstrip("/").split("/")[-2]; self.send_json(200,{"item":DB.transition_material_request(request_id,data,user)})
                return
            if parsed.path == "/api/inventory/purchase":
                user = self.require_inventory()
                if user: self.send_json(201, DB.stock_purchase(data, user))
                return
            if parsed.path == "/api/suppliers":
                user = self.require_inventory()
                if user: self.send_json(201, {"item": DB.create_supplier(data, user)})
                return
            if parsed.path == "/api/inventory/adjust":
                user = self.require_inventory()
                if user: self.send_json(200, {"item": DB.stock_adjust(data, user), "movements": DB.stock_movements()})
                return
            if parsed.path == "/api/inventory/physical-count/draft":
                user = self.require_inventory()
                if user: self.send_json(201, {"result": DB.stock_physical_count_draft(data, user)})
                return
            if parsed.path.startswith("/api/inventory/physical-count/") and parsed.path.endswith("/submit"):
                user = self.require_inventory()
                if user:
                    session_id = parsed.path.rstrip("/").split("/")[-2]
                    self.send_json(200, {"result": DB.submit_inventory_count(session_id, user)})
                return
            if parsed.path.startswith("/api/inventory/physical-count/") and parsed.path.endswith("/approve"):
                user = self.require_inventory_approval()
                if user:
                    session_id = parsed.path.rstrip("/").split("/")[-2]
                    self.send_json(200, {"result": DB.approve_inventory_count(session_id, user, bool(data.get("approved", True)), data.get("reason"))})
                return
            if parsed.path == "/api/inventory/physical-count":
                user = self.require_inventory()
                if user: self.send_json(201, {"result": DB.stock_physical_count_draft(data, user), "movements": DB.stock_movements()})
                return
            if parsed.path == "/api/finance/receivables":
                user = self.require_finance()
                if user: self.send_json(201, {"item": DB.finance_create_account("accounts_receivable", data, user), "summary": DB.finance_summary()})
                return
            if parsed.path == "/api/finance/payables":
                user = self.require_finance()
                if user: self.send_json(201, {"item": DB.finance_create_account("accounts_payable", data, user), "summary": DB.finance_summary()})
                return
            if parsed.path == "/api/finance/cash/open":
                user = self.require_finance()
                if user: self.send_json(201, {"item": DB.finance_open_cash(data, user), "summary": DB.finance_summary()})
                return
            if parsed.path == "/api/finance/cash/movement":
                user = self.require_finance()
                if user: self.send_json(201, {"item": DB.finance_cash_movement(data, user), "summary": DB.finance_summary()})
                return
            if parsed.path == "/api/finance/cash/close":
                user = self.require_finance()
                if user: self.send_json(200, {"item": DB.finance_close_cash(data, user), "summary": DB.finance_summary()})
                return
            if parsed.path == "/api/admin/clear":
                if not user["admin"]: self.send_json(403, {"error": "forbidden"}); return
                DB.clear_data(user["id"])
                self.send_json(200, {"ok": True, "user": DB.snapshot(user).get("users", [user])[0], "state": DB.snapshot(user)})
                return
            if parsed.path == "/api/backup/import":
                if not user["admin"]: self.send_json(403, {"error": "forbidden"}); return
                if self.headers.get("Content-Type", "").startswith("application/vnd.sqlite3") or payload.startswith(b"SQLite format 3"):
                    DB.import_sqlite(payload, user)
                else:
                    DB.save_snapshot(data, user)
                self.send_json(200, {"ok": True, "state": DB.snapshot(user)})
                return
            self.send_json(404, {"error": "not_found"})
        except Exception as exc:
            self.send_json(400, {"error": "bad_request", "message": str(exc)})

    @serialized_request
    def do_PUT(self):
        parsed = urlparse(self.path)
        if parsed.path.startswith("/api/inventory/items/"):
            user = self.require_inventory()
            if not user: return
            try:
                code = parsed.path.rstrip("/").split("/")[-1]
                data = json.loads(body_bytes(self).decode("utf-8"))
                self.send_json(200, {"item": DB.update_stock_item(code, data, user)})
            except Exception as exc:
                self.send_json(400, {"error": "bad_request", "message": str(exc)})
            return
        if parsed.path.startswith("/api/suppliers/"):
            user = self.require_inventory()
            if not user: return
            try:
                supplier_id = int(parsed.path.rstrip("/").split("/")[-1])
                data = json.loads(body_bytes(self).decode("utf-8"))
                self.send_json(200, {"item": DB.update_supplier(supplier_id, data, user)})
            except Exception as exc:
                self.send_json(400, {"error": "bad_request", "message": str(exc)})
            return
        if parsed.path.startswith("/api/users/"):
            user = self.require_user()
            if not user: return
            if not user["admin"]:
                self.send_json(403, {"error": "forbidden", "message": "Apenas administradores podem alterar usuários."})
                return
            try:
                data = json.loads(body_bytes(self).decode("utf-8"))
                user_id = int(parsed.path.rstrip("/").split("/")[-1])
                self.send_json(200, {"item": DB.update_user(user_id, data, user)})
            except Exception as exc:
                self.send_json(400, {"error": "bad_request", "message": str(exc)})
            return
        if parsed.path.startswith("/api/clients/"):
            user = self.require_user()
            if not user: return
            try:
                client_id = int(parsed.path.rstrip("/").split("/")[-1])
                data = json.loads(body_bytes(self).decode("utf-8"))
                self.send_json(200, {"item": DB.update_client(client_id, data, user)})
            except Exception as exc:
                self.send_json(400, {"error": "bad_request", "message": str(exc)})
            return
        if parsed.path.startswith("/api/finance/receivables/") or parsed.path.startswith("/api/finance/payables/"):
            user = self.require_finance()
            if not user: return
            try:
                data = json.loads(body_bytes(self).decode("utf-8"))
                parts = parsed.path.rstrip("/").split("/")
                table = "accounts_receivable" if parts[-2] == "receivables" else "accounts_payable"
                item = DB.finance_settle(table, parts[-1], data, user)
                self.send_json(200, {"item": item, "summary": DB.finance_summary()})
            except Exception as exc:
                self.send_json(400, {"error": "bad_request", "message": str(exc)})
            return
        if parsed.path != "/api/state":
            self.send_json(404, {"error": "not_found"})
            return
        user = self.require_user()
        if not user: return
        try:
            data = json.loads(body_bytes(self).decode("utf-8"))
            DB.save_snapshot(data, user)
            self.send_json(200, {"ok": True, "state": DB.snapshot(user)})
        except Exception as exc:
            self.send_json(400, {"error": "bad_request", "message": str(exc)})


    @serialized_request
    def do_DELETE(self):
        parsed = urlparse(self.path)
        if parsed.path.startswith("/api/clients/"):
            user = self.require_user()
            if not user: return
            try:
                client_id = int(parsed.path.rstrip("/").split("/")[-1])
                self.send_json(200, {"item": DB.delete_client(client_id, user)})
            except Exception as exc:
                self.send_json(400, {"error": "bad_request", "message": str(exc)})
            return
        if parsed.path.startswith("/api/auth/sessions/"):
            user = self.require_user()
            if not user: return
            try:
                session_id = parsed.path.rstrip("/").split("/")[-1]
                self.send_json(200, {"item": DB.revoke_session(session_id, user)})
            except Exception as exc:
                self.send_json(400, {"error": "bad_request", "message": str(exc)})
            return
        if parsed.path.startswith("/api/users/"):
            user = self.require_user()
            if not user: return
            if not user["admin"]:
                self.send_json(403, {"error": "forbidden", "message": "Apenas administradores podem desativar usuários."})
                return
            try:
                user_id = int(parsed.path.rstrip("/").split("/")[-1])
                self.send_json(200, {"item": DB.deactivate_user(user_id, user), "mode": "deactivated"})
            except Exception as exc:
                self.send_json(400, {"error": "bad_request", "message": str(exc)})
            return
        if parsed.path.startswith("/api/finance/transactions/"):
            user = self.require_finance()
            if not user: return
            try:
                transaction_id = parsed.path.rstrip("/").split("/")[-1]
                item = DB.finance_cancel_transaction(transaction_id, user)
                self.send_json(200, {"item": item, "summary": DB.finance_summary()})
            except Exception as exc:
                self.send_json(400, {"error": "bad_request", "message": str(exc)})
            return
        self.send_json(404, {"error": "not_found"})


def run():
    server = ThreadingHTTPServer((HOST, PORT), Handler)
    print(f"{APP_NAME} backend ativo em http://{HOST}:{PORT}")
    print(f"SQLite: {DB_PATH}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
        DB.conn.close()


if __name__ == "__main__":
    run()
