"""Жива перевірка публічних джерел: pytest -m live"""
import asyncio

import pytest

from desk.core import Desk
from desk.db import DB


@pytest.mark.live
def test_public_feeds():
    async def go():
        d = Desk(DB(":memory:"))
        await d.refresh()
        for q in ("PLN", "EUR", "USD", "UAH"):
            for a in ("USDT", "BTC", "ETH", "BNB", "SOL", "XRP"):
                assert d.fair(a, q) > 0, (a, q)
        assert 2 < d.fair("USDT", "PLN") < 8 and abs(d.fair("BTC", "EUR") * d.fx("EUR", "PLN") / d.fair("BTC", "PLN") - 1) < 0.03 and d.adverse("BTC") > 0
        d.nbp.pause_until = 9e12
        await d.load_fx()
        assert d.fx_label.startswith("ЄЦБ") and 2 < d.fx("USD", "PLN") < 8
        await d.http.aclose()
    asyncio.run(go())
