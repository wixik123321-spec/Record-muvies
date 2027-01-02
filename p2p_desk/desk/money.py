"""Гроші: тільки Decimal. Калькулятор чистого прибутку і ціни беззбитковості."""
import re
from decimal import ROUND_HALF_UP, Decimal, InvalidOperation

ZERO, HUNDRED = Decimal(0), Decimal(100)


def dec(x, default=None, group=False) -> Decimal | None:
    """5 000,50 · 5,000.50 · '4.21' → Decimal. Сміття, NaN і нескінченність → default.

    Одна кома («4,215») — це дріб. group=True: «20,000» читаємо як двадцять тисяч (ліміти в скопійованому тексті).
    """
    if x is None or x == "":
        return default
    if isinstance(x, Decimal):
        return x if x.is_finite() else default
    s = re.sub(r"[\s\u00a0\u202f']", "", str(x))
    if "," in s and "." in s:
        s = s.replace(",", "") if s.rfind(".") > s.rfind(",") else s.replace(".", "").replace(",", ".")
    elif s.count(",") == 1:
        a, b = s.split(",")
        s = a + b if group and len(b) == 3 and a not in ("0", "") else a + "." + b
    elif s.count(",") > 1:
        s = s.replace(",", "")
    try:
        v = Decimal(s)
        return v if v.is_finite() else default
    except InvalidOperation:
        return default


def q2(x: Decimal) -> Decimal:
    return x.quantize(Decimal("0.01"), ROUND_HALF_UP)


def fmt(x, unit="") -> str:
    if x is None:
        return "—"
    x = Decimal(str(x))
    s = f"{x:,.2f}" if abs(x) >= 100 or x == x.to_integral() else f"{x:,.4f}".rstrip("0").rstrip(".") if abs(x) >= Decimal("0.01") else f"{x:.8f}".rstrip("0").rstrip(".")
    if "." in s and len(s.split(".")[1]) == 1:
        s += "0"
    return (s.replace(",", " ").replace(".", ",").replace("-", "−") + (" " + unit if unit else "")).strip()


def fpct(x) -> str:
    return f"{x:.2f}%".replace(".", ",").replace("-", "−")


def calc(qty, buy_price, sell_price, costs: dict, fx=Decimal(1), cross=False, transfer=ZERO) -> dict:
    """Чистий прибуток = сума продажу − сума купівлі − усі комісії. Усе у валюті купівлі.

    fx: скільки валюти купівлі дають за 1 одиницю валюти продажу. transfer: комісія мережі, у монетах.
    """
    qty, bp, sp, fx, transfer = (dec(v, ZERO) for v in (qty, buy_price, sell_price, fx, transfer))
    c = {k: dec(costs.get(k), ZERO) for k in ("buy_fee_pct", "sell_fee_pct", "bank_buy_fixed", "bank_buy_pct", "bank_sell_fixed", "bank_sell_pct", "fx_pct", "other_fixed")}
    if qty <= 0 or bp <= 0 or fx <= 0:
        raise ValueError("кількість, ціна і курс мають бути більші за нуль")
    sold = max(qty - transfer, ZERO)
    buy_sum = qty * bp
    sale_full, sale = qty * sp * fx, sold * sp * fx
    parts = {
        "platform": buy_sum * c["buy_fee_pct"] / 100 + sale * c["sell_fee_pct"] / 100,
        "bank": c["bank_buy_fixed"] + buy_sum * c["bank_buy_pct"] / 100 + c["bank_sell_fixed"] * fx + sale * c["bank_sell_pct"] / 100,
        "conversion": sale * c["fx_pct"] / 100 if cross else ZERO,
        "network": sale_full - sale,
        "other": c["other_fixed"],
    }
    total_cost = sum(parts.values())
    gross = sale_full - buy_sum
    net = gross - total_cost
    upfront = buy_sum * (1 + (c["buy_fee_pct"] + c["bank_buy_pct"]) / 100) + c["bank_buy_fixed"] + c["other_fixed"]
    keep = 1 - (c["sell_fee_pct"] + c["bank_sell_pct"] + (c["fx_pct"] if cross else ZERO)) / 100
    be = (upfront + c["bank_sell_fixed"] * fx) / (sold * fx * keep) if sold > 0 and keep > 0 else None
    return {"qty": qty, "sold_qty": sold, "buy_price": bp, "sell_price": sp, "fx": fx, "buy_sum": buy_sum, "invest": upfront, "sell_sum": sale_full,
            "sell_sum_local": sold * sp, "costs": parts, "costs_total": total_cost, "gross": gross, "net": net, "keep": keep,
            "net_pct": net / upfront * 100, "break_even": be}


def price_for_profit(c: dict, pct) -> Decimal | None:
    """Ціна продажу, яка дає pct % чистими від вкладеного."""
    return None if c["break_even"] is None else c["break_even"] + c["invest"] * dec(pct) / 100 / (c["sold_qty"] * c["fx"] * c["keep"])


def fg(x) -> str:
    return format(float(x), "g").replace(".", ",")


def out(v):
    """Decimal → рядок для JSON, рекурсивно."""
    if isinstance(v, Decimal):
        return format(round(v, 10).normalize() + 0, "f")
    if isinstance(v, dict):
        return {k: out(x) for k, x in v.items()}
    if isinstance(v, (list, tuple)):
        return [out(x) for x in v]
    return v
