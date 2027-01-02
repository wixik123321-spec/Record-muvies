from decimal import Decimal as D

import pytest

from desk.money import calc, dec, fmt, out, price_for_profit

COSTS = {"buy_fee_pct": "0.2", "sell_fee_pct": "0.3", "bank_buy_fixed": 1, "bank_buy_pct": "0.1", "bank_sell_fixed": 2, "bank_sell_pct": "0.05", "fx_pct": "0.5", "other_fixed": 3}


@pytest.mark.parametrize("s,v", [("5 000,50", "5000.50"), ("5,000.50", "5000.50"), ("5.000,50", "5000.50"), ("4,215", "4.215"), ("0,001", "0.001"), ("-3", "-3"), ("1\u00a0000", "1000"), (4.1, "4.1")])
def test_dec(s, v): assert dec(s) == D(v)


@pytest.mark.parametrize("s", ["", None, "abc", "NaN", "Infinity", "1-2"])
def test_dec_rejects(s): assert dec(s) is None


def test_hand_calculation():
    """100 монет по 4, продаж по 4.5. Рахунок руками, без програми."""
    c = calc(100, 4, "4.5", COSTS)
    assert (c["buy_sum"], c["sell_sum"]) == (400, 450)
    assert c["costs"]["platform"] == D("0.8") + D("1.35")
    assert c["costs"]["bank"] == 1 + D("0.4") + 2 + D("0.225")
    assert c["costs_total"] == D("8.775")
    assert c["net"] == D("41.225") == c["gross"] - c["costs_total"]


@pytest.mark.parametrize("qty,bp,fx,cross,tr", [(1000, "4.1", 1, False, 0), ("0.01", 190000, 1, False, "0.0001"), (500, "4.15", "4.4", True, "1.5"), (3, 250, 1, False, 0)])
def test_break_even_and_target(qty, bp, fx, cross, tr):
    c = calc(qty, bp, 5, COSTS, fx, cross, tr)
    assert abs(calc(qty, bp, c["break_even"], COSTS, fx, cross, tr)["net"]) < D("1e-15")
    for p in (1, "2.5", -1):
        got = calc(qty, bp, price_for_profit(c, p), COSTS, fx, cross, tr)["net_pct"]
        assert abs(got - D(str(p))) < D("1e-15")


def test_all_lost_in_transfer():
    c = calc(1, 4, 5, {}, transfer=2)
    assert c["break_even"] is None and c["net"] == -4 and price_for_profit(c, 1) is None


@pytest.mark.parametrize("bad", [(0, 1, 1), (1, 0, 1), (-1, 1, 1)])
def test_calc_rejects(bad):
    with pytest.raises(ValueError):
        calc(*bad, {})


def test_format():
    assert fmt(D("5000"), "PLN") == "5 000,00 PLN" and fmt(D("4.215")) == "4,215" and fmt(D("-1234.5")) == "−1 234,50" and fmt(D("0.00001")) == "0,00001" and fmt(None) == "—"
    assert out({"a": [D("1.50"), D("1E+3"), D("0E-8")]}) == {"a": ["1.5", "1000", "0"]}
