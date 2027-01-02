import json

import httpx
import pytest
from conftest import offer
from fastapi.testclient import TestClient
from starlette.websockets import WebSocketDisconnect

from desk.server import create_app, token

H = {"x-desk": "1"}


@pytest.fixture
def web(desk):
    with TestClient(create_app(desk, loop=False), base_url="http://127.0.0.1:8787") as c:
        yield c


@pytest.fixture
def me(web):
    web.get("/login", params={"t": token()})
    return web


def test_closed_without_token(web):
    for m, p in (("GET", "/api/state"), ("POST", "/api/ask"), ("GET", "/api/export/ledger.csv"), ("DELETE", "/api/secrets/BINANCE_API_KEY"), ("GET", "/")):
        assert web.request(m, p, headers=H).status_code == 401, p
    assert web.get("/login", params={"t": "wrong"}).status_code == 403 and web.get("/login", params={"t": "ї"}).status_code == 403
    assert web.get("/api/state", headers={"x-desk-token": "ї".encode()}).status_code == 401


def test_cookie_and_headers(web):
    r = web.get("/login", params={"t": token()}, follow_redirects=False)
    c = r.headers["set-cookie"].lower()
    assert "httponly" in c and "samesite=strict" in c
    r = web.get("/api/state")
    assert r.status_code == 200 and r.headers["x-frame-options"] == "DENY" and "default-src 'self'" in r.headers["content-security-policy"] and r.headers["cache-control"] == "no-store"


def test_foreign_site_cannot_post(me):
    assert me.post("/api/settings", json={"mode": "auto"}).status_code == 403
    assert me.patch("/api/settings", json={"mode": "auto"}, headers=H).status_code == 200


def test_ws_needs_login_and_origin(web):
    for h in ({}, {"origin": "http://evil.example", "cookie": "desk=" + token()}):
        with pytest.raises(WebSocketDisconnect):
            with web.websocket_connect("ws://127.0.0.1:8787/ws", headers=h):
                pass
    with web.websocket_connect("ws://127.0.0.1:8787/ws", headers={"origin": "http://127.0.0.1:8787", "cookie": "desk=" + token()}) as ws:
        web.patch("/api/settings", json={"min_profit": 2}, headers={**H, "x-desk-token": token()})
        assert ws.receive_text() == "changed"


def test_secret_never_comes_back(me, desk):
    s = "TOPSECRETVALUE123456"
    assert me.post("/api/secrets", json={"BYBIT_API_KEY": s, "BYBIT_API_SECRET": s}, headers=H).status_code == 200
    assert desk.vault.get("BYBIT_API_KEY") == s
    for p in ("/api/state", "/api/history", "/api/export/audit.csv"):
        assert s not in me.get(p).text
    assert s.encode() not in desk.db.one("SELECT blob FROM secrets LIMIT 1")["blob"]
    me.delete("/api/secrets/BYBIT_API_KEY", headers=H)
    assert desk.vault.get("BYBIT_API_KEY") is None
    assert me.post("/api/secrets", json={"SEED_PHRASE": "a b c"}, headers=H).status_code == 400


@pytest.mark.parametrize("rights,ok", [({"enableReading": True, "ipRestrict": True}, True), ({"enableReading": True, "enableWithdrawals": True}, False), ({"enableReading": True, "enableSpotAndMarginTrading": True}, False), ({"enableReading": False}, False)])
def test_binance_key_rights(me, desk, rights, ok):
    desk.http = httpx.AsyncClient(transport=httpx.MockTransport(lambda r: httpx.Response(200, json=rights)))
    r = me.post("/api/secrets", json={"BINANCE_API_KEY": "k" * 30, "BINANCE_API_SECRET": "s" * 30}, headers=H)
    assert (r.status_code == 200) is ok and bool(desk.vault.get("BINANCE_API_SECRET")) is ok


def test_user_journey(me, desk):
    def post(p, **b):
        r = me.post("/api" + p, json=b, headers=H)
        assert r.status_code == 200, r.text
        return r.json()
    text = "King\n900 orders 99%\n4.10 PLN\nAvailable 5,000 USDT\nLimit 100 - 20,000 PLN\nBLIK"
    items = post("/offers/parse", text=text, asset="USDT", fiat="PLN", side="ask")["items"]
    post("/offers", venue="Binance", items=items)
    post("/offers", venue="Binance", items=[offer("bid", "4,20", "B")])
    st = me.get("/api/state").json()
    assert st["advice"]["kind"] == "opp" and len(st["permissions"]) == 6
    post("/trades", opp=st["opps"][0]["key"], amount="1000")
    t = me.get("/api/state").json()["trades"][0]
    assert t["label"] == "Знайдено можливість" and t["advice"]["now"]
    r = me.post(f"/api/trades/{t['id']}/move", json={"to": "completed"}, headers=H)
    assert r.status_code == 400 and "не можна" in r.json()["error"]
    assert me.get("/api/history").json()["trades"][0]["id"] == t["id"]


@pytest.mark.parametrize("items", [[{}], [offer("ask", "0", "x")], [offer("ask", "-4", "x")], [offer("ask", "4", "x", lo="500", hi="100")], [{**offer("ask", "4", "x"), "asset": "<b>"}], [{**offer("ask", "4", "x"), "side": "up"}]])
def test_bad_offers(me, items):
    assert me.post("/api/offers", json={"items": items}, headers=H).status_code == 400


def test_bad_input_is_400_not_500(me):
    for m, p, b in (("POST", "/api/calc", {"qty": "x"}), ("POST", "/api/watch", {"asset": "../etc"}), ("POST", "/api/watch", {"asset": "NOSUCHCOIN"}), ("POST", "/api/ledger", {"currency": "PLN", "amount": "-5"}), ("POST", "/api/clients", {}),
                    ("POST", "/api/requests", {"asset": "USDT", "fiat": "PLN", "client_id": 99, "side": "buy", "qty": 1, "price": 1}), ("PATCH", "/api/settings", {"min_profit": []}), ("GET", "/api/export/secrets.csv", None), ("POST", "/api/trades/77/move", {"to": "paid"})):
        r = me.request(m, p, json=b, headers=H)
        assert r.status_code == 400, (p, r.status_code, r.text)


def test_csv_formula_injection(me, desk):
    desk.adjust("PLN", 5, note="x")
    desk.db.x("UPDATE ledger SET reason='=HYPERLINK(1)'")
    assert "'=HYPERLINK" in me.get("/api/export/ledger.csv").text


def test_path_traversal(me):
    for p in ("/assets/../../desk/config.py", "/assets/%2e%2e/%2e%2e/desk/config.py", "/../.env", "/..%2f.env"):
        assert "DEFAULTS" not in me.get(p).text and "DESK_HOST" not in me.get(p).text


def test_state_is_plain_json(me): json.dumps(me.get("/api/state").json())
