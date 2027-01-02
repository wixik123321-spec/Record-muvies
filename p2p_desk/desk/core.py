"""Desk: стан програми. Збирає джерела, рахує можливості й сигнали, переоцінює угоди, розсилає сповіщення."""
import asyncio
import copy
import json
import logging
import math
import re
import statistics
import time
from decimal import Decimal

import httpx

from . import arbitrage, pays, risk, signals
from .clients import Clients
from .config import ASSETS, DEFAULTS, EEA, FIATS, RISK_ORDER, STABLE, data_dir
from .db import DB
from .money import ZERO, dec, fg, fmt, fpct, q2
from .sources.base import Offer, SourceError
from .sources.binance import BinanceAccount, BinanceP2PAds, BinanceSpot
from .sources.bybit import BybitP2P
from .sources.fx import Ecb, Nbp
from .sources.p2parmy import P2PArmy
from .sources.paste import offer_id
from .telegram import Telegram
from .trades import HOLDING, Trades
from .vault import Vault

log = logging.getLogger("desk")
SPOT_MAX_AGE, FX_MAX_AGE = 120, 5 * 86400


def _num(lo, hi):
    def f(v):
        v = float(v)
        if not (math.isfinite(v) and lo <= v <= hi):
            raise ValueError(f"від {lo:g} до {hi:g}")
        return v
    return f


def _one(opts):
    def f(v):
        if v not in opts:
            raise ValueError("можна лише: " + ", ".join(opts))
        return v
    return f


def _text(n):
    return lambda v: str(v).strip()[:n]


def _bool(v):
    if not isinstance(v, bool):
        raise ValueError("так або ні")
    return v


def _country(v):
    if not re.fullmatch(r"[A-Z]{2}", str(v)):
        raise ValueError("дволітерний код країни, наприклад PL")
    return v


def _pays(v):
    return pays.clean(v)


CHECK = {"base_fiat": _one(FIATS), "country": _country, "mode": _one(["analysis", "semi", "auto"]), "min_profit": _num(0, 50), "max_risk": _one(RISK_ORDER[:3]), "min_amount": _num(0, 1e7),
         "max_amount": _num(1, 1e7), "payments": _pays, "hold_hours": _num(0.1, 168), "warn_margin": _num(0, 20), "costs_confirmed": _bool, "max_age_api": _num(10, 600), "max_age_user": _num(60, 86400),
         "spot_interval": _num(5, 3600), "p2p_interval": _num(10, 3600), "min_orders": _num(0, 1e5), "min_rate": _num(0, 100), "bank_month_limit": _num(0, 1e9), "c2c_legal": _text(300), "claude_model": _text(80), "price_alert_pct": _num(0.1, 50)}
CHECK_DICT = {"costs": _num(0, 1e5), "transfer_fee": _num(0, 1e5), "platform_ok": _bool, "notify": _bool}


