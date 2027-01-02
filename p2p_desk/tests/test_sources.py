import asyncio
import hashlib
import hmac
import json
import time
from decimal import Decimal as D
from urllib.parse import parse_qs

import httpx
import pytest

from desk.sources.base import SourceError
from desk.sources.paste import guess, parse


def net(desk, fn): desk.http = httpx.AsyncClient(transport=httpx.MockTransport(fn))
def run(c): return asyncio.run(c)


EN = "CryptoKing\n1254 orders  99.20% completion\nzł 4.215\nAvailable 5,230.55 USDT\nLimit 500.00 - 20,000.00 PLN\nBLIK\nBank Transfer\nBuy USDT\nkantor24\n6400 orders | 97.5%\n4,23\nPLN\nAvailable\n1,000.00 USDT\nLimits\nzł100.00 - zł4,000.00\nRevolut\nBuy"
UA = "Оксана_UA\nордерів 300 | 99,1 % виконання\n41,85 UAH\nДоступно 12 500,00 USDT\nЛіміт 1 000,00 – 50 000,00 UAH\nMonobank\nПриватБанк\nКупити USDT"


def test_paste_english():
    a, b = parse(EN, "USDT", "PLN", "ask")
    assert (a["nick"], a["price"], a["available"], a["min_fiat"], a["max_fiat"], a["orders"], a["rate"], a["payments"]) == ("CryptoKing", D("4.215"), D("5230.55"), 500, 20000, 1254, 99.2, ["BLIK", "Bank Transfer"])
    # цифри в кінці ніка не склеюються з кількістю ордерів у наступному рядку
    assert (b["nick"], b["price"], b["orders"], b["min_fiat"], b["max_fiat"]) == ("kantor24", D("4.23"), 6400, 100, 4000)


def test_paste_ukrainian():
    (o,) = parse(UA, "USDT", "UAH", "ask")
    assert (o["price"], o["available"], o["min_fiat"], o["max_fiat"], o["orders"], o["rate"]) == (D("41.85"), 12500, 1000, 50000, 300, 99.1)


@pytest.mark.parametrize("wait", ["15 min", "15 Min(s)", "15 хв", "| 15 минут", "Payment time 15 minutes"])
def test_paste_bybit_payment_time_is_not_price(wait):
    text = f"KryptoJan\n1254 Order(s) | 99%\n{wait}\n4.115 PLN\n5,230.5500 USDT\n500.00 ~ 20,000.00 PLN\nBLIK\nBuy USDT\nAnna\n870 Order(s) | 97%\n{wait}\n4.13 PLN\n1,000.0000 USDT\n100 ~ 4,000 PLN\nRevolut\nBuy USDT"
    a, b = parse(text, "USDT", "PLN", "ask")
    assert (a["nick"], a["price"], a["available"], a["min_fiat"], a["max_fiat"], a["orders"], a["rate"]) == ("KryptoJan", D("4.115"), D("5230.55"), 500, 20000, 1254, 99)
    assert (b["nick"], b["price"], b["max_fiat"], b["payments"]) == ("Anna", D("4.13"), 4000, ["Revolut"])


SCREEN = """10:15
LTE 77
Express P2P Блокова то
PLN
Купівля Продаж
DOGS
USDT
Сума
Всі способи оплати
A ALFAUSER
31 Ордери (100%)
zł 3,95
Ліміти транзакцій 10,00 - 12,50 PLN
Кількість 4 USDT
Cash Deposit to B... ING Santander Poland
Bank Transfer PKO Bank
ineligible
BetaCoin
305 Ордери (100%)
7хв
zł 4,05
Ліміти транзакцій 250,00 - 6000,00 PLN
Кількість 2400 USDT
Bank Pekao Santander Poland Millenium
Bank Transfer PKO Bank
Купівля
GammaGamma777
Рів. 4 (98%)
2хв Швидке відправлення
zł 4,14
Ліміти транзакцій 600,00 - 600,00 PLN
Кількість 911,2345 USDT
Bank Transfer PKO Bank
ineligible
Delta24
170 Ордери (100%)
P2P
Orders
Ads
Чат
Profile"""


