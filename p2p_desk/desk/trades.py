"""Угода від пошуку до закриття: автомат станів, підтвердження, журнал грошей і пояснення, що робити зараз."""
import time
from decimal import Decimal

from . import risk
from .money import ZERO, calc, dec, fg, fmt, fpct, price_for_profit, q2

LABEL = {"found": "Знайдено можливість", "awaiting": "Чекає підтвердження", "buying": "Купівлю розпочато", "paid": "Оплату надіслано", "received": "Монети отримано",
         "ready": "Готово до продажу", "selling": "Продаж розпочато", "verifying": "Перевірка платежу", "completed": "Завершено", "cancelled": "Скасовано", "disputed": "Суперечка"}
EN = {"found": "Opportunity found", "awaiting": "Awaiting confirmation", "buying": "Purchase initiated", "paid": "Payment pending", "received": "Crypto received", "ready": "Ready to sell",
      "selling": "Sale initiated", "verifying": "Payment verification", "completed": "Completed", "cancelled": "Cancelled", "disputed": "Disputed"}
FLOW = {"found": ["awaiting", "cancelled"], "awaiting": ["buying", "cancelled"], "buying": ["paid", "cancelled"], "paid": ["received", "disputed"], "received": ["ready", "disputed"],
        "ready": ["selling"], "selling": ["verifying", "ready", "disputed"], "verifying": ["completed", "disputed"], "disputed": ["resume", "cancelled"], "completed": [], "cancelled": []}
OPEN = ("found", "awaiting", "buying", "paid", "received", "ready", "selling", "verifying", "disputed")
HOLDING = ("received", "ready", "selling", "verifying")          # монета вже в мене
LOCKED = ("buying", "paid", "received", "ready", "selling", "verifying", "disputed")

# Що саме користувач підтверджує на кожному кроці. Скриншот чи повідомлення не рахуються.
CONFIRM = {
    "buying": [("seller_checked", "Профіль продавця, ліміти й ціну в самому оголошенні перевірено")],
    "paid": [("own_account", "Оплата пішла з мого власного рахунку, на моє ім'я"), ("no_crypto_words", "У призначенні платежу немає нічого, чого не просив продавець")],
    "received": [("in_wallet", "Монети вже у моєму гаманці на платформі. Бачу їх у балансі на власні очі, а не на скриншоті")],
    "selling": [("buyer_checked", "Профіль покупця і суму перевірено")],
    "verifying": [("buyer_marked", "Покупець позначив оплату на платформі. Монети ще не відпущено")],
    "completed": [("money_in_bank", "Гроші вже зараховані. Бачу їх у своєму банку на власні очі, а не на скриншоті"), ("released_after", "Монети відпускаю тільки після цього")],
}


class TradeError(Exception):
    def __init__(self, msg, field=""):
        super().__init__(msg)
        self.field = field


