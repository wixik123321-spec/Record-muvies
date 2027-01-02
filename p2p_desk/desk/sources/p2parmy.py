"""P2P.Army: сторонній сервіс, який збирає P2P-оголошення бірж і віддає їх через власний API.

Звертаємося не напряму, а через твій маленький сервер (папка relay): браузер телефона до P2P.Army не пускає,
а сервер ще й тримає ключ, рахує ліміт і перевіряє ціни, коли програма закрита.
"""
import hashlib
import json
import re
import time
from statistics import median

from ..money import dec
from .base import Offer, Source, SourceError

SIDE = {"BUY": "ask", "SELL": "bid"}          # розділ «Купити» на біржі — це продавці


class P2PArmy(Source):
    id, name = "p2p_army", "P2P.Army: оголошення Bybit"
    role = "Оголошення Bybit P2P без ручного вставляння. Це сторонній сервіс, не Bybit, тому перед угодою звір ціну на біржі"
    docs = "https://p2p.army/en/p2p-api/docs"
    limits = "Безкоштовно 1000 запитів на місяць, одне оновлення пари бере 2"

    def __init__(self, desk):
        super().__init__(desk)
        self.info: dict = {}
        self.seen: dict = {}                   # пара → коли сервер її зібрав

    def status(self) -> dict:
        on = bool(self.desk.s["relay"])
        st = "inactive" if not on else "error" if self.error else "active" if self.last_ok else "ready"
        return {"id": self.id, "name": self.name, "role": self.role, "docs": self.docs, "limits": self.limits, "status": st, "why": self.error if on else "Не підключено: потрібен твій сервер і ключ P2P.Army",
                "last_ok": self.last_ok, "needs": []}

    def view(self) -> dict:
        """Те, що показує екран. Адреса є, відбиток ключа — ні."""
        return {"on": bool(self.desk.s["relay"]), "url": self.desk.s["relay"].get("url", ""), "error": self.error, **self.info}

    async def call(self, path: str, relay=None, **body) -> dict:
        relay = relay or self.desk.s["relay"]
        if not relay:
            raise SourceError("Автоматичні оголошення ще не підключено")
        r = await self.req("POST", relay["url"] + path, content=json.dumps({**body, "token": relay["token"]}))
        try:
            d = r.json()
        except ValueError:
            d = None
        if not isinstance(d, dict) or not ("error" in d or "month" in d):
            raise self._fail("За цією адресою немає сервера P2P Desk")
        if d.get("error"):
            self.last_ok = None
            self.error = str(d["error"])[:300]
            raise SourceError(self.error)
        self.info = {"used": int(d.get("used") or 0), "month": int(d["month"]), "vapid": str(d.get("vapid") or ""), "push": bool(d.get("push")), "last": d.get("last")}
        return d

    async def connect(self, url: str, key: str) -> None:
        m = re.match(r"(https://[a-z0-9-]+(?:\.[a-z0-9-]+)+|http://127\.0\.0\.1:\d+)(?:/|$)", url.strip().lower() if "://" in url else "https://" + url.strip().lower())
        key = key.strip()
        if not m:
            raise ValueError("Адреса сервера має бути такою: https://назва.workers.dev")
        if not re.fullmatch(r"[\x21-\x7e]{8,300}", key):
            raise ValueError("Встав ключ із кабінету P2P.Army")
        self.error, self.pause_until, self.fails = "", 0, 0
        old = self.desk.s["relay"]
        new = {"url": m.group(1), "token": hashlib.sha256(("p2p-desk:" + key).encode()).hexdigest()}
        await self.call("/setup", {"url": m.group(1), "token": old.get("token", "") if old.get("url") == m.group(1) else ""}, key=key)
        self.save(new)

    def save(self, relay: dict) -> None:
        self.desk.db.insert("settings", key="relay", value=json.dumps(relay))
        self.desk.db.audit("relay", "підключено" if relay else "відключено")
        self.desk._s, self.info, self.seen, self.error = None, {} if not relay else self.info, {}, ""

    def want(self) -> dict:
        """Що перевіряти у фоні: USDT у твоїй валюті, за твоїми ж умовами й комісіями."""
        s, c = self.desk.s, self.desk.s["costs"]
        w = next((w for w in self.desk.watch() if (w["asset"], w["fiat"]) == ("USDT", s["base_fiat"])), None) or s
        return {"asset": "USDT", "fiat": s["base_fiat"], "min_orders": s["min_orders"], "min_rate": s["min_rate"], "buy_pct": c["buy_fee_pct"] + c["bank_buy_pct"], "sell_pct": c["sell_fee_pct"] + c["bank_sell_pct"],
                "fixed": c["bank_buy_fixed"] + c["bank_sell_fixed"] + c["other_fixed"], **{k: w[k] for k in ("min_amount", "max_amount", "min_profit")}}

    async def sync(self) -> dict:
        return self._pairs(await self.call("/sync", watch=self.want(), since=max(self.seen.values(), default=0)))

    async def fresh(self, asset: str, fiat: str) -> dict:
        return self._pairs(await self.call("/load", asset=asset, fiat=fiat))

    def _pairs(self, d: dict) -> dict:
        res = {}
        for p in d.get("pairs") or []:
            a, f = str(p.get("asset")), str(p.get("fiat"))
            self.seen[a, f] = float(p["at"])
            res[a, f] = self._offers(p, a, f)
        return res

    def _offers(self, p: dict, asset: str, fiat: str) -> list[Offer]:
        res, now = [], time.time()
        for code, side in SIDE.items():
            for x in p.get(code) or []:
                price = dec(x.get("price"))
                if not price or price <= 0 or str(x.get("market", "bybit")) != "bybit" or str(x.get("asset", asset)) != asset or str(x.get("fiat", fiat)) != fiat:
                    continue
                n, rate, at = dec(x.get("user_orders")), dec(x.get("user_rate")), float(x.get("updated_at") or p["at"])
                res.append(Offer(id=f"army:{x.get('adv_id') or x.get('user_name')}:{code}", source=self.id, venue="Bybit", asset=asset, fiat=fiat, side=side, price=price, available=dec(x.get("surplus_amount")),
                                 min_fiat=dec(x.get("min_fiat"), dec(0)), max_fiat=dec(x.get("max_fiat")), payments=[str(m)[:40] for m in x.get("payment_methods") or []][:30], nick=str(x.get("user_name") or "")[:40],
                                 orders=int(n) if n is not None else None, rate=float(rate) if rate is not None else None, origin="army", fetched=min(now, at, float(p["at"]))))
        # Якщо сторони переплутано, продавці в середньому вийдуть дешевшими за покупців. Тоді міняємо: краще так, ніж намалювати фальшивий прибуток
        mid = {s: median([o.price for o in res if o.side == s] or [0]) for s in ("ask", "bid")}
        if mid["ask"] and mid["bid"] and mid["ask"] < mid["bid"] * dec("0.98"):
            for o in res:
                o.side = "bid" if o.side == "ask" else "ask"
        return res
