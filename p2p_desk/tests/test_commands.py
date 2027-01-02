import asyncio
from types import SimpleNamespace

import pytest
from conftest import offer, put

from desk import ai
from desk.commands import follow, handle, parse


@pytest.mark.parametrize("text,intent,assets,fiats", [
    ("Стеж за USDT, BTC, ETH", "watch", ["USDT", "BTC", "ETH"], []), ("Перевір всі доступні монети", "scan_all", [], []), ("Знайди найвигіднішу купівлю USDT за PLN", "best_buy", ["USDT"], ["PLN"]),
    ("Знайди, де можна купити дешевше і продати дорожче", "find_arbitrage", [], []), ("Перевір арбітраж між PLN та EUR", "cross", [], ["PLN", "EUR"]), ("Знайди можливості перепродажу між клієнтами", "clients", [], []),
    ("Покажи угоди з прибутком від 1%", "list_profit", [], []), ("Стеж за цими п'ятьма монетами постійно", "watch", [], []), ("Зупини моніторинг BTC", "unwatch", ["BTC"], []), ("Перерахуй прибутковість усіх активних угод", "recalc", [], []),
    ("Що зараз найвигідніше зробити?", "advise", [], []), ("Як закрити цю угоду?", "close_trade", [], []), ("Скільки я зароблю?", "earn", [], []), ("Знайди можливості між клієнтами", "clients", [], []),
    ("Знайди мені угоду в гривнях до 3000", "find_arbitrage", [], ["UAH"]), ("найди сделку в гривнах с прибылью", "find_arbitrage", [], ["UAH"]), ("Знайди угоду USDT за UAH до 3000 UAH", "find_arbitrage", ["USDT"], ["UAH"]),
    ("следи за биткоином за евро", "watch", ["BTC"], ["EUR"]), ("найди самую выгодную продажу USDT за злотые", "best_sell", ["USDT"], ["PLN"]), ("останови мониторинг ETH", "unwatch", ["ETH"], []), ("что сейчас выгоднее сделать", "advise", [], []),
    ("what should I do now", "advise", [], []), ("Find the best place to buy USDT for EUR", "best_buy", ["USDT"], ["EUR"]), ("курс біткоїна в гривнях", "price", ["BTC"], ["UAH"]), ("мій баланс", "portfolio", [], [])])
def test_intents(desk, text, intent, assets, fiats):
    a = parse(text, desk)
    assert (a["intent"], a["assets"], a["fiats"]) == (intent, assets, fiats)


def say(d, t): return asyncio.run(handle(d, t))


def test_watch_and_stop(desk):
    say(desk, "Стеж за SOL та XRP за EUR")
    on = {(w["asset"], w["fiat"]) for w in desk.watch() if w["enabled"]}
    assert {("SOL", "EUR"), ("XRP", "EUR")} <= on
    say(desk, "Зупини моніторинг SOL")
    assert not [w for w in desk.watch() if w["asset"] == "SOL" and w["enabled"]]


def test_these_five_needs_known_five(desk):
    say(desk, "ціна BTC, ETH")
    assert "Не впевнений" in say(desk, "Стеж за цими п'ятьма монетами постійно")["text"]
    say(desk, "ціна BTC, ETH, SOL, XRP, BNB")
    assert say(desk, "Стеж за цими п'ятьма монетами постійно")["text"].startswith("Стежу: BTC, ETH, SOL, XRP, BNB")


def test_answers_use_engine_numbers(desk):
    assert "прибуток не вигадую" in say(desk, "Знайди, де купити дешевше і продати дорожче")["text"]
    put(desk, offer("ask", "4.10", "S"), offer("bid", "4.20", "B"))
    r = say(desk, "Покажи угоди з прибутком від 1%")
    assert r["opps"] and "121,95 PLN" in r["text"]
    assert "немає" in say(desk, "Покажи угоди з прибутком від 9%")["text"]
    assert "100,00 PLN" in say(desk, "Скільки я зароблю, якщо куплю 1000 USDT по 4,10 і продам по 4.20?")["text"]
    assert "не вистачає ліквідності" in say(desk, "Знайди найвигіднішу купівлю USDT за PLN на 90000 PLN")["text"].lower()


def test_close_trade_steps(desk):
    put(desk, offer("ask", "4.10", "S"), offer("bid", "4.20", "B"))
    t = desk.trades.from_opp(desk.opps[0]["key"])
    r = say(desk, "Як закрити цю угоду?")
    assert r["trades"] == [t] and "Безпечний вихід" in r["text"]


def test_settings_by_voice(desk):
    say(desk, "Постав мінімальний прибуток 2,5%")
    say(desk, "Постав режим аналіз")
    assert desk.s["min_profit"] == 2.5 and desk.s["mode"] == "analysis"


def fake(reply=None, stop="end_turn", exc=None):
    seen = []

    async def parse_(**kw):
        seen.append(kw)
        if exc:
            raise exc
        return SimpleNamespace(stop_reason=stop, parsed_output=reply)
    return SimpleNamespace(beta=SimpleNamespace(messages=SimpleNamespace(parse=parse_)), seen=seen)


def cmd(**kw): return ai.Command(**{"intent": "watch", "assets": ["btc", "FAKECOIN"], "fiats": ["pln", "XXX"], "percent": None, "trade_number": None, **kw})