@pytest.mark.parametrize("text", [SCREEN, SCREEN.replace("zł ", "zł\n").replace("транзакцій ", "транзакцій\n").replace("Кількість ", "Кількість\n").replace("Poland ", "Poland\n"),
                                  SCREEN.replace("\n31 Орд", " 31 Орд").replace("\n305 Орд", " 305 Орд").replace("\nРів.", " Рів."), SCREEN + "\n" + SCREEN.replace("10:15", "10:16")])
def test_paste_bybit_screen(text):
    a, b, c = parse(text, "USDT", "PLN", "ask")[:3]
    assert [(o["nick"], o["price"], o["available"], o["min_fiat"], o["max_fiat"], o["orders"], o["rate"], o["closed"]) for o in (a, b, c)] == [
        ("ALFAUSER", D("3.95"), 4, 10, D("12.5"), 31, 100, True), ("BetaCoin", D("4.05"), 2400, 250, 6000, 305, 100, False), ("GammaGamma777", D("4.14"), D("911.2345"), 600, 600, None, 98, True)]
    assert {"Santander", "Pekao", "Millenium", "PKO Bank", "Bank Transfer"} <= set(b["payments"])
    assert len(parse(text, "USDT", "PLN", "ask")) in (3, 6)          # обрізане знизу й рядки меню не стають оголошеннями


def test_paste_csv_and_garbage():
    a, b = parse("side;price;min;max;nick;payments\nпокупець;4,31;100;5000;Petro;BLIK|Revolut\nпродавець;4,29;;;;", "USDT", "PLN", "ask")
    assert (a["side"], a["price"], a["payments"]) == ("bid", D("4.31"), ["BLIK", "Revolut"]) and b["side"] == "ask"
    assert parse("", "USDT", "PLN", "ask") == [] and parse("просто текст без цін", "USDT", "PLN", "ask") == []


def test_spot_drops_dead_pairs(desk):
    net(desk, lambda r: httpx.Response(200, json=[{"symbol": "BTCUSDT", "bidPrice": "99", "askPrice": "101"}, {"symbol": "BTCPLN", "bidPrice": "0.00", "askPrice": "0.00"}, {"symbol": "ODDUSDT", "bidPrice": "1", "askPrice": "9"}]))
    assert run(desk.binance.prices()) == {"BTCUSDT": 100}


def test_stale_prices_give_nothing(desk):
    assert desk.fair("BTC", "PLN") == 210000 and desk.fair("USDT", "PLN") == D("4.2")
    desk.spot_ts = time.time() - 200
    assert desk.fair("BTC", "PLN") is None
    desk.fx_ts = time.time() - 6 * 86400
    assert desk.fx("EUR", "PLN") is None and desk.fx("PLN", "PLN") == 1


@pytest.mark.parametrize("code,words", [(429, "ліміт"), (418, "ліміт"), (403, "відхилено"), (500, "HTTP 500")])
def test_errors_pause_requests(desk, code, words):
    calls = []
    net(desk, lambda r: calls.append(1) or httpx.Response(code, headers={"Retry-After": "7"}))
    with pytest.raises(SourceError, match=words):
        run(desk.binance.prices())
    with pytest.raises(SourceError, match="пауза"):
        run(desk.binance.prices())
    assert len(calls) == 1 and desk.binance.status()["status"] == "error"


def test_fx_fallback(desk):
    def h(r):
        return httpx.Response(503) if "nbp" in r.url.host else httpx.Response(200, json={"date": "2026-12-31", "rates": {"PLN": 4.4, "USD": 1.1}})
    net(desk, h); desk.rates = {}
    run(desk.load_fx())
    assert desk.fx_label.startswith("ЄЦБ") and round(desk.fx("USD", "PLN"), 6) == 4 and desk.fx("EUR", "PLN") == D("4.4")


