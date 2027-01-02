"""Секрети: Fernet (AES + HMAC). Ключ лежить окремо від бази, назовні віддаємо лише останні 4 символи."""
import os
import time

from cryptography.fernet import Fernet, InvalidToken

from .config import data_dir

NAMES = {"BINANCE_API_KEY", "BINANCE_API_SECRET", "BYBIT_API_KEY", "BYBIT_API_SECRET", "TELEGRAM_BOT_TOKEN", "TELEGRAM_CHAT_ID", "ANTHROPIC_API_KEY"}


class Vault:
    def __init__(self, db):
        self.db = db
        key = os.environ.get("DESK_MASTER_KEY")
        if not key:
            f = data_dir() / "master.key"
            if not f.exists():
                fd = os.open(f, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
                os.write(fd, Fernet.generate_key())
                os.close(fd)
            key = f.read_bytes()
        self.f = Fernet(key)

    def get(self, name: str) -> str | None:
        r = self.db.one("SELECT blob FROM secrets WHERE name=?", name)
        if r:
            try:
                return self.f.decrypt(r["blob"]).decode()
            except InvalidToken:
                return None
        return os.environ.get(name) or None

    def set(self, name: str, value: str) -> None:
        if name not in NAMES:
            raise ValueError("невідома назва секрету")
        value = value.strip()
        self.db.insert("secrets", name=name, blob=self.f.encrypt(value.encode()), hint="••••" + value[-4:] if len(value) > 8 else "••••", created=time.time())
        self.db.audit("secret.set", name)

    def drop(self, name: str) -> None:
        self.db.x("DELETE FROM secrets WHERE name=?", name)
        self.db.audit("secret.revoke", name)

    def listing(self) -> list[dict]:
        have = {r["name"]: r for r in self.db.q("SELECT name, hint, created FROM secrets")}
        return [{"name": n, "set": n in have or bool(os.environ.get(n)), "hint": have.get(n, {}).get("hint") or ("з файлу .env" if os.environ.get(n) else ""),
                 "created": have.get(n, {}).get("created"), "from_env": n not in have and bool(os.environ.get(n))} for n in sorted(NAMES)]
