"""Команди звичайною мовою (українська, російська, англійська). Один розбірник для чату, CLI і Claude Code.

Розбір дає намір + параметри, а відповідь завжди рахує програма. Claude (якщо підключено) лише допомагає зрозуміти фразу.
"""
import re
import time

from .config import ASSETS, FIATS
from .money import calc, dec, fg, fmt, fpct, q2
from .pays import ANY, fits, spoken
from .sources.base import SourceError
from .trades import LABEL

COIN = {"BTC": r"б[іи]то?к(?:а|у|ом|и)?|бітко[їй]?н\w*|битко[ий]?н\w*|bitcoin", "ETH": r"ефір\w*|эфир\w*|ether\w*", "USDT": r"тезер\w*|tether|юсдт|усдт", "SOL": r"сол|солан\w*|solana", "XRP": r"рипл\w*|ріпл\w*|ripple", "DOGE": r"додж\w*|dogecoin", "TON": r"тон|тонко[їий]?н\w*|toncoin", "LTC": r"лайтко[їий]?н\w*|litecoin"}
CASH = {"PLN": r"злот\w*|zł|zloty", "EUR": r"євро|евро|euros?|€", "USD": r"долар\w*|доллар\w*|dollars?|бакс\w*|\$", "UAH": r"гривн\w*|гривен\w*|₴|hryvnia", "GBP": r"фунт\w*|pounds?|£", "CZK": r"чеськ\w* крон\w*|чешск\w* крон\w*"}
N = r"(\d[\d\s\u00a0.,]*\d|\d)"
MODE = {"analysis": r"аналіз|анализ|analysis", "semi": r"напівавто\w*|полуавто\w*|semi", "auto": r"автомат\w*|авто|auto\w*"}

COUNT = {2: r"2\b|дв[аоеу]", 3: r"3\b|тр[иьеёо]", 4: r"4\b|чотир|четыр", 5: r"5\b|п.?ят|five", 6: r"6\b|шіст|шест", 7: r"7\b|сім|сем", 10: r"10\b|десят"}

INTENTS = ["watch", "unwatch", "scan_all", "best_buy", "best_sell", "find_arbitrage", "cross", "clients", "list_profit", "recalc", "advise", "close_trade", "earn", "price", "portfolio", "trades", "settings", "help"]
HELP = """Що я розумію:
• Стеж за USDT, BTC, ETH за PLN · Зупини моніторинг BTC
• Перевір всі доступні монети
• Знайди найвигіднішу купівлю USDT за PLN · найвигідніший продаж
• Знайди угоду в гривнях до 3000 через Monobank
• Де купити дешевше і продати дорожче?
• Перевір арбітраж між PLN та EUR
• Можливості між клієнтами
• Покажи угоди з прибутком від 1%
• Перерахуй прибутковість усіх активних угод
• Що зараз найвигідніше зробити? · Як закрити угоду 3?
• Скільки я зароблю, якщо купити 1000 USDT по 4.10 і продати по 4.20?
• Ціна BTC в EUR · Мій портфель · Постав мінімальний прибуток 2%"""


def _find(text, desk):
    low = text.lower()
    hits = []
    for m in re.finditer(r"\b[A-Za-z][A-Za-z0-9]{1,11}\b", text):
        t = m.group(0)
        u = t.upper()
        if u in ASSETS or (t == u and u not in FIATS and u != "P2P" and desk.known(u)):
            hits.append((m.start(), u))
    hits += [(m.start(), a) for a, rx in COIN.items() for m in re.finditer(r"(?<!\w)(?:" + rx + r")(?!\w)", low)]
    fi = [(m.start(), m.group(0).upper()) for m in re.finditer(r"(?<!\w)(?:" + "|".join(FIATS) + r")(?!\w)", text, re.I)]
    fi += [(m.start(), f) for f, rx in CASH.items() for m in re.finditer(r"(?<!\w)(?:" + rx + r")", low)]
    return [list(dict.fromkeys(v for _, v in sorted(h))) for h in (hits, fi)]


