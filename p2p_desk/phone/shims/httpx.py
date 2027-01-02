"""Замінник httpx для браузера: лише те, чим користується програма. Запити йдуть через fetch."""
import json
from urllib.parse import urlencode


class HTTPError(Exception): pass
class ConnectError(HTTPError): pass
class TimeoutException(HTTPError): pass


class Response:
    def __init__(self, status_code, headers=None, text="", json=None):
        self.status_code, self.headers, self.text = status_code, headers or {}, text
        self._json = json

    def json(self):
        return json.loads(self.text) if self._json is None else self._json


class AsyncClient:
    def __init__(self, timeout=15, transport=None, **_):
        self.timeout, self.transport = timeout, transport

    async def request(self, method, url, params=None, headers=None, content=None, **_):
        if params:
            url += "?" + urlencode(params)
        if self.transport:
            return self.transport(method, url) if content is None else self.transport(method, url, content)
        import asyncio
        from pyodide.http import pyfetch
        try:                                       # власні заголовки не шлемо: через них браузер вимагає додаткового дозволу
            async with asyncio.timeout(self.timeout):
                r = await pyfetch(url, method=method, cache="no-store", credentials="omit", referrerPolicy="no-referrer", **({} if content is None else {"body": content}))
                text = await r.text()
        except TimeoutError:
            raise TimeoutException("час вийшов") from None
        except Exception as e:
            raise ConnectError(str(e)) from None
        return Response(r.status, {k.title(): v for k, v in dict(r.headers).items()}, text)

    async def aclose(self): pass
