import asyncio
import hashlib
import json
import time

import httpx
import pytest

from desk.commands import handle
from desk.core import Desk
from desk.money import dec
from desk.sources.base import SourceError
from desk.sources.p2parmy import address

KEY, URL = "army-test-key-123", "https://p2p-desk.example.workers.dev"
TOKEN = hashlib.sha256(("p2p-desk:" + KEY).encode()).hexdigest()


def ad(nick, price, side, **o):
    return {"updated_at": int(time.time()) - 20, "market": "bybit", "asset": "USDT", "fiat": "PLN", "payment_methods": ["BLIK"], "price": str(price), "surplus_amount": "2500.5", "min_fiat": "200", "max_fiat": "5000",
            "user_name": nick, "adv_id": nick, "user_orders": 292, "user_rate": 99, "side": side, **o}


class Relay:
    """Поводиться як relay/src/index.js."""
    def __init__(self):
        self.key, self.seen, self.fail, self.used, self.pair, self.v, self.ads = None, [], "", 0, None, 2, None

    def __call__(self, req):
        b, p = json.loads(req.content), req.url.path
        self.seen.append((p, b))
        info = {"v": self.v, "used": self.used, "month": 1000, "vapid": "B" * 87, "push": False, "last": None}
        if p == "/setup":
            self.key = b["key"]
            return httpx.Response(200, json=info)
        if b["token"] != hashlib.sha256(("p2p-desk:" + self.key).encode()).hexdigest():
            return httpx.Response(200, json={"error": "Ключ не збігається"})
        if self.fail:
            return httpx.Response(200, json={"error": self.fail})
        if p == "/load":
            self.used += 2
            self.pair = {"asset": b["asset"], "fiat": b["fiat"], "at": int(time.time()), "BUY": [ad("Sell1", "4.10", "BUY"), ad("Sell2", "4.15", "BUY")], "SELL": [ad("Buy1", "4.09", "SELL")], "amount": b.get("amount", 0), **(self.ads or {})}
        pairs = [self.pair] if self.pair and (p == "/load" or self.pair["at"] > b.get("since", 0)) else []
        return httpx.Response(200, json={**info, "used": self.used, "pairs": pairs})


@pytest.fixture
def relay(desk):
    r = Relay()
    desk.http = httpx.AsyncClient(transport=httpx.MockTransport(r))
    return r


def go(c): return asyncio.run(c)


def test_connect_and_sides(desk, relay):
    go(desk.army.connect(URL + "/", f" {KEY} "))
    go(desk.load_army(("USDT", "PLN")))
    assert relay.seen[0] == ("/setup", {"key": KEY, "token": ""}) and desk.s["relay"] == {"url": URL, "token": TOKEN}
    assert KEY not in json.dumps(desk.db.q("SELECT * FROM settings")) + json.dumps(desk.db.q("SELECT * FROM audit"))      # сам ключ у програмі не лишається
    got = {(o["nick"], o["side"], o["price"], o["origin"]) for o in desk.offers()}
    assert got == {("Sell1", "ask", "4.10", "army"), ("Sell2", "ask", "4.15", "army"), ("Buy1", "bid", "4.09", "army")}
    assert desk.army.status()["status"] == "active" and desk.army.view()["used"] == 2


@pytest.mark.parametrize("text", [f"X-APIKEY: {KEY}", f'"{KEY}"', KEY[:6] + "\n" + KEY[6:], KEY + "\u200b"])
def test_key_from_any_copy(desk, relay, text):
    go(desk.army.connect(URL, text))
    assert relay.key == KEY and desk.s["relay"]["token"] == TOKEN


def test_sync_is_free_and_sends_terms(desk, relay):
    desk.set({"costs": {"buy_fee_pct": 0.2, "sell_fee_pct": 0.2}})
    go(desk.army.connect(URL, KEY))
    go(desk.load_army(("USDT", "PLN")))
    desk.army.seen.clear()
    go(desk.load_army())
    path, b = relay.seen[-1]
    assert path == "/sync" and relay.used == 2 and b["watches"] == [b["watch"]] and b["watch"] == {"asset": "USDT", "fiat": "PLN", "amount": 0, "ref": 4.2, "min_amount": 200.0, "max_amount": 5000.0, "min_profit": 1.0, "min_orders": 50, "min_rate": 95.0, "buy_pct": 0.2, "sell_pct": 0.2, "fixed": 0, "payments": []}
    assert len(desk.offers()) == 3


