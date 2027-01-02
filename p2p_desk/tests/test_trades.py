import time
from decimal import Decimal as D

import pytest
from conftest import offer, put

from desk.trades import CONFIRM, FLOW, LABEL, TradeError

ALL = {f: True for c in CONFIRM.values() for f, _ in c}


@pytest.fixture
def deal(desk):
    desk.adjust("PLN", 10000)
    put(desk, offer("ask", "4.10", "S"), offer("bid", "4.20", "B"))
    return desk, desk.trades.from_opp(desk.opps[0]["key"], "4100")


def go(d, t, *steps, **form):
    for s in steps:
        r = d.trades.move(t, s, {**ALL, **form})
    return r


def test_full_cycle_matches_money(deal):
    d, t = deal
    go(d, t, "awaiting", "buying", "paid")
    assert d.balance("PLN") == 5900 and d.portfolio()["total"] == 10000 and d.portfolio()["locked"] == 4100
    go(d, t, "received")
    assert d.balance("USDT") == 1000 and d.portfolio()["available"] == 5900
    go(d, t, "ready", "selling", "verifying", buyer_name="Jan Test")
    r = go(d, t, "completed", payer_name="TEST JAN", amount="4200")
    assert D(r["net"]) == 100 and d.balance("PLN") == 10100 and d.balance("USDT") == 0 and d.portfolio()["realized"] == 100 and d.portfolio()["locked"] == 0


@pytest.mark.parametrize("step", ["buying", "paid", "received", "selling", "verifying", "completed"])
def test_every_step_needs_confirmation(deal, step):
    d, t = deal
    path = ["awaiting", "buying", "paid", "received", "ready", "selling", "verifying", "completed"]
    go(d, t, *path[:path.index(step)], buyer_name="A B")
    for f, _ in CONFIRM[step]:
        with pytest.raises(TradeError) as e:
            d.trades.move(t, step, {**ALL, f: False, "payer_name": "A B", "amount": "4200"})
        assert e.value.field == f
        with pytest.raises(TradeError):
            d.trades.move(t, step, {**ALL, f: "yes", "payer_name": "A B", "amount": "4200"})     # лише справжнє true


def test_cannot_skip_steps(deal):
    d, t = deal
    for to in set(LABEL) - set(FLOW["found"]):
        with pytest.raises(TradeError):
            go(d, t, to)


def test_third_party_short_and_missing_payment(deal):
    d, t = deal
    go(d, t, "awaiting", "buying", "paid", "received", "ready", "selling", "verifying", buyer_name="Jan Test")
    for form, field in (({"payer_name": "Other Man", "amount": "4200"}, "payer_name"), ({"payer_name": "Jan Test", "amount": "4100"}, "amount"), ({"payer_name": "Jan Test"}, "amount"), ({"amount": "4200"}, "payer_name")):
        with pytest.raises(TradeError) as e:
            go(d, t, "completed", **form)
        assert e.value.field == field
    assert d.trades.get(t)["status"] == "verifying" and d.balance("USDT") == 1000


def test_loss_is_blocked_before_and_confirmed_after(deal):
    d, t = deal
    go(d, t, "awaiting")
    with pytest.raises(TradeError, match="збиткова"):
        go(d, t, "buying", buy_price="4.30")
    go(d, t, "buying", "paid", "received", "ready")
    with pytest.raises(TradeError) as e:
        go(d, t, "selling", sell_price="4.00")
    assert e.value.field == "accept_loss"
    assert go(d, t, "selling", sell_price="4.00", accept_loss=True)["status"] == "selling"


def test_critical_risk_blocks_purchase(deal):
    d, t = deal
    go(d, t, "awaiting")
    d.set({"platform_ok": {"Binance": False}})
    with pytest.raises(TradeError, match="Критичний ризик"):
        go(d, t, "buying")


def test_market_turn_warns_at_once(deal):
    d, t = deal
    go(d, t, "awaiting", "buying", "paid", "received")
    put(d, offer("bid", "4.05", "B"))
    ev = d.trades.get(t)["data"]["eval"]
    assert ev["state"] == "loss" and D(ev["net"]) == -50
    n = d.db.one("SELECT * FROM notifications WHERE kind='risk' ORDER BY id DESC")
    assert "збиток" in n["title"] and any(s["key"] == f"trade:{t}" and s["type"] == "HIGH RISK" for s in d.signals)
    put(d, offer("bid", "4.30", "B"))
    assert any(s["type"] == "EXIT TRADE" for s in d.signals)
    d.db.x("UPDATE offers SET fetched=?", time.time() - 5000)
    d._offers = None
    d.recompute()
    assert d.trades.get(t)["data"]["eval"]["state"] == "nodata"


