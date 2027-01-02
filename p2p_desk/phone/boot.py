"""Запуск P2P Desk у браузері. База живе в пам'яті, а після кожної зміни її копія лягає у сховище телефона."""
import asyncio
import contextlib
import json
import logging
import sqlite3

from pyodide.ffi import to_js

from desk.core import Desk
from desk.db import DB, SCHEMA
from desk.server import create_app

log = logging.getLogger("desk")
TABLES = {r[0] for r in (lambda c: (c.executescript(SCHEMA), c.execute("SELECT name FROM sqlite_master WHERE type='table'"))[1])(sqlite3.connect(":memory:"))}
MAX = 60_000_000


class Phone:
    def __init__(self, app, desk, save):
        self.app, self.desk, self.save = app, desk, save
        self.seen, self.lock = -1, asyncio.Lock()

    async def keep(self):
        """Копія бази у сховище, якщо щось змінилося. Зберігається вся або ніяка."""
        async with self.lock:
            n = self.desk.db.con.total_changes
            if n != self.seen:
                await self.save(to_js(self.desk.db.con.serialize()))
                self.seen = n

    async def call(self, method, path, body):
        try:
            r = await self.app.call(method, path, json.loads(body) if body else None)
        except Exception:
            log.exception("збій %s %s", method, path)
            return to_js([500, json.dumps({"error": "Внутрішня помилка програми"})])
        if method != "GET":
            try:
                await self.keep()
            except Exception:
                log.exception("не збережено")
                return to_js([500, json.dumps({"error": "Телефон не дав зберегти зміни. Звільни місце й спробуй ще раз, інакше вони зникнуть після закриття"})])
        return to_js([r.status_code, r.text])

    async def loop(self):
        while True:
            await asyncio.sleep(30)
            with contextlib.suppress(Exception):
                await self.keep()

    def backup(self):
        return to_js(self.desk.db.con.serialize())


def check(image) -> bytes:
    """Чи це справді копія P2P Desk. Чужий або пошкоджений файл не чіпає поточних даних."""
    image = bytes(image) if isinstance(image, bytes) else image.to_bytes()
    bad = ValueError("Це не копія P2P Desk або файл пошкоджено")
    if not image.startswith(b"SQLite format 3\0"):
        raise bad
    if len(image) > MAX:
        raise ValueError("Файл завеликий")
    con = sqlite3.connect(":memory:")
    try:
        con.deserialize(image)
        con.execute("PRAGMA trusted_schema=OFF")
        rows = con.execute("SELECT type, name FROM sqlite_master WHERE name NOT LIKE 'sqlite_%'").fetchall()
        if {n for t, n in rows if t == "table"} != TABLES or any(t not in ("table", "index") for t, _ in rows) or con.execute("PRAGMA integrity_check").fetchone()[0] != "ok":
            raise bad
        new = DB(":memory:", image)                # чи читаються самі дані
        for t in TABLES:
            new.q(f"SELECT * FROM {t}")
        new.con.close()
    except (sqlite3.Error, ValueError, TypeError):
        raise bad from None
    finally:
        con.close()
    return image


class Page:
    """Сторінка замість вебсокета: «changed» → перечитай стан."""
    def __init__(self, post): self.post = post

    async def send_text(self, text): self.post(text)


async def start(image, save, post) -> Phone:
    desk = Desk(DB(":memory:", check(image) if image else None))
    desk.sockets.add(Page(post))
    app = create_app(desk)
    life = app.lifespan(app)
    await life.__aenter__()
    p = Phone(app, desk, save)
    p.life, p.task = life, asyncio.create_task(p.loop())
    await p.keep()
    return p