def test_replaces_old_pasted_bybit_only(desk, relay):
    item = {"asset": "USDT", "fiat": "PLN", "side": "ask", "price": "4.00", "min_fiat": "100", "max_fiat": "500"}
    desk.add_user_offers("Bybit", [{**item, "nick": "old"}])
    desk.add_user_offers("Binance", [{**item, "nick": "other"}])
    desk.db.x("UPDATE offers SET fetched=?", time.time() - 60)
    go(desk.army.connect(URL, KEY))
    go(desk.load_army(("USDT", "PLN")))
    assert {o["nick"] for o in desk.offers()} == {"other", "Sell1", "Sell2", "Buy1"}


def test_stale_ads_do_not_count(desk, relay):
    go(desk.army.connect(URL, KEY))
    go(desk.load_army(("USDT", "PLN")))
    assert len(desk.fresh_offers(time.time())) == 3 and desk.fresh_offers(time.time() + 1000) == []


@pytest.mark.parametrize("url,key,msg", [("http://p2p.example", KEY, "Адреса|адреса"), ("щось", KEY, "Адреса"), (URL, "коротк", "ключ"), (URL, "", "ключ")])
def test_bad_input(desk, relay, url, key, msg):
    with pytest.raises(ValueError, match=msg):
        go(desk.army.connect(url, key))
    assert relay.seen == [] and desk.s["relay"] == {}


@pytest.mark.parametrize("text", ["https://my-repo.nick1.workers.dev", "my-repo.nick1.workers.dev", " https://my-repo.nick1.workers.dev/ \n", "my-\nrepo.nick1.workers.dev", "Production my- repo.nick1 .workers.dev"[11:], "*-my-repo.nick1.workers.dev",
                                  "http://My-Repo.nick1.workers.dev/setup", "https://my-repo.nick1.workers.dev\u200b"])
def test_address_from_any_copy(text):
    assert address(text) == "https://my-repo.nick1.workers.dev"


@pytest.mark.parametrize("text", ["", "my-repo.nick1", "https://dash.cloudflare.com/abc/workers", "https://github.com/a/b"])
def test_not_an_address(text):
    with pytest.raises(ValueError, match="workers.dev"):
        address(text)


@pytest.fixture
def pull(desk, relay, monkeypatch):
    """Оновлення жестом: біржа відповідає, сервер теж."""
    async def spot(): desk.spot_ts = time.time() + 1
    async def skip(): pass
    monkeypatch.setattr(desk, "load_spot", spot), monkeypatch.setattr(desk, "load_fx", skip), monkeypatch.setattr(desk, "load_vol", skip)
    return lambda *pair: (relay.seen.clear(), go(desk.pull(*pair)))[1]


def loads(relay): return [p for p, _ in relay.seen].count("/load")


def test_pull_spends_requests_only_on_old_ads(desk, relay, pull):
    assert pull("USDT", "PLN") == "Ціни оновлено" and not relay.seen                       # сервер не підключено
    go(desk.army.connect(URL, KEY))
    assert pull() == "Ціни оновлено" and loads(relay) == 0                                 # інша вкладка: лише безкоштовне
    assert pull("USDT", "PLN") == "Ціни оновлено. Свіжих оголошень USDT за PLN: 3" and loads(relay) == 1
    assert pull("USDT", "PLN").endswith("USDT за PLN зібрано щойно") and loads(relay) == 0
    desk.army.seen["USDT", "PLN"] -= 200; relay.pair = None
    assert pull("USDT", "PLN").endswith("зібрано 3 хв тому") and loads(relay) == 0
    desk.army.seen["USDT", "PLN"] -= 200
    assert pull("USDT", "PLN").endswith("Свіжих оголошень USDT за PLN: 3") and loads(relay) == 1


