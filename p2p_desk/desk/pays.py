"""Способи оплати: одна назва для людини, різні написання на біржах («Privat Bank», «Privatbank (card)»)."""
import re
from collections import Counter

ANY = "*"                       # у парі явно обрано «будь-який», навіть якщо в налаштуваннях є свій список
EU = "EUR GBP CZK RON HUF CHF SEK NOK DKK USD"
# назва, як пишуть біржі, як кажуть люди, де поширена
KNOWN = [
    ("BLIK", ["blik"], r"blik|блік|блик", "PLN"),
    ("Revolut", ["revolut"], r"revolut|револют", "PLN " + EU),
    ("Wise", ["wise"], r"\bwise\b|\bвайз", "PLN " + EU),
    ("ZEN", ["zen"], r"\bzen\b|\bзен\b", "PLN EUR"),
    ("PKO Bank", ["pko bank", "pko bank polski", "pko"], r"\bpko\b|\bпко\b", "PLN"),
    ("Santander", ["santander", "santander poland"], r"santander|сантандер", "PLN"),
    ("mBank", ["mbank"], r"\bm-?bank|\bмбанк", "PLN"),
    ("ING", ["ing", "ing bank"], r"\bing\b|\bінг\b|\bинг\b", "PLN"),
    ("Millennium", ["millenium", "millennium", "bank millennium"], r"mill?enn?ium|мілл?енн?іум|милл?енн?иум", "PLN"),
    ("Pekao", ["bank pekao", "pekao"], r"pekao|пекао", "PLN"),
    ("Alior Bank", ["alior bank", "alior"], r"alior|аліор|алиор", "PLN"),
    ("BNP Paribas", ["bnp paribas"], r"\bbnp\b|\bбнп\b", "PLN"),
    ("Monobank", ["monobank", "monobank (iban)"], r"\bmono|\bмоно", "UAH"),
    ("ПриватБанк", ["privat bank", "privatbank", "privatbank (card)", "privatbank (iban)", "приватбанк"], r"\bprivat|\bприват", "UAH"),
    ("PUMB", ["pumb", "пумб"], r"\bpumb|\bпумб", "UAH"),
    ("A-Bank", ["a-bank", "abank"], r"\ba-?bank|\b[аa]-?банк", "UAH"),
    ("Sense Bank", ["sense superapp", "sense bank"], r"\bsense\b|\bсенс[\s-]?банк", "UAH"),
    ("Raiffeisen", ["raiffeisenbank", "raiffeisen bank aval", "raiffeisen"], r"raif|райф", "UAH"),
    ("Ощадбанк", ["oschadbank", "ощадбанк"], r"oschad|\bощад", "UAH"),
    ("izibank", ["izibank"], r"izibank|ізібанк|изибанк", "UAH"),
    ("OTP Bank", ["otp bank"], r"\botp\b|\bотп\b", "UAH"),
    ("Ukrsibbank", ["ukrsibbank"], r"ukrsib|укрсиб", "UAH"),
    ("SEPA", ["sepa", "sepa instant"], r"\bsepa\b|\bсепа\b", "EUR PLN"),
    ("Банківський переказ", ["bank transfer", "przelew bankowy", "банківський переказ", "банковский перевод"], r"bank transfer|банк\w* переказ|банк\w* перевод", "PLN UAH " + EU),
    ("Баланс Bybit", ["balance"], r"баланс\w*\s+(?:bybit|байб[іи]т)|bybit balance", "PLN EUR"),
]
BALANCE = "Баланс Bybit"        # гроші лишаються на біржі. Bybit EU виводить лише євро, тож це не «будь-який» спосіб: лише коли людина обрала сама
NAME = {x: n for n, xs, _, _ in KNOWN for x in [n.lower(), *xs]}
ASK = r"через|оплат|\bvia\b|карт"                       # ZEN — ще й монета: банком вважаємо лише після цих слів


def key(p: str) -> str:
    p = str(p).strip()
    return NAME.get(p.lower(), p)


def clean(v) -> list[str]:
    return list(dict.fromkeys(key(p)[:40] for p in v if str(p).strip()))[:30]


def match(pays, offer: dict) -> list[str]:
    """Якими з обраних способів можна платити в цьому оголошенні. Нічого не обрано — підходять усі, що ведуть у банк."""
    return [p for p in offer["payments"] if (key(p) in pays if pays else key(p) != BALANCE)]


def fits(pays, offer: dict) -> bool:
    return bool(match(pays, offer)) or not (pays or offer["payments"])


def spell(pays) -> list[str]:
    """Усі написання обраних способів: сервер порівнює назви дослівно."""
    return [x for p in pays for x in (next((xs for n, xs, _, _ in KNOWN if n == p), None) or [p.lower()])]


def options(offers: list[dict], fiats) -> dict[str, list[str]]:
    """Що запропонувати на вибір: спершу те, що найчастіше трапляється в оголошеннях валюти."""
    n = {f: Counter() for f in fiats}
    for o in offers:
        if o["fiat"] in n:
            n[o["fiat"]].update({key(p) for p in o["payments"] if not p.startswith("Bybit #")})
    return {f: list(dict.fromkeys([p for p, _ in c.most_common(40)] + [k[0] for k in KNOWN if f in k[3].split()])) for f, c in n.items()}


def spoken(text: str) -> tuple[list[str] | None, str]:
    """Способи оплати з фрази і текст без них. None — про оплату не сказано, [] — «будь-яка»."""
    if m := re.search(r",?\s*оплата:\s*(.+)$", text, re.I):
        return clean(m.group(1).split(",")), text[:m.start()]
    if m := re.search(r",?\s*(?:будь-як\w*|любо[йая]\w*|any)\s+(?:оплат\w*|спос[оі]б\w*(?:\s+оплат\w*)?|банк\w*|payment\w*)|,?\s*оплата\s+(?:будь-яка|любая)", text, re.I):
        return [], text[:m.start()] + text[m.end():]
    res, asked = [], re.search(ASK, text, re.I)
    for n, _, rx, _ in KNOWN:
        if (m := re.search(rf"(?:{rx})\w*", text, re.I)) and (n != "ZEN" or asked and asked.start() < m.start()):
            res.append((m.start(), n))
            text = text[:m.start()] + " " * (m.end() - m.start()) + text[m.end():]
    return [n for _, n in sorted(res)] or None, text
