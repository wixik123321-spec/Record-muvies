import time
from decimal import Decimal as D

import pytest
from conftest import offer, put

from desk.arbitrage import fill_book
from desk.risk import payer_check


def test_finds_best_pair(desk):
    put(desk, offer("ask", "4.10", "S1"), offer("ask", "4.15", "S2"), offer("bid", "4.20", "B1"), offer("bid", "4.18", "B2"))
    o = desk.opps[0]
    assert (o["ask"]["nick"], o["bid"]["nick"], o["ok"]) == ("S1", "B1", True)
    assert round(o["calc"]["net"], 2) == D("121.95") and desk.advise()["kind"] == "opp"


@pytest.mark.parametrize("a,b,amount,why", [({"hi": "1000"}, {}, 1000, "ліміт продавця"), ({"available": "100"}, {}, 410, "у продавця"), ({}, {"hi": "840"}, 820, "ліміт покупця"), ({}, {"available": "50"}, 205, "покупцеві"), ({}, {}, 5000, "твій ліміт")])
def test_partial_fill(desk, a, b, amount, why):
    """Прибуток рахується лише з обсягу, який справді можна провести."""
    put(desk, offer("ask", "4.10", "S", **a), offer("bid", "4.20", "B", **b))
    o = desk.opps[0]
    assert abs(o["calc"]["buy_sum"] - amount) < D("0.001") and why in o["limited_by"]


def test_limits_do_not_meet(desk):
    put(desk, offer("ask", "4.10", "S", hi="500"), offer("bid", "4.20", "B", lo="2000"))
    assert desk.opps == []


def test_fees_kill_fake_profit(desk):
    desk.set({"costs": {"buy_fee_pct": 1, "sell_fee_pct": 1, "bank_buy_fixed": 30}})
    put(desk, offer("ask", "4.10", "S"), offer("bid", "4.20", "B"))
    assert desk.opps == [] and desk.market[0]["pair"]["calc"]["net"] < 0 and desk.advise()["kind"] == "wait"


def test_stale_offers_vanish(desk):
    put(desk, offer("ask", "4.10", "S"), offer("bid", "4.20", "B"))
    assert desk.signals
    desk.db.x("UPDATE offers SET fetched=?", time.time() - 1000)
    desk._offers = None
    desk.recompute()
    assert desk.opps == [] and desk.signals == [] and desk.advise()["kind"] == "nodata"


def test_cross_currency_and_network_fee(desk):
    desk.set({"transfer_fee": {"USDT": 2}})
    desk.add_user_offers("Bybit", [offer("bid", "0.98", "E", fiat="EUR")])
    put(desk, offer("ask", "4.10", "S"))
    o = next(o for o in desk.opps if o["sell_fiat"] == "EUR")
    q = o["calc"]["qty"]
    assert o["calc"]["net"] == (q - 2) * D("0.98") * D("4.4") - q * D("4.10") and any(r["code"] == "fx" for r in o["risks"])


@pytest.mark.parametrize("bad,code,level", [({"rate": 70}, "cp_rate", "critical"), ({"orders": 3}, "cp_new", "high"), ({"orders": None, "rate": None}, "cp_unknown", "medium")])
def test_counterparty_risk(desk, bad, code, level):
    put(desk, offer("ask", "4.10", "S"), offer("bid", "4.20", "B", **bad))
    o = desk.opps[0]
    assert next(r for r in o["risks"] if r["code"] == code)["level"] == level
    assert o["ok"] == (level == "medium")


def test_too_good_price_is_critical(desk):
    put(desk, offer("ask", "3.50", "Scam"), offer("bid", "4.20", "B"))
    assert desk.opps[0]["risk"] == "critical" and desk.advise()["kind"] == "wait"
    assert all(s["type"] in ("HIGH RISK", "HOLD") for s in desk.signals)


def test_cheap_dollar_coin_is_suspicious(desk):
    fair = desk.fair("USDT", "PLN")
    put(desk, offer("ask", str(round(fair * D("0.965"), 4)), "Cheap"), offer("bid", str(fair), "B"))
    assert desk.opps[0]["risk"] == "high" and not desk.opps[0]["ok"] and desk.advise()["kind"] == "wait"
    s = next(s for s in desk.signals if s["key"] == "px:ask:USDT:PLN")
    assert s["type"] == "HIGH RISK" and s["reason"].count("3,5") == 2               # той самий відсоток у поясненні та в ризику


