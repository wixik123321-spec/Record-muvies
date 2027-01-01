"""python3 ../engine/build.py ПАПКА → build/data.json (+ build/voice.wav, когда озвучены все реплики).
lines.txt + timing.json + build/voice/<id>.wav: паузы, тайминги слов (faster-whisper, кэш в build/align.json), огибающая для губ. Нет файла — прикидка по тексту."""
import json, os, re, sys
from pathlib import Path
import numpy as np
R = Path(__file__).resolve().parent.parent; P = R / sys.argv[1]; B = P / "build"; sys.path.insert(0, str(R.parent / "real_shorts"))
from voice import parse, squeeze, align_words, polish, _read_wav, _write_wav, _resample, SR  # noqa: E402
from voice_clone import trim  # noqa: E402
import voice as _v  # noqa: E402
_AL = _v.WhisperAligner; _one = []
_v.WhisperAligner = lambda *k: _one[0] if _one else (_one.append(_AL(*k)) or _one[0])  # одна загрузка модели на все реплики
TM = json.loads((P / "timing.json").read_text()); CARD, POST, GAP = TM.get("card", {}), TM.get("post", {}), TM.get("gap", 1)  # паузы: длина карточек, добавка после реплики
rows = [l.split("|") for l in (P / "lines.txt").read_text().splitlines() if l and l[0] != "#"]
AF = B / "align.json"; AL = json.loads(AF.read_text()) if AF.exists() else {}
t, items, cap, lines, cards, parts, missing, ch = TM.get("start", .35), {}, [], {}, [], [], 0, "0"
for n, r in enumerate(rows):
    if r[0] == "CARD":
        d = CARD.get(r[1], TM.get("card_default", 3.3)); cards.append({"id": r[1], "l1": r[2], "l2": r[3], "s": round(t, 3), "e": round(t + d, 3)}); t += d + .12; ch = r[1]; continue
    i, who, text = r[0], r[1], "|".join(r[2:]); f = B / f"voice/{i}.wav"; spoken, toks = parse(text)
    if f.exists():
        key = f"{f.stat().st_size}:{int(f.stat().st_mtime)}:{spoken}{TM.get("squeeze", "")}"; x, sr = _read_wav(f); x = polish(trim(squeeze(_resample(x, sr, SR), SR, TM.get("squeeze", .42))))
        if AL.get(i, {}).get("key") != key:
            AL[i] = {"key": key, "w": [{"s": round(float(w["s"]), 3), "e": round(float(w["e"]), 3)} for w in align_words(spoken.split(), x, SR)]}; AF.write_text(json.dumps(AL))
        ws = AL[i]["w"]; parts.append((t, x)); d = len(x) / SR
        hop = SR // 30; env = np.array([np.sqrt(np.mean(x[a:a + hop] ** 2)) for a in range(0, len(x), hop)]); env = np.clip(env / (np.percentile(env[env > 1e-3], 90) * 1.05), 0, 1) ** .8
    else:
        missing += 1; ws, a = [], .04
        for w in spoken.split(): dd = (.1 + .058 * len(re.sub(r"\W", "", w))) if re.search(r"\w", w) else .1; ws.append({"s": round(a, 3), "e": round(a + dd - .02, 3)}); a += dd + (.24 if w[-1] in ".!?…" else .1 if w[-1] in ",:" else 0)
        d = a; env = np.array([.5 + .4 * abs(np.sin(k * 1.3)) for k in range(int(d * 30) + 2)])
    k, first = 0, len(cap)
    for tk in toks:
        w = ws[k:k + tk["n"]]; k += tk["n"]
        if not re.search(r"[\wЁё]", tk["disp"]): cap[-1]["w"] += " " + tk["disp"]; continue
        cap.append({"w": tk["disp"], "s": round(w[0]["s"] + t, 3), "e": round(w[-1]["e"] + t, 3), "hl": tk["hl"], "line": i, "who": who})
    items[i] = {"s": round(t, 3), "e": round(t + d, 3), "who": who, "ch": ch}
    if who != "narr" or TM.get("narr_env"): lines[i] = {"words": [{"w": c["w"], "s": round(c["s"] - t, 3), "e": round(c["e"] - t, 3)} for c in cap[first:]], "env": [round(float(v), 3) for v in env]}
    nx = rows[n + 1] if n + 1 < len(rows) else None; gap = .5 if not nx or nx[0] == "CARD" else .34 if nx[1] == who else .26
    t += d + gap * GAP + POST.get(i, 0)
dur = round(t + .2, 3)
(B / "data.json").write_text(json.dumps({"dur": dur, "fps": 30, "items": items, "cap": cap, "lines": lines, "cards": cards}, ensure_ascii=False))
print(f"{dur:.1f} с = {int(dur // 60)}:{int(dur % 60):02d}, без озвучки: {missing}")
print(" ".join(f"{c['id']}@{c['s']:.0f}" for c in cards))
if not missing:
    v = np.zeros(int((dur + .5) * SR), np.float32)
    for a, x in parts: v[int(a * SR):int(a * SR) + len(x)] += x
    _write_wav(B / "voice.wav", v, SR); print("voice.wav")
