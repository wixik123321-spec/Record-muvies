"""Пошук пар. Кожна пара рахується окремо, з лімітами оголошень, ліквідністю, комісіями і курсом."""
from decimal import ROUND_DOWN, Decimal

from . import pays, risk
from .money import ZERO, calc, dec, price_for_profit

TICK = Decimal("0.001")


def qty_range(ask: dict, bid: dict, budget, min_amount, transfer):
    """Скільки монет реально провести через ці два оголошення. Повертає (мін, макс, що обмежує)."""
    ap, bp = dec(ask["price"]), dec(bid["price"])
    lo = max(dec(ask["min_fiat"], ZERO) / ap, dec(min_amount, ZERO) / ap, dec(bid["min_fiat"], ZERO) / bp + transfer)
    caps = [(dec(budget) / ap, "твій ліміт суми")]
    if ask["max_fiat"]:
        caps.append((dec(ask["max_fiat"]) / ap, "ліміт продавця"))
    if ask["available"]:
        caps.append((dec(ask["available"]), "у продавця більше немає монет"))
    if bid["max_fiat"]:
        caps.append((dec(bid["max_fiat"]) / bp + transfer, "ліміт покупця"))
    if bid["available"]:
        caps.append((dec(bid["available"]) + transfer, "покупцеві більше не треба"))
    hi, why = min(caps, key=lambda c: c[0])
    return lo, hi, why


def pair(ask: dict, bid: dict, w: dict, ctx: "Ctx") -> dict | None:
    asset = ask["asset"]
    cross = ask["fiat"] != bid["fiat"]
    fx = ctx.fx(bid["fiat"], ask["fiat"])
    if fx is None:
        return None
    transfer = dec(ctx.s["transfer_fee"].get(asset), ZERO) if ask["venue"] != bid["venue"] else ZERO
    lo, hi, why = qty_range(ask, bid, w["max_amount"], w["min_amount"], transfer)
    qty = hi.quantize(Decimal("0.00000001"), ROUND_DOWN)
    if qty <= 0 or lo > hi:
        return None
    c = calc(qty, ask["price"], bid["price"], ctx.s["costs"], fx, cross, transfer)
    adverse = ctx.adverse(asset)
    items = (risk.platform({ask["venue"], bid["venue"]}, asset, ctx.s) + risk.counterparty(ask, ctx.s, "Продавець") + risk.counterparty(bid, ctx.s, "Покупець")
             + risk.price_sanity(ask, ctx.fair(asset, ask["fiat"]), "Продавець") + risk.price_sanity(bid, ctx.fair(asset, bid["fiat"]), "Покупець")
             + risk.volatility(asset, adverse) + risk.bank(ctx.moved, ctx.s, c["buy_sum"] * (ctx.fx(ask["fiat"], ctx.s["base_fiat"]) or 1)))
    if not ask["available"] or not bid["available"]:
        items.append(risk.item("liq_unknown", "medium", "Обсяг монет в оголошенні не вказано, уточни його перед угодою"))
    if c["buy_sum"] < dec(w["max_amount"]) * Decimal("0.5") and why != "твій ліміт суми":
        items.append(risk.item("liq_low", "info", f"Повну суму провести не вийде: {why}"))
    if cross:
        items.append(risk.item("fx", "medium", "Дві різні валюти: курс твого банку може відрізнятися від офіційного"))
    to = pays.match(ctx.pays(asset, bid["fiat"]), bid)
    if to and all(pays.key(p) == pays.BALANCE for p in to):
        items.append(risk.item("balance", "medium", f"Гроші прийдуть на баланс Bybit, а не в банк. Перевір, чи виводить Bybit {bid['fiat']} у твоєму акаунті: Bybit EU виводить лише євро"))
    if not ctx.s["costs_confirmed"]:
        items.append(risk.item("costs", "info", "Комісії типові, не твої. Впиши свої в «Налаштуваннях»"))
    worst_net = c["net"] - c["sell_sum"] * dec(adverse, ZERO) / 100
    return {"kind": "taker", "key": f"{ask['id']}>{bid['id']}", "asset": asset, "fiat": ask["fiat"], "sell_fiat": bid["fiat"], "ask": ask, "bid": bid, "pay_from": pays.match(ctx.pays(asset, ask["fiat"]), ask), "pay_to": to, "calc": c, "limited_by": why,
            "adverse_pct": adverse, "net_worst": worst_net, "risks": items, "risk": risk.worst(items), "fetched": min(ask["fetched"], bid["fetched"]), "target_price": price_for_profit(c, w["min_profit"])}