def test_eea_gate(desk):
    desk.set({"platform_ok": {"Binance": False}})
    put(desk, offer("ask", "4.10", "S"), offer("bid", "4.20", "B"))
    assert desk.opps[0]["risk"] == "critical" and desk.banner()
    desk.set({"country": "UA"})
    desk.recompute()
    assert desk.opps[0]["risk"] != "critical" and not desk.banner()


@pytest.mark.parametrize("venue", ["Bybit", "bybit", "Bybit EU"])
def test_eea_gate_bybit(desk, venue):
    desk.add_user_offers(venue, [offer("ask", "4.10", "S"), offer("bid", "4.20", "B")])
    desk.recompute()
    assert desk.opps[0]["risk"] == "critical" and "bybit.eu" in str(desk.opps[0]["risks"]) and not desk.banner()
    desk.set({"platform_ok": {"Bybit": True}})
    desk.recompute()
    assert desk.opps[0]["risk"] != "critical"


def test_same_person_is_not_a_pair(desk):
    put(desk, offer("ask", "4.10", "X"), offer("bid", "4.20", "x"))
    assert desk.opps == []


def test_payment_filter(desk):
    desk.set({"payments": ["SEPA"]})
    put(desk, offer("ask", "4.10", "S"), offer("bid", "4.20", "B"))
    assert desk.opps == []


def test_signal_fields(desk):
    put(desk, offer("ask", "4.08", "S"), offer("bid", "4.20", "B"))          # на 2,9% нижче орієнтира 4,2; від 3% це вже підозріло
    s = next(s for s in desk.signals if s["type"] == "ARBITRAGE OPPORTUNITY")
    assert all(s[k] is not None for k in ("asset", "fiat", "price", "buy", "sell", "size", "net", "net_pct", "risk", "confidence", "reason", "ts", "valid_until")) and s["valid_until"] > s["ts"]
    assert any(s["type"] == "STRONG BUY" for s in desk.signals)
    ts = s["ts"]
    desk.recompute()
    assert next(x for x in desk.signals if x["key"] == s["key"])["ts"] == ts


def test_no_reference_no_price_signal(desk):
    put(desk, offer("ask", "4.10", "S"))
    desk.spot_ts = 0
    desk.recompute()
    assert desk.signals == []


def test_book_fill():
    b = [offer("ask", "4.10", "a", available="100"), offer("ask", "4.20", "b", hi="300"), offer("ask", "4.00", "c", lo="9000")]
    r = fill_book([{**o, "id": o["nick"]} for o in b], 1000)
    assert r["spent"] == 710 and r["missing"] == 290 and [u["id"] for u in r["used"]] == ["a", "b"]


@pytest.mark.parametrize("a,b,ok", [("Marek Kowalski", "KOWALSKI MAREK", True), ("Anna Nowak-Lis", "Anna Nowak Lis", True), ("Marek Kowalski", "Jan Kowalski", False), ("", "", False), ("Marek", "Marek Kowalski", False)])
def test_payer(a, b, ok): assert payer_check(a, b) is ok


def test_settings_validation(desk):
    for bad in ({"min_profit": "x"}, {"mode": "robot"}, {"min_amount": 9e6}, {"costs": {"buy_fee_pct": -1}}, {"nope": 1}, {"min_profit": float("nan")}, {"country": "poland"}):
        with pytest.raises(ValueError):
            desk.set(bad)
    desk.set({"costs": {"bank_buy_pct": 1}})
    assert desk.s["costs"]["bank_buy_pct"] == 1 and desk.s["costs"]["buy_fee_pct"] == 0


def test_notifications_do_not_spam(desk):
    put(desk, offer("ask", "4.10", "S"), offer("bid", "4.20", "B"))
    desk.recompute()
    desk.recompute()
    assert len(desk.db.q("SELECT * FROM notifications WHERE kind='opportunity'")) == 1


def test_trap_price_never_draws_profit(desk):
    """Пастка видна в списку й у ризиках, але не в найкращих цінах і спредах, і не ховає справжньої пари."""
    put(desk, offer("ask", "3.50", "trap"), offer("ask", "4.10", "seller"), offer("bid", "4.19", "buyer"))
    row = next(m for m in desk.market if (m["asset"], m["fiat"]) == ("USDT", "PLN"))
    assert row["ask"]["nick"] == "seller" and row["pair"]["ask"]["nick"] == "seller" and row["ask_n"] == 2 and row["pair"]["calc"]["net_pct"] < 3
    risks = {o["ask"]["nick"]: o["risk"] for o in desk.opps}
    assert risks["trap"] == "critical" and risks["seller"] != "critical" and desk.opps[0]["ask"]["nick"] == "seller"
