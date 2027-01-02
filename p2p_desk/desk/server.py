"""HTTP і WebSocket. Один користувач, вхід за локальним токеном, за замовчуванням видно лише з цього комп'ютера."""
import asyncio
import contextlib
import csv
import hmac
import io
import logging
import os
import re
import secrets
import time
from logging.handlers import RotatingFileHandler

from fastapi import Body, FastAPI, Request, WebSocket, WebSocketDisconnect
from fastapi.responses import FileResponse, JSONResponse, RedirectResponse, Response
from fastapi.staticfiles import StaticFiles

from . import ai, commands
from .clients import KYC
from .config import APP, ASSETS, EEA, FIATS, PHONE, data_dir
from .core import Desk
from .money import calc, dec, out, price_for_profit
from .sources.base import SourceError
from .sources.paste import PAY, guess, parse
from .trades import TradeError

log = logging.getLogger("desk")
DIST = APP / "web" / "dist"
COOKIE = "desk"


def token() -> str:
    f = data_dir() / "access.token"
    if not f.exists():
        fd = os.open(f, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        os.write(fd, secrets.token_urlsafe(24).encode())
        os.close(fd)
    return f.read_text().strip()


def permissions(d: Desk) -> list[dict]:
    st = {x["id"]: x["status"] for x in [*(s.status() for s in d.sources), ai.status(d)]}
    def row(name, why, rights, state): return {"name": name, "why": why, "rights": rights, "state": state}
    def key(id_): return {"inactive": "off", "error": "error"}.get(st[id_], "on")
    army = row("P2P.Army через твій сервер", "Оголошення Bybit без ручного вставляння", "Серверу йдуть ключ P2P.Army, валюта й твої умови (сума, прибуток, комісії). Угод, клієнтів і балансів він не бачить", key("p2p_army"))
    if PHONE:
        return [
            {"id": "A", "title": "Обов'язкові", "items": [row("Інтернет: stream.bybit.com, data-stream.binance.vision, data-api.binance.vision, api.nbp.pl, api.frankfurter.dev", "Біржові ціни й курси валют", "Тільки читання публічних даних, без ключів", "on"),
                                                          row("Сховище браузера", "Угоди, клієнти, налаштування", "Лише на цьому телефоні. Нікуди не надсилаються", "on")]},
            {"id": "B", "title": "Додаткові", "items": [army, row("Ключі Binance, Bybit, Claude, Telegram", "На телефоні не використовуються", "Вони є лише у версії для комп'ютера", "never")]},
            {"id": "D", "title": "Для повідомлень", "items": [row("Сповіщення айфона", "Пише, коли з'являється вигідна різниця, навіть якщо програма закрита", "Вмикаєш ти. Надсилає лише твій сервер", "on" if d.army.info.get("push") else "off")]},
            {"id": "E", "title": "Для управління фінансами та угодами", "items": [row("Торгівля, виведення, банк", "Не запитую", "Оплату, підтвердження платежу й відпускання монет робиш тільки ти на платформі", "never")]},
        ]
    return [
        {"id": "A", "title": "Обов'язкові", "items": [row("Інтернет: stream.bybit.com, data-stream.binance.vision, data-api.binance.vision, api.nbp.pl, api.frankfurter.dev", "Біржові ціни й курси валют", "Тільки читання публічних даних, без ключів", "on"),
                                                      row("Папка даних програми", "База, журнал, ключ шифрування", "Лише власна папка " + str(data_dir()), "on")]},
        {"id": "B", "title": "Додаткові", "items": [army, row("Binance API: читання", "Імпорт твоїх P2P-ордерів і балансів", "Тільки «Enable Reading», бажано з прив'язкою до IP. Ключ із торгівлею чи виведенням програма відхилить", key("binance_account")),
                                                    row("Bybit P2P API", "Живі оголошення замість ручного вставляння", "Читання P2P. Bybit дає його лише рекламодавцям (General Advertiser)", key("bybit_p2p")),
                                                    row("Claude API", "Розуміння складних фраз", "Бачить лише текст твого повідомлення", key("claude"))]},
        {"id": "C", "title": "Для автоматизації", "items": [row("Режим «Автоматизація»", "Сам оновлює історію ордерів кожні 15 хв", "Нових прав не треба. Грошових дій режим не виконує", "on" if d.s["mode"] == "auto" else "off")]},
        {"id": "D", "title": "Для повідомлень", "items": [row("Telegram-бот", "Сповіщення на телефон", "Токен бота від @BotFather та ID твого чату. Бот тільки надсилає", key("telegram"))]},
        {"id": "E", "title": "Для управління фінансами та угодами", "items": [row("Торгівля, виведення, банк", "Не запитую", "Оплату, підтвердження платежу й відпускання монет робиш тільки ти на платформі", "never")]},
        {"id": "F", "title": "Для локальної інфраструктури", "items": [row("Порт " + os.environ.get("DESK_PORT", "8787"), "Сторінка програми у браузері", "Тільки цей комп'ютер; домашня мережа вмикається через DESK_HOST", "on")]},
    ]


def state(d: Desk) -> dict:
    now = time.time()
    book = sorted(d.offers(), key=lambda o: -o["fetched"])[:400]
    return {
        "now": now, "phone": PHONE, "settings": {k: v for k, v in d.s.items() if k != "relay"}, "army": d.army.view(), "banner": d.banner(), "advice": d.advise(), "market": d.market, "opps": d.opps, "signals": [s for s in d.signals if s["valid_until"] > now],
        "offers": [{**o, "fresh": now - o["fetched"] <= d.max_age(o), "valid_until": d.valid_until(o)} for o in book],
        "trades": [d.trades.view(t) for t in d.open_trades()], "portfolio": d.portfolio(),
        "clients": d.clients.all(), "requests": d.clients.requests(), "matches": d.clients.matches(), "legal_ok": bool(d.s["c2c_legal"]), "kyc": [{"id": k, "text": v} for k, v in KYC.items()],
        "notifications": d.db.q("SELECT id, ts, kind, level, title, text, read FROM notifications ORDER BY id DESC LIMIT 60"), "unread": d.db.one("SELECT COUNT(*) n FROM notifications WHERE read=0")["n"],
        "sources": [*(s.status() for s in d.sources), ai.status(d)], "secrets": d.vault.listing(), "permissions": permissions(d),
        "fx": {"label": d.fx_label, "rates": d.rates, "ok": d.fx_ts > 0}, "spot_ts": d.spot_ts, "lists": {"assets": ASSETS, "fiats": FIATS, "payments": PAY, "eea": d.s["country"] in EEA},
    }


def create_app(desk: Desk | None = None, loop=True) -> FastAPI:
    @contextlib.asynccontextmanager
    async def life(app):
        d = app.state.desk = desk or Desk()
        d.recompute()
        task = asyncio.create_task(d.run()) if loop else None
        yield
        if task:
            task.cancel()
            with contextlib.suppress(asyncio.CancelledError):
                await task
        await d.http.aclose()

    app = FastAPI(title="P2P Desk", lifespan=life, docs_url=None, redoc_url=None, openapi_url=None)
    tok = token()

    def authed(c) -> bool:
        given = c.cookies.get(COOKIE) or c.headers.get("x-desk-token") or ""
        return hmac.compare_digest(given.encode(), tok.encode())

    @app.middleware("http")
    async def guard(req: Request, call_next):
        p = req.url.path
        if p.startswith("/api/"):
            if not authed(req):
                return JSONResponse({"error": "Відкрий програму за посиланням із вікна запуску"}, 401)
            # чужий сайт не може поставити цей заголовок без дозволу CORS
            if req.method != "GET" and req.headers.get("x-desk") != "1":
                return JSONResponse({"error": "Запит відхилено"}, 403)
        r = await call_next(req)
        r.headers.update({"X-Content-Type-Options": "nosniff", "X-Frame-Options": "DENY", "Referrer-Policy": "no-referrer",
                          "Content-Security-Policy": "default-src 'self'; img-src 'self' data:; style-src 'self' 'unsafe-inline'; connect-src 'self' wss://stream.bybit.com wss://data-stream.binance.vision; frame-ancestors 'none'; base-uri 'none'; form-action 'self'"})
        if p.startswith("/api/"):
            r.headers["Cache-Control"] = "no-store"
        return r

    @app.exception_handler(TradeError)
    async def _t(_, e): return JSONResponse({"error": str(e), "field": e.field}, 400)

    @app.exception_handler(ValueError)
    async def _v(_, e): return JSONResponse({"error": str(e)}, 400)

    @app.exception_handler(SourceError)
    async def _s(_, e): return JSONResponse({"error": str(e)}, 502)

    def D() -> Desk: return app.state.desk

    async def done(extra=None):
        D().recompute()
        await D().push()
        return JSONResponse(out({"ok": True, **(extra or {})}))

    @app.get("/login")
    async def login(t: str = ""):
        if not hmac.compare_digest(t.encode(), tok.encode()):
            return Response("Неправильне посилання. Візьми його з вікна запуску програми.", 403, media_type="text/plain; charset=utf-8")
        r = RedirectResponse("/", 303)
        r.set_cookie(COOKIE, tok, httponly=True, samesite="strict", max_age=90 * 86400)
        return r

    @app.get("/api/state")
    async def get_state(): return JSONResponse(out(state(D())))

    @app.post("/api/ask")
    async def ask(b: dict = Body()):
        for _ in range(40):                       # щойно запустились: дай першим цінам прийти
            if D().spot_ts or D().binance.error or not loop:
                break
            await asyncio.sleep(0.2)
        return JSONResponse(out(await commands.handle(D(), str(b.get("text") or ""))))

    @app.post("/api/refresh")
    async def refresh(b: dict = Body()):
        text = await D().pull(str(b.get("asset") or "").upper(), str(b.get("fiat") or "").upper())
        return await done({"message": text})

    @app.post("/api/calc")
    async def do_calc(b: dict = Body()):
        f, sf = b.get("fiat") or D().s["base_fiat"], b.get("sell_fiat") or b.get("fiat") or D().s["base_fiat"]
        fx = D().fx(sf, f)
        if fx is None:
            raise ValueError(f"Немає курсу {sf} → {f}")
        c = calc(dec(b.get("qty"), 0), dec(b.get("buy"), 0), dec(b.get("sell"), 0), {**D().s["costs"], **(b.get("costs") or {})}, fx, f != sf, dec(b.get("transfer"), 0))
        return JSONResponse(out({**c, "target": price_for_profit(c, D().s["min_profit"])}))

    # моніторинг
    @app.post("/api/watch")
    async def add_watch(b: dict = Body()):
        w = D().add_watch(str(b.get("asset", "")).strip(), str(b.get("fiat") or D().s["base_fiat"]))
        await D().refresh()
        return await done({"id": w["id"]})

    @app.patch("/api/watch/{id_}")
    async def edit_watch(id_: int, b: dict = Body()):
        D().edit_watch(id_, b)
        return await done()

    @app.delete("/api/watch/{id_}")
    async def del_watch(id_: int):
        D().db.x("DELETE FROM watch WHERE id=?", id_)
        return await done()

    # оголошення
    @app.post("/api/offers/parse")
    async def parse_offers(b: dict = Body()):
        found = parse(str(b.get("text") or "")[:200_000], str(b.get("asset") or "USDT").upper(), str(b.get("fiat") or "PLN"), "bid" if b.get("side") == "bid" else "ask")
        return JSONResponse(out({"items": [o for o in found if not o.get("closed")], "closed": [o["nick"] or str(o["price"]) for o in found if o.get("closed")]}))

    @app.post("/api/offers/guess")
    async def guess_offers(b: dict = Body()):
        """Що це за список: монета, валюта й бік. Чого з тексту не видно, те лишається за користувачем."""
        return JSONResponse(guess(str(b.get("text") or "")[:200_000]))

    @app.post("/api/live")
    async def live(b: dict = Body()):
        """«BTC, sol і тон» → список стеження."""
        got = commands.follow(str(b.get("text") or "")[:80], D(), b.get("bybit") or [])
        return await done({"message": "Стежу: " + ", ".join(got)})

    @app.post("/api/offers")
    async def save_offers(b: dict = Body()):
        n = D().add_user_offers(str(b.get("venue") or ""), b.get("items") or [])
        return await done({"saved": n})

    @app.post("/api/army/connect")
    async def army_connect(b: dict = Body()):
        await D().army.connect(str(b.get("url") or "")[:200], str(b.get("key") or "")[:400])
        try:
            await D().load_army(("USDT", D().s["base_fiat"]))            # одразу перевіряємо ключ справжнім запитом
        except SourceError:
            D().army.save({})
            raise
        return await done({"message": "Підключено, оголошення вже тут"})

    @app.post("/api/army/refresh")
    async def army_refresh(b: dict = Body()):
        a, f = str(b.get("asset") or "").upper(), str(b.get("fiat") or "").upper()
        await D().load_army((a, f))
        n = sum(o["source"] == "p2p_army" and o["asset"] == a and o["fiat"] == f for o in D().offers())
        hid = D().army.hidden.get((a, f), 0)
        return await done({"message": f"Оголошень {a} за {f}: {n}" + (f". Приховано покупців, які платять із чужих рахунків: {hid}" if hid else "")})

    @app.post("/api/army/push")
    async def army_push(b: dict = Body()):
        await D().army.call("/push", sub=b.get("sub"))
        return await done()

    @app.delete("/api/army")
    async def army_off():
        """Спершу сервер забуває підписку на сповіщення, щоб він не писав відключеній програмі."""
        with contextlib.suppress(SourceError):
            await D().army.call("/push", sub=None)
        D().army.save({})
        D().db.x("DELETE FROM offers WHERE source='p2p_army'")
        D()._offers = None
        return await done()

    @app.post("/api/offers/{id_}/confirm")
    async def confirm_offer(id_: str):
        """Користувач перевірив оголошення на сайті: ціна та сама."""
        D().db.x("UPDATE offers SET fetched=? WHERE id=? AND origin='user'", time.time(), id_)
        D()._offers = None
        return await done()

    @app.delete("/api/offers/{id_}")
    async def del_offer(id_: str):
        D().db.x("DELETE FROM offers WHERE " + ("fetched<?" if id_ == "stale" else "id=?"), time.time() - D().s["max_age_user"] if id_ == "stale" else id_)
        D()._offers = None
        return await done()

    # угоди
    @app.post("/api/trades")
    async def new_trade(b: dict = Body()):
        d = D()
        if b.get("opp"):
            tid = d.trades.from_opp(str(b["opp"]), b.get("amount"))
        elif b.get("match"):
            tid = d.clients.start(str(b["match"]))
        else:
            asset, f = str(b.get("asset") or "").upper(), b.get("fiat")
            sf = b.get("sell_fiat") or f
            if not d.known(asset) or f not in FIATS or sf not in FIATS:
                raise TradeError("Обери монету й валюту")
            tid = d.trades.create("manual", asset, f, sf, b.get("qty"), b.get("buy"), b.get("sell"), data={"ask": {"nick": str(b.get("seller") or "")[:40], "venue": str(b.get("venue") or "")[:30]}, "bid": {"nick": str(b.get("buyer") or "")[:40], "venue": str(b.get("venue") or "")[:30]}})
        d.context["trade"] = tid
        return await done({"id": tid})

    @app.post("/api/trades/{id_}/move")
    async def move(id_: int, b: dict = Body()):
        d = D()
        t = d.trades.move(id_, str(b.get("to")), b.get("form") or {})
        if t["status"] == "verifying":
            d.notify("trade", "warn", f"Угода №{id_}: перевір платіж", "Зайди у свій банк. Монети не відпускай, доки гроші не зараховані й ім'я не збіглося", f"v{id_}", 60)
        elif t["status"] == "completed":
            d.notify("trade", "good", f"Угоду №{id_} завершено", f"Чистий результат {commands.fmt(commands.q2(dec(t['net'])), t['fiat'])}", f"c{id_}", 60)
        return await done()

    @app.get("/api/history")
    async def history():
        db = D().db
        return JSONResponse(out({"trades": db.q("SELECT * FROM trades ORDER BY id DESC LIMIT 500"), "events": db.q("SELECT * FROM trade_events ORDER BY id DESC LIMIT 1000"), "ledger": db.q("SELECT * FROM ledger ORDER BY id DESC LIMIT 500"),
                                 "imported": db.q("SELECT * FROM imported ORDER BY ts DESC LIMIT 500"), "signals": db.q("SELECT * FROM signals ORDER BY id DESC LIMIT 200"), "audit": db.q("SELECT * FROM audit ORDER BY id DESC LIMIT 300")}))

    @app.get("/api/export/{what}.csv")
    async def export(what: str):
        sql = {"trades": "SELECT id, kind, status, asset, fiat, sell_fiat, qty, buy_price, sell_price, net, created, closed FROM trades", "ledger": "SELECT * FROM ledger", "imported": "SELECT * FROM imported", "audit": "SELECT * FROM audit"}.get(what)
        if not sql:
            raise ValueError("Такого звіту немає")
        rows, buf = D().db.q(sql), io.StringIO()
        if rows:
            w = csv.DictWriter(buf, rows[0].keys())
            w.writeheader()
            for r in rows:
                for k in ("ts", "created", "closed"):
                    if r.get(k):
                        r[k] = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(r[k]))
                # текст, що починається з =, +, @, Excel виконав би як формулу
                w.writerow({k: "'" + v if isinstance(v, str) and re.match(r"[=+@\t\r]|-(?![\d.])", v) else v for k, v in r.items()})
        return Response("\ufeff" + buf.getvalue(), media_type="text/csv; charset=utf-8", headers={"Content-Disposition": f'attachment; filename="{what}.csv"'})

    @app.get("/api/chart/{asset}/{fiat}")
    async def chart(asset: str, fiat: str):
        d = D()
        if not re.fullmatch(r"[A-Z0-9]{2,12}", asset) or fiat not in FIATS:
            raise ValueError("Невідома пара")
        ref = []
        if asset + fiat in d.spot:
            sym, k = asset + fiat, 1
        elif asset == "USDT":                     # USDT: через євро або долар, як і сам орієнтир
            sym, k = ("EURUSDT", None) if fiat == "EUR" else ("USDTUSD", d.fx("USD", fiat))
        else:
            sym, k = asset + "USDT", d.fair("USDT", fiat)
        if sym in d.spot and (k or fiat == "EUR"):
            ref = [[ts, p * k if k else 1 / p] for ts, p in await d.binance.klines(sym)]
        pts = d.db.q("SELECT ts, ask, bid FROM history WHERE asset=? AND fiat=? AND ts>? ORDER BY ts", asset, fiat, time.time() - 72 * 3600)
        return JSONResponse(out({"ref": ref, "p2p": pts[:: max(1, len(pts) // 400)], "note": "Курс валюти сталий: графік показує рух монети до долара" if ref and k not in (1, None) else ""}))

    # гроші, клієнти
    @app.post("/api/ledger")
    async def ledger(b: dict = Body()):
        D().adjust(str(b.get("currency") or ""), b.get("amount"), str(b.get("note") or ""))
        return await done()

    def client_fields(b):
        name = str(b.get("name") or "").strip()[:80]
        if not name:
            raise ValueError("Впиши ім'я клієнта")
        return {"name": name, "contact": str(b.get("contact") or "")[:120], "payer_name": str(b.get("payer_name") or "")[:80], "country": str(b.get("country") or "")[:2].upper(), "notes": str(b.get("notes") or "")[:500],
                "blocked": int(bool(b.get("blocked"))), "kyc": {k: bool((b.get("kyc") or {}).get(k)) for k in KYC}}

    @app.post("/api/clients")
    async def add_client(b: dict = Body()):
        id_ = D().db.insert("clients", created=time.time(), **client_fields(b))
        D().db.audit("client.add", f"№{id_}")
        return await done({"id": id_})

    @app.patch("/api/clients/{id_}")
    async def edit_client(id_: int, b: dict = Body()):
        D().db.update("clients", id_, **client_fields(b))
        D().db.audit("client.edit", f"№{id_} " + ", ".join(k for k, v in client_fields(b)["kyc"].items() if v))
        return await done()

    @app.post("/api/requests")
    async def add_request(b: dict = Body()):
        asset, f = str(b.get("asset") or "").upper(), b.get("fiat")
        if not D().known(asset) or f not in FIATS:
            raise ValueError("Обери монету й валюту")
        return await done({"id": D().clients.add_request(int(b.get("client_id") or 0), b.get("side"), asset, f, b.get("qty"), b.get("price"), b.get("payments") or [])})

    @app.delete("/api/requests/{id_}")
    async def del_request(id_: int):
        D().db.x("UPDATE requests SET status='closed' WHERE id=? AND status='open'", id_)
        return await done()

    # налаштування, ключі
    @app.patch("/api/settings")
    async def settings(b: dict = Body()):
        D().set(b)
        return await done()

    @app.post("/api/secrets")
    async def set_secrets(b: dict = Body()):
        d, msg = D(), "Збережено"
        vals = {k: str(v) for k, v in b.items() if str(v or "").strip()}
        for k, v in vals.items():
            if len(v) > 500:
                raise ValueError("Занадто довге значення")
            d.vault.set(k, v)
        for s in d.sources:                       # новий ключ: помилки й паузи старого не заважають
            if set(s.needs) & set(vals):
                s.error, s.pause_until, s.fails = "", 0, 0
        if any(k.startswith("BINANCE") for k in vals) and d.account.status()["status"] != "inactive":
            try:
                c = await d.account.check_key()
            except SourceError as e:
                return await done({"message": f"Ключ збережено, але перевірити його не вдалося: {e}"})
            if not c["ok"]:
                d.vault.drop("BINANCE_API_KEY")
                d.vault.drop("BINANCE_API_SECRET")
                raise ValueError("Ключ видалено: " + (f"він має зайві права ({', '.join(c['extra'])}). Створи ключ лише з «Enable Reading»" if c["extra"] else "у нього немає права читання"))
            msg = "Ключ працює, права лише на читання" + ("" if c["ip_restricted"] else ". Раджу ще обмежити його за IP на Binance")
        return await done({"message": msg})

    @app.delete("/api/secrets/{name}")
    async def drop_secret(name: str):
        D().vault.drop(name)
        return await done()

    @app.post("/api/sync/binance")
    async def sync(): return await done({"message": f"Імпортовано ордерів: {await D().sync_orders(90)}"})

    @app.get("/api/binance/balances")
    async def bal(): return JSONResponse(out(await D().account.balances()))

    @app.post("/api/telegram/test")
    async def tg():
        await D().telegram.send("P2P Desk: сповіщення працюють ✅")
        return await done({"message": "Надіслано, перевір Telegram"})

    @app.post("/api/notifications/read")
    async def read():
        D().db.x("UPDATE notifications SET read=1 WHERE read=0")
        return await done()

    @app.websocket("/ws")
    async def ws(sock: WebSocket):
        origin = (sock.headers.get("origin") or "").split("//")[-1]
        if not authed(sock) or origin != sock.headers.get("host"):
            await sock.close(4401)
            return
        await sock.accept()
        D().sockets.add(sock)
        try:
            while True:
                await sock.receive_text()
        except WebSocketDisconnect:
            pass
        finally:
            D().sockets.discard(sock)

    if DIST.exists():
        app.mount("/assets", StaticFiles(directory=DIST / "assets"))

        @app.get("/{path:path}")
        async def index(req: Request, path: str):
            if not authed(req):
                return Response("Відкрий програму за посиланням із вікна запуску (там є ключ входу).", 401, media_type="text/plain; charset=utf-8")
            return FileResponse(DIST / "favicon.svg" if path == "favicon.svg" else DIST / "index.html", headers={"Cache-Control": "no-cache"})
    return app


def setup_log():
    h = RotatingFileHandler(data_dir() / "desk.log", maxBytes=2_000_000, backupCount=3, encoding="utf-8")
    h.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
    log.addHandler(h)
    log.setLevel(logging.INFO)
    logging.getLogger("httpx").setLevel(logging.WARNING)      # адреси запитів містять підписи