def scan(offers: list[dict], w: dict, ctx: "Ctx", sell_fiats=None, top=5) -> list[dict]:
    """Усі сумісні пари для однієї позиції моніторингу, найвигідніші зверху (разом зі збитковими: їх видно в ринку, але не в можливостях)."""
    def ok(o): return pays.fits(ctx.pays(o["asset"], o["fiat"]), o) and dec(o["min_fiat"], ZERO) <= dec(w["max_amount"]) * (ctx.fx(w["fiat"], o["fiat"]) or 1) * Decimal("1.1")
    asks = [o for o in offers if o["side"] == "ask" and o["asset"] == w["asset"] and o["fiat"] == w["fiat"] and ok(o)]
    bids = [o for o in offers if o["side"] == "bid" and o["asset"] == w["asset"] and o["fiat"] in (sell_fiats or [w["fiat"]]) and ok(o)]
    asks.sort(key=lambda o: dec(o["price"]))
    bids.sort(key=lambda o: -dec(o["price"]) * (ctx.fx(o["fiat"], w["fiat"]) or 0))
    same = lambda a, b: a["nick"] and a["nick"].lower() == b["nick"].lower() and a["venue"] == b["venue"]
    res = [p for a in asks[:25] for b in bids[:25] if not same(a, b) and (p := pair(a, b, w, ctx))]
    res.sort(key=lambda p: -p["calc"]["net"])
    return res[:top]


def maker(offers: list[dict], w: dict, ctx: "Ctx") -> dict | None:
    """Спред для власних оголошень: стати першим покупцем і першим продавцем. Виконання не гарантоване."""
    asks = [dec(o["price"]) for o in offers if o["side"] == "ask" and o["asset"] == w["asset"] and o["fiat"] == w["fiat"]]
    bids = [dec(o["price"]) for o in offers if o["side"] == "bid" and o["asset"] == w["asset"] and o["fiat"] == w["fiat"]]
    if not asks or not bids:
        return None
    buy_at, sell_at = max(bids) * (1 + TICK / 10), min(asks) * (1 - TICK / 10)
    if sell_at <= buy_at:
        return None
    c = calc(dec(w["max_amount"]) / buy_at, buy_at, sell_at, ctx.s["costs"])
    return {"kind": "maker", "asset": w["asset"], "fiat": w["fiat"], "buy_at": buy_at, "sell_at": sell_at, "spread_pct": (min(asks) / max(bids) - 1) * 100, "calc": c}


def fill_book(offers: list[dict], amount, side="ask") -> dict:
    """Пройти стакан на суму amount (фіат): середня ціна і скільки бракує ліквідності. Оголошення без обсягу рахуємо за їхнім максимальним лімітом."""
    left, qty, spent, used = dec(amount), ZERO, ZERO, []
    for o in sorted((o for o in offers if o["side"] == side), key=lambda o: dec(o["price"]) * (1 if side == "ask" else -1)):
        p = dec(o["price"])
        caps = [x for x in (dec(o["max_fiat"]), dec(o["available"]) * p if o["available"] else None) if x is not None]
        take = min([left, *caps]) if caps else ZERO
        if take <= 0 or take < dec(o["min_fiat"], ZERO):
            continue
        left, qty, spent = left - take, qty + take / p, spent + take
        used.append({"id": o["id"], "nick": o["nick"], "price": p, "fiat": take})
        if left <= 0:
            break
    return {"qty": qty, "spent": spent, "avg": spent / qty if qty else None, "missing": max(left, ZERO), "used": used}


class Ctx:
    """Усе, що потрібно розрахунку: налаштування, оборот через банк, курси, справедлива ціна, коливання."""
    def __init__(self, s, moved, fx, fair, adverse, pays):
        self.s, self.moved, self.fx, self.fair, self.adverse, self.pays = s, moved, fx, fair, adverse, pays