def follow(text: str, desk, bybit=()) -> list[str]:
    """Поле «Монета»: код у будь-якому регістрі або назва, кілька за раз. bybit — те, на що щойно відгукнулася сама Bybit: там є монети, яких нема на Binance."""
    assets, fiats = _find(text.upper(), desk)
    extra = [a for a in bybit if re.fullmatch(r"[A-Z0-9]{2,12}", str(a)) and a not in assets and a not in FIATS][:10]
    assets += extra
    if not assets:
        raise ValueError(f"Не знаю монети «{text.strip()}». Напиши її код, наприклад BTC або SOL" if desk.spot else "Ціни ще завантажуються. Спробуй за кілька секунд")
    for a in assets:
        for f in fiats or [desk.s["base_fiat"]]:
            desk.add_watch(a, f, a in extra)
    return assets


def parse(text: str, desk) -> dict:
    pays, text = spoken(text)
    t = re.sub(r"\s+", " ", text.lower().replace("’", "'")).strip()
    assets, fiats = _find(text, desk)
    a = {"intent": None, "assets": assets, "fiats": fiats, "pct": None, "trade": None, "qty": None, "buy": None, "sell": None, "amount": None, "pays": pays, "set": {}}

    def has(*rx): return all(re.search(r, t) for r in rx)
    if m := re.search(r"(\d+(?:[.,]\d+)?)\s*(?:%|відсот|процент|percent)", t):
        a["pct"] = float(dec(m.group(1)))
    if m := re.search(r"(?:угод\w*|сделк\w*|trade|deal)\s*(?:№|#|номер|number)?\s*(\d+)(?!\s*%)", t):
        a["trade"] = int(m.group(1))
    BUY, SELL = r"куп[иіуо]|купл|\bbuy", r"прода|\bsell"
    nums = re.search(N + r"[^\d]{0,30}?(?:по|за ціною|at|@)\s*" + N + r".{0,40}?(?:прод\w*|sell)\D{0,20}" + N, t)
    if nums:
        a["qty"], a["buy"], a["sell"] = (dec(x) for x in nums.groups())
    elif m := re.search(N + r"\s*(?:pln|eur|usd|uah|gbp|злот|євро|евро|долар|доллар|грив[не]|₴|zł|€|\$)", t):
        a["amount"] = dec(m.group(1))
    elif m := re.search(r"(?<!\w)(?:до|на|максимум|не більше|не больше|up to|max)\s+" + N + r"(?!\s*(?:%|відсот|процент|percent)|[\d.,])", t):
        a["amount"] = dec(m.group(1))

    if has(r"зупин|останов|стоп|\bstop|вимкн|выключ|прибер|убери|не стеж|не след|видал|удали|remove|unwatch") and (assets or has(r"моніт|монит|стеж|слеж|monitor|watch")):
        i = "unwatch"
    elif has(r"постав|встанов|установ|зміни|измени|поменяй|\bset\b|\bchange\b", r"прибут|прибыл|profit|ризик|риск|risk|режим|mode|сум|amount"):
        i = "settings"
        if has(r"прибут|прибыл|profit") and a["pct"] is not None:
            a["set"]["min_profit"] = a["pct"]
        if has(r"ризик|риск|risk"):
            lv = next((k for k, rx in {"low": r"низьк|низк|мінім|миним|\blow", "medium": r"середн|средн|medium", "high": r"висок|высок|high"}.items() if re.search(rx, t)), None)
            if lv:
                a["set"]["max_risk"] = lv
        if has(r"режим|mode"):
            md = next((k for k, rx in MODE.items() if re.search(rx, t)), None)
            if md:
                a["set"]["mode"] = md
        if has(r"сум|amount") and (m := re.search(N, t)) and a["pct"] is None:
            a["set"]["min_amount" if has(r"мінім|миним|\bmin") else "max_amount"] = float(dec(m.group(1)))
    elif has(r"перерах|пересч|recalc|переоцін|переоцен"):
        i = "recalc"
    elif has(r"клієнт|клиент|client"):
        i = "clients"
    elif has(r"\bяк\b|\bкак\b|\bhow\b", r"закри|закры|close|вийти|выйти|exit|заверш") or has(r"закри|закры|close", r"угод|сделк|trade|deal"):
        i = "close_trade"
    elif nums or has(r"скільки|сколько|how much", r"зароб|прибут|прибыл|earn|profit|make"):
        i = "earn"
    elif has(r"\bщо\b|\bчто\b|\bwhat\b", r"вигідн|выгодн|робити|сделать|делать|зробити|\bbest|\bdo\b"):
        i = "advise"
    elif len(fiats) >= 2 and has(r"арб[іи]тр|arbitr|між|между|between"):
        i = "cross"
    elif a["pct"] is not None and has(r"прибут|прибыл|profit|дохід|доход|маржа|margin|спред|spread"):
        i = "list_profit"
    elif has(r"знайд|найди|найти|шука|ищи|поищи|підбер|подбер|\bfind\b", r"угод|сделк|\bdeal|прибут|прибыл|зароб|вигод|выгод"):
        i = "find_arbitrage" if not has(r"куп[иіуо]|купл|\bbuy|прода|\bsell") or has(BUY, SELL) else "best_buy" if has(BUY) else "best_sell"
    elif has(r"стеж|слід|следи|след[иі]ть|монітор|монитор|відстеж|отслеж|додай|добавь|\bwatch|\btrack|monitor"):
        i = "watch"
    elif has(r"\bвс[іие]\b|\bусі\b|\bвсіх\b|\bвсех\b|\ball\b", r"монет|coin|крипт|crypto"):
        i = "scan_all"
    elif has(BUY, SELL) or has(r"арб[іи]тр|arbitr|можливост|возможност|opportunit|перепрод"):
        i = "find_arbitrage"
    elif has(BUY):
        i = "best_buy"
    elif has(SELL):
        i = "best_sell"
    elif has(r"портфел|баланс|капітал|капитал|balance|portfolio|залишк|остатк"):
        i = "portfolio"
    elif has(r"ціна|ціну|курс|цена|цену|price|rate|почому|скільки коштує|сколько стоит"):
        i = "price"
    elif has(r"угод|сделк|trades|deals"):
        i = "trades"
    elif has(r"допомо|помощ|помоги|help|вмієш|умеешь|команд"):
        i = "help"
    else:
        i = None
    a["intent"] = i
    return a


