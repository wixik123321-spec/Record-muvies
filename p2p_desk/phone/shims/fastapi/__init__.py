"""Замінник FastAPI для браузера: ті самі маршрути server.py викликаються напряму, без мережі й сервера."""
import inspect
import re
from types import SimpleNamespace
from urllib.parse import unquote


class Request: pass
class WebSocket: pass
class WebSocketDisconnect(Exception): pass


def Body(*_): return inspect.Parameter.empty


class FastAPI:
    def __init__(self, lifespan=None, **_):
        self.lifespan, self.state, self.routes, self.handlers = lifespan, SimpleNamespace(), [], {}

    def _route(self, method):
        def at(path):
            rx = re.compile(re.sub(r"\\\{(\w+)\\\}", r"(?P<\1>[^/]+)", re.escape(path)))

            def keep(fn):
                self.routes.append((method, rx, fn, inspect.signature(fn).parameters))
                return fn
            return keep
        return at

    def __getattr__(self, name):
        if name in ("get", "post", "patch", "delete"):
            return self._route(name.upper())
        raise AttributeError(name)

    def middleware(self, _): return lambda fn: fn
    def websocket(self, _): return lambda fn: fn
    def mount(self, *_): pass

    def exception_handler(self, cls):
        def keep(fn):
            self.handlers[cls] = fn
            return fn
        return keep

    async def call(self, method, path, body=None):
        from .responses import JSONResponse
        for m, rx, fn, params in self.routes:
            hit = m == method and rx.fullmatch(path)
            if not hit:
                continue
            try:
                kw = {k: int(unquote(v)) if params[k].annotation is int else unquote(v) for k, v in hit.groupdict().items()}
                if "b" in params:
                    if not isinstance(body, dict):
                        raise ValueError("Порожній запит")
                    kw["b"] = body
                return await fn(**kw)
            except Exception as e:
                for c in type(e).__mro__:
                    if c in self.handlers:
                        return await self.handlers[c](None, e)
                raise
        return JSONResponse({"error": "Такої дії немає"}, 404)
