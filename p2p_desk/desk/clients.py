"""Клієнт ↔ клієнт. Дві окремі угоди на власні кошти й рахунок: купив у А, потім продав Б. Жодного транзиту чужих грошей."""
import time
from decimal import ROUND_DOWN, Decimal

from . import risk
from .money import ZERO, calc, dec

KYC = {"identity": "Документ перевірено, дані збігаються", "account_owner": "Рахунок належить самому клієнту", "funds_source": "Походження коштів пояснено", "sanctions": "Перевірено за санкційними списками", "agreement": "Умови й ціну погоджено письмово"}


def verified(c: dict) -> bool:
    return not c["blocked"] and all(c["kyc"].get(k) for k in KYC)


class Clients:
    def __init__(self, desk):
        self.d, self.db = desk, desk.db

    def all(self):
        rows = self.db.q("SELECT * FROM clients ORDER BY id DESC")
        for c in rows:
            c["verified"] = verified(c)
            c["missing"] = [v for k, v in KYC.items() if not c["kyc"].get(k)]
        return rows

    def requests(self, status=None):
        rows = self.db.q("SELECT r.*, c.name FROM requests r JOIN clients c ON c.id=r.client_id ORDER BY r.id DESC")
        return [r for r in rows if status is None or r["status"] == status]

    def add_request(self, client_id, side, asset, fiat, qty, price, payments=()):
        if side not in ("sell", "buy"):
            raise ValueError("Обери: клієнт продає чи купує")
        if not self.db.one("SELECT id FROM clients WHERE id=?", client_id):
            raise ValueError("Клієнта не знайдено")
        q, p = dec(qty), dec(price)
        if not q or q <= 0 or not p or p <= 0:
            raise ValueError("Кількість і ціна мають бути більші за нуль")
        return self.db.insert("requests", client_id=client_id, side=side, asset=asset, fiat=fiat, qty=format(q, "f"), price=format(p, "f"), payments=list(payments), status="open", created=time.time())

    def legal(self) -> list[dict]:
        if self.d.s["c2c_legal"]:
            return []
        return [risk.item("license", "critical", "Купувати й продавати криптовалюту для клієнтів у ЄС — це послуга, на яку потрібен дозвіл CASP (MiCA). Впиши свою правову підставу в «Безпека й API», а поки це тільки розрахунок")]

    def matches(self) -> list[dict]:
        """Усі пари: клієнт продає ↔ клієнт купує. Також видно, скільки бракує другій стороні."""
        by_id = {c["id"]: c for c in self.all()}
        reqs, res = self.requests("open"), []
        for a in (r for r in reqs if r["side"] == "sell"):
            for b in (r for r in reqs if r["side"] == "buy" and r["asset"] == a["asset"] and r["client_id"] != a["client_id"]):
                fx = self.d.fx(b["fiat"], a["fiat"])
                if fx is None:
                    continue
                qty = min(dec(a["qty"]), dec(b["qty"])).quantize(Decimal("0.00000001"), ROUND_DOWN)
                cross = a["fiat"] != b["fiat"]
                # між клієнтами немає комісії P2P-платформи: лишаються банк, конвертація та інше
                costs = {**self.d.s["costs"], "buy_fee_pct": 0, "sell_fee_pct": 0}
                c = calc(qty, a["price"], b["price"], costs, fx, cross)
                items = self.legal()
                for who, cl in (("Продавець", by_id[a["client_id"]]), ("Покупець", by_id[b["client_id"]])):
                    if cl["blocked"]:
                        items.append(risk.item("blocked", "critical", f"{who} {cl['name']}: клієнта заблоковано"))
                    elif not cl["verified"]:
                        items.append(risk.item("kyc", "critical", f"{who} {cl['name']}: перевірку не завершено, лишилось пунктів: {len(cl['missing'])}"))
                if cross:
                    items.append(risk.item("fx", "medium", "Різні валюти: курс твого банку може відрізнятися від офіційного"))
                items += risk.volatility(a["asset"], self.d.adverse(a["asset"]))
                res.append({"kind": "client", "key": f"client:{a['id']}:{b['id']}", "asset": a["asset"], "fiat": a["fiat"], "sell_fiat": b["fiat"], "seller": a, "buyer": b, "calc": c, "costs": costs, "risks": items, "risk": risk.worst(items),
                            "pay_seller": c["buy_sum"], "get_buyer": c["sell_sum_local"], "left_seller": dec(a["qty"]) - qty, "left_buyer": dec(b["qty"]) - qty})
        return sorted(res, key=lambda m: -m["calc"]["net"])

    def start(self, key: str) -> int:
        m = next((m for m in self.matches() if m["key"] == key), None)
        if not m:
            raise ValueError("Ця пара вже неактуальна")
        if m["calc"]["net"] <= 0:
            raise ValueError("Після витрат ця пара збиткова")
        with self.db.tx():
            by_id = {c["id"]: c for c in self.all()}
            sa, sb = by_id[m["seller"]["client_id"]], by_id[m["buyer"]["client_id"]]
            tid = self.d.trades.create("client", m["asset"], m["fiat"], m["sell_fiat"], m["calc"]["qty"], m["seller"]["price"], m["buyer"]["price"], costs=m["costs"],
                                       data={"ask": {"nick": sa["name"], "venue": "прямо з клієнтом"}, "bid": {"nick": sb["name"], "venue": "прямо з клієнтом"}, "buyer_name": sb["payer_name"] or sb["name"], "requests": [m["seller"]["id"], m["buyer"]["id"]], "clients": [sa["id"], sb["id"]]})
            for r in (m["seller"], m["buyer"]):
                self.db.update("requests", r["id"], status="matched", trade_id=tid)
        return tid

    def deal_risks(self, t) -> list[dict]:
        r = self.legal()
        by_id = {c["id"]: c for c in self.all()}
        for who, cid in zip(("Продавець", "Покупець"), t["data"].get("clients", [])):
            c = by_id.get(cid)
            if not c or not c["verified"]:
                r.append(risk.item("kyc", "critical", f"{who}: клієнта не перевірено або заблоковано"))
        return r

    def close(self, tid, status):
        """Після угоди: виконане списуємо, залишок заявки лишаємо відкритим."""
        t = self.d.trades.get(tid)
        for r in self.db.q("SELECT * FROM requests WHERE trade_id=?", tid):
            left = dec(r["qty"]) - dec(t["qty"]) if status == "done" else ZERO
            self.db.update("requests", r["id"], status=status, trade_id=None if status == "open" else tid)
            if left > dec(r["qty"]) * Decimal("0.001"):
                self.add_request(r["client_id"], r["side"], r["asset"], r["fiat"], left, r["price"], r["payments"])