def test_pull_keeps_last_requests_and_tells_about_failures(desk, relay, pull, monkeypatch):
    go(desk.army.connect(URL, KEY))
    relay.used = 901
    assert "ліміт місяця майже вичерпано" in pull("USDT", "PLN") and loads(relay) == 0
    relay.used, relay.fail = 0, "P2P.Army не відповідає"
    desk.army.info = {}
    assert pull("USDT", "PLN") == "Ціни оновлено. Оголошення USDT за PLN не оновилися. P2P.Army не відповідає"
    async def down(): raise SourceError("немає зв'язку")
    monkeypatch.setattr(desk, "load_spot", down)
    assert pull() == "Ціни не оновилися. Перевір інтернет"


def uah(nick, price, side, **o): return ad(nick, price, side, fiat="UAH", min_fiat="1000", max_fiat="3000", payment_methods=["Monobank"], **o)


@pytest.fixture
def hryvnia(desk, relay, pull):
    go(desk.army.connect(URL, KEY))
    desk.rates.update({"UAH": dec("0.0923"), "USD": dec("4.18")}), desk.set({"platform_ok": {"Bybit": True}})
    relay.ads = {"BUY": [uah(f"S{i}", 46.6 + i / 100, "BUY") for i in range(9)], "SELL": [uah("Cost", 47.1, "SELL", why="cost"), uah("Firm", 47.8, "SELL", why="firm"), *(uah(f"B{i}", 46.1 - i / 100, "SELL") for i in range(9))]}
    return lambda text="Знайди мені угоду в гривнях до 3000 гривень з прибутком": go(handle(desk, text))


def test_find_in_hryvnia_says_no_honestly(desk, relay, hryvnia):
    r = hryvnia()
    assert "USDT до 3 000,00 UAH: угоди з прибутком від 1% зараз немає. Найближча пара: купити по 46,6" in r["text"].replace("\u00a0", " ") and "−" in r["text"] and not r["opps"]
    assert "Приховано 2:" in r["text"] and "віднімають «витрати»" in r["text"] and "47" not in r["text"]
    assert [(b["asset"], b["fiat"], b["amount"]) for p, b in relay.seen if p == "/load"] == [("USDT", "UAH", 3000)]
    assert [b["watches"][1]["amount"] for p, b in relay.seen if p == "/sync" and len(b["watches"]) == 2] == [3000]
    assert [(w["fiat"], w["amount"], w["min_amount"]) for w in desk.army.want()] == [("PLN", 0, 200.0), ("UAH", 3000, 300.0)]      # і далі сервер сам стежить за обома


def test_find_in_hryvnia_shows_real_profit(desk, relay, hryvnia):
    relay.ads["BUY"].insert(0, uah("Cheap", 45.2, "BUY"))
    r = hryvnia()
    assert "1. USDT: купити по 45,2" in r["text"].replace("\u00a0", " ") and len(r["opps"]) >= 1
    relay.seen.clear(); hryvnia()
    assert loads(relay) == 0                                                                 # те саме одразу ще раз ліміту не витрачає
    hryvnia("Знайди угоду в гривнях до 2000")
    assert loads(relay) == 1                                                                 # інша сума — інші оголошення


def test_chosen_bank_reaches_server_in_every_spelling(desk, relay, hryvnia):
    relay.ads["BUY"] = [uah("Card", 46.6, "BUY") | {"payment_methods": ["Privatbank (card)", "PUMB"]}, uah("Mono", 46.5, "BUY")]
    r = hryvnia("Знайди угоду в гривнях до 3000 через приват")
    w = desk.army.want()
    assert w[0]["payments"] == [] and {"privat bank", "privatbank (card)", "privatbank (iban)"} <= set(w[1]["payments"]) and "monobank" not in w[1]["payments"]
    assert "Оплата: ПриватБанк. Підходять продавців 1, покупців 0" in r["text"]


def test_old_server_gets_no_hryvnia(desk, relay, hryvnia):
    relay.v = 1; go(desk.army.sync())
    r = hryvnia()
    assert "Твій сервер ще не вміє читати" in r["text"] and not loads(relay) and not [o for o in desk.offers() if o["fiat"] == "UAH"]