def test_ai_only_translates(desk):
    c = fake(cmd())
    a = asyncio.run(ai.understand(desk, "глянь за бітком", c))
    assert a["intent"] == "watch" and a["assets"] == ["BTC"] and a["fiats"] == ["PLN"]
    assert c.seen[0]["messages"] == [{"role": "user", "content": "глянь за бітком"}]           # нічого, крім самої фрази


@pytest.mark.parametrize("c", [fake(cmd(), "refusal"), fake(None, "max_tokens"), fake(cmd(intent="none")), fake(exc=ValueError("schema"))])
def test_ai_bad_answers(desk, c): assert asyncio.run(ai.understand(desk, "x", c)) is None


def test_ai_off_without_key(desk):
    assert ai.status(desk)["status"] == "inactive" and asyncio.run(ai.understand(desk, "x")) is None
    assert "Не зрозумів" in say(desk, "розкажи анекдот")["text"]


def test_follow_by_name(desk):
    assert follow("sol, Біткоїн", desk) == ["SOL", "BTC"] and follow("eth eur", desk) == ["ETH"]
    assert follow("тон, біток і сол", desk) == ["TON", "BTC", "SOL"]
    assert {("SOL", "PLN"), ("ETH", "EUR")} <= {(w["asset"], w["fiat"]) for w in desk.watch()}
    with pytest.raises(ValueError, match="Не знаю монети"):
        follow("щось таке", desk)
    assert follow("mnt", desk, ["MNT", "<b>", "PLN"]) == ["MNT"]                       # є лише на Bybit


def test_payment_methods_in_words(desk):
    for text, want in [("Знайди угоду в гривнях до 3000 через монобанк і приват", ["Monobank", "ПриватБанк"]), ("Знайди угоду USDT за UAH до 3000 UAH, оплата: Monobank, Tascombank", ["Monobank", "Tascombank"]),
                       ("Знайди угоду USDT за PLN до 900 PLN, оплата будь-яка", []), ("Стеж за USDT, ZEN", None), ("купить USDT за злотые через ZEN или блик", ["ZEN", "BLIK"]), ("Знайди угоду в гривнях до 3000", None)]:
        a = parse(text, desk)
        assert a["pays"] == want, text
        assert a["assets"] in ([], ["USDT"]) or want is None, text
        assert a["amount"] == (3000 if "3000" in text else 900 if "900" in text else None), text


def test_trap_profit_is_not_in_the_answer(desk):
    put(desk, offer("ask", "4.10", "Good"), offer("bid", "4.20", "Fine"), offer("bid", "5.05", "Trap"))
    t = say(desk, "Знайди угоду USDT за PLN до 2000 PLN")["text"]
    assert "продати по 4,20" in t and "5,05" not in t and "надто гарною ціною: 1" in t


def test_payment_choice_filters_and_stays(desk):
    put(desk, offer("ask", "4.08", "Blik", payments=["BLIK"]), offer("ask", "4.10", "Pko", payments=["PKO Bank Polski"]), offer("bid", "4.25", "Rev", payments=["Revolut"]), offer("bid", "4.20", "Pko2", payments=["PKO Bank", "BLIK"]))
    r = say(desk, "Знайди угоду USDT за PLN до 2000 PLN, оплата: PKO Bank")
    assert "купити по 4,10" in r["text"] and "4,20" in r["text"] and "4,25" not in r["text"] and "Оплата: PKO Bank. Підходять продавців 1, покупців 1" in r["text"]
    desk.recompute(); assert {(o["ask"]["nick"], *o["pay_from"], *o["pay_to"]) for o in desk.opps if o["sell_fiat"] == "PLN"} == {("Pko", "PKO Bank", "PKO Bank")}
    assert "через PKO Bank: купити найвигідніше по 4,10" in say(desk, "Знайди найвигіднішу купівлю USDT за PLN")["text"]
    assert "через Revolut: свіжих оголошень немає" in say(desk, "Де купити USDT за PLN через Revolut")["text"]
    desk.set({"payments": ["blik", "BLIK"]}); assert desk.s["payments"] == ["BLIK"] and desk.pays_of("USDT", "PLN") == ["PKO Bank"]
    r = say(desk, "Знайди угоду USDT за PLN до 2000 PLN, оплата будь-яка")
    assert desk.pays_of("USDT", "PLN") == [] and "купити по 4,08" in r["text"] and "Оплата:" not in r["text"]


def test_exchange_balance_only_by_choice(desk):
    put(desk, offer("ask", "4.10", "Bank"), offer("bid", "4.25", "Bal", payments=["Balance"]), offer("bid", "4.20", "Blik"))
    t = say(desk, "Знайди угоду USDT за PLN до 2000 PLN, оплата будь-яка")["text"]
    assert "продати по 4,20" in t and "4,25" not in t
    t = say(desk, "Знайди угоду USDT за PLN до 2000 PLN через BLIK і баланс Bybit")["text"]
    assert "продати по 4,25" in t and "Баланс Bybit" in t
    assert any(r["code"] == "balance" for o in desk.opps if o["bid"]["nick"] == "Bal" for r in o["risks"])
