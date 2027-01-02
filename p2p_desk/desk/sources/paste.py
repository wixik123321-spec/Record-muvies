"""Розбір скопійованого списку оголошень або CSV. Результат — чернетка: користувач перевіряє її перед збереженням."""
import csv
import hashlib
import io
import re

from ..config import ASSETS, FIATS
from ..money import dec

NUM = r"\d[\d \u00a0\u202f.,']*\d|\d"          # без переносу рядка: інакше «kantor24⏎6400 orders» стає 246400
SIGN = {"zł": "PLN", "€": "EUR", "$": "USD", "₴": "UAH", "£": "GBP", "Kč": "CZK", "₺": "TRY", "lei": "RON"}
PAY = ["BLIK", "Revolut", "Wise", "SEPA Instant", "SEPA", "PayPal", "Skrill", "ZEN", "Monobank", "PrivatBank", "ПриватБанк", "Santander", "mBank", "ING", "PKO Bank", "PKO",
       "Pekao", "Millennium", "Alior", "N26", "Bunq", "Advcash", "Payeer", "Western Union", "Cash", "Готівка", "Bank Transfer", "Przelew bankowy", "Банківський переказ", "Банковский перевод"]
ORDERS = re.compile(r"(" + NUM + r")\s*(?:orders?|trades?|ордер\w*|замовлен\w*|угод\w*|сдел\w*|zlece\w*|transakcj\w*)|(?:ордер\w*|замовлен\w*|orders?)\s*:?\s*(" + NUM + r")", re.I)
RATE = re.compile(r"(\d{1,3}(?:[.,]\d+)?)\s*%")
LIMIT = re.compile(r"(" + NUM + r")\s*([^\d\s]{1,4})?\s*[-–—~]\s*[^\d\s]{0,4}\s*(" + NUM + r")")
AVAIL = re.compile(r"(?:available|доступн\w*|dostępn\w*|кількість|количество|quantity|amount)\D{0,12}(" + NUM + r")", re.I)
WAIT = re.compile(r"(?<![\d.,])\d{1,3}\s*(?:min(?:ut\w*|s)?|хв(?:илин\w*)?|мин(?:ут\w*)?)(?!\w)(?:\(s\))?\.?", re.I)     # час на оплату: «15 min» — не ціна
STOP = re.compile(r"^(buy|sell|купити|продати|купить|продать|kup|sprzedaj|limits?|ліміт\w*|лимит\w*|price|ціна|цена|cena|available|доступн\w*|dostępn\w*|online|онлайн|verified|advertiser\w*|payment\w*|trade|p2p)\b", re.I)


def _pays(t):
    low, res = t.lower(), []
    for p in PAY:
        if re.search(r"(?<!\w)" + re.escape(p.lower()) + r"(?!\w)", low) and not any(p.lower() in r.lower() for r in res):
            res.append(p)
    return res


def _cash(t, default):
    return next((f for f in FIATS if re.search(rf"\b{f}\b", t)), next((v for k, v in SIGN.items() if k in t), default))


def parse_text(text: str, asset: str, fiat: str, side: str) -> list[dict]:
    """Блок = одне оголошення. Новий блок починається з рядка-ніка після того, як попередній уже має ціну."""
    lines = [re.sub(r"[ \t]+", " ", WAIT.sub(" ", l)).strip(" |·") for l in text.replace("\u00a0", " ").splitlines()]
    lines = [l for l in lines if l]
    blocks, cur = [], []

    def has_price(b):
        return _block(b, asset, fiat, side)["price"] is not None

    for i, l in enumerate(lines):
        is_nick = bool(re.search(r"[^\W\d_]{2}", l)) and len(l) <= 40 and not STOP.match(l) and not _pays(l) and not LIMIT.search(l) and not AVAIL.search(l) \
            and not ORDERS.search(l) and not RATE.search(l) and not re.search(rf"\b({'|'.join(ASSETS + FIATS)})\b", l)
        if is_nick and cur and has_price(cur):
            blocks.append(cur)
            cur = []
        cur.append(l)
    if cur:
        blocks.append(cur)
    return [r for r in (_block(b, asset, fiat, side) for b in blocks) if r["price"] is not None]


