import os
import tempfile
import time
from decimal import Decimal

import httpx
import pytest

os.environ["DESK_DATA"] = tempfile.mkdtemp(prefix="desk-test-")
for k in list(os.environ):
    if k.startswith(("BINANCE_", "BYBIT_", "TELEGRAM_", "ANTHROPIC_API", "CLAUDE_MODEL")):
        del os.environ[k]

from desk.core import Desk  # noqa: E402
from desk.db import DB  # noqa: E402


def no_net(req):
    raise AssertionError("тест пішов у мережу: " + str(req.url))


@pytest.fixture
def desk():
    d = Desk(DB(":memory:"), httpx.AsyncClient(transport=httpx.MockTransport(no_net)))
    d.spot = {"EURUSDT": Decimal("1.05"), "USDTUSD": Decimal("1"), "BTCUSDT": Decimal("50000"), "BTCEUR": Decimal("47600"), "ETHUSDT": Decimal("1700"), "BNBUSDT": Decimal("500"), "SOLUSDT": Decimal("60"), "XRPUSDT": Decimal("0.8")}
    d.spot_ts = d.fx_ts = time.time()
    d.rates = {"PLN": Decimal(1), "USD": Decimal("4.2"), "EUR": Decimal("4.4"), "UAH": Decimal("0.1")}
    d.fx_label = "НБП тест"
    d.vol = {"EUR": Decimal("0.1"), "BTC": Decimal("1.2")}
    for k in ("spot", "fx", "vol"):
        d.due[k] = time.time() + 3600
    d.set({"platform_ok": {"Binance": True}, "costs_confirmed": True, "costs": {"buy_fee_pct": 0, "sell_fee_pct": 0, "fx_pct": 0}})
    return d


def offer(side, price, nick, *, asset="USDT", fiat="PLN", available="10000", lo="100", hi="20000", orders=900, rate=99, payments=("BLIK",)):
    return {"asset": asset, "fiat": fiat, "side": side, "price": price, "available": available, "min_fiat": lo, "max_fiat": hi, "nick": nick, "orders": orders, "rate": rate, "payments": list(payments)}


def put(d, *offers, venue="Binance"):
    d.add_user_offers(venue, list(offers))
    d.recompute()
