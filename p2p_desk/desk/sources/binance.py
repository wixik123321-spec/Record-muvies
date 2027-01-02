"""Binance. Публічні ціни — без ключа. Власна історія P2P і баланси — ключ лише для читання.

Пошуку чужих P2P-оголошень в офіційному API немає (у бібліотеці binance-sdk-c2c один метод: історія власних ордерів),
тому внутрішній ендпоїнт сайту тут свідомо НЕ використовується.
"""
import hashlib
import hmac
import time
from decimal import Decimal
from urllib.parse import urlencode

from ..money import dec
from .base import Source, SourceError

PUBLIC = "https://data-api.binance.vision"
PRIVATE = "https://api.binance.com"


class BinanceSpot(Source):
    id, name = "binance_spot", "Binance: біржові ціни"
    role = "Орієнтир справедливої ціни та коливань. Публічні дані, ключ не потрібен"
    docs = "https://developers.binance.com/docs/binance-spot-api-docs/rest-api/market-data-endpoints"
    limits = "Один пакетний запит на всі пари раз на 15 с"

    async def prices(self) -> dict[str, Decimal]:
        """Середня ціна всіх пар одним запитом. Пари без живого стакана (ціна 0) відкидаються."""
        rows = (await self.req("GET", PUBLIC + "/api/v3/ticker/bookTicker")).json()
        res = {}
        for r in rows:
            b, a = dec(r.get("bidPrice"), Decimal(0)), dec(r.get("askPrice"), Decimal(0))
            if b > 0 and a > 0 and a / b < Decimal("1.05"):
                res[r["symbol"]] = (a + b) / 2
        if not res:
            raise self._fail("Binance: порожня відповідь із цінами")
        return res

    async def klines(self, symbol: str, interval="1h", limit=72) -> list[tuple[float, Decimal]]:
        rows = (await self.req("GET", PUBLIC + "/api/v3/klines", params={"symbol": symbol, "interval": interval, "limit": limit})).json()
        return [(r[0] / 1000, Decimal(r[4])) for r in rows]


class BinanceAccount(Source):
    id, name = "binance_account", "Binance: моя історія P2P і баланси"
    role = "Імпорт твоїх завершених P2P-ордерів і залишків. Тільки читання"
    docs = "https://developers.binance.com/docs/c2c/rest-api/Get-C2C-Trade-History"
    limits = "Історія — вікнами до 30 днів"
    needs = ("BINANCE_API_KEY", "BINANCE_API_SECRET")

    async def _signed(self, path, **params):
        key, sec = self.secret(self.needs[0]), self.secret(self.needs[1])
        if not key or not sec:
            raise SourceError("Binance: ключ не підключено")
        qs = urlencode({**params, "recvWindow": 5000, "timestamp": int(time.time() * 1000)})
        sig = hmac.new(sec.encode(), qs.encode(), hashlib.sha256).hexdigest()
        return (await self.req("GET", f"{PRIVATE}{path}?{qs}&signature={sig}", headers={"X-MBX-APIKEY": key})).json()

    async def check_key(self) -> dict:
        """Ключ із правом виведення чи переказу коштів не приймаємо."""
        r = await self._signed("/sapi/v1/account/apiRestrictions")
        bad = [n for n in ("enableWithdrawals", "enableInternalTransfer", "permitsUniversalTransfer", "enableSpotAndMarginTrading", "enableMargin", "enableFutures") if r.get(n)]
        return {"ok": bool(r.get("enableReading")) and not bad, "reading": bool(r.get("enableReading")), "extra": bad, "ip_restricted": bool(r.get("ipRestrict"))}

    async def p2p_history(self, days=30) -> list[dict]:
        end, res = int(time.time() * 1000), []
        while days > 0:
            span = min(days, 30)
            start = end - span * 86400_000
            page = 1
            while True:
                r = await self._signed("/sapi/v1/c2c/orderMatch/listUserOrderHistory", startTimestamp=start, endTimestamp=end, page=page, rows=100)
                data = r.get("data") or []
                res += data
                if len(data) < 100:
                    break
                page += 1
            end, days = start - 1, days - span
        return res

    async def balances(self) -> dict[str, Decimal]:
        r = await self._signed("/api/v3/account", omitZeroBalances="true")
        return {b["asset"]: dec(b["free"], Decimal(0)) + dec(b["locked"], Decimal(0)) for b in r.get("balances", [])}


class BinanceP2PAds(Source):
    id, name = "binance_p2p", "Binance P2P: чужі оголошення"
    role = "Пряме зчитування оголошень"
    docs = "https://pypi.org/project/binance-sdk-c2c/"

    def status(self):
        return {**super().status(), "status": "unavailable",
                "why": "В офіційному API Binance немає пошуку P2P-оголошень, є лише історія власних ордерів. Внутрішній ендпоїнт сайту не використовую: "
                       "він недокументований. Заміна: скопіюй список із Binance P2P і встав у «Ринок P2P» → «Вставити оголошення»"}