def test_less_coins_received(deal):
    d, t = deal
    go(d, t, "awaiting", "buying", "paid")
    with pytest.raises(TradeError) as e:
        go(d, t, "received", qty="900")
    assert e.value.field == "note"
    r = go(d, t, "received", qty="900", note="біржа утримала")
    assert d.trades.calc(r)["buy_sum"].quantize(D("0.01")) == 4100 and d.balance("USDT") == 900


@pytest.mark.parametrize("stage,refund,net", [("paid", "4100", 0), ("paid", "0", -4100), ("received", "4000", -100)])
def test_dispute_refund(deal, stage, refund, net):
    d, t = deal
    go(d, t, "awaiting", "buying", "paid", *(["received"] if stage == "received" else []))
    with pytest.raises(TradeError):
        go(d, t, "disputed")
    go(d, t, "disputed", note="не відпускає")
    assert d.portfolio()["total"] == (10000 if stage == "paid" else 5900 + 4200)
    with pytest.raises(TradeError):
        go(d, t, "cancelled")
    with pytest.raises(TradeError):
        go(d, t, "cancelled", refund="5000")
    r = go(d, t, "cancelled", refund=refund)
    assert D(r["net"]) == net and d.balance("PLN") == 5900 + D(refund) and (d.balance("USDT") or 0) == 0


def test_dispute_resume(deal):
    d, t = deal
    go(d, t, "awaiting", "buying", "paid")
    go(d, t, "disputed", note="x")
    assert go(d, t, "resume")["status"] == "paid"


def test_amounts_and_duplicates(desk):
    put(desk, offer("ask", "4.10", "S", lo="500"), offer("bid", "4.20", "B"))
    k = desk.opps[0]["key"]
    for amt in ("99999", "100", "-5", "0.0"):
        with pytest.raises(TradeError):
            desk.trades.from_opp(k, amt)
    desk.trades.from_opp(k)
    with pytest.raises(TradeError, match="вже є"):
        desk.trades.from_opp(k)
    with pytest.raises(TradeError, match="неактуальна"):
        desk.trades.from_opp("nope")


def test_analysis_mode_creates_nothing(desk):
    desk.set({"mode": "analysis"})
    put(desk, offer("ask", "4.10", "S"), offer("bid", "4.20", "B"))
    with pytest.raises(TradeError, match="Аналіз"):
        desk.trades.from_opp(desk.opps[0]["key"])


def test_failed_step_changes_nothing(deal, monkeypatch):
    d, t = deal
    go(d, t, "awaiting", "buying")
    monkeypatch.setattr(d.trades, "_event", lambda *a: 1 / 0)
    with pytest.raises(ZeroDivisionError):
        go(d, t, "paid")
    assert d.trades.get(t)["status"] == "buying" and d.balance("PLN") == 10000


def test_every_status_has_guidance(deal):
    d, t = deal
    for s in LABEL:
        d.db.update("trades", t, status=s, net="0")
        a = d.trades.view(d.trades.get(t))["advice"]
        assert a["done"] and a["now"] and a["exit"] and a["market"] and a["next"]


# ---- клієнти
def clients(d, verified=True):
    kyc = {k: verified for k in ("identity", "account_owner", "funds_source", "sanctions", "agreement")}
    ids = [d.db.insert("clients", name=n, payer_name=n + " Test", kyc=kyc, blocked=0, created=1) for n in ("Ola", "Petro")]
    d.clients.add_request(ids[0], "sell", "USDT", "PLN", "500", "4.05")
    d.clients.add_request(ids[1], "buy", "USDT", "PLN", "300", "4.20")
    return ids


def test_match_and_margin(desk):
    clients(desk)
    (m,) = desk.clients.matches()
    assert m["calc"]["net"] == 45 and m["left_seller"] == 200 and m["risk"] == "critical"      # без правової підстави
    t = desk.clients.start(m["key"])
    go(desk, t, "awaiting")
    with pytest.raises(TradeError, match="CASP"):
        go(desk, t, "buying")
    desk.set({"c2c_legal": "тестова підстава"})
    assert desk.clients.requests("open") == []
    go(desk, t, "buying", "paid", "received", "ready", "selling", "verifying")
    with pytest.raises(TradeError):
        go(desk, t, "completed", payer_name="Ola Test", amount="1260")
    assert D(go(desk, t, "completed", payer_name="Petro Test", amount="1260")["net"]) == 45
    (left,) = desk.clients.requests("open")
    assert D(left["qty"]) == 200 and left["side"] == "sell"


def test_unverified_client_blocks(desk):
    desk.set({"c2c_legal": "тестова підстава"})
    clients(desk, verified=False)
    m = desk.clients.matches()[0]
    assert m["risk"] == "critical"
    t = desk.clients.start(m["key"])
    go(desk, t, "awaiting")
    with pytest.raises(TradeError, match="не перевірено"):
        go(desk, t, "buying")
    go(desk, t, "cancelled")
    assert len(desk.clients.requests("open")) == 2
