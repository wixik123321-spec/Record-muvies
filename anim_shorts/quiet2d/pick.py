"""python3 pick.py id=seed … → build/voice/<id>.wav: выбранные дубли, выровненные по громкости и темпу речи (без пауз) — чтобы голос шёл ровно.
Темп: цель TEMPO (слогов в секунду чистой речи), поправка не больше −8…+17 %."""
import json, os, re, subprocess, sys
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parent; sys.path.insert(0, str(P.parent.parent / "real_shorts"))
from voice import parse, _read_wav  # noqa: E402
pick = dict(a.split("=") for a in sys.argv[1:]); TEMPO = float(os.environ.get("TEMPO", 6.5)); V = "аеёиоуыэюя"; (P / "build/voice").mkdir(exist_ok=True)
for it in json.loads((P / "script.json").read_text())["items"]:
    i = it["id"]; f = P / f"build/takes/{i}_{pick.get(i, '7')}.wav"; x, sr = _read_wav(f); h = int(.02 * sr)
    r = np.array([np.sqrt(np.mean(x[a:a + h] ** 2)) for a in range(0, len(x) - h, h)]); th = .06 * np.percentile(r, 95); on = r > th
    n = sum(c in V for c in parse(it["text"])[0].lower()); rate = n / (on.sum() * .02); k = float(np.clip(TEMPO / rate, .92, 1.17)); g = .11 / np.sqrt(np.mean(r[on] ** 2))
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(f), "-af", f"volume={g:.4f},rubberband=tempo={k:.4f}:pitchq=quality:formant=preserved,alimiter=limit=.95:level=0", "-ar", str(sr), "-c:a", "pcm_s16le", str(P / f"build/voice/{i}.wav")], check=True)
    print(f"{i} {f.stem:8s} речь {rate:.2f} сл/с → ×{k:.2f}  громк. ×{g:.2f}")