def _opp(o) -> str:
    c, x = o["calc"], "" if o["ok"] else " ⚠ ризиковано"
    return f"{o['asset']}: купити по {fmt(c['buy_price'], o['fiat'])}, продати по {fmt(c['sell_price'], o['sell_fiat'])}, обсяг {fmt(q2(c['buy_sum']), o['fiat'])} → чистими {fmt(q2(c['net']), o['fiat'])} ({fpct(c['net_pct'])}){x}"


NO_OFFERS = "Свіжих оголошень немає, тому прибуток не вигадую. Встав скопійований список у «Ринок P2P» або введи ціни вручну."


async def handle(desk, text: str) -> dict:
    """→ {text, opps: [ключі], trades: [id], tab, intent}"""
    text = text.strip()[:1000]
    if not text:
        return {"text": HELP, "intent": "help"}
    a = parse(text, desk)
    if a["intent"] is None:
        from .ai import understand
        try:
            a = {**a, **(await understand(desk, text) or {})}
        except SourceError as e:
            return {"text": f"{e}\n\n{HELP}", "intent": None}
    if a["assets"]:
        desk.context["assets"] = a["assets"]
    desk.db.audit("command", f"{a['intent']}: {text}")
    if a["intent"] is None:
        return {"text": "Не зрозумів. " + HELP, "intent": None}
    try:
        r = await globals()["do_" + a["intent"]](desk, a, text)
    except ValueError as e:
        r = {"text": str(e)}
    return {"opps": [], "trades": [], "tab": "", **r, "intent": a["intent"]}


def _fiats(desk, a):
    return a["fiats"] or [desk.s["base_fiat"]]


def _fresh(desk, a=None, side=None):
    return [o for o in desk.fresh_offers(time.time()) if (not a or not a["assets"] or o["asset"] in a["assets"]) and (not a or not a["fiats"] or o["fiat"] in a["fiats"]) and (side is None or o["side"] == side)]


async def _update(desk):
    await desk.refresh()
    desk.recompute()
    await desk.push()