def _block(b: list[str], asset, fiat, side) -> dict:
    t = "\n".join(b)
    lim = next((m for m in map(LIMIT.search, b) if m), None)
    av = AVAIL.search(t) or re.search(r"(" + NUM + rf")\s*{asset}\b", t)
    orders, rate = ORDERS.search(t), RATE.search(t)
    rest = t
    for m in (lim, av, orders, rate):
        if m:
            rest = rest.replace(m.group(0), " ")
    price = None
    for l in rest.splitlines():
        m = re.search(r"(" + NUM + r")", l)
        if m and (_cash(l, None) or re.fullmatch(r"[^\d]{0,4}" + "(?:" + NUM + ")" + r"[^\d]{0,5}", l.strip())):
            v = dec(m.group(1))
            if v and v > 0:
                price = v
                break
    nick = next((l for l in b if re.search(r"[^\W\d_]", l) and not STOP.match(l) and not _pays(l) and not LIMIT.search(l) and not ORDERS.search(l) and not AVAIL.search(l)
                 and not re.search(rf"\b({'|'.join(FIATS)})\b", l)), "")
    return {"asset": asset, "fiat": _cash(t, fiat), "side": side, "price": price, "available": dec(av.group(1), group=True) if av else None,
            "min_fiat": dec(lim.group(1), group=True) if lim else None, "max_fiat": dec(lim.group(3), group=True) if lim else None,
            "payments": _pays(t), "nick": nick[:40], "orders": int(dec(orders.group(1) or orders.group(2), group=True) or 0) if orders else None,
            "rate": float(dec(rate.group(1))) if rate else None}


COLS = {"side": ("side", "тип", "сторона"), "asset": ("asset", "coin", "монета"), "fiat": ("fiat", "валюта"), "price": ("price", "ціна"), "available": ("available", "кількість", "доступно"),
        "min_fiat": ("min", "min_fiat", "мін"), "max_fiat": ("max", "max_fiat", "макс"), "payments": ("payments", "payment", "оплата"), "nick": ("nick", "name", "нік"),
        "orders": ("orders", "ордери"), "rate": ("rate", "відсоток")}


def parse_csv(text: str, asset, fiat, side) -> list[dict]:
    head = text.lstrip().splitlines()[0]
    res = []
    for r in csv.DictReader(io.StringIO(text.strip()), delimiter=";" if head.count(";") > head.count(",") else ","):
        low = {(k or "").strip().lower(): (v or "").strip() for k, v in r.items()}
        g = {c: next((low[n] for n in names if low.get(n)), None) for c, names in COLS.items()}
        price = dec(g["price"])
        if not price or price <= 0:
            continue
        s = (g["side"] or side).lower()
        n, rate = dec(g["orders"]), dec(g["rate"])
        res.append({"asset": (g["asset"] or asset).upper(), "fiat": (g["fiat"] or fiat).upper(), "side": "bid" if s in ("bid", "buyer", "покупець", "купує") else "ask" if s in ("ask", "seller", "продавець", "продає") else side,
                    "price": price, "available": dec(g["available"]), "min_fiat": dec(g["min_fiat"]), "max_fiat": dec(g["max_fiat"]),
                    "payments": [p.strip() for p in re.split(r"[|/]", g["payments"] or "") if p.strip()], "nick": g["nick"] or "", "orders": int(n) if n is not None else None, "rate": float(rate) if rate is not None else None})
    return res


def parse(text: str, asset: str, fiat: str, side: str) -> list[dict]:
    if not text.strip():
        return []
    head = text.strip().splitlines()[0].lower()
    return parse_csv(text, asset, fiat, side) if re.search(r"\b(price|ціна)\b", head) and re.search(r"[,;]", head) else parse_text(text, asset, fiat, side)


def offer_id(venue, d) -> str:
    """Той самий автор, монета, валюта і бік → оновлення, а не дубль."""
    return "user:" + hashlib.sha1("|".join([venue.lower(), d["asset"], d["fiat"], d["side"], (d["nick"] or str(d["price"])).lower()]).encode()).hexdigest()[:16]
