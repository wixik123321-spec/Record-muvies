"""P2P.Army: сторонній сервіс, який збирає P2P-оголошення бірж і віддає їх через власний API.

Звертаємося не напряму, а через твій маленький сервер (папка relay): браузер телефона до P2P.Army не пускає,
а сервер ще й тримає ключ, рахує ліміт і перевіряє ціни, коли програма закрита.
"""
import hashlib
import json
import re
import time
from collections import Counter

from ..money import dec
from ..pays import spell
from .base import Offer, Source, SourceError

SIDE = {"BUY": "ask", "SELL": "bid"}          # розділ «Купити» на біржі — це продавці. Звірено зі справжніми даними 2027-01-02

WHY = {"third": "гроші через чужу картку", "cost": "віднімають «витрати» з твоїх грошей", "firm": "платять лише фірмам", "outside": "кличуть за межі біржі", "euro": "платять у євро, а не за цією ціною"}
OLD = "Твій сервер ще не вміє читати умови гривневих оголошень, а там багато пасток. Спершу його треба оновити"


def address(text: str) -> str:
    """Адреса сервера з будь-якого скопійованого шматка: з пробілами, переносом рядка, зірочкою чи без https."""
    t = re.sub(r"[\s\u200b-\u200f\u2060\ufeff]+", "", text).lower()
    if m := re.search(r"[a-z0-9-]+\.[a-z0-9-]+\.workers\.dev", t):
        return "https://" + m.group().lstrip("-")
    if "cloudflare.com" in t or "github" in t:
        raise ValueError("Це не адреса сервера. Потрібна та, що закінчується на workers.dev: у Cloudflare відкрий свій сервер → Domains → рядок Production")
    if m := re.match(r"(https://[a-z0-9-]+(?:\.[a-z0-9-]+)+|http://127\.0\.0\.1:\d+)(?:/|$)", t):
        return m.group(1)
    raise ValueError("Адреса сервера закінчується на workers.dev. Вона є в Cloudflare: твій сервер → Domains → рядок Production")