def test_old_server_does_not_waste_requests(desk, relay, hryvnia):
    relay.v = 1; go(desk.army.sync()); go(desk.load_army(("USDT", "PLN"))); relay.ads = {"amount": 0}; relay.seen.clear()
    hryvnia("Знайди угоду USDT за PLN до 2000 PLN через BLIK")
    assert loads(relay) == 0 and desk.army.want()[0]["payments"] == ["blik"]


def test_normal_price_trusts_people_only_when_they_agree(desk, relay, hryvnia):
    hryvnia(); fair = desk.fair("USDT", "UAH")
    desk._normal = {}; assert desk.normal("USDT", "UAH") > fair                               # гривня на P2P дорожча за курс: 9 + 9 досвідчених згодні
    desk.army.seen.clear(); relay.ads["SELL"] = [uah(f"Trap{i}", 52, "SELL") for i in range(20)]; go(desk.load_army(("USDT", "UAH")))
    desk._normal = {}; assert desk.normal("USDT", "UAH") == fair


def test_missing_rate(desk, relay, hryvnia, monkeypatch):
    async def down(): raise SourceError("немає зв'язку")
    async def ecb(): return {"PLN": dec(1), "EUR": dec("4.4"), "USD": dec("4.2")}, "ЄЦБ"
    monkeypatch.setattr(desk.nbp, "rates", down), monkeypatch.setattr(desk.ecb, "rates", ecb)
    with pytest.raises(SourceError):
        go(Desk.load_fx(desk))                                                               # гривневий курс не губиться через одну невдачу НБП
    assert "UAH" in desk.rates
    desk.fx_ts = 0; go(Desk.load_fx(desk)); assert desk.fair("USDT", "UAH") is None
    assert "немає з чим звірити" not in hryvnia()["text"]                                    # досвідчені з обох боків згодні між собою
    relay.ads["SELL"] = [uah(f"Trap{i}", 52, "SELL") for i in range(20)]
    desk.army.seen.clear(); assert "немає з чим звірити" in hryvnia()["text"]


def test_relay_error_is_shown(desk, relay):
    go(desk.army.connect(URL, KEY))
    relay.fail = "Ліміт P2P.Army на цей місяць вичерпано (1000)"
    with pytest.raises(SourceError, match="Ліміт"):
        go(desk.load_army(("USDT", "PLN")))
    assert desk.army.status()["status"] == "error" and "Ліміт" in desk.army.view()["error"]


def test_not_our_server(desk):
    desk.http = httpx.AsyncClient(transport=httpx.MockTransport(lambda r: httpx.Response(200, text="<html>")))
    with pytest.raises(SourceError, match="Production"):
        go(desk.army.connect("p2p-desk.example.workers.dev", KEY))
    assert desk.s["relay"] == {}


def test_wall_of_traps_changes_nothing(desk, relay):
    """Як на справжньому Bybit: чверть покупців — однакові оголошення по 5,05. Боки не перевертаються, прибуток не малюється."""
    go(desk.army.connect(URL, KEY))
    relay.pair = {"asset": "USDT", "fiat": "PLN", "at": int(time.time()), "BUY": [ad(f"s{i}", "4.15", "BUY") for i in range(5)], "SELL": [ad(f"trap{i}", "5.05", "SELL", user_orders=23) for i in range(12)] + [ad("good", "4.16", "SELL")]}
    go(desk.load_army())
    desk.recompute()
    row = next(m for m in desk.market if (m["asset"], m["fiat"]) == ("USDT", "PLN"))
    assert row["ask"]["price"] == "4.15" and row["bid"]["nick"] == "good" and row["pair"]["calc"]["net_pct"] < 1


def test_buyers_paying_from_other_accounts_are_dropped(desk):
    p = {"at": time.time(), "BUY": [ad("a", "4.10", "BUY")], "SELL": [ad("b", "4.12", "SELL", third=True), ad("c", "4.11", "SELL", third=False)]}
    assert {o.nick for o in desk.army._offers(p, "USDT", "PLN")} == {"a", "c"} and desk.army.hidden["USDT", "PLN"] == {"third": 1}
