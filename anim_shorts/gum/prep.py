"""Готовит build/data.json для сцены: время каждой реплики (диктор — по словам, дети — по цитатам)
и огибающую громкости детских реплик (30 к/с) для движения рта.  python3 prep.py [PROJECT_DIR]"""
import json, sys, wave
from pathlib import Path
import numpy as np

P = Path(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).parent)
items = json.loads((P / "script.json").read_text())["items"]
wj = json.loads((P / "build/words.json").read_text())
out, lips, qi = {}, {}, 0
for i, it in enumerate(items):
    if it.get("kind") == "quote":
        q = wj["quotes"][qi]; qi += 1
        out[it["id"]] = {"s": q["t"], "e": round(q["t"] + q["dur"], 3)}
        with wave.open(str(P / it["src"])) as w:
            sr, n = w.getframerate(), w.getnframes()
            a = np.frombuffer(w.readframes(n), np.int16).astype(np.float32) / 32768
            if w.getnchannels() > 1: a = a.reshape(-1, w.getnchannels()).mean(1)
        hop = sr // 30
        env = np.array([np.sqrt(np.mean(a[k:k + hop] ** 2)) for k in range(0, len(a), hop)])
        env = np.clip(env / (np.percentile(env, 90) + 1e-6), 0, 1.2)
        env = np.convolve(env, [.25, .5, .25], "same")
        lips[it["id"]] = [round(float(v), 3) if v > .12 else 0 for v in env]
    else:
        ws = [w for w in wj["words"] if w["sent"] == i]
        out[it["id"]] = {"s": ws[0]["s"], "e": ws[-1]["e"]}
for k, v in out.items(): print(f"{k}: {v['s']:6.2f} – {v['e']:6.2f}")
(P / "build/data.json").write_text(json.dumps({"items": out, "lips": lips, "dur": wj["dur"]}, ensure_ascii=False))
print("dur", wj["dur"])