class P2PArmy(Source):
    id, name = "p2p_army", "P2P.Army: оголошення Bybit"
    role = "Оголошення Bybit P2P без ручного вставляння. Це сторонній сервіс, не Bybit, тому перед угодою звір ціну на біржі"
    docs = "https://p2p.army/en/p2p-api/docs"
    limits = "Безкоштовно 1000 запитів на місяць, одне оновлення пари бере 2"

    def __init__(self, desk):
        super().__init__(desk)
        self.info: dict = {}
        self.hidden: dict = {}                 # пара → {причина: скільки оголошень приховано}
        self.amount: dict = {}                 # пара → на яку суму просили оголошення
        self.seen: dict = {}                   # пара → коли сервер її зібрав

    def status(self) -> dict:
        on = bool(self.desk.s["relay"])
        st = "inactive" if not on else "error" if self.error else "active" if self.last_ok else "ready"
        return {"id": self.id, "name": self.name, "role": self.role, "docs": self.docs, "limits": self.limits, "status": st, "why": self.error if on else "Не підключено: потрібен твій сервер і ключ P2P.Army",
                "last_ok": self.last_ok, "needs": []}

    def view(self) -> dict:
        """Те, що показує екран. Адреса є, відбиток ключа — ні."""
        return {"pairs": [{k: w[k] for k in ("asset", "fiat", "max_amount")} for w in self.want()][: 4 if self.info.get("v", 2) > 1 else 1], "on": bool(self.desk.s["relay"]), "url": self.desk.s["relay"].get("url", ""), "error": self.error, **self.info}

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
        self.info = {"v": int(d.get("v") or 1), "used": int(d.get("used") or 0), "month": int(d["month"]), "vapid": str(d.get("vapid") or ""), "push": bool(d.get("push")), "last": d.get("last")}
        return d

    async def connect(self, url: str, key: str) -> None:
        url = address(url)
        key = re.sub(r"(?i)^x-?api-?key[:=]", "", re.sub(r"[\s\u200b-\u200f\u2060\ufeff'\"`«»]+", "", key))       # разом із ключем часто копіюють зайве
        if not re.fullmatch(r"[\x21-\x7e]{8,300}", key):
            raise ValueError("Встав ключ із кабінету P2P.Army")
        self.error, self.pause_until, self.fails = "", 0, 0
        old = self.desk.s["relay"]
        new = {"url": url, "token": hashlib.sha256(("p2p-desk:" + key).encode()).hexdigest()}
        try:
            await self.call("/setup", {"url": url, "token": old.get("token", "") if old.get("url") == url else ""}, key=key)
        except SourceError:
            if self.fails:                     # не відповідь сервера, а збій зв'язку: адреса вимкнена, не та або сервер не встановився
                raise SourceError(f"{url} не відповідає. У Cloudflare відкрий свій сервер → Domains і ввімкни перемикач Production. Потім відкрий цю адресу в Safari: там має бути напис «сервер працює»") from None
            raise
        self.save(new)

    def save(self, relay: dict) -> None:
        self.desk.db.insert("settings", key="relay", value=json.dumps(relay))
        self.desk.db.audit("relay", "підключено" if relay else "відключено")
        self.desk._s, self.info, self.seen, self.error = None, {} if not relay else self.info, {}, ""

    def want(self) -> list[dict]:
        """Що перевіряти у фоні, по черзі: USDT у твоїй валюті та в кожній, де задано свою суму. Умови й комісії твої."""
        s, c = self.desk.s, self.desk.s["costs"]
        return [{"asset": "USDT", "fiat": w["fiat"], "amount": self.sum_of(w), "ref": round(float(self.desk.normal("USDT", w["fiat"]) or 0), 3), "min_orders": s["min_orders"], "min_rate": s["min_rate"], "buy_pct": c["buy_fee_pct"] + c["bank_buy_pct"], "sell_pct": c["sell_fee_pct"] + c["bank_sell_pct"],
                 "payments": spell(w["pays"]), "fixed": c["bank_buy_fixed"] + c["bank_sell_fixed"] + c["other_fixed"], **{k: w[k] for k in ("min_amount", "max_amount", "min_profit")}}
                for w in self.desk.watch() if w["asset"] == "USDT" and w["enabled"] and (w["fiat"] == s["base_fiat"] or w["own"]["max_amount"])][:4]

    @staticmethod
    def sum_of(w: dict | None) -> int:
        """Своя межа суми в парі: просимо лише оголошення, що її приймають. 0 — без фільтра."""
        return round(w["own"]["max_amount"] or 0) if w else 0

    async def sync(self) -> dict:
        list_ = self.want()
        return self._pairs(await self.call("/sync", watches=list_, since=max(self.seen.values(), default=0), **({"watch": list_[0]} if list_ else {})))       # watch читає сервер першої версії

    async def fresh(self, asset: str, fiat: str) -> dict:
        if fiat == "UAH" and not self.info:
            await self.sync()
        if fiat == "UAH" and self.info["v"] < 2:
            raise SourceError(OLD)
        w = next((w for w in self.desk.watch() if (w["asset"], w["fiat"]) == (asset, fiat)), None)
        return self._pairs(await self.call("/load", asset=asset, fiat=fiat, amount=self.sum_of(w)))

    def hid(self, asset: str, fiat: str) -> str:
        h = self.hidden.get((asset, fiat)) or {}
        return f"Приховано {sum(h.values())}: " + ", ".join(f"{WHY.get(k, k)} {n}" for k, n in sorted(h.items(), key=lambda x: -x[1])) if h else ""

    def _pairs(self, d: dict) -> dict:
        res = {}
        for p in d.get("pairs") or []:
            a, f = str(p.get("asset")), str(p.get("fiat"))
            if f == "UAH" and self.info["v"] < 2:
                continue
            self.amount[a, f] = int(p.get("amount") or 0)
            self.seen[a, f] = float(p["at"])
            res[a, f] = self._offers(p, a, f)
        return res

    def _offers(self, p: dict, asset: str, fiat: str) -> list[Offer]:
        res, now = [], time.time()
        why = lambda x: x.get("why") or ("third" if x.get("third") else "")
        self.hidden[asset, fiat] = dict(Counter(why(x) for code in SIDE for x in p.get(code) or [] if why(x)))
        for code, side in SIDE.items():
            for x in p.get(code) or []:
                price = dec(x.get("price"))
                if why(x) or not price or price <= 0:                     # умови в тексті оголошення роблять ціну або гроші несправжніми
                    continue
                n, rate, at = dec(x.get("user_orders")), dec(x.get("user_rate")), float(x.get("updated_at") or p["at"])
                res.append(Offer(id=f"army:{x.get('adv_id') or x.get('user_name')}:{code}", source=self.id, venue="Bybit", asset=asset, fiat=fiat, side=side, price=price, available=dec(x.get("surplus_amount")),
                                 min_fiat=dec(x.get("min_fiat"), dec(0)), max_fiat=dec(x.get("max_fiat")), payments=[str(m)[:40] for m in x.get("payment_methods") or []][:30], nick=str(x.get("user_name") or "")[:40],
                                 orders=int(n) if n is not None else None, rate=float(rate) if rate is not None else None, origin="army", fetched=min(now, at, float(p["at"]))))
        return res
