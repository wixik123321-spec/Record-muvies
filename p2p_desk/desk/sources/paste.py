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
       "Pekao", "Millennium", "Millenium", "Alior", "N26", "Bunq", "Advcash", "Payeer", "Western Union", "Cash", "Готівка", "Bank Transfer", "Przelew bankowy", "Банківський переказ", "Банковский перевод"]
ORDERS = re.compile(r"(" + NUM + r")\s*(?:orders?|trades?|ордер\w*|замовлен\w*|угод\w*|сдел\w*|zlece\w*|transakcj\w*)|(?:ордер\w*|замовлен\w*|orders?)\s*:?\s*(" + NUM + r")", re.I)
RATE = re.compile(r"(\d{1,3}(?:[.,]\d+)?)\s*%")
LIMIT = re.compile(r"(" + NUM + r")\s*([^\d\s]{1,4})?\s*[-–—~]\s*[^\d\s]{0,4}\s*(" + NUM + r")")
AVAIL = re.compile(r"(?:available|доступн\w*|dostępn\w*|кількість|количество|quantity|amount)\D{0,12}(" + NUM + r")", re.I)
WAIT = re.compile(r"(?<![\d.,])\d{1,3}\s*(?:min(?:ut\w*|s)?|хв(?:илин\w*)?|мин(?:ут\w*)?)(?!\w)(?:\(s\))?\.?", re.I)     # час на оплату: «15 min» — не ціна
LEVEL = r"(?:рів|lv|level|poziom|ур)\w*\.?\s*\d+"                        # Bybit: «Рів. 4 (98%)» замість кількості ордерів
GLUED = re.compile(r"^(.*[^\W\d_].*?)\s+(\d[\d ]*\s*(?:orders?|ордер|замовлен|zlece)\w*.*|" + LEVEL + r".*)$", re.I)   # нік і ордери в одному рядку
CLOSED = re.compile(r"\b(?:ineligible|not eligible|restricted)\b", re.I)   # біржа не пускає саме цього користувача
STOP = re.compile(r"^(ineligible|not eligible|restricted|express|купівля|продаж|kupno|sprzedaż|кількість|сума|швидке|fast|orders?|ads|чат|chat|profile|buy|sell|купити|продати|купить|продать|kup|sprzedaj|limits?|ліміт\w*|лимит\w*|price|ціна|цена|cena|available|доступн\w*|dostępn\w*|online|онлайн|verified|advertiser\w*|payment\w*|trade|p2p)\b", re.I)


def _pays(t):
    low, res = t.lower(), []
    for p in PAY:
        if re.search(r"(?<!\w)" + re.escape(p.lower()) + r"(?!\w)", low) and not any(p.lower() in r.lower() for r in res):
            res.append(p)
    return res


def _cash(t, default):
    return next((f for f in FIATS if re.search(rf"\b{f}\b", t)), next((v for k, v in SIGN.items() if k in t), default))


def _nickish(l):
    return bool(re.search(r"[^\W\d_]{2}", l)) and len(l) <= 40 and not STOP.match(l) and not _pays(l) and not LIMIT.search(l) and not AVAIL.search(l) \
        and not ORDERS.search(l) and not RATE.search(l) and not re.search(rf"\b({'|'.join(ASSETS + FIATS)})\b", l)


def parse_text(text: str, asset: str, fiat: str, side: str) -> list[dict]:
    """Оголошення починається з ніка над рядком з ордерами. Усе до першого ніка (годинник, меню) відкидаємо."""
    lines = []
    for l in text.replace("\u00a0", " ").splitlines():
        l = re.sub(r"[ \t]+", " ", WAIT.sub(" ", l)).strip(" |·")
        l = re.sub(r"^(\w) (?=\1)", "", l, flags=re.I)                       # літера з аватарки: «A Alfa»
        m = GLUED.match(l)
        lines += [x for x in (m.groups() if m and _nickish(m.group(1)) else (l,)) if x]

    def block(a, z):
        return _block(lines[a:z], asset, fiat, side)

    starts, last = [], -1
    for i, l in enumerate(lines):
        if ORDERS.search(l) or re.match(LEVEL, l, re.I):
            nick = next((k for k in range(i - 1, max(last, i - 4), -1) if _nickish(lines[k])), None)
            if nick is not None or not starts or block(starts[-1], i)["price"] is not None:
                starts.append(i if nick is None else nick)
            last = i
    if not starts:                                                          # ордерів немає: новий блок після того, як попередній має ціну
        for i, l in enumerate(lines):
            if not starts or (_nickish(l) and block(starts[-1], i)["price"] is not None):
                starts.append(i)
    rows = [block(a, z) for a, z in zip(starts, starts[1:] + [len(lines)])]
    full = [r for r in rows if r["min_fiat"] is not None or r["available"] is not None]
    return [r for r in full or rows if r["price"] is not None]              # обрізане знизу оголошення без лімітів не беремо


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
    nick = next(filter(_nickish, b), "")
    return {"asset": asset, "fiat": _cash(t, fiat), "side": side, "price": price, "available": dec(av.group(1), group=True) if av else None,
            "min_fiat": dec(lim.group(1), group=True) if lim else None, "max_fiat": dec(lim.group(3), group=True) if lim else None,
            "payments": _pays(t), "nick": nick[:40], "orders": int(dec(orders.group(1) or orders.group(2), group=True) or 0) if orders else None,
            "rate": float(dec(rate.group(1))) if rate else None, "closed": bool(CLOSED.search(t))}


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


def guess(text: str) -> dict:
    """Монета, валюта й бік зі самого списку. Бік видно з кнопок: у списку продавців «Купити» трапляється частіше за «Продати»."""
    def top(names):
        n = {x: len(re.findall(rf"(?<![A-Z]){x}(?![A-Z])", text)) for x in names}
        best = max(n, key=n.get)
        return best if n[best] and list(n.values()).count(n[best]) == 1 else None
    coins = re.findall(r"\d[ \u00a0]*([A-Z][A-Z0-9]{1,11})(?![A-Za-z0-9])", text)                 # «2500 USDT»: монета стоїть після кількості
    buy, sell = (len(re.findall(rf"(?<!\w)(?:{w})(?!\w)", text, re.I)) for w in ("купівля|купити|buy|kup|kupno|купить|покупка", "продаж|продати|sell|sprzedaj|sprzedaż|продать|продажа"))
    return {"asset": top([c for c in ASSETS if c in coins]) if set(ASSETS) & set(coins) else None, "fiat": top(FIATS) or next((v for k, v in SIGN.items() if k in text), None),
            "side": "ask" if buy > sell else "bid" if sell > buy else None}


def parse(text: str, asset: str, fiat: str, side: str) -> list[dict]:
    if not text.strip():
        return []
    if re.fullmatch(r"(?:\s*https?://\S+)+\s*", text):
        raise ValueError("За посиланням програма оголошення не прочитає: біржа показує його лише після входу в акаунт. Скопіюй текст оголошення або зроби знімок списку")
    head = text.strip().splitlines()[0].lower()
    return parse_csv(text, asset, fiat, side) if re.search(r"\b(price|ціна)\b", head) and re.search(r"[,;]", head) else parse_text(text, asset, fiat, side)


def offer_id(venue, d) -> str:
    """Той самий автор, монета, валюта і бік → оновлення, а не дубль."""
    return "user:" + hashlib.sha1("|".join([venue.lower(), d["asset"], d["fiat"], d["side"], (d["nick"] or str(d["price"])).lower()]).encode()).hexdigest()[:16]
