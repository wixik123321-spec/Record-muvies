"""SQLite: одна база на одного користувача. Гроші зберігаються текстом (Decimal), без float."""
import json
import sqlite3
import threading
import time
from pathlib import Path

SCHEMA = """
CREATE TABLE IF NOT EXISTS settings(key TEXT PRIMARY KEY, value TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS watch(id INTEGER PRIMARY KEY, asset TEXT, fiat TEXT, enabled INTEGER DEFAULT 1,
  min_profit REAL, max_risk TEXT, min_amount REAL, max_amount REAL, payments TEXT, interval INTEGER, created REAL, UNIQUE(asset, fiat));
CREATE TABLE IF NOT EXISTS offers(id TEXT PRIMARY KEY, source TEXT, venue TEXT, asset TEXT, fiat TEXT, side TEXT, price TEXT,
  available TEXT, min_fiat TEXT, max_fiat TEXT, payments TEXT, nick TEXT, orders INTEGER, rate REAL, country TEXT, origin TEXT, fetched REAL);
CREATE INDEX IF NOT EXISTS offers_k ON offers(asset, fiat, side);
CREATE TABLE IF NOT EXISTS history(ts REAL, asset TEXT, fiat TEXT, ask TEXT, bid TEXT, fair TEXT);
CREATE INDEX IF NOT EXISTS history_k ON history(asset, fiat, ts);
CREATE TABLE IF NOT EXISTS signals(id INTEGER PRIMARY KEY, key TEXT, ts REAL, valid_until REAL, type TEXT, asset TEXT, fiat TEXT,
  price TEXT, buy TEXT, sell TEXT, size TEXT, net TEXT, net_pct REAL, risk TEXT, confidence INTEGER, reason TEXT, data TEXT);
CREATE TABLE IF NOT EXISTS trades(id INTEGER PRIMARY KEY, kind TEXT, status TEXT, asset TEXT, fiat TEXT, sell_fiat TEXT, qty TEXT,
  buy_price TEXT, sell_price TEXT, costs TEXT, data TEXT, created REAL, updated REAL, closed REAL, net TEXT);
CREATE TABLE IF NOT EXISTS trade_events(id INTEGER PRIMARY KEY, trade_id INTEGER, ts REAL, src TEXT, dst TEXT, note TEXT, data TEXT);
CREATE TABLE IF NOT EXISTS ledger(id INTEGER PRIMARY KEY, ts REAL, currency TEXT, amount TEXT, trade_id INTEGER, reason TEXT);
CREATE TABLE IF NOT EXISTS clients(id INTEGER PRIMARY KEY, name TEXT, contact TEXT, payer_name TEXT, country TEXT, kyc TEXT, blocked INTEGER DEFAULT 0, notes TEXT, created REAL);
CREATE TABLE IF NOT EXISTS requests(id INTEGER PRIMARY KEY, client_id INTEGER, side TEXT, asset TEXT, fiat TEXT, qty TEXT, price TEXT,
  payments TEXT, status TEXT DEFAULT 'open', trade_id INTEGER, created REAL);
CREATE TABLE IF NOT EXISTS notifications(id INTEGER PRIMARY KEY, ts REAL, kind TEXT, level TEXT, title TEXT, text TEXT, read INTEGER DEFAULT 0, key TEXT);
CREATE TABLE IF NOT EXISTS audit(id INTEGER PRIMARY KEY, ts REAL, action TEXT, detail TEXT);
CREATE TABLE IF NOT EXISTS secrets(name TEXT PRIMARY KEY, blob BLOB, hint TEXT, created REAL);
CREATE TABLE IF NOT EXISTS imported(order_no TEXT PRIMARY KEY, source TEXT, ts REAL, side TEXT, asset TEXT, fiat TEXT, qty TEXT, price TEXT, total TEXT, fee TEXT, nick TEXT, status TEXT);
"""
JSON_COLS = {"payments", "data", "costs", "kyc"}


class DB:
    def __init__(self, path: Path | str, image: bytes | None = None):
        self.lock = threading.RLock()
        self.con = sqlite3.connect(str(path), check_same_thread=False, isolation_level=None)
        if image:
            self.con.deserialize(image)
        self.con.row_factory = sqlite3.Row
        self.con.executescript("PRAGMA journal_mode=WAL; PRAGMA foreign_keys=ON;" + SCHEMA)
        if str(path) != ":memory:":
            Path(path).chmod(0o600)

    def q(self, sql, *a) -> list[dict]:
        with self.lock:
            rows = [dict(r) for r in self.con.execute(sql, a).fetchall()]
        for r in rows:
            for c in JSON_COLS & r.keys():
                r[c] = json.loads(r[c]) if r[c] else ([] if c == "payments" else {})
        return rows

    def one(self, sql, *a) -> dict | None:
        rows = self.q(sql, *a)
        return rows[0] if rows else None

    def x(self, sql, *a) -> int:
        with self.lock:
            return self.con.execute(sql, [json.dumps(v, ensure_ascii=False) if isinstance(v, (dict, list)) else v for v in a]).lastrowid

    def insert(self, table: str, **kw) -> int:
        return self.x(f"INSERT OR REPLACE INTO {table}({','.join(kw)}) VALUES({','.join('?' * len(kw))})", *kw.values())

    def update(self, table: str, id_, **kw) -> None:
        self.x(f"UPDATE {table} SET {','.join(k + '=?' for k in kw)} WHERE id=?", *kw.values(), id_)

    def tx(self):
        return _Tx(self)

    def audit(self, action: str, detail: str = "") -> None:
        self.x("INSERT INTO audit(ts, action, detail) VALUES(?,?,?)", time.time(), action, detail[:500])


class _Tx:
    """Усе або нічого: переходи угоди змінюють і статус, і баланс."""
    def __init__(self, db): self.db = db

    def __enter__(self):
        self.db.lock.acquire()
        self.db.con.execute("SAVEPOINT s")

    def __exit__(self, et, *_):
        try:
            if et:
                self.db.con.execute("ROLLBACK TO s")
            self.db.con.execute("RELEASE s")
        finally:
            self.db.lock.release()
