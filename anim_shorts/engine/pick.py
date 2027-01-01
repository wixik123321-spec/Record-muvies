"""python3 engine/pick.py ПАПКА [id=seed …] → build/voice/<id>.wav: выбранные дубли (build/pick.json помнит выбор), ровная громкость и темп.
Цель темпа (слогов/с чистой речи) у каждого голоса своя, поправка мягкая. Без аргументов — пересобрать всё, что уже озвучено."""
import json, re, subprocess, sys
from pathlib import Path
import numpy as np
R = Path(__file__).resolve().parent.parent; P = R / sys.argv[1]; B = P / "build"; sys.path.insert(0, str(R.parent / "real_shorts"))
from voice import parse, _read_wav  # noqa: E402
F = B / "pick.json"; pick = json.loads(F.read_text()) if F.exists() else {}; pick.update(a.split("=") for a in sys.argv[2:]); F.write_text(json.dumps(pick)); (B / "voice").mkdir(exist_ok=True)
CFG = {"bern": (6.9, .95, 1.14, .108), "vit": (6.7, .95, 1.2, .11), "did": (5.6, .95, 1.12, .11), "narr": (6.6, .94, 1.18, .11), "max": (7.0, .95, 1.12, .108), "zina": (6.0, .95, 1.12, .108), "prof": (6.4, .95, 1.14, .108), "lust": (5.9, .95, 1.12, .108), "col": (6.0, .95, 1.12, .108), "kid": (5.2, .95, 1.1, .1), "fem": (6.7, .95, 1.15, .108), "komet": (6.0, .95, 1.12, .108)}; V = "аеёиоуыэюя"; ST = {}
TM = json.loads((P / "timing.json").read_text()) if (P / "timing.json").exists() else {}; CFG.update({k: tuple(v) for k, v in TM.get("tempo", {}).items()})  # свой темп ролика
items = [l.split("|", 2) for l in (P / "lines.txt").read_text().splitlines() if l and l[0] != "#" and not l.startswith("CARD")]
(B / "script.json").write_text(json.dumps({"items": [{"id": i, "text": t} for i, w, t in items]}, ensure_ascii=False))
for i, who, text in items:
    f = B / f"takes/{i}_{pick.get(i, '7')}.wav"; o = B / f"voice/{i}.wav"
    if not f.exists(): continue
    T, lo, hi, L = CFG[who]; x, sr = _read_wav(f); h = int(.02 * sr); r = np.array([np.sqrt(np.mean(x[a:a + h] ** 2)) for a in range(0, len(x) - h, h)]); on = r > .06 * np.percentile(r, 95)
    rate = sum(c in V for c in parse(text)[0].lower()) / (on.sum() * .02); k = float(np.clip(T / rate, lo, hi)); g = L / np.sqrt(np.mean(r[on] ** 2)); key = f"{f.name}:{f.stat().st_mtime:.0f}:{k:.4f}:{g:.4f}"; m = o.with_suffix(".key")
    if o.exists() and m.exists() and m.read_text() == key: continue
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(f), "-af", f"volume={g:.4f},rubberband=tempo={k:.4f}:pitchq=quality:formant=preserved,alimiter=limit=.95:level=0", "-ar", str(sr), "-c:a", "pcm_s16le", str(o)], check=True); m.write_text(key)
    print(f"{i} {who:4s} {f.stem:8s} {rate:.2f} сл/с → ×{k:.2f}  громк. ×{g:.2f}")