class Trades:
    def __init__(self, desk):
        self.d, self.db = desk, desk.db

    def get(self, id_) -> dict:
        t = self.db.one("SELECT * FROM trades WHERE id=?", int(id_))
        if not t:
            raise TradeError(f"Угоди №{id_} немає")
        return t

    def open(self) -> list[dict]:
        return self.db.q(f"SELECT * FROM trades WHERE status IN ({','.join('?' * len(OPEN))}) ORDER BY id DESC", *OPEN)

    # ---- розрахунок -------------------------------------------------
    def calc(self, t: dict, sell_price=None, qty=None) -> dict:
        fx = self.d.fx(t["sell_fiat"], t["fiat"])
        if fx is None:
            raise TradeError(f"Немає курсу {t['sell_fiat']} → {t['fiat']}")
        return calc(qty or t["qty"], t["buy_price"], sell_price or t["sell_price"], t["costs"], fx, t["fiat"] != t["sell_fiat"], dec(t["data"].get("transfer"), ZERO))

    def final(self, t: dict, received_net: Decimal) -> Decimal:
        """Підсумок за фактом: скільки справді прийшло мінус скільки справді вклали."""
        fx = self.d.fx(t["sell_fiat"], t["fiat"]) or Decimal(1)
        c = self.calc(t)
        conv = received_net * fx * dec(t["costs"].get("fx_pct"), ZERO) / 100 if t["fiat"] != t["sell_fiat"] else ZERO
        return received_net * fx - conv - c["invest"]

    # ---- створення --------------------------------------------------
    def create(self, kind, asset, fiat, sell_fiat, qty, buy_price, sell_price, *, costs=None, data=None) -> int:
        if self.d.s["mode"] == "analysis":
            raise TradeError("Увімкнено режим «Аналіз»: угоди не створюються. Перемкни на «Напівавтомат» у налаштуваннях")
        qty, bp, sp = dec(qty), dec(buy_price), dec(sell_price)
        if not qty or qty <= 0 or not bp or bp <= 0 or not sp or sp <= 0:
            raise TradeError("Кількість і ціни мають бути більші за нуль")
        now = time.time()
        tid = self.db.insert("trades", kind=kind, status="found", asset=asset, fiat=fiat, sell_fiat=sell_fiat, qty=format(qty, "f"), buy_price=format(bp, "f"), sell_price=format(sp, "f"),
                             costs=costs or self.d.s["costs"], data=data or {}, created=now, updated=now)
        self._event(tid, "", "found", "Створено", {})
        self.db.audit("trade.create", f"№{tid} {kind} {asset} {fmt(qty)} {fmt(bp)}→{fmt(sp)}")
        return tid

    def from_opp(self, key: str, amount=None) -> int:
        o = next((o for o in self.d.opps if o["key"] == key), None)
        if not o:
            raise TradeError("Ця можливість уже неактуальна: ціни змінились або застаріли")
        if any(t["data"].get("opp") == key for t in self.open()):
            raise TradeError("За цією парою вже є відкрита угода")
        qty = o["calc"]["qty"]
        if amount:
            want = dec(amount) / o["calc"]["buy_price"]
            if want > qty * Decimal("1.0001"):
                raise TradeError(f"Більше ніж {fmt(o['calc']['buy_sum'], o['fiat'])} провести не вийде: {o['limited_by']}", "amount")
            if want * o["calc"]["buy_price"] < max(dec(o["ask"]["min_fiat"], ZERO), ZERO):
                raise TradeError(f"Мінімум продавця: {fmt(o['ask']['min_fiat'], o['fiat'])}", "amount")
            qty = min(want, qty)
        transfer = self.d.s["transfer_fee"].get(o["asset"], 0) if o["ask"]["venue"] != o["bid"]["venue"] else 0
        return self.create("p2p", o["asset"], o["fiat"], o["sell_fiat"], qty, o["calc"]["buy_price"], o["calc"]["sell_price"],
                           data={"opp": key, "ask": o["ask"], "bid": o["bid"], "risks": o["risks"], "transfer": str(transfer)})

    # ---- переходи ---------------------------------------------------
    def risks(self, t: dict) -> list[dict]:
        a, b = t["data"].get("ask") or {}, t["data"].get("bid") or {}
        s, r = self.d.s, []
        r += risk.platform({a.get("venue"), b.get("venue")} - {None}, t["asset"], s)
        if t["kind"] == "client":
            r += self.d.clients.deal_risks(t)
        before = t["status"] in ("found", "awaiting", "buying")
        if a.get("price") and before:
            r += risk.counterparty(a, s, "Продавець") + risk.price_sanity(a, self.d.fair(t["asset"], t["fiat"]), "Продавець")
        if b.get("price") and t["status"] != "completed":
            r += risk.counterparty(b, s, "Покупець")
        r += risk.volatility(t["asset"], self.d.adverse(t["asset"]))
        if before:
            base = self.d.fx(t["fiat"], s["base_fiat"]) or Decimal(1)
            r += risk.bank(risk.bank_moved(self.db, s), s, dec(t["qty"]) * dec(t["buy_price"]) * base)
            bal = self.d.balance(t["fiat"])
            need = self.calc(t)["invest"]
            if bal is not None and bal < need:
                r.append(risk.item("balance", "medium", f"У портфелі {fmt(bal, t['fiat'])}, а треба {fmt(q2(need), t['fiat'])}"))
        return r

    def move(self, id_, to: str, form: dict | None = None) -> dict:
        form = form or {}
        with self.db.tx():
            t = self.get(id_)
            src, data = t["status"], dict(t["data"])
            if to not in FLOW[src]:
                raise TradeError(f"Зі стану «{LABEL[src]}» не можна перейти до «{LABEL.get(to, to)}»")
            if to == "resume":
                to = data.pop("before_dispute", "paid")
            else:
                for f, text in CONFIRM.get(to, []):
                    if form.get(f) is not True:
                        raise TradeError("Підтвердь: " + text, f)
            upd, note = {}, str(form.get("note") or "")[:300]
            if to == "buying":
                if self.d.s["mode"] == "analysis":
                    raise TradeError("Режим «Аналіз»: фінансові дії вимкнено")
                crit = [r["text"] for r in self.risks(t) if r["level"] == "critical"]
                if crit:
                    raise TradeError("Критичний ризик, далі не пускаю: " + "; ".join(crit))
                upd |= self._actual(t, form, "buy_price", "qty")
                t2 = {**t, **upd}
                c = self.calc(t2)
                if c["net"] <= 0:
                    raise TradeError(f"За цими цифрами угода збиткова: {fmt(q2(c['net']), t['fiat'])}. Мінімальна ціна продажу {fmt(c['break_even'], t['sell_fiat'])}", "buy_price")
            elif to == "paid":
                c = self.calc(t)
                self._book(t, t["fiat"], -c["invest"], "Оплата купівлі")
                data["invested"] = str(c["invest"])
            elif to == "received" and src == "paid":
                got = dec(form.get("qty"), dec(t["qty"]))
                if got <= 0:
                    raise TradeError("Вкажи, скільки монет прийшло", "qty")
                if got < dec(t["qty"]) * Decimal("0.999"):
                    if not note:
                        raise TradeError(f"Прийшло менше, ніж домовлено ({fmt(got)} із {fmt(t['qty'])}). Відкрий «Суперечка» або поясни причину в примітці", "note")
                # вклад уже сплачено: нова кількість змінює собівартість монети, а не суму
                upd["buy_price"] = format(dec(t["qty"]) * dec(t["buy_price"]) / got, "f")
                upd["qty"] = format(got, "f")
                self._book(t, t["asset"], got, "Монети отримано")
            elif to == "selling":
                upd |= self._actual(t, form, "sell_price")
                c = self.calc({**t, **upd})
                if c["net"] < 0 and form.get("accept_loss") is not True:
                    raise TradeError(f"Продаж по {fmt(c['sell_price'])} дає збиток {fmt(q2(c['net']), t['fiat'])}. Якщо виходиш свідомо, постав «Погоджуюсь на збиток»", "accept_loss")
                if form.get("buyer_name"):
                    data["buyer_name"] = str(form["buyer_name"])[:80]
            elif to == "completed":
                name, payer = (data.get("buyer_name") or str(form.get("buyer_name") or "")), str(form.get("payer_name") or "")
                if not name or not payer:
                    raise TradeError("Впиши ім'я покупця з платформи та ім'я відправника з банку", "payer_name")
                if not risk.payer_check(name, payer):
                    raise TradeError(f"Ім'я відправника «{payer}» не збігається з покупцем «{name}». Це платіж від третьої особи: монети не відпускай, відкрий «Суперечка»", "payer_name")
                c = self.calc(t)
                due, got = c["sell_sum_local"], dec(form.get("amount"))
                if not got or got <= 0:
                    raise TradeError("Впиши суму, яка справді прийшла", "amount")
                if got < due - max(due * Decimal("0.001"), Decimal("0.05")):
                    raise TradeError(f"Прийшло {fmt(got)}, а має бути {fmt(q2(due), t['sell_fiat'])}. Монети не відпускай, доки не прийде решта", "amount")
                fees = got * (dec(t["costs"].get("sell_fee_pct"), ZERO) + dec(t["costs"].get("bank_sell_pct"), ZERO)) / 100 + dec(t["costs"].get("bank_sell_fixed"), ZERO)
                net = self.final(t, got - fees)
                self._book(t, t["asset"], -dec(t["qty"]), "Монети продано")
                self._book(t, t["sell_fiat"], got - fees, "Гроші від продажу")
                upd |= {"net": format(net, "f"), "closed": time.time()}
                data["received"], data["payer_name"] = str(got), payer
                if t["kind"] == "client":
                    self.d.clients.close(t["id"], "done")
            elif to == "disputed":
                if not note:
                    raise TradeError("Коротко опиши, що сталося: це знадобиться для апеляції", "note")
                data["before_dispute"] = src
            elif to == "cancelled":
                if src == "disputed" and data.get("invested"):
                    upd |= self._refund(t, data, form)
                if "net" not in upd:
                    upd["net"] = "0"
                upd["closed"] = time.time()
                if t["kind"] == "client":
                    self.d.clients.close(t["id"], "open")
            self.db.update("trades", t["id"], status=to, data=data, updated=time.time(), **upd)
            self._event(t["id"], src, to, note, {k: v for k, v in form.items() if k != "note"})
            self.db.audit("trade.move", f"№{t['id']} {src}→{to}")
        return self.get(id_)

    def _refund(self, t, data, form) -> dict:
        """Скасування після суперечки: фіксуємо, що повернулося, решта — збиток."""
        back = dec(form.get("refund"))
        if back is None or back < 0:
            raise TradeError("Впиши, скільки грошей повернулося (0, якщо нічого)", "refund")
        if back > dec(data["invested"]):
            raise TradeError("Повернути могли не більше, ніж ти вклав", "refund")
        held = sum((dec(r["amount"]) for r in self.db.q("SELECT amount FROM ledger WHERE trade_id=? AND currency=?", t["id"], t["asset"])), ZERO)
        if held > 0:
            self._book(t, t["asset"], -held, "Монети вибули через суперечку")
        if back:
            self._book(t, t["fiat"], back, "Повернення коштів")
        return {"net": format(back - dec(data["invested"]), "f")}

    def _actual(self, t, form, *fields) -> dict:
        res = {}
        for f in fields:
            if form.get(f) not in (None, ""):
                v = dec(form[f])
                if not v or v <= 0:
                    raise TradeError("Число має бути більше за нуль", f)
                res[f] = format(v, "f")
        return res

    def _event(self, tid, src, dst, note, data):
        self.db.insert("trade_events", trade_id=tid, ts=time.time(), src=src, dst=dst, note=note, data=data)

    def _book(self, t, cur, amount: Decimal, reason):
        self.db.insert("ledger", ts=time.time(), currency=cur, amount=format(round(amount, 10), "f"), trade_id=t["id"], reason=f"Угода №{t['id']}: {reason}")

    # ---- переоцінка після кожного оновлення цін ------------------------
    def evaluate(self, t: dict, now: float) -> dict:
        """Скільки дасть продаж просто зараз. Тільки зі свіжих цін покупців; немає даних — так і кажемо."""
        sell_amt = dec(t["qty"]) * dec(t["sell_price"])
        best = None
        for o in self.d.fresh_offers(now):
            if o["asset"] != t["asset"] or o["side"] != "bid" or o["fiat"] != t["sell_fiat"] or t["kind"] == "client":
                continue
            p = dec(o["price"])
            amt = dec(t["qty"]) * p
            if (o["max_fiat"] and dec(o["max_fiat"]) < amt) or dec(o["min_fiat"], ZERO) > amt or (o["available"] and dec(o["available"]) < dec(t["qty"])):
                continue
            if best is None or p > dec(best["price"]):
                best = o
        locked = t["status"] in ("selling", "verifying") or t["kind"] == "client"
        price = dec(t["sell_price"]) if locked else dec(best["price"]) if best else None
        if price is None:
            fair = self.d.fair(t["asset"], t["sell_fiat"])
            return {"state": "nodata", "ts": now, "price": None, "net": None, "net_pct": None, "fair": str(fair) if fair else None, "conf": 0,
                    "text": "Немає свіжої ціни покупця на весь обсяг. Онови оголошення у «Ринок P2P»"}
        c = self.calc(t, sell_price=price)
        target = dec(self.d.s["min_profit"])
        st = "fixed" if locked else "loss" if c["net"] < 0 else "near" if c["net_pct"] < dec(self.d.s["warn_margin"]) else "profit" if c["net_pct"] >= target and t["status"] in HOLDING else "ok"
        text = {"loss": f"Зараз продаж дає збиток {fmt(q2(c['net']), t['fiat'])}. Не поспішай: ціна беззбитковості {fmt(c['break_even'], t['sell_fiat'])}",
                "near": f"Близько до нуля: лишилося {fmt(q2(c['net']), t['fiat'])} ({fpct(c['net_pct'])})",
                "profit": f"Можна продавати по {fmt(price, t['sell_fiat'])}: чистими {fmt(q2(c['net']), t['fiat'])} ({fpct(c['net_pct'])})",
                "ok": f"Поки в плюсі: {fmt(q2(c['net']), t['fiat'])} ({fpct(c['net_pct'])})",
                "fixed": f"Ціну зафіксовано: чистими {fmt(q2(c['net']), t['fiat'])} ({fpct(c['net_pct'])})"}[st]
        return {"state": st, "ts": now, "price": str(price), "net": str(c["net"]), "net_pct": str(round(c["net_pct"], 4)), "buyer": best["nick"] if best and not locked else "", "conf": 90 if best and best["origin"] == "api" else 70, "text": text}

    # ---- пояснення ---------------------------------------------------
    def advice(self, t: dict) -> dict:
        c = self.calc(t)
        ev = t["data"].get("eval") or {}
        f, sf, a = t["fiat"], t["sell_fiat"], t["asset"]
        ask, bid = t["data"].get("ask") or {}, t["data"].get("bid") or {}
        seller, buyer = ask.get("nick") or "продавець", bid.get("nick") or "покупець"
        tgt = price_for_profit(c, self.d.s["min_profit"])
        hold = dec(t["qty"])
        buy_line = f"{fmt(hold, a)} по {fmt(t['buy_price'], f)}, разом {fmt(q2(c['buy_sum']), f)}"
        done = {"found": "Знайдено пару і пораховано прибуток.", "awaiting": "Розрахунок готовий, гроші ще не рухались.", "buying": f"Ордер на купівлю відкрито: {buy_line}.",
                "paid": f"Продавцю надіслано {fmt(q2(c['buy_sum']), f)}.", "received": f"{fmt(hold, a)} у твоєму гаманці.", "ready": f"{fmt(hold, a)} готові до продажу.",
                "selling": f"Продаж відкрито по {fmt(t['sell_price'], sf)}.", "verifying": "Покупець повідомив, що оплатив.", "completed": f"Угоду закрито. Чистий результат {fmt(q2(dec(t['net'], ZERO)), f)}.",
                "cancelled": f"Угоду скасовано. Результат {fmt(q2(dec(t['net'], ZERO)), f)}.", "disputed": "Відкрито суперечку, рух грошей зупинено."}[t["status"]]
        now = {"found": ["Переглянь ризики нижче.", "Якщо все гаразд, натисни «Готую угоду»."],
               "awaiting": [f"Відкрий оголошення «{seller}» ({ask.get('venue') or 'платформа'}).", f"Звір ціну {fmt(t['buy_price'], f)} і ліміти. Якщо ціна інша, впиши нову: прибуток перерахується.", "Переконайся, що покупець «" + buyer + "» ще активний: спершу вихід, потім вхід."],
               "buying": [f"Заплати рівно {fmt(q2(c['buy_sum']), f)} зі СВОГО рахунку на ім'я, вказане на платформі.", "Якщо ім'я отримувача інше, не плати й скасуй ордер.", "Після переказу натисни «Оплачено» на платформі й тут."],
               "paid": ["Чекай, доки продавець відпустить монети. Усе спілкування веди лише в чаті платформи.", "Ордер не скасовуй: після оплати це втрата захисту.", "Якщо час ордера минув, а монет немає, відкрий апеляцію на платформі та «Суперечка» тут."],
               "received": ["Звір кількість у гаманці з ордером.", "Підготуй продаж."],
               "ready": [f"Продавай не дешевше ніж {fmt(c['break_even'], sf)}: це нуль.", f"Ціль {fg(self.d.s['min_profit'])}% чистими: від {fmt(tgt, sf)}.", "Обери покупця з повним обсягом і рейтингом та відкрий ордер на продаж."],
               "selling": [f"Чекай на платіж {fmt(q2(c['sell_sum_local']), sf)}.", "Монети НЕ відпускай, доки гроші не зараховані у твоєму банку."],
               "verifying": ["Зайди у свій банк напряму, не за посиланням від покупця.", f"Перевір: сума {fmt(q2(c['sell_sum_local']), sf)}, статус «зараховано», ім'я відправника збігається з покупцем.", "Тільки після цього відпусти монети й закрий угоду тут."],
               "completed": ["Нічого. Збережи підтвердження платежів для податкової."], "cancelled": ["Нічого."],
               "disputed": ["Збери докази: чек банку, чат ордера, ID ордера.", "Подай апеляцію на платформі. Не домовляйся поза нею і не відпускай монети.", "Коли вирішиться, натисни «Продовжити» або «Скасувати» з сумою повернення."]}[t["status"]]
        nxt = next((LABEL[x] for x in FLOW[t["status"]] if x not in ("cancelled", "disputed", "resume")), "—")
        before = t["status"] in ("found", "awaiting", "buying")
        exit_ = ("Гроші ще не пішли: просто скасуй, втрат немає." if before else "Скасувати після оплати не можна. Якщо щось не так, відкрий «Суперечка» й апеляцію на платформі." if t["status"] == "paid"
                 else f"Продай першому надійному покупцю від {fmt(c['break_even'], sf)}. Нижче цієї ціни кожні 0,01 {sf} коштують {fmt(c['sold_qty'] * c['fx'] * Decimal('0.01'), f)}." if t["status"] in ("received", "ready")
                 else "Не відпускай монети без грошей у банку. Якщо платіж не прийшов, відкрий «Суперечка»." if t["status"] in ("selling", "verifying", "disputed") else "Угоду закрито.")
        chg = {"loss": "Ринок пішов проти тебе. " + ("Не заходь в угоду." if before else "Можна почекати або вийти з малим збитком: обери ціну, програма покаже суму."),
               "near": "Запас майже вичерпано. " + ("Краще не починати." if before else "Якщо є покупець вище нуля, продавай."), "nodata": ev.get("text", ""),
               "profit": "Ринок на твоєму боці. " + ev.get("text", ""), "ok": ev.get("text", ""), "fixed": "Ціну вже зафіксовано ордером, ринок на неї не впливає."}.get(ev.get("state"), "Чекаю на оновлення цін.")
        return {"done": done, "now": now if isinstance(now, list) else [now], "next": nxt, "risks": [] if t["status"] in ("completed", "cancelled") else self.risks(t), "when_sell": f"Від {fmt(tgt, sf)} ({fg(self.d.s['min_profit'])}% чистими)" if tgt else "—",
                "break_even": c["break_even"], "target": tgt, "net": c["net"], "net_pct": c["net_pct"], "market": chg, "exit": exit_}

    def view(self, t: dict) -> dict:
        flow = [x for x in FLOW[t["status"]]]
        r = {**t, "label": LABEL[t["status"]], "label_en": EN[t["status"]], "calc": self.calc(t), "flow": [{"to": x, "label": "Продовжити" if x == "resume" else LABEL[x], "confirm": [{"id": i, "text": tx} for i, tx in CONFIRM.get(x, [])]} for x in flow],
             "advice": self.advice(t), "open": t["status"] in OPEN}
        r["risk"] = risk.worst(r["advice"]["risks"])
        return r