class Desk:
    def __init__(self, db: DB | None = None, http: httpx.AsyncClient | None = None):
        self.db = db or DB(data_dir() / "desk.db")
        self.vault = Vault(self.db)
        self.http = http or httpx.AsyncClient(timeout=15)
        self.spot: dict[str, Decimal] = {}
        self.spot_ts = self.fx_ts = 0.0
        self.rates: dict[str, Decimal] = {}
        self.fx_label = ""
        self.vol: dict[str, Decimal] = {}
        self.binance, self.account, self.bybit = BinanceSpot(self), BinanceAccount(self), BybitP2P(self)
        self.army = P2PArmy(self)
        self.nbp, self.ecb, self.telegram = Nbp(self), Ecb(self), Telegram(self)
        self.sources = [self.binance, self.nbp, self.ecb, BinanceP2PAds(self), self.army, self.bybit, self.account, self.telegram]
        self.trades, self.clients = Trades(self), Clients(self)
        self.opps: list[dict] = []
        self.market: list[dict] = []
        self.signals: list[dict] = []
        self.sockets: set = set()
        self.due: dict[str, float] = {}
        self.context: dict = {"assets": [], "trade": None}
        self._offers = self._s = None
        self._sent: set = set()
        self._normal: dict = {}
        if not self.db.one("SELECT id FROM watch LIMIT 1") and not self.db.one("SELECT key FROM settings WHERE key='seeded'"):
            for a, f in [("USDT", "PLN"), ("USDT", "EUR"), ("BTC", "PLN"), ("ETH", "PLN"), ("BNB", "PLN"), ("SOL", "PLN"), ("XRP", "PLN")]:
                self.add_watch(a, f)
            self.db.insert("settings", key="seeded", value="true")

    # ---- налаштування -------------------------------------------------
    @property
    def s(self) -> dict:
        if self._s is None:
            s = copy.deepcopy(DEFAULTS)
            for r in self.db.q("SELECT key, value FROM settings"):
                v = json.loads(r["value"])
                if isinstance(s.get(r["key"]), dict):
                    s[r["key"]].update(v)
                elif r["key"] in s:
                    s[r["key"]] = v
            self._s = s
        return self._s

    def set(self, patch: dict) -> None:
        clean = {}
        for k, v in patch.items():
            try:
                if k in CHECK_DICT:
                    clean[k] = {**self.s[k], **{str(n)[:20]: CHECK_DICT[k](x) for n, x in v.items()}}
                elif k in CHECK:
                    clean[k] = CHECK[k](v)
                else:
                    raise ValueError("невідоме налаштування")
            except (ValueError, TypeError, AttributeError) as e:
                raise ValueError(f"{k}: {e}") from None
        new = {**self.s, **clean}
        if new["min_amount"] > new["max_amount"]:
            raise ValueError("min_amount: мінімальна сума більша за максимальну")
        for k, v in clean.items():
            self.db.insert("settings", key=k, value=json.dumps(v, ensure_ascii=False))
            self.db.audit("settings", f"{k} = {json.dumps(v, ensure_ascii=False)}")
        self._s = None

    def watch(self) -> list[dict]:
        rows, s = self.db.q("SELECT * FROM watch"), self.s
        for w in rows:
            k = float(self.fx(s["base_fiat"], w["fiat"]) or 1)
            w["own"] = {f: w[f] for f in ("min_profit", "max_risk", "min_amount", "max_amount", "interval")}
            w["pays"] = [p for p in pays.clean(w["payments"] or s["payments"]) if p != pays.ANY]        # що діє насправді: своє або загальне
            for f in ("min_amount", "max_amount"):
                w[f] = round(s[f] * k, 2) if w[f] is None else w[f]
            w["min_profit"] = s["min_profit"] if w["min_profit"] is None else w["min_profit"]
            w["max_risk"] = w["max_risk"] or s["max_risk"]
            w["interval"] = w["interval"] or s["p2p_interval"]
        return sorted(rows, key=lambda w: (w["fiat"] != s["base_fiat"], w["fiat"], w["id"]))

    def known(self, asset: str) -> bool:
        return asset in ASSETS or asset + "USDT" in self.spot or asset + "EUR" in self.spot

    def add_watch(self, asset: str, fiat: str, seen=False) -> dict:
        asset, fiat = asset.upper(), fiat.upper()
        if not re.fullmatch(r"[A-Z0-9]{2,12}", asset) or not (seen or self.known(asset) or not self.spot):
            raise ValueError(f"Монети {asset} немає на Binance. Перевір назву")
        if fiat not in FIATS:
            raise ValueError(f"Валюта {fiat} не підтримується")
        if self.db.one("SELECT id FROM watch WHERE asset=? AND fiat=?", asset, fiat):
            self.db.x("UPDATE watch SET enabled=1 WHERE asset=? AND fiat=?", asset, fiat)
        else:
            self.db.insert("watch", asset=asset, fiat=fiat, enabled=1, payments=[], created=time.time())
        self.due.pop("vol", None)
        return self.db.one("SELECT * FROM watch WHERE asset=? AND fiat=?", asset, fiat)

    def edit_watch(self, id_: int, patch: dict) -> None:
        clean = {}
        for k, v in patch.items():
            if k == "enabled":
                clean[k] = int(_bool(v))
            elif k == "payments":
                clean[k] = _pays(v)
            elif k == "interval":
                clean[k] = None if v in (None, "") else int(_num(10, 3600)(v))
            elif k in ("min_profit", "max_risk", "min_amount", "max_amount"):
                clean[k] = None if v in (None, "") else CHECK[k](v)
            else:
                raise ValueError("невідоме поле " + k)
        lo, hi = clean.get("min_amount"), clean.get("max_amount")
        if lo is not None and hi is not None and lo > hi:
            raise ValueError("мінімальна сума більша за максимальну")
        if clean:
            self.db.update("watch", id_, **clean)

    # ---- ціни ---------------------------------------------------------
    def fx(self, src: str, dst: str) -> Decimal | None:
        """Скільки dst дають за 1 src."""
        if src == dst:
            return Decimal(1)
        if time.time() - self.fx_ts > FX_MAX_AGE or src not in self.rates or dst not in self.rates:
            return None
        return self.rates[src] / self.rates[dst]

    def fair(self, asset: str, fiat: str) -> Decimal | None:
        """Біржовий орієнтир. Немає свіжих даних — None, а не стара чи нульова ціна."""
        if time.time() - self.spot_ts > SPOT_MAX_AGE:
            return None
        p = self.spot
        if asset + fiat in p:
            return p[asset + fiat]
        usdt = Decimal(1) if asset == "USDT" else p.get(asset + "USDT")
        if usdt is None:
            return None
        if fiat == "EUR" and "EURUSDT" in p:
            return usdt / p["EURUSDT"]
        fx = self.fx("USD", fiat)
        return usdt * p.get("USDTUSD", Decimal(1)) * fx if fx else None

    def adverse(self, asset: str) -> Decimal | None:
        """На скільки % ціна може піти проти тебе за час угоди (95% випадків, за погодинними змінами за 3 доби).
        Для стейблкоїнів ризик — це курс валюти, тому беремо коливання EUR/USDT."""
        v = self.vol.get("EUR" if asset in STABLE else asset)
        return None if v is None else v * dec(math.sqrt(self.s["hold_hours"]))

    async def load_spot(self):
        self.spot, self.spot_ts = await self.binance.prices(), time.time()

    async def load_fx(self):
        try:
            self.rates, self.fx_label = await self.nbp.rates()
        except SourceError:
            if "UAH" in self.rates and time.time() - self.fx_ts < 86400:       # у ЄЦБ немає гривні: курс НБП за сьогодні кращий, ніж жодного
                raise
            self.rates, self.fx_label = await self.ecb.rates()
        self.fx_ts = time.time()

    async def load_vol(self):
        if not self.spot:
            raise SourceError("ще немає списку пар")
        assets = {"EUR"} | {w["asset"] for w in self.watch() if w["enabled"]} | {t["asset"] for t in self.open_trades()}
        for a in sorted(assets - STABLE):
            sym = next((a + q for q in ("USDT", "EUR") if a + q in self.spot), None)
            if not sym:
                continue
            cl = [float(p) for _, p in await self.binance.klines(sym)]
            r = [math.log(b / a_) for a_, b in zip(cl, cl[1:]) if a_ > 0 and b > 0]
            if len(r) >= 24:
                self.vol[a] = dec(round(statistics.pstdev(r) * 1.65 * 100, 4))

    async def load_p2p(self, asset, fiat):
        offers = await self.bybit.offers(asset, fiat)
        with self.db.tx():
            self.db.x("DELETE FROM offers WHERE source=? AND asset=? AND fiat=?", self.bybit.id, asset, fiat)
            self.save_offers(offers)

    async def load_army(self, pair=None):
        """Оголошення з твого сервера. Без pair бере те, що сервер уже зібрав, і ліміту не витрачає; pair — свіжий запит."""
        for (a, f), offers in (await (self.army.fresh(*pair) if pair else self.army.sync())).items():
            with self.db.tx():
                self.db.x("DELETE FROM offers WHERE asset=? AND fiat=? AND (source=? OR (origin='user' AND venue='Bybit' AND fetched<?))", a, f, self.army.id, self.army.seen[a, f])
                self.save_offers(offers)
            if not self.db.one("SELECT id FROM watch WHERE asset=? AND fiat=?", a, f):
                self.add_watch(a, f, True)
        self._offers = None

    # ---- оголошення ---------------------------------------------------
    def save_offers(self, offers: list[Offer]) -> None:
        for o in offers:
            self.db.insert("offers", **o.row())
        self._offers = None

    def add_user_offers(self, venue: str, items: list[dict]) -> int:
        venue, good = (venue.strip() or "Вручну")[:30], []
        for i, d in enumerate(items[:200], 1):
            g = {k: dec(d.get(k)) for k in ("price", "available", "min_fiat", "max_fiat")}
            if not g["price"] or g["price"] <= 0:
                raise ValueError(f"Рядок {i}: немає ціни")
            if any(v is not None and v < 0 for v in g.values()) or (g["max_fiat"] is not None and (g["min_fiat"] or ZERO) > g["max_fiat"]):
                raise ValueError(f"Рядок {i}: перевір ліміти й кількість")
            if d.get("side") not in ("ask", "bid") or d.get("fiat") not in FIATS or not re.fullmatch(r"[A-Z0-9]{2,12}", str(d.get("asset"))):
                raise ValueError(f"Рядок {i}: перевір монету, валюту й тип оголошення")
            n, rate = dec(d.get("orders")), dec(d.get("rate"))
            d = {**d, "nick": str(d.get("nick") or "")[:40]}
            good.append(Offer(id=offer_id(venue, d), source="user", venue=venue, asset=d["asset"], fiat=d["fiat"], side=d["side"], price=g["price"], available=g["available"], min_fiat=g["min_fiat"] or ZERO,
                              max_fiat=g["max_fiat"], payments=_pays(d.get("payments") or []), nick=d["nick"], orders=int(n) if n is not None else None, rate=float(rate) if rate is not None else None, origin="user"))
        with self.db.tx():
            self.save_offers(good)
        for a, f in {(o.asset, o.fiat) for o in good}:
            if not self.db.one("SELECT id FROM watch WHERE asset=? AND fiat=?", a, f):
                self.add_watch(a, f)
        self.db.audit("offers.add", f"{venue}: {len(good)}")
        return len(good)

    def offers(self) -> list[dict]:
        if self._offers is None:
            self._offers = self.db.q("SELECT * FROM offers ORDER BY fetched DESC LIMIT 5000")
        return self._offers

    def max_age(self, o) -> float:
        return self.s["max_age_api"] if o["origin"] == "api" else self.s["max_age_user"]

    def fresh_offers(self, now: float) -> list[dict]:
        return [o for o in self.offers() if now - o["fetched"] <= self.max_age(o)]

    def valid_until(self, *offers) -> float:
        return min(o["fetched"] + self.max_age(o) for o in offers)

    # ---- угоди й гроші --------------------------------------------------
    def open_trades(self):
        return self.trades.open()

    def balances(self) -> dict[str, Decimal]:
        res: dict[str, Decimal] = {}
        for r in self.db.q("SELECT currency, amount FROM ledger"):
            res[r["currency"]] = res.get(r["currency"], ZERO) + dec(r["amount"])
        return res

    def balance(self, cur) -> Decimal | None:
        return self.balances().get(cur)

    def adjust(self, cur: str, amount, note="") -> None:
        cur, a = cur.upper(), dec(amount)
        if not a or not (cur in FIATS or self.known(cur)):
            raise ValueError("Вкажи валюту й суму (з мінусом, якщо забираєш)")
        if a < 0 and (self.balance(cur) or ZERO) + a < 0:
            raise ValueError("У портфелі немає стільки")
        self.db.insert("ledger", ts=time.time(), currency=cur, amount=format(a, "f"), reason="Вручну: " + (note.strip()[:100] or ("поповнення" if a > 0 else "зняття")))
        self.db.audit("ledger", f"{cur} {a}")

    def portfolio(self) -> dict:
        base, rows, unknown = self.s["base_fiat"], [], []
        for cur, a in sorted(self.balances().items()):
            if abs(a) < Decimal("1e-9"):
                continue
            p = self.fx(cur, base) if cur in FIATS else self.fair(cur, base)
            if p is None:
                unknown.append(cur)
            rows.append({"currency": cur, "amount": a, "price": p, "value": a * p if p else None, "fiat": cur in FIATS})
        transit = locked = potential = ZERO
        for t in self.open_trades():
            k = self.fx(t["fiat"], base) or ZERO
            if t["data"].get("invested"):
                inv = dec(t["data"]["invested"]) * k
                locked += inv
                # гроші вже пішли, монет ще немає: їх не видно в жодному залишку
                st = t["data"].get("before_dispute", t["status"])
                if st not in HOLDING:
                    transit += inv
            net = dec((t["data"].get("eval") or {}).get("net"))
            potential += (net if net is not None else self.trades.calc(t)["net"]) * k
        closed = self.db.q("SELECT asset, fiat, net, closed FROM trades WHERE closed IS NOT NULL")
        by, realized, curve = {}, ZERO, []
        for t in sorted(closed, key=lambda t: t["closed"]):
            n = dec(t["net"], ZERO) * (self.fx(t["fiat"], base) or ZERO)
            realized += n
            by[t["asset"]] = by.get(t["asset"], ZERO) + n
            curve.append([t["closed"], realized])
        return {"base": base, "rows": rows, "unknown": unknown, "total": sum((r["value"] or ZERO for r in rows), ZERO) + transit, "available": sum((r["value"] or ZERO for r in rows if r["fiat"]), ZERO),
                "locked": locked, "realized": realized, "potential": potential, "by_asset": sorted(by.items(), key=lambda x: -x[1]), "curve": curve, "closed": len(closed)}

    # ---- перерахунок ----------------------------------------------------
    def normal(self, asset, fiat):
        """Звичайна ціна для перевірки «надто гарної». Гривня на P2P стало дорожча за офіційний курс, тому, коли досвідчених людей з обох боків багато й вони згодні між собою, вірю їм, а не курсу."""
        key = (asset, fiat)
        if key not in self._normal:
            fair, s, mid = self.fair(asset, fiat), self.s, []
            if asset in STABLE:
                for side in ("ask", "bid"):
                    p = [dec(o["price"]) for o in self.fresh_offers(time.time()) if (o["asset"], o["fiat"], o["side"], o["source"]) == (*key, side, self.army.id) and (o["orders"] or 0) >= s["min_orders"] and (o["rate"] or 0) >= s["min_rate"]]
                    mid += [statistics.median(p)] if len(p) >= 8 else []
            good = len(mid) == 2 and abs(mid[1] / mid[0] - 1) <= Decimal("0.04") and (not fair or abs(sum(mid) / 2 / fair - 1) <= Decimal("0.08"))
            self._normal[key] = sum(mid) / 2 if good else fair
        return self._normal[key]

    def pays_of(self, asset, fiat) -> list[str]:
        return next((w["pays"] for w in self.watch() if (w["asset"], w["fiat"]) == (asset, fiat)), self.s["payments"])

    def ctx(self):
        self._normal, own = {}, {(w["asset"], w["fiat"]): w["pays"] for w in self.watch()}
        return arbitrage.Ctx(self.s, risk.bank_moved(self.db, self.s), self.fx, self.normal, self.adverse, lambda a, f: own.get((a, f), self.s["payments"]))

    def recompute(self) -> None:
        now, ctx, watch = time.time(), self.ctx(), self.watch()
        fresh, on = self.fresh_offers(now), [w for w in watch if w["enabled"]]
        opps, market = {}, []
        sane = [o for o in fresh if not risk.price_sanity(o, self.normal(o["asset"], o["fiat"]), "")]       # надто гарна ціна — пастка: вона не має малювати прибуток
        for w in watch:
            book, good = ([o for o in x if o["asset"] == w["asset"] and o["fiat"] == w["fiat"]] for x in (fresh, sane))
            row = {**w, "fair": self.fair(w["asset"], w["fiat"]), "usdt": self.fair("USDT", w["fiat"]), "adverse": self.adverse(w["asset"])}
            for side, pick in (("ask", min), ("bid", max)):
                so = [o for o in book if o["side"] == side]
                best = pick([o for o in good if o["side"] == side] or so, key=lambda o: dec(o["price"]), default=None)
                row[side] = best
                row[side + "_n"] = len(so)
                row[side + "_liq"] = sum((dec(o["available"]) for o in so if o["available"]), ZERO)
            row["pair"] = row["maker"] = None
            if w["enabled"]:
                into = list({x["fiat"] for x in on if x["asset"] == w["asset"]} | {w["fiat"]})
                found = arbitrage.scan(sane, w, ctx, sell_fiats=into)
                row["pair"] = next((p for p in found if p["sell_fiat"] == w["fiat"]), None)
                row["maker"] = arbitrage.maker(sane, w, ctx)
                for p in found + (arbitrage.scan(fresh, w, ctx, sell_fiats=into) if len(sane) < len(fresh) else []):       # пастки лишаються видимими як ризик
                    if p["calc"]["net"] > 0 and p["calc"]["net_pct"] >= dec(w["min_profit"]):
                        opps[p["key"]] = {**p, "max_risk": w["max_risk"], "ok": RISK_ORDER.index(p["risk"]) <= RISK_ORDER.index(w["max_risk"]), "valid_until": self.valid_until(p["ask"], p["bid"])}
                self._history(w, row, now)
            market.append(row)
        self.market = market
        self.opps = sorted(opps.values(), key=lambda o: (not o["ok"], -o["calc"]["net"]))
        self._revalue(now)
        old = {x["key"]: x for x in self.signals}
        self.signals = signals.build(self, now)
        for x in self.signals:
            o = old.get(x["key"])
            if o and o["type"] == x["type"] and o["buy"] == x["buy"] and o["sell"] == x["sell"]:
                x["ts"] = o["ts"]
            elif x["type"] != "HOLD" and not (o and o["type"] == x["type"]):
                self.db.insert("signals", key=x["key"], ts=now, valid_until=x["valid_until"], type=x["type"], asset=x["asset"], fiat=x["fiat"], price=_s(x["price"]), buy=_s(x["buy"]), sell=_s(x["sell"]),
                               size=_s(x["size"]), net=_s(x["net"]), net_pct=float(x["net_pct"]), risk=x["risk"], confidence=x["confidence"], reason=x["reason"], data=x["data"])
        order = ["HIGH RISK", "EXIT TRADE", "ARBITRAGE OPPORTUNITY", "STRONG BUY", "STRONG SELL", "BUY", "SELL", "HOLD"]
        self.signals.sort(key=lambda x: (not x["key"].startswith("trade:"), x["type"] == "HIGH RISK", order.index(x["type"]), -x["net"]))
        self._alerts(old, now)

    def _history(self, w, row, now):
        last = self.due.get(f"h{w['id']}", 0)
        if now - last < 60 or not (row["ask"] or row["bid"]):
            return
        self.due[f"h{w['id']}"] = now
        self.db.x("INSERT INTO history(ts, asset, fiat, ask, bid, fair) VALUES(?,?,?,?,?,?)", now, w["asset"], w["fiat"], row["ask"] and row["ask"]["price"], row["bid"] and row["bid"]["price"], _s(row["fair"]))

    def _revalue(self, now):
        for t in self.open_trades():
            try:
                ev = self.trades.evaluate(t, now)
            except Exception as e:                       # немає курсу тощо: угода лишається, оцінка чесно порожня
                log.warning("оцінка угоди %s: %s", t["id"], e)
                continue
            was = (t["data"].get("eval") or {}).get("state")
            self.db.update("trades", t["id"], data={**t["data"], "eval": ev})
            if ev["state"] != was:
                if ev["state"] in ("loss", "near"):
                    self.notify("risk", "bad" if ev["state"] == "loss" else "warn", f"Угода №{t['id']}: {'збиток' if ev['state'] == 'loss' else 'близько до збитку'}", ev["text"], f"t{t['id']}{ev['state']}", 900)
                elif ev["state"] == "profit":
                    self.notify("trade", "good", f"Угода №{t['id']}: час продавати", ev["text"], f"t{t['id']}p", 900)

    def _alerts(self, old, now):
        for o in self.opps[:5]:
            c, pr = o["calc"], f"{o['asset']} {o['fiat']}" + (f" → {o['sell_fiat']}" if o["sell_fiat"] != o["fiat"] else "")
            if o["ok"]:
                self.notify("opportunity", "good", f"{pr}: +{fmt(q2(c['net']), o['fiat'])} ({fpct(c['net_pct'])})", f"Купити по {fmt(c['buy_price'])}, продати по {fmt(c['sell_price'])}. Обсяг {fmt(q2(c['buy_sum']), o['fiat'])}", "o" + o["key"], 3600)
            elif o["risk"] == "critical":
                self.notify("risk", "warn", f"{pr}: вигідно, але небезпечно", "; ".join(i["text"] for i in o["risks"] if i["level"] == "critical"), "r" + o["key"], 21600)
        now_arb = {o["key"] for o in self.opps if o["ok"]}
        gone = [x for k, x in old.items() if x["type"] == "ARBITRAGE OPPORTUNITY" and k[4:] not in now_arb]
        for x in gone[:3]:
            self.notify("opportunity", "info", f"{x['asset']} {x['fiat']}: можливість зникла", "Ціни змінились або застаріли. Не заходь у цю пару без нової перевірки", "g" + x["key"], 3600)
        for a in {w["asset"] for w in self.market if w["enabled"]} - STABLE:
            p, k = self.spot.get(a + "USDT"), "ref" + a
            if p:
                ref, ts = self.context.get(k, (p, now))
                ch = (p / ref - 1) * 100
                if abs(ch) >= dec(self.s["price_alert_pct"]):
                    self.notify("price", "warn", f"{a}: {'+' if ch > 0 else '−'}{fpct(abs(ch))} за {max(1, int((now - ts) / 60))} хв", f"Зараз {fmt(p)} USDT", k, 300)
                if k not in self.context or abs(ch) >= dec(self.s["price_alert_pct"]) or now - ts > 3600:
                    self.context[k] = (p, now)

    # ---- сповіщення -----------------------------------------------------
    def notify(self, kind, level, title, text, key, every=3600):
        if not self.s["notify"].get(kind, True):
            return
        if self.db.one("SELECT id FROM notifications WHERE key=? AND ts>? LIMIT 1", key, time.time() - every):
            return
        self.db.insert("notifications", ts=time.time(), kind=kind, level=level, title=title, text=text, key=key)
        if self.s["notify"].get("telegram") and level != "info":
            try:
                t = asyncio.get_running_loop().create_task(self._tg(f"{title}\n{text}"))
                self._sent.add(t)
                t.add_done_callback(self._sent.discard)
            except RuntimeError:
                pass

    async def _tg(self, text):
        try:
            await self.telegram.send(text)
        except SourceError as e:
            log.warning("%s", e)

    # ---- цикл -----------------------------------------------------------
    async def job(self, name, every, fn) -> bool:
        if time.time() < self.due.get(name, 0):
            return False
        self.due[name] = time.time() + every
        try:
            await fn()
            return True
        except SourceError as e:
            log.info("%s: %s", name, e)
            self.due[name] = time.time() + min(every, 30)
        except Exception:
            log.exception("збій у %s", name)
        return False

    async def refresh(self, force=False) -> bool:
        """Оновити все, чому настав час. Повертає True, якщо щось змінилося."""
        if force:
            self.due.clear()
        s = self.s
        done = await asyncio.gather(self.job("spot", s["spot_interval"], self.load_spot), self.job("fx", 6 * 3600, self.load_fx))
        jobs = [self.job("vol", 3600, self.load_vol)]
        if self.bybit.status()["status"] not in ("inactive", "unavailable"):
            jobs += [self.job(f"p2p:{w['asset']}:{w['fiat']}", w["interval"], lambda w=w: self.load_p2p(w["asset"], w["fiat"])) for w in self.watch() if w["enabled"]]
        if s["relay"]:
            jobs.append(self.job("army", 60, self.load_army))
        if s["mode"] == "auto" and self.account.status()["status"] not in ("inactive", "unavailable"):
            jobs.append(self.job("orders", 900, self.sync_orders))
        done += await asyncio.gather(*jobs)
        return any(done)

    async def pull(self, asset="", fiat="") -> str:
        """Людина сама попросила оновити. Ціни й уже зібрані сервером оголошення беремо завжди, а запит із місячного ліміту витрачаємо, лише коли оголошенням пари понад 5 хвилин."""
        old = self.spot_ts
        await self.refresh(force=True)
        text = "Ціни оновлено" if self.spot_ts > old else "Ціни не оновилися. Перевір інтернет"
        if not (asset and fiat and self.s["relay"]):
            return text
        return f"{text}. {await self.ads(asset, fiat)}"

    async def ads(self, asset: str, fiat: str) -> str:
        """Оголошення пари не старші за 5 хвилин. Повертає, що вийшло, одним реченням."""
        army = self.army
        if not army.info:
            await self.job("army", 60, self.load_army)
        w = next((w for w in self.watch() if (w["asset"], w["fiat"]) == (asset, fiat)), None)
        pair, age = f"{asset} за {fiat}", time.time() - army.seen.get((asset, fiat), 0)
        if age < 300 and (army.info.get("v", 1) < 2 or army.amount.get((asset, fiat), 0) == army.sum_of(w)):        # перша версія сервера суму не розрізняє
            return f"Оголошення {pair} зібрано " + (f"{int(age // 60)} хв тому" if age >= 60 else "щойно")
        if army.info and army.info["month"] - army.info["used"] < 100:          # решту лишаємо для кнопки «Свіжі оголошення»
            return "Нові оголошення не запитано: ліміт місяця майже вичерпано"
        try:
            await self.load_army((asset, fiat))
        except SourceError as e:
            return f"Оголошення {pair} не оновилися. {e}"
        return f"Свіжих оголошень {pair}: {self.ads_n(asset, fiat)}"

    def ads_n(self, asset, fiat) -> int:
        return sum(o["source"] == self.army.id and (o["asset"], o["fiat"]) == (asset, fiat) for o in self.offers())

    async def run(self):
        last, clean = 0.0, 0.0
        while True:
            try:
                changed = await self.refresh()
                if changed or time.time() - last > 20:      # навіть без нових даних ціни старіють
                    self.recompute()
                    await self.push()
                    last = time.time()
                if time.time() - clean > 86400:
                    clean = time.time()
                    self.db.x("DELETE FROM history WHERE ts<?", clean - 30 * 86400)
                    self.db.x("DELETE FROM offers WHERE fetched<?", clean - 7 * 86400)
                    self.db.x("DELETE FROM notifications WHERE ts<?", clean - 60 * 86400)
                    self._offers = None
            except Exception:
                log.exception("збій у циклі моніторингу")
            await asyncio.sleep(1)

    async def push(self):
        for ws in list(self.sockets):
            try:
                await ws.send_text("changed")
            except Exception:
                self.sockets.discard(ws)

    async def sync_orders(self, days=30) -> int:
        rows = await self.account.p2p_history(days)
        for o in rows:
            self.db.insert("imported", order_no=str(o["orderNumber"]), source="Binance", ts=float(o["createTime"]) / 1000, side=o["tradeType"], asset=o["asset"], fiat=o["fiat"], qty=str(o["amount"]), price=str(o["unitPrice"]),
                           total=str(o["totalPrice"]), fee=str(o.get("commission") or 0), nick=o.get("counterPartNickName") or "", status=o["orderStatus"])
        self.db.audit("binance.sync", f"{len(rows)} ордерів")
        return len(rows)

    # ---- головна порада ---------------------------------------------------
    def advise(self) -> dict:
        """«Що зараз найвигідніше зробити?» Спершу безпека відкритих угод, потім нові можливості."""
        ts = self.open_trades()
        rank = {"disputed": 0, "verifying": 1, "paid": 2, "selling": 3, "received": 4, "ready": 4, "buying": 5}
        act = sorted((t for t in ts if t["status"] in rank), key=lambda t: rank[t["status"]])
        if act:
            t = act[0]
            a = self.trades.advice(t)
            return {"kind": "trade", "title": f"Спершу закінчи угоду №{t['id']}", "text": a["now"][0], "steps": a["now"], "trade": t["id"], "net": a["net"], "fiat": t["fiat"]}
        o = next((o for o in self.opps if o["ok"]), None)
        if o:
            c = o["calc"]
            return {"kind": "opp", "title": f"Купи {o['asset']} за {fmt(q2(c['buy_sum']), o['fiat'])} і перепродай", "opp": o["key"], "net": c["net"], "fiat": o["fiat"],
                    "text": f"Чистими {fmt(q2(c['net']), o['fiat'])} ({fpct(c['net_pct'])}) після всіх витрат. Якщо ринок піде проти тебе: {fmt(q2(o['net_worst']), o['fiat'])}.",
                    "steps": [f"Купити {fmt(c['qty'], o['asset'])} у «{o['ask']['nick'] or 'продавця'}» ({o['ask']['venue']}) по {fmt(c['buy_price'], o['fiat'])}.", f"Продати «{o['bid']['nick'] or 'покупцю'}» ({o['bid']['venue']}) по {fmt(c['sell_price'], o['sell_fiat'])}.",
                              f"Не продавай дешевше ніж {fmt(c['break_even'], o['sell_fiat'])}: це нуль."]}
        m = next((m for m in self.clients.matches() if m["risk"] != "critical" and m["calc"]["net"] > 0), None)
        if m:
            return {"kind": "client", "title": f"Зведи клієнтів: {m['seller']['name']} і {m['buyer']['name']}", "text": f"Твоя маржа {fmt(q2(m['calc']['net']), m['fiat'])}", "steps": [], "net": m["calc"]["net"], "fiat": m["fiat"]}
        if not self.fresh_offers(time.time()):
            return {"kind": "nodata", "title": "Немає свіжих P2P-оголошень", "text": "Без них я не називаю жодних прибутків. Скопіюй список оголошень зі сторінки P2P і встав у «Ринок P2P», або введи ціни вручну.", "steps": [], "net": None, "fiat": ""}
        bad = next((o for o in self.opps if not o["ok"]), None)
        mk = max((m for m in self.market if m["maker"] and m["maker"]["calc"]["net_pct"] >= dec(m["min_profit"])), key=lambda m: m["maker"]["calc"]["net_pct"], default=None)
        if bad:
            return {"kind": "wait", "title": "Нічого не відкривай", "text": "Вигідні на вигляд пари є, але вони ризиковані: " + "; ".join(i["text"] for i in bad["risks"] if i["level"] in ("critical", "high")), "steps": [], "net": None, "fiat": ""}
        if mk:
            k = mk["maker"]
            return {"kind": "maker", "title": f"Постав власні оголошення на {mk['asset']}/{mk['fiat']}", "text": f"Миттєвої пари немає, але спред {fpct(k['spread_pct'])}. Якщо обидва оголошення виконають, чистими {fpct(k['calc']['net_pct'])}. Виконання не гарантоване.",
                    "steps": [f"Купую по {fmt(k['buy_at'], mk['fiat'])}", f"Продаю по {fmt(k['sell_at'], mk['fiat'])}"], "net": k["calc"]["net"], "fiat": mk["fiat"]}
        best = max((m["pair"] for m in self.market if m["pair"]), key=lambda p: p["calc"]["net_pct"], default=None)
        return {"kind": "wait", "title": "Зараз краще чекати", "text": (f"Найкраща пара дає лише {fpct(best['calc']['net_pct'])} після витрат, твій мінімум {fg(self.s['min_profit'])}%." if best else "Є оголошення лише з одного боку: потрібні і продавці, і покупці."), "steps": [], "net": None, "fiat": ""}

    def banner(self) -> str:
        s = self.s
        if s["country"] in EEA and not any(s["platform_ok"].values()):
            return "За повідомленнями ЗМІ, Binance і Bybit обмежили глобальні платформи для мешканців ЄС, зокрема Польщі. Перевір, чи працює P2P у твоєму акаунті: поки не підтвердиш, угоди на цих біржах заблоковано."
        return ""


def _s(v):
    return None if v is None else str(v)