async def do_watch(desk, a, text):
    assets = a["assets"]
    if not assets:
        assets = desk.context["assets"]
        if not re.search(r"ц[иі]м|эти|these|ними|them", text.lower()) or not assets:
            return {"text": "Назви монети, наприклад: «Стеж за USDT, BTC, ETH за PLN»."}
        n = next((v for v, rx in COUNT.items() if re.search(r"(?<!\w)(?:" + rx + ")", text.lower())), None)
        if n and n != len(assets):
            return {"text": f"Не впевнений, які саме {n}. Востаннє ми говорили про: {', '.join(assets)}. Перелічи всі назви одним повідомленням."}
    for x in assets:
        for f in _fiats(desk, a):
            _take(desk, x, f, a["amount"], a["pays"])
    await _update(desk)
    have = {o["asset"] for o in _fresh(desk)}
    no = [x for x in assets if x not in have]
    return {"text": f"Стежу: {', '.join(assets)} за {', '.join(_fiats(desk, a))}. Біржову ціну оновлюю раз на {desk.s['spot_interval']:g} с." + (f" Оплата: {', '.join(a['pays'])}." if a["pays"] else "")
            + (f"\nДля {', '.join(no)} ще немає P2P-оголошень, тому поки видно лише біржовий орієнтир." if no else ""), "tab": "market"}


async def do_unwatch(desk, a, text):
    rows = [w for w in desk.watch() if w["enabled"] and (w["asset"] in a["assets"] if a["assets"] else True) and (not a["fiats"] or w["fiat"] in a["fiats"])]
    if not rows:
        return {"text": "Таких монет у моніторингу немає."}
    for w in rows:
        desk.edit_watch(w["id"], {"enabled": False})
    await _update(desk)
    return {"text": "Зупинив: " + ", ".join(f"{w['asset']}/{w['fiat']}" for w in rows) + ". Увімкнути знову можна тут або в «Ринок P2P».", "tab": "market"}


async def do_scan_all(desk, a, text):
    await _update(desk)
    rows = []
    for x in ASSETS:
        p = desk.fair(x, _fiats(desk, a)[0])
        n = len([o for o in _fresh(desk) if o["asset"] == x])
        best = next((o for o in desk.opps if o["asset"] == x), None)
        if p:
            rows.append(f"{x}: біржа {fmt(p, _fiats(desk, a)[0])}, " + (f"оголошень {n}" if n else "оголошень немає") + (f", найкраще {fpct(best['calc']['net_pct'])}" if best else ""))
    if not a["assets"]:
        desk.context["assets"] = [r.split(":")[0] for r in rows]
    others = len({s[:-4] for s in desk.spot if s.endswith("USDT")} - set(ASSETS))
    return {"text": "\n".join(rows) + f"\nЩе {others} монет є на біржі: додай будь-яку командою «Стеж за …»." + ("" if _fresh(desk) else "\n" + NO_OFFERS), "opps": [o["key"] for o in desk.opps[:5]], "tab": "market"} if rows else {"text": "Біржові ціни зараз недоступні. Спробую ще раз автоматично."}


async def _best(desk, a, side):
    a = {**a, "assets": a["assets"] or ["USDT"], "fiats": _fiats(desk, a)}
    from .arbitrage import fill_book
    await _update(desk)
    out = []
    for x in a["assets"]:
        for f in a["fiats"]:
            fair = desk.fair(x, f)
            pays = desk.pays_of(x, f) if a["pays"] is None else a["pays"]
            book = [o for o in _fresh(desk, side=side) if o["asset"] == x and o["fiat"] == f and fits(pays, o)]
            via = f" через {', '.join(pays)}" if pays else ""
            ref = f" Біржовий орієнтир {fmt(fair, f)}." if fair else ""
            if not book:
                out.append(f"{x}/{f}{via}: свіжих оголошень немає.{ref}")
                continue
            o = (min if side == "ask" else max)(book, key=lambda o: dec(o["price"]))
            line = f"{x}/{f}{via}: {'купити' if side == 'ask' else 'продати'} найвигідніше по {fmt(o['price'], f)} ({o['venue']}, «{o['nick'] or 'без ніка'}», ліміт {fmt(o['min_fiat'])}–{fmt(o['max_fiat'])}).{ref}"
            amt = a["amount"] or dec(desk.s["max_amount"]) * (desk.fx(desk.s["base_fiat"], f) or 1)
            b = fill_book(book, amt, side)
            if b["avg"]:
                line += f"\n  На суму {fmt(q2(amt), f)}: середня ціна {fmt(b['avg'])} через {len(b['used'])} огол." + (f" Не вистачає ліквідності на {fmt(q2(b['missing']), f)}." if b["missing"] > 0 else "")
            out.append(line)
    return {"text": "\n".join(out), "tab": "market"}


