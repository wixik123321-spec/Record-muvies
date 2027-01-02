"""Сигнали. Лише зі свіжих цін із відомим походженням; без даних сигналів немає."""
import time
from decimal import Decimal

from . import risk
from .config import RISK_ORDER
from .money import ZERO, calc, dec, fmt, fpct

LABEL = {"ask": "Найкраща ціна купівлі", "bid": "Найкраща ціна продажу"}


def confidence(offers: list[dict], s: dict, now: float, cross=False) -> tuple[int, str]:
    """Прозора формула: походження даних × свіжість, мінус штрафи. Не «відчуття ШІ»."""
    base = min(0.95 if o["origin"] == "api" else 0.75 for o in offers)
    age = max((now - o["fetched"]) / (s["max_age_api"] if o["origin"] == "api" else s["max_age_user"]) for o in offers)
    c = base * (1 - 0.3 * min(age, 1))
    notes = ["дані з API" if base > 0.9 else "ціни зібрав P2P.Army" if any(o["origin"] == "army" for o in offers) else "ціни внесено вручну", f"свіжість {100 - int(min(age, 1) * 100)}%"]
    if any(o.get("orders") is None for o in offers):
        c -= 0.1
        notes.append("профіль контрагента невідомий")
    if not s["costs_confirmed"]:
        c -= 0.1
        notes.append("комісії типові, не підтверджені")
    if cross:
        c -= 0.05
        notes.append("орієнтовний курс валют")
    return max(5, int(c * 100)), ", ".join(notes)


def build(desk, now=None) -> list[dict]:
    now = now or time.time()
    s, res = desk.s, []
    for o in desk.opps:
        crit = o["risk"] == "critical"
        c = o["calc"]
        conf, why = confidence([o["ask"], o["bid"]], s, now, o["fiat"] != o["sell_fiat"])
        typ = "HIGH RISK" if crit or RISK_ORDER.index(o["risk"]) > RISK_ORDER.index(o["max_risk"]) else "ARBITRAGE OPPORTUNITY"
        reason = (f"Купити в «{o['ask']['nick'] or 'продавця'}» по {fmt(c['buy_price'])} {o['fiat']}, продати «{o['bid']['nick'] or 'покупцю'}» по {fmt(c['sell_price'])} {o['sell_fiat']}. "
                  + ("Не раджу: " + "; ".join(i["text"] for i in o["risks"] if i["level"] in ("critical", "high")) if typ == "HIGH RISK" else f"Обсяг обмежує: {o['limited_by']}."))
        res.append(mk(typ, f"arb:{o['key']}", o["asset"], o["fiat"], now, desk.valid_until(o["ask"], o["bid"]), price=desk.fair(o["asset"], o["fiat"]), buy=c["buy_price"], sell=c["sell_price"],
                      size=c["buy_sum"], net=c["net"], net_pct=c["net_pct"], risk=o["risk"], conf=conf, why=why, reason=reason, data={"opp": o["key"], "sell_fiat": o["sell_fiat"]}))
    for w in desk.watch():
        if not w["enabled"]:
            continue
        fair = desk.fair(w["asset"], w["fiat"])
        if not fair:
            continue
        book = [o for o in desk.fresh_offers(now) if o["asset"] == w["asset"] and o["fiat"] == w["fiat"]]
        for side in ("ask", "bid"):
            side_offers = [o for o in book if o["side"] == side]
            if not side_offers:
                continue
            best = (min if side == "ask" else max)(side_offers, key=lambda o: dec(o["price"]))
            p = dec(best["price"])
            edge = (1 - p / fair if side == "ask" else p / fair - 1) * 100
            buy, sell = (p, fair) if side == "ask" else (fair, p)
            amt = min([dec(w["max_amount"])] + [x for x in (dec(best["max_fiat"]), dec(best["available"]) * p if best["available"] else None) if x])
            c = calc(amt / buy, buy, sell, s["costs"])
            items = risk.platform({best["venue"]}, w["asset"], s) + risk.counterparty(best, s, "Продавець" if side == "ask" else "Покупець") + risk.price_sanity(best, fair, "Продавець" if side == "ask" else "Покупець") + risk.volatility(w["asset"], desk.adverse(w["asset"]))
            lv = risk.worst(items)
            conf, why = confidence([best], s, now)
            act = ("BUY", "нижча") if side == "ask" else ("SELL", "вища")
            if lv == "critical" or RISK_ORDER.index(lv) > RISK_ORDER.index(w["max_risk"]):
                typ = "HIGH RISK"
            elif c["net_pct"] >= max(2.5, w["min_profit"] * 2):
                typ = "STRONG " + act[0]
            elif c["net_pct"] >= w["min_profit"]:
                typ = act[0]
            else:
                typ = "HOLD"
            txt = f"{LABEL[side]} {fmt(p)} {w['fiat']}: " + (f"на {fpct(edge)} {act[1]} за біржовий орієнтир {fmt(fair)}." if edge > 0 else f"гірша за біржовий орієнтир {fmt(fair)} на {fpct(abs(edge))}.")
            if typ == "HIGH RISK":
                txt += " Не раджу: " + "; ".join(i["text"] for i in items if i["level"] in ("critical", "high"))
            elif typ == "HOLD":
                txt += " Після комісій вигоди немає, чекай."
            res.append(mk(typ, f"px:{side}:{w['asset']}:{w['fiat']}", w["asset"], w["fiat"], now, desk.valid_until(best), price=fair, buy=buy, sell=sell, size=amt, net=c["net"], net_pct=c["net_pct"], risk=lv,
                          conf=conf, why=why, reason=txt, data={"side": side, "offer": best["id"]}))
    for t in desk.open_trades():
        ev = t["data"].get("eval") or {}
        if ev.get("state") in ("profit", "loss", "near"):
            typ = "EXIT TRADE" if ev["state"] == "profit" else "HIGH RISK"
            res.append(mk(typ, f"trade:{t['id']}", t["asset"], t["sell_fiat"], now, now + 300, price=dec(ev.get("price")), buy=dec(t["buy_price"]), sell=dec(ev.get("price")), size=dec(t["qty"]) * dec(t["buy_price"]),
                          net=dec(ev.get("net")), net_pct=dec(ev.get("net_pct")), risk="low" if typ == "EXIT TRADE" else "high", conf=int(ev.get("conf", 60)), why="", reason=f"Угода №{t['id']}: {ev['text']}", data={"trade": t["id"]}))
    return res


def mk(typ, key, asset, fiat, ts, until, *, price, buy, sell, size, net, net_pct, risk, conf, why, reason, data) -> dict:
    return {"type": typ, "key": key, "asset": asset, "fiat": fiat, "ts": ts, "valid_until": until, "price": price, "buy": buy, "sell": sell, "size": size, "net": net or ZERO,
            "net_pct": net_pct if net_pct is not None else Decimal(0), "risk": risk, "confidence": conf, "confidence_why": why, "reason": reason, "data": data}
