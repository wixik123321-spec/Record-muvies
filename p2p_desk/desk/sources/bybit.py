"""Bybit P2P Open API: POST /v5/p2p/item/online — офіційний список оголошень.

Доступ дають лише акаунтам зі статусом General Advertiser і вище; для користувачів ЄЕЗ (api.bybit.eu) API працює тільки через брокерів.
"""
import hashlib
import hmac
import json
import os
import time
from statistics import median

from ..money import dec
from .base import Offer, Source


class BybitP2P(Source):
    id, name = "bybit_p2p", "Bybit P2P: оголошення"
    role = "Живий стакан P2P через офіційний API"
    docs = "https://bybit-exchange.github.io/docs/p2p/ad/online-ad-list"
    limits = "Потрібен статус P2P-рекламодавця (General Advertiser). Для акаунтів ЄЕЗ API обмежений"
    needs = ("BYBIT_API_KEY", "BYBIT_API_SECRET")

    async def offers(self, asset: str, fiat: str) -> list[Offer]:
        res = []
        for code, side in (("1", "ask"), ("0", "bid")):   # side оголошення: 0 — автор купує, 1 — автор продає
            body = json.dumps({"tokenId": asset, "currencyId": fiat, "side": code, "page": "1", "size": "50"}, separators=(",", ":"))
            ts, key = str(int(time.time() * 1000)), self.secret(self.needs[0])
            sig = hmac.new(self.secret(self.needs[1]).encode(), f"{ts}{key}5000{body}".encode(), hashlib.sha256).hexdigest()
            base = os.environ.get("BYBIT_BASE_URL", "https://api.bybit.com").rstrip("/")
            r = (await self.req("POST", base + "/v5/p2p/item/online", content=body, headers={
                "X-BAPI-API-KEY": key, "X-BAPI-TIMESTAMP": ts, "X-BAPI-RECV-WINDOW": "5000", "X-BAPI-SIGN": sig, "Content-Type": "application/json"})).json()
            if r.get("ret_code", r.get("retCode", 0)) != 0:
                raise self._fail(f"Bybit: {r.get('ret_msg') or r.get('retMsg')}", 120)
            for it in (r.get("result") or {}).get("items") or []:
                price = dec(it.get("price"))
                if not price or price <= 0 or str(it.get("side", code)) != code:
                    continue
                rate = dec(it.get("recentExecuteRate"))
                n = dec(it.get("recentOrderNum"))
                res.append(Offer(id=f"bybit:{it['id']}", source=self.id, venue="Bybit", asset=asset, fiat=fiat, side=side, price=price,
                                 available=dec(it.get("lastQuantity")), min_fiat=dec(it.get("minAmount"), dec(0)), max_fiat=dec(it.get("maxAmount")),
                                 payments=[f"Bybit #{p}" for p in it.get("payments") or []], nick=str(it.get("nickName") or ""),
                                 orders=int(n) if n is not None else None, rate=float(rate) if rate is not None else None))
        # Документація не пояснює, чий це бік (автора чи мій). У живому стакані продавці в середньому дорожчі за покупців;
        # якщо вийшло навпаки — бік інший. Так помилка ніколи не намалює фальшивий прибуток.
        # Рахуємо лише ціни біля ринкової: пачка однакових пасток інакше зсуне середину й переверне боки.
        fair = self.desk.fair(asset, fiat)
        mid = {s: median([o.price for o in res if o.side == s and (not fair or abs(o.price / fair - 1) <= dec("0.05"))] or [0]) for s in ("ask", "bid")}
        if mid["ask"] and mid["bid"] and mid["ask"] < mid["bid"]:
            for o in res:
                o.side = "bid" if o.side == "ask" else "ask"
        return res
