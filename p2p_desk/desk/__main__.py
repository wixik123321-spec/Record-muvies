"""python -m desk            запустити програму
python -m desk ask "..."  поставити запитання з термінала (так само це робить Claude Code)
python -m desk link       показати посилання для входу"""
import asyncio
import os
import sys
import threading
import webbrowser

import httpx

from .config import load_env


def addr():
    return os.environ.get("DESK_HOST", "127.0.0.1"), int(os.environ.get("DESK_PORT", "8787"))


def links():
    import socket
    from .server import token
    host, port = addr()
    res = [f"http://127.0.0.1:{port}/login?t={token()}"]
    if host == "0.0.0.0":
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            try:
                s.connect(("192.0.2.1", 9))           # нічого не надсилає, лише показує адресу в домашній мережі
                res.append(f"http://{s.getsockname()[0]}:{port}/login?t={token()}")
            except OSError:
                pass
    return res


async def ask(text):
    from .server import token
    _, port = addr()
    try:
        async with httpx.AsyncClient(timeout=60, trust_env=False) as c:
            r = await c.post(f"http://127.0.0.1:{port}/api/ask", json={"text": text}, headers={"x-desk-token": token(), "x-desk": "1"})
            return r.json().get("text") or r.json().get("error")
    except httpx.ConnectError:                       # програма не запущена: рахуємо самі на тій самій базі
        from .commands import handle
        from .core import Desk
        d = Desk()
        await d.refresh()
        d.recompute()
        r = await handle(d, text)
        await d.http.aclose()
        return r["text"]


def main():
    load_env()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    cmd = sys.argv[1] if len(sys.argv) > 1 else "serve"
    if cmd == "ask":
        print(asyncio.run(ask(" ".join(sys.argv[2:]))))
    elif cmd == "link":
        print("\n".join(links()))
    elif cmd == "serve":
        import uvicorn
        from .server import create_app, setup_log
        setup_log()
        host, port = addr()
        ls = links()
        print("\n  P2P Desk запущено. Відкрий у браузері (посилання секретне, нікому не давай):\n\n  " + ls[0])
        if len(ls) > 1:
            print("\n  З телефона в тій самій мережі Wi-Fi:\n\n  " + ls[1])
        print("\n  Зупинити: Ctrl+C\n")
        if "--no-browser" not in sys.argv:
            threading.Timer(1.5, lambda: webbrowser.open(ls[0])).start()
        uvicorn.run(create_app(), host=host, port=port, log_level="warning", access_log=False, timeout_graceful_shutdown=2)
    else:
        print(__doc__)


if __name__ == "__main__":
    main()
