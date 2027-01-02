"""Телефонна збірка: те саме ядро без FastAPI, httpx і cryptography (їх замінюють phone/shims)."""
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CODE = r'''
import asyncio, json, sqlite3, sys, types
sys.path[:0] = [ROOT + "/phone/shims", ROOT + "/phone", ROOT]
ffi = types.ModuleType("pyodide.ffi"); ffi.to_js = lambda x: x
sys.modules.update({"pyodide": types.ModuleType("pyodide"), "pyodide.ffi": ffi})
import httpx, boot
assert "shims" in httpx.__file__
def net(self, *a, **k): raise httpx.ConnectError("немає мережі")
httpx.AsyncClient.request = net
store = []
async def save(b): store.append(b)
async def main():
    p = await boot.start(None, save, lambda t: None)
    async def go(m, path, **b):
        s, t = await p.call(m, "/api" + path, json.dumps(b) if m != "GET" else None)
        return s, json.loads(t)
    n = len(store)
    assert (await go("POST", "/ledger", currency="PLN", amount="10000"))[0] == 200 and len(store) == n + 1
    s, st = await go("GET", "/state")
    assert st["phone"] and st["portfolio"]["total"] == "10000" and [x["id"] for x in st["sources"] if x["status"] == "inactive"] == ["p2p_army"]
    assert st["army"]["on"] is False and "relay" not in st["settings"]
    assert (await go("POST", "/secrets", BINANCE_API_KEY="k" * 30))[0] == 400
    assert (await go("PATCH", "/settings", min_profit="x"))[0] == 400
    assert (await go("POST", "/trades/77/move", to="paid"))[0] == 400
    assert (await go("GET", "/nope"))[0] == 404
    async def broken(b): raise OSError("місця немає")
    p.save = broken
    s, r = await go("POST", "/ledger", currency="PLN", amount="1")
    assert s == 500 and "не дав зберегти" in r["error"]
    again = await boot.start(store[-1], save, lambda t: None)
    assert str(again.desk.balance("PLN")) == "10000"
    for bad in (b"", b"hello", store[-1][:5000], b"SQLite format 3\0" + b"x" * 9000):
        try: boot.check(bad)
        except ValueError as e: assert "не копія" in str(e)
        else: raise AssertionError("прийнято чужий файл")
    c = sqlite3.connect(":memory:"); c.deserialize(store[-1]); c.execute("CREATE TRIGGER t AFTER INSERT ON ledger BEGIN DELETE FROM trades; END"); c.commit()
    try: boot.check(c.serialize())
    except ValueError: pass
    else: raise AssertionError("прийнято базу зі сторонньою дією")
    print("добре")
asyncio.run(main())
'''


def test_phone_engine(tmp_path):
    r = subprocess.run([sys.executable, "-c", f"ROOT = {str(ROOT)!r}\n" + CODE], capture_output=True, text=True, timeout=60, env={**os.environ, "DESK_PHONE": "1", "DESK_DATA": str(tmp_path)})
    assert r.returncode == 0 and "добре" in r.stdout, r.stderr[-1500:]
