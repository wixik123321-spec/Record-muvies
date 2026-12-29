"""python3 engine/uk_align.py ПАПКА [fix] — порівнює час слів у build/data.json з українським розпізнаванням build/voice.wav; fix — слова, чий початок потрапив у тишу перед ними, пересуває на кінець паузи."""
import json, re, subprocess, sys
from difflib import SequenceMatcher
from pathlib import Path
import numpy as np
from faster_whisper import WhisperModel
B = Path(__file__).resolve().parent.parent / sys.argv[1] / "build"; D = json.loads((B / "data.json").read_text()); f = B / "voice.wav"; C = B / f"uk_asr_{int(f.stat().st_mtime)}.json"
if C.exists(): A = json.loads(C.read_text())
else:
    m = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=4); X = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(f), "-f", "f32le", "-ac", "1", "-ar", "16000", "-"], capture_output=True).stdout, np.float32); A = {}
    for i, q in D["items"].items():
        a = max(0, q["s"] - .1); s = m.transcribe(X[int(a * 16000):int((q["e"] + .2) * 16000)], language="uk", beam_size=3, word_timestamps=True)[0]; A[i] = [[w.word.strip(), round(a + w.start, 3), round(a + w.end, 3)] for g in s for w in g.words]
    C.write_text(json.dumps(A, ensure_ascii=False))
nz = lambda s: re.sub(r"[^а-яіїєґ]", "", s.lower()); sim = lambda a, b: SequenceMatcher(None, a, b).ratio(); bad = tot = 0
for i, q in D["items"].items():
    cw = [c for c in D["cap"] if c["line"] == i]; aw = A[i]; n, k = len(cw), len(aw); S = np.zeros((n + 1, k + 1))
    for a in range(1, n + 1):
        for b in range(1, k + 1): S[a, b] = max(S[a - 1, b], S[a, b - 1], S[a - 1, b - 1] + max(0, sim(nz(cw[a - 1]["w"]), nz(aw[b - 1][0])) - .35))
    a, b, M = n, k, {}
    while a and b:
        v = max(0, sim(nz(cw[a - 1]["w"]), nz(aw[b - 1][0])) - .35)
        if v > 0 and abs(S[a, b] - S[a - 1, b - 1] - v) < 1e-9: M[a - 1] = aw[b - 1]; a -= 1; b -= 1
        elif S[a, b] == S[a - 1, b]: a -= 1
        else: b -= 1
    d = [(cw[x]["w"], round(M[x][1] - cw[x]["s"], 2)) for x in M]; w = [e for e in d if abs(e[1]) > .2]; tot += n; bad += len(w); print(i, f"{len(M)}/{n}", w)
if len(sys.argv) > 2:
    X = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(f), "-f", "f32le", "-ac", "1", "-ar", "16000", "-"], capture_output=True).stdout, np.float32); q_ = np.array([np.sqrt(np.mean(X[a:a + 320] ** 2)) for a in range(0, len(X) - 320, 320)]) < .008; G, st = [], None
    for k, v in enumerate(np.append(q_, False)):
        if v and st is None: st = k
        if not v and st is not None:
            if k - st >= 5: G.append((st * .02, k * .02))
            st = None
    for i, q in D["items"].items():
        cw = [c for c in D["cap"] if c["line"] == i]
        for x, c in enumerate(cw):
            g = next((g for g in G if g[0] - .08 <= c["s"] < g[1] and x), None)
            if g and (x + 1 == len(cw) or cw[x + 1]["s"] > g[1] + .06): print("  пауза:", i, c["w"], c["s"], "→", round(g[1], 2)); c["s"] = round(g[1], 3); c["e"] = max(c["e"], c["s"] + .12)
        if i in D["lines"]: D["lines"][i]["words"] = [{"w": c["w"], "s": round(c["s"] - q["s"], 3), "e": round(c["e"] - q["s"], 3)} for c in cw]
    (B / "data.json").write_text(json.dumps(D, ensure_ascii=False))
print("розбіжність > 0.2 с:", bad, "з", tot)