async def do_best_buy(desk, a, text): return await _best(desk, a, "ask")
async def do_best_sell(desk, a, text): return await _best(desk, a, "bid")


def _take(desk, asset, fiat, amount=None, pays=None):
    """Пара в роботу. Названа сума стає її межею, а найменша угода — десятою частиною цієї суми."""
    w = desk.add_watch(asset, fiat)
    if amount:
        desk.edit_watch(w["id"], {"max_amount": float(amount), "min_amount": round(float(amount) / 10, 2)})
    if pays is not None:
        desk.edit_watch(w["id"], {"payments": pays or [ANY]})


async def _look(desk, a, pct):
    """Людина назвала валюту або суму: свіжі оголошення саме під це і чесна відповідь, навіть коли вона «ні»."""
    pairs, notes = [(x, f) for x in a["assets"] or ["USDT"] for f in _fiats(desk, a)], []
    for x, f in pairs:
        _take(desk, x, f, a["amount"], a["pays"])
        if desk.s["relay"]:
            notes += [await desk.ads(x, f), desk.army.hid(x, f)]
    desk.due["army"] = 0                        # сервер має одразу дізнатися про нову пару й суму
    await _update(desk)
    notes += [f"Ціни {x} за {f} немає з чим звірити, тому не поспішай" for x, f in pairs if desk.normal(x, f) is None]
    for x, f in pairs:
        if pays := desk.pays_of(x, f):
            n = [sum(o["asset"] == x and o["fiat"] == f and fits(pays, o) for o in _fresh(desk, side=s)) for s in ("ask", "bid")]
            notes.append(f"Оплата: {', '.join(pays)}. Підходять продавців {n[0]}, покупців {n[1]}")
    min_ = dec(pct if pct is not None else desk.s["min_profit"])
    rows = [o for o in desk.opps if (o["asset"], o["fiat"]) in pairs and (o["asset"], o["sell_fiat"]) in pairs and o["calc"]["net_pct"] >= min_]
    trap = [o for o in rows if any(r["code"] == "too_good" for r in o["risks"])]        # «прибуток» із пастки у відповідь не потрапляє
    if trap:
        rows = [o for o in rows if o not in trap]
        notes.append(f"Не показую пар із надто гарною ціною: {len(trap)}. Це майже завжди шахрайство")
    notes = "".join(f"\n{n}." for n in notes if n)
    if rows:
        return {"text": "\n".join(f"{i}. {_opp(o)}" for i, o in enumerate(rows[:7], 1)) + notes, "opps": [o["key"] for o in rows[:7]], "tab": "arbitrage"}
    out = []
    for m in desk.market:
        if (m["asset"], m["fiat"]) in pairs:
            up = f" до {fmt(m['max_amount'], m['fiat'])}" if a["amount"] else f" за {m['fiat']}"
            near = f"Найближча пара: {_opp({**m['pair'], 'ok': True}).split(': ', 1)[1]}." if m["pair"] else "" if trap else "Жодна пара не сходиться за сумою і способом оплати." if m["ask_n"] and m["bid_n"] else NO_OFFERS
            out.append(f"{m['asset']}{up}: угоди з прибутком від {fg(min_)}% зараз немає. {near}")
    bg = [w for w in desk.army.want() if (w["asset"], w["fiat"]) in pairs] if desk.s["relay"] else []
    return {"text": "\n".join(out) + notes + ("\nСервер перевірятиме це удень сам і напише, коли з'явиться." if bg and desk.army.info.get("push") and desk.army.info["v"] > 1 else ""), "tab": "arbitrage"}


async def do_find_arbitrage(desk, a, text, pct=None):
    if a["fiats"] or a["amount"]:
        return await _look(desk, a, pct)
    await _update(desk)
    rows = [o for o in desk.opps if (not a["assets"] or o["asset"] in a["assets"]) and (pct is None or o["calc"]["net_pct"] >= dec(pct))]
    if not rows:
        best = [m["pair"] for m in desk.market if m["pair"] and (not a["assets"] or m["asset"] in a["assets"])]
        top = max(best, key=lambda p: p["calc"]["net_pct"], default=None)
        return {"text": f"Пар із прибутком від {fg(pct if pct is not None else desk.s['min_profit'])}% зараз немає. " + (f"Найближча: {_opp({**top, 'ok': True})}" if top else NO_OFFERS), "tab": "arbitrage"}
    return {"text": "\n".join(f"{i}. {_opp(o)}" for i, o in enumerate(rows[:7], 1)), "opps": [o["key"] for o in rows[:7]], "tab": "arbitrage"}


