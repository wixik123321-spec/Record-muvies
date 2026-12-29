"""Один суцільний запис ElevenLabs → репліки build/voice/<id>.wav (межі — найтихіша точка між словами з таймінгів запису).
python3 engine/cut_el.py ПАПКА ЗАПИС words.json ГОЛОС [tempo] [pitch]   words.json: [[слово, початок, кінець], …] з відповіді ElevenLabs"""
import json, re, subprocess, sys
from pathlib import Path
import numpy as np
R = Path(__file__).resolve().parent.parent; P = R / sys.argv[1]; sys.path.insert(0, str(R.parent / "real_shorts"))
from voice import parse, _write_wav, SR  # noqa: E402
W = json.loads(Path(sys.argv[3]).read_text()); who = sys.argv[4]; t = float(sys.argv[5]) if len(sys.argv) > 5 else 1; pt = float(sys.argv[6]) if len(sys.argv) > 6 else 1
x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", sys.argv[2], "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).copy()
rows = [l.split("|", 2) for l in (P / "lines.txt").read_text().splitlines() if l and l[0] != "#"]; V = P / "build/voice"; V.mkdir(parents=True, exist_ok=True)
h = int(.005 * SR); e = np.array([np.sqrt(np.mean(x[a:a + h] ** 2)) for a in range(0, len(x) - h, h)]); e = np.convolve(e, np.ones(9) / 9, "same"); on = e > .06 * np.percentile(e, 95); gn = .11 / np.sqrt(np.mean(e[on] ** 2))
nz = lambda s: re.sub(r"[^а-яіїєґ]", "", s.lower()); k = 0; seg = []
for i, w, txt in rows:
    if w != who: continue
    ws = parse(txt)[0].split()
    for a, b in zip(ws, W[k:k + len(ws)]): assert nz(a) == nz(b[0]), (i, a, b)
    seg.append((i, k, k + len(ws))); k += len(ws)
assert k == len(W), (k, len(W)); cut = [0.0]
for (_, _, b), _n in zip(seg, seg[1:]): p, q = int((W[b - 1][2] - .06) / .005), int((W[b][1] + .06) / .005); cut.append((p + int(np.argmin(e[p:max(q, p + 1)]))) * .005)
cut.append(len(x) / SR)
for (i, a, b), s, z in zip(seg, cut, cut[1:]):
    y = x[int(s * SR):int(z * SR)].copy(); n = int(.006 * SR); y[:n] *= np.linspace(0, 1, n); y[-n:] *= np.linspace(1, 0, n); tmp = V / f"{i}.raw.wav"; _write_wav(tmp, y, SR)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(tmp), "-af", f"highpass=f=60,volume={gn:.4f}," + (f"rubberband=tempo={t}:pitch={pt}:pitchq=quality:formant=preserved," if t != 1 or pt != 1 else "") + "alimiter=limit=.95:level=0", "-ar", str(SR), "-c:a", "pcm_s16le", str(V / f"{i}.wav")], check=True); print(i, f"{s:.2f}–{z:.2f} = {z - s:.2f} с, на стику {e[int(z / .005) - 1] if z < len(x) / SR else 0:.4f}")
