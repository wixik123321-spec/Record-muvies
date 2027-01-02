"""Ризики й антифрод. Кожна перевірка повертає {code, level, text}; critical = не рекомендуємо і не пускаємо далі."""
import time
from decimal import Decimal

from .config import EEA, EEA_LIMITS, RISK_ORDER, STABLE
from .money import dec, fg, fmt, fpct

# Наскільки легко платник може повернути платіж (евристика, не правило банку)
REVERSIBLE = {"paypal": "high", "skrill": "high", "card": "high", "картк": "high", "western union": "medium", "revolut": "medium", "wise": "medium", "advcash": "medium", "payeer": "medium"}


def worst(items) -> str:
    return max((i["level"] for i in items if i["level"] != "info"), key=RISK_ORDER.index, default="low")


def item(code, level, text):
    return {"code": code, "level": level, "text": text}


def counterparty(o: dict, s: dict, who: str) -> list[dict]:
    r = []
    n, rate = o.get("orders"), o.get("rate")
    if n is None and rate is None:
        r.append(item("cp_unknown", "medium", f"{who}: немає даних про ордери й рейтинг. Перевір профіль перед угодою"))
    if n is not None and n < s["min_orders"]:
        r.append(item("cp_new", "high" if n < 10 else "medium", f"{who}: лише {n} ордерів (твій мінімум {s['min_orders']})"))
    if rate is not None and rate < s["min_rate"]:
        r.append(item("cp_rate", "critical" if rate < 85 else "high", f"{who}: виконує {fg(rate)}% ордерів (твій мінімум {fg(s['min_rate'])}%)"))
    for p in o.get("payments") or []:
        lv = next((v for k, v in REVERSIBLE.items() if k in p.lower()), None)
        if lv and who == "Покупець":
            r.append(item("chargeback", lv, f"{p}: платник може оскаржити чи повернути платіж після того, як ти віддаси монету"))
            break
    return r


def price_sanity(o: dict, fair, who: str) -> list[dict]:
    """Занадто гарна ціна — типова ознака шахрайства або помилки у цифрах."""
    if not fair:
        return []
    dev = (dec(o["price"]) / fair - 1) * 100
    good = -dev if o["side"] == "ask" else dev
    if good > 10:
        return [item("too_good", "critical", f"{who}: ціна на {fpct(good)} вигідніша за ринок. Це помилка в цифрах або шахрайство")]
    if good > (3 if o.get("asset") in STABLE else 4):                      # доларова монета сама так не дешевшає
        return [item("too_good", "high", f"{who}: ціна на {fpct(good)} вигідніша за ринок. Підозріло, перевір оголошення")]
    return []


def platform(venues, asset, s: dict) -> list[dict]:
    r = []
    for name, why in EEA_LIMITS.items():
        if s["country"] in EEA and not s["platform_ok"].get(name) and any(name.lower() in (v or "").lower() for v in venues):
            r.append(item("platform_eea", "critical", f"{why}. Перевір, чи працює P2P у твоєму акаунті, і підтвердь це в «Безпека й API»"))
    if s["country"] in EEA and asset == "USDT":
        r.append(item("usdt_mica", "info", "USDT не має дозволу MiCA: ліцензовані біржі ЄС обмежують торгівлю ним"))
    return r


def volatility(asset, adverse) -> list[dict]:
    if asset in STABLE or adverse is None:
        return [] if asset in STABLE else [item("vol_unknown", "medium", "Немає даних про коливання ціни цієї монети")]
    if adverse >= 3:
        return [item("volatile", "high", f"За час угоди ціна може піти проти тебе на {fpct(adverse)}")]
    if adverse >= 1:
        return [item("volatile", "medium", f"За час угоди ціна може піти проти тебе на {fpct(adverse)}")]
    return []


def bank_moved(db, s: dict) -> Decimal:
    """Оборот угод через банк за 30 днів у базовій валюті."""
    return sum((abs(dec(r["amount"])) for r in db.q("SELECT amount FROM ledger WHERE ts>? AND trade_id IS NOT NULL AND currency=?", time.time() - 30 * 86400, s["base_fiat"])), Decimal(0))


def bank(moved: Decimal, s: dict, amount_base: Decimal) -> list[dict]:
    """Часті великі перекази незнайомим людям — головна причина запитань і блокувань від банку."""
    lim = dec(s["bank_month_limit"], Decimal(0))
    if lim and moved + amount_base > lim:
        return [item("bank_limit", "high", f"Оборот через банк за 30 днів перевищить твій орієнтир {fmt(lim, s['base_fiat'])}. Зростає ризик запитань або блокування рахунку")]
    return []


def payer_check(expected: str, actual: str) -> bool:
    """Ім'я платника має збігатися (порядок слів, регістр і дефіси не важливі)."""
    def norm(x): return sorted(x.casefold().replace("-", " ").replace(".", " ").split())
    return bool(norm(expected)) and norm(expected) == norm(actual)
