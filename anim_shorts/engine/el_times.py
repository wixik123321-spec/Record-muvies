"""Точні таймінги слів ElevenLabs → build/data.json (після build.py). Кожне слово шукається у готовій доріжці кореляцією, бо паузи там підрізані.
python3 engine/el_times.py ПАПКА ЗАПИС:words.json:ГОЛОС …"""
import json, re, subprocess, sys
from pathlib import Path
import numpy as np
from scipy.signal import fftconvolve
R = Path(__file__).resolve().parent.parent; P = R / sys.argv[1]; SR = 16000
rd = lambda f: np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(f), "-af", "highpass=f=90", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32)
D = json.loads((P / "build/data.json").read_text()); X = rd(P / "build/voice.wav"); mx = 0; low = []
for a in sys.argv[2:]:
    f, wf, who = a.split(":"); Y = rd(f); W = json.loads(Path(wf).read_text()); k = 0
    for i, q in D["items"].items():
        if q["who"] != who: continue
        cw = [c for c in D["cap"] if c["line"] == i]; ws = W[k:k + len(cw)]; k += len(cw); nz = lambda s: re.sub(r"[^а-яіїєґ]", "", s.lower()); assert all(nz(c["w"]) == nz(w[0]) for c, w in zip(cw, ws)), i
        A, B = int((q["s"] - .05) * SR), int((q["e"] + .1) * SR); seg = np.concatenate([np.zeros(int(.3 * SR), np.float32), X[A:B], np.zeros(int(.6 * SR), np.float32)]); A -= int(.3 * SR); cs = np.concatenate([[0], np.cumsum(seg.astype(np.float64) ** 2)]); prev = None; out = []
        for j, (c, w) in enumerate(zip(cw, ws)):
            s, e = w[1] - .03, w[2] + .03
            if e - s < .3: m = (s + e) / 2; s, e = m - .15, m + .15   # короткі слова — разом із сусідами
            y = Y[max(0, int(s * SR)):int(e * SR)]; s = max(0, int(s * SR)) / SR; n = len(y); cc = fftconvolve(seg, y[::-1], "valid"); pw = np.sqrt(np.maximum(cs[n:] - cs[:-n], .1 * (cs[n:] - cs[:-n]).max()) * np.sum(y ** 2))  # у тиші знаменник не дає шуму виграти
            r = cc / pw
            if prev is not None: r[:max(0, int((prev - .1 - (w[1] - s)) * SR))] = -1
            b = int(np.argmax(r)); t = b / SR + (w[1] - s); low.append((round(float(r[b]), 2), i, c["w"])); prev = t; out.append((t + A / SR, t + A / SR + w[2] - w[1]))
        for j, (c, (s, e)) in enumerate(zip(cw, out)): mx = max(mx, abs(c["s"] - s)); c["s"] = round(max(q["s"], s), 3); c["e"] = round(min(q["e"], e if j + 1 == len(out) else min(e, out[j + 1][0])), 3)
        D["lines"][i]["words"] = [{"w": c["w"], "s": round(c["s"] - q["s"], 3), "e": round(c["e"] - q["s"], 3)} for c in cw]
(P / "build/data.json").write_text(json.dumps(D, ensure_ascii=False)); print("найбільший зсув", round(mx, 2), "с; найслабші збіги:", sorted(low)[:6])
for i in D["items"]:
    c = [c for c in D["cap"] if c["line"] == i]; assert all(a["s"] < b["s"] for a, b in zip(c, c[1:])), (i, c)