def test_binance_signature_and_windows(desk):
    desk.vault.set("BINANCE_API_KEY", "k" * 20)
    desk.vault.set("BINANCE_API_SECRET", "s" * 20)
    seen = []

    def h(r):
        raw, sig = r.url.query.decode().rsplit("&signature=", 1)
        assert sig == hmac.new(b"s" * 20, raw.encode(), hashlib.sha256).hexdigest() and r.headers["X-MBX-APIKEY"] == "k" * 20
        q = {k: v[0] for k, v in parse_qs(raw).items()}
        seen.append((int(q["startTimestamp"]), int(q["endTimestamp"])))
        return httpx.Response(200, json={"data": [{"orderNumber": str(len(seen)), "createTime": 1, "tradeType": "BUY", "asset": "USDT", "fiat": "PLN", "amount": "1", "unitPrice": "4", "totalPrice": "4", "orderStatus": "COMPLETED"}]})
    net(desk, h)
    assert run(desk.sync_orders(70)) == 3
    assert all(b - a <= 30 * 86400_000 for a, b in seen) and seen[0][0] > seen[1][1]
    assert len(desk.db.q("SELECT * FROM imported")) == 3


def bybit(desk, flip):
    desk.vault.set("BYBIT_API_KEY", "key")
    desk.vault.set("BYBIT_API_SECRET", "sec")

    def h(r):
        b, hd = json.loads(r.content), r.headers
        assert r.url.path == "/v5/p2p/item/online" and hd["X-BAPI-SIGN"] == hmac.new(b"sec", (hd["X-BAPI-TIMESTAMP"] + "key5000").encode() + r.content, hashlib.sha256).hexdigest()
        high = (b["side"] == "1") != flip
        return httpx.Response(200, json={"ret_code": 0, "result": {"items": [{"id": b["side"] + str(i), "side": int(b["side"]), "price": str(4.25 + i / 100 if high else 4.15 - i / 100), "lastQuantity": "100", "minAmount": "10", "maxAmount": "400", "payments": ["14"], "recentOrderNum": 70, "recentExecuteRate": 98, "nickName": "n"} for i in range(3)]}})
    net(desk, h)
    return run(desk.bybit.offers("USDT", "PLN"))


@pytest.mark.parametrize("flip", [False, True])
def test_bybit_never_invents_profit(desk, flip):
    """Як би біржа не позначала бік, продавці мають бути дорожчі за покупців."""
    os = bybit(desk, flip)
    assert min(o.price for o in os if o.side == "ask") > max(o.price for o in os if o.side == "bid") and len(os) == 6


def test_inactive_without_keys(desk):
    st = {s.id: s.status()["status"] for s in desk.sources}
    assert st["bybit_p2p"] == st["binance_account"] == st["telegram"] == "inactive" and st["binance_p2p"] == "unavailable"


def test_telegram(desk):
    desk.vault.set("TELEGRAM_BOT_TOKEN", "123:SECRETTOKEN")
    desk.vault.set("TELEGRAM_CHAT_ID", "42")
    got = []
    net(desk, lambda r: got.append(json.loads(r.content)) or httpx.Response(200, json={"ok": True}))
    run(desk.telegram.send("привіт"))
    assert got == [{"chat_id": "42", "text": "привіт"}]
    net(desk, lambda r: httpx.Response(401))
    with pytest.raises(SourceError) as e:
        run(desk.telegram.send("x"))
    assert "SECRET" not in str(e.value)


def test_guess_side_coin_and_fiat():
    assert guess(SCREEN) == {"asset": "USDT", "fiat": "PLN", "side": "ask"}
    assert guess(SCREEN.replace("Купівля", "\0").replace("Продаж", "Купівля").replace("\0", "Продаж"))["side"] == "bid"
    assert guess("Купівля Продаж\nzł 4,02") == {"asset": None, "fiat": "PLN", "side": None}          # порівну — не вгадуємо


def test_link_is_explained():
    with pytest.raises(ValueError, match="За посиланням"):
        parse("https://www.bybit.com/p2p/item/1", "USDT", "PLN", "ask")