async def do_list_profit(desk, a, text):
    low = a["pct"] is not None and a["pct"] < desk.s["min_profit"]
    r = await do_find_arbitrage(desk, a, text, a["pct"])
    if low:
        r["text"] += f"\nУ налаштуваннях мінімум {fg(desk.s['min_profit'])}%, дрібніші пари я відкидаю. Щоб бачити від {fg(a['pct'])}%, скажи: «Постав мінімальний прибуток {fg(a['pct'])}%»."
    return r


async def do_cross(desk, a, text):
    f1, f2 = a["fiats"][:2]
    assets = a["assets"] or sorted({w["asset"] for w in desk.watch() if w["enabled"]} | {"USDT"})
    for x in assets:
        for f in (f1, f2):
            desk.add_watch(x, f)
    await _update(desk)
    rows = [o for o in desk.opps if {o["fiat"], o["sell_fiat"]} == {f1, f2} and o["asset"] in assets]
    fx = desk.fx(f2, f1)
    head = f"Курс {desk.fx_label}: 1 {f2} = {fmt(fx, f1)}. " if fx else "Курс валют недоступний. "
    if rows:
        return {"text": head + "\n" + "\n".join(f"{i}. {_opp(o)}" for i, o in enumerate(rows[:7], 1)), "opps": [o["key"] for o in rows[:7]], "tab": "arbitrage"}
    miss = [f"{'продавців' if s == 'ask' else 'покупців'} за {f}" for f in (f1, f2) for s in ("ask", "bid") if not [o for o in _fresh(desk, side=s) if o["fiat"] == f and o["asset"] in assets]]
    return {"text": head + f"Вигідних пар {f1} ↔ {f2} немає." + (f" Бракує оголошень: {', '.join(miss)}." if miss else ""), "tab": "arbitrage"}


async def do_clients(desk, a, text):
    ms = desk.clients.matches()
    if not ms:
        return {"text": "Немає зустрічних заявок. Додай клієнтів і їхні заявки (хто продає, хто купує) у «Клієнти».", "tab": "clients"}
    out = [f"{i}. {m['seller']['name']} продає {fmt(m['calc']['qty'], m['asset'])} по {fmt(m['seller']['price'], m['fiat'])}, {m['buyer']['name']} купує по {fmt(m['buyer']['price'], m['sell_fiat'])} → маржа {fmt(q2(m['calc']['net']), m['fiat'])} ({fpct(m['calc']['net_pct'])})"
           + (" ⛔ " + "; ".join(r["text"] for r in m["risks"] if r["level"] == "critical") if m["risk"] == "critical" else "") for i, m in enumerate(ms[:7], 1)]
    return {"text": "\n".join(out), "tab": "clients"}


async def do_recalc(desk, a, text):
    await _update(desk)
    ts = desk.open_trades()
    if not ts:
        return {"text": "Активних угод немає."}
    out = []
    for t in ts:
        c, ev = desk.trades.calc(t), t["data"].get("eval") or {}
        out.append(f"№{t['id']} {t['asset']} ({LABEL[t['status']]}): план {fmt(q2(c['net']), t['fiat'])} ({fpct(c['net_pct'])}), нуль при {fmt(c['break_even'], t['sell_fiat'])}. {ev.get('text', '')}")
    return {"text": "\n".join(out), "trades": [t["id"] for t in ts], "tab": "trades"}


async def do_trades(desk, a, text): return await do_recalc(desk, a, text)


async def do_advise(desk, a, text):
    await _update(desk)
    d = desk.advise()
    return {"text": d["title"] + "\n" + d["text"] + "".join(f"\n{i}. {s}" for i, s in enumerate(d["steps"], 1)), "opps": [d["opp"]] if d.get("opp") else [], "trades": [d["trade"]] if d.get("trade") else []}


