"""Спільний інтерфейс джерел. Нова біржа = новий клас Source у registry.py."""
import asyncio
import time
from dataclasses import asdict, dataclass, field
from decimal import Decimal

import httpx

from ..config import PHONE

UA = {"User-Agent": "p2p-desk/1.0"}


@dataclass
class Offer:
    """Оголошення з МОГО боку: ask — людина продає (я купую), bid — людина купує (я продаю)."""
    id: str
    source: str
    venue: str
    asset: str
    fiat: str
    side: str
    price: Decimal
    available: Decimal | None = None      # None = невідомо
    min_fiat: Decimal = Decimal(0)
    max_fiat: Decimal | None = None
    payments: list = field(default_factory=list)
    nick: str = ""
    orders: int | None = None
    rate: float | None = None
    country: str = ""
    origin: str = "api"                    # api | user
    fetched: float = field(default_factory=time.time)

    def row(self) -> dict:
        d = asdict(self)
        for k in ("price", "available", "min_fiat", "max_fiat"):
            d[k] = None if d[k] is None else format(d[k], "f")
        return d


class SourceError(Exception):
    """Людське пояснення, чому джерело не відповіло."""


class Source:
    id = name = docs = role = ""
    needs: tuple = ()                      # назви секретів
    limits = ""

    def __init__(self, desk):
        self.desk = desk
        self.last_ok: float | None = None
        self.error = ""
        self.pause_until = 0.0
        self.fails = 0
        self.slot = asyncio.Semaphore(4)

    def secret(self, name):
        return self.desk.vault.get(name)

    def status(self) -> dict:
        if PHONE and self.needs:
            return {"id": self.id, "name": self.name, "role": self.role, "docs": self.docs, "limits": "", "status": "unavailable", "why": "Є лише у версії для комп'ютера: ключі на телефоні не зберігаються", "last_ok": None, "needs": []}
        miss = [n for n in self.needs if not self.secret(n)]
        st = "inactive" if miss else "error" if self.error else "active" if self.last_ok else "ready"
        return {"id": self.id, "name": self.name, "role": self.role, "docs": self.docs, "limits": self.limits, "status": st,
                "why": ("Не вистачає: " + ", ".join(miss)) if miss else self.error, "last_ok": self.last_ok, "needs": list(self.needs)}

    async def req(self, method, url, **kw) -> httpx.Response:
        """Один запит із повагою до лімітів: 429/418 → пауза за Retry-After, інші збої → зростаюча пауза."""
        if time.time() < self.pause_until:
            raise SourceError(f"{self.name}: пауза ще {int(self.pause_until - time.time()) + 1} с після помилки")
        try:
            async with self.slot:
                r = await self.desk.http.request(method, url, headers={**UA, **kw.pop("headers", {})}, **kw)
        except httpx.HTTPError as e:
            raise self._fail(f"{self.name}: немає зв'язку ({type(e).__name__})") from None
        if r.status_code in (418, 429):
            try:
                wait = float(r.headers.get("Retry-After", 60))
            except ValueError:
                wait = 60
            raise self._fail(f"{self.name}: вичерпано ліміт запитів, чекаю {int(wait)} с", wait)
        if r.status_code in (401, 403):
            raise self._fail(f"{self.name}: доступ відхилено (HTTP {r.status_code}). Перевір ключ, його права та країну акаунта", 300)
        if r.status_code >= 400:
            raise self._fail(f"{self.name}: помилка HTTP {r.status_code}")
        self.fails, self.error, self.last_ok = 0, "", time.time()
        return r

    def _fail(self, msg, wait=None) -> SourceError:
        self.fails += 1
        self.error = msg
        self.pause_until = time.time() + (wait if wait is not None else min(300, 5 * 2 ** min(self.fails, 6)))
        return SourceError(msg)