async def do_close_trade(desk, a, text):
    ts = {t["id"]: t for t in desk.open_trades()}
    tid = a["trade"] or desk.context.get("trade") or (next(iter(ts)) if len(ts) == 1 else None)
    if not ts:
        return {"text": "Відкритих угод немає."}
    if tid not in ts:
        return {"text": "Яку саме? " + ", ".join(f"№{i} ({t['asset']}, {LABEL[t['status']]})" for i, t in ts.items()), "trades": list(ts), "tab": "trades"}
    desk.context["trade"] = tid
    await _update(desk)
    t = desk.trades.get(tid)
    d = desk.trades.advice(t)
    return {"text": f"Угода №{tid}: {LABEL[t['status']]}. {d['done']}\nЗараз:" + "".join(f"\n{i}. {s}" for i, s in enumerate(d["now"], 1)) + f"\nПотім: {d['next']}.\nПродавати: {d['when_sell']}. Нуль: {fmt(d['break_even'], t['sell_fiat'])}.\nЧистими за планом: {fmt(q2(d['net']), t['fiat'])} ({fpct(d['net_pct'])}).\n{d['market']}\nБезпечний вихід: {d['exit']}"
            + "".join(f"\n⚠ {r['text']}" for r in d["risks"] if r["level"] != "info"), "trades": [tid], "tab": "trades"}


async def do_earn(desk, a, text):
    if a["qty"] and a["buy"] and a["sell"]:
        f = _fiats(desk, a)[0]
        c = calc(a["qty"], a["buy"], a["sell"], desk.s["costs"])
        return {"text": f"Купівля {fmt(q2(c['buy_sum']), f)}, продаж {fmt(q2(c['sell_sum']), f)}, витрати {fmt(q2(c['costs_total']), f)}.\nЧистими {fmt(q2(c['net']), f)} ({fpct(c['net_pct'])}). Нуль при ціні {fmt(c['break_even'], f)}."
                + ("" if desk.s["costs_confirmed"] else "\nКомісії поки типові: впиши свої в «Налаштуваннях».")}
    if a["trade"] or desk.open_trades():
        if a["trade"] and a["trade"] not in [t["id"] for t in desk.open_trades()]:
            t = desk.db.one("SELECT * FROM trades WHERE id=?", a["trade"])
            return {"text": f"Угода №{t['id']}: {LABEL[t['status']]}, результат {fmt(q2(dec(t['net'], dec(0))), t['fiat'])}."} if t else {"text": f"Угоди №{a['trade']} немає."}
        return await do_recalc(desk, a, text)
    return await do_advise(desk, a, text)


async def do_price(desk, a, text):
    await desk.refresh()
    rows = [f"{x}: {fmt(p, f)}" if (p := desk.fair(x, f)) else f"{x}/{f}: свіжої ціни немає" for x in (a["assets"] or desk.context["assets"] or ["USDT", "BTC", "ETH"]) for f in _fiats(desk, a)]
    return {"text": "Біржовий орієнтир (не P2P):\n" + "\n".join(rows)}


async def do_portfolio(desk, a, text):
    p = desk.portfolio()
    if not p["rows"] and not p["closed"]:
        return {"text": "Портфель порожній. Впиши свій стартовий капітал у «Портфель».", "tab": "portfolio"}
    b = p["base"]
    return {"text": f"Капітал {fmt(q2(p['total']), b)}, вільно {fmt(q2(p['available']), b)}, в угодах {fmt(q2(p['locked']), b)}.\nЗароблено {fmt(q2(p['realized']), b)}, очікується {fmt(q2(p['potential']), b)}.", "tab": "portfolio"}


async def do_settings(desk, a, text):
    if not a["set"]:
        return {"text": "Скажи точніше, наприклад: «Постав мінімальний прибуток 2%», «Постав режим аналіз», «Постав максимальну суму 3000».", "tab": "settings"}
    desk.set(a["set"])
    await _update(desk)
    names = {"min_profit": "мінімальний прибуток, %", "max_risk": "максимальний ризик", "mode": "режим", "max_amount": "максимальна сума", "min_amount": "мінімальна сума"}
    rv = {"low": "низький", "medium": "середній", "high": "високий", "analysis": "аналіз", "semi": "напівавтомат", "auto": "автоматизація"}
    return {"text": "Готово: " + ", ".join(f"{names[k]} = {rv.get(v, v) if isinstance(v, str) else format(v, 'g')}" for k, v in a["set"].items()) + ".", "tab": "settings"}


async def do_help(desk, a, text): return {"text": HELP}


assert all("do_" + i in globals() for i in INTENTS)
