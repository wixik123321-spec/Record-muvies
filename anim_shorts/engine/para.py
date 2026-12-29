"""Озвучка абзацами (жива інтонація між реченнями) і вибір найкращих дублів.
python3 engine/para.py ПАПКА job СІДИ      → engine/build/para_job.json (для voices_gen.py): групи з ПАПКА/groups.json
python3 engine/para.py ПАПКА score         → розпізнавання всіх дублів, помилки слів, жвавість, найкращий сід кожної групи → build/para_pick.json
python3 engine/para.py ПАПКА cut [g=сід…]  → нарізка на репліки build/voice/<id>.wav (один темп на персонажа, гучність по абзацу)
groups.json: {"script": "script_ru.txt", "lang": "ru", "voices": {"vit": {"ref": "...", "text": "..."}}, "tempo": {"vit": 1.0, "r02-r04": 1.1}, "groups": [["r02","r03"], …], "say": {"r03": "вимова, якщо інша"}}"""
import json, re, subprocess, sys
from difflib import SequenceMatcher
from pathlib import Path
import numpy as np
R = Path(__file__).resolve().parent.parent; P = R / sys.argv[1]; B = P / "build"; (B / "para").mkdir(parents=True, exist_ok=True); sys.path.insert(0, str(R.parent / "real_shorts"))
from voice import parse, align_words, _read_wav, _write_wav, _resample, SR  # noqa: E402
G = json.loads((P / "groups.json").read_text()); L = {r[0]: (r[1], r[2]) for r in (l.split("|", 2) for l in (P / G["script"]).read_text().splitlines() if l and l[0] != "#")}
SP = {i: parse(t)[0] for i, (w, t) in L.items()}; SAY = {**SP, **G.get("say", {})}; GR = G["groups"]; name = lambda g: g[0] if len(g) == 1 else f"{g[0]}-{g[-1]}"
nz = lambda s: re.sub(r"[^а-яіїєґ ]", "", s.lower().replace("ё", "е").replace("-", " ")).split()
if sys.argv[2] == "job":
    F = R / "engine/build/para_job.json"; J = json.loads(F.read_text()) if F.exists() else {"items": []}; have = {i["out"] for i in J["items"]}
    snap = sorted(Path("/root/.cache/huggingface/hub/models--Qwen--Qwen3-TTS-12Hz-1.7B-Base/snapshots").glob("*"))[-1]
    J.update({"model": str(snap), "dtype": "bfloat16", "threads": 4, "max_new_tokens": 420, "voices": {**J.get("voices", {}), **{f"{P.name}_{k}": {"ref": str(P / v["ref"]), "text": v["text"]} for k, v in G["voices"].items()}}})
    only = [a for a in sys.argv[4:]]
    for s in sys.argv[3].split(","):
        for g in GR:
            o = str(B / "para" / f"{name(g)}_{s}.wav")
            if o not in have and (not only or name(g) in only): J["items"].append({"who": f"{P.name}_{L[g[0]][0]}", "text": " ".join(SAY[i] for i in g).replace("…", "..."), "out": o, "seed": int(s)})
    F.write_text(json.dumps(J, ensure_ascii=False, indent=1)); print(sum(not Path(i["out"]).exists() for i in J["items"]), "дублів у черзі")
elif sys.argv[2] == "score":
    from faster_whisper import WhisperModel
    C = B / "para_asr.json"; A = json.loads(C.read_text()) if C.exists() else {}; m = None; best = {}
    for g in GR:
        want = nz(" ".join(SP[i] for i in g)); rows = []
        for f in sorted((B / "para").glob(f"{name(g)}_*.wav")):
            if ".tmp" in f.name: continue
            x, sr = _read_wav(f); x = _resample(x, sr, 16000)
            if f.name not in A:
                m = m or WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=4)
                sg = list(m.transcribe(x, language=G["lang"], beam_size=5)[0]); A[f.name] = {"t": "".join(s.text for s in sg).strip(), "p": float(np.mean([s.avg_logprob for s in sg])) if sg else -9}; C.write_text(json.dumps(A, ensure_ascii=False, indent=0))
            a = A[f.name]; got = nz(a["t"]); err = 1 - SequenceMatcher(None, " ".join(want), " ".join(got)).ratio()
            # жвавість: розкид висоти голосу (автокореляція) в півтонах; найдовша тиша; хвіст
            fr = [x[k:k + 800] for k in range(0, len(x) - 800, 240)]; r = np.array([np.sqrt(np.mean(q ** 2)) for q in fr]); on = r > .12 * np.percentile(r, 95); f0 = []
            for q, o in zip(fr, on):
                if not o: continue
                w = (q - q.mean()) * np.hanning(800); c = np.correlate(w, w, "full")[799:]; k = 40 + int(np.argmax(c[40:230]))
                if c[k] > .45 * c[0]: f0.append(16000 / k)
            st = 12 * np.log2(np.array(f0) / np.median(f0)); st = st[np.abs(st) < 11]; live = float(np.std(st)); sil = max((len(s) for s in "".join("1" if o else "0" for o in on).split("1")), default=0) * .015
            syl = sum(c in "аеёиоуыэюяіїє" for c in " ".join(want)); rate = syl / (on.sum() * .015); clip = float(np.mean(np.abs(x) > .985))
            sc = -9 * err + .35 * min(live, 4.5) + .8 * a["p"] - .8 * max(0, sil - .9) - 40 * clip - .25 * abs(rate - G.get("rate", 6.2)); rows.append((sc, f.stem.split("_")[-1], err, live, a["p"], sil, rate, float(np.median(f0)), a["t"]))
        rows.sort(reverse=True); best[name(g)] = rows[0][1] if rows else None; print(f"\n{name(g)}: " + " ".join(want))
        for q in rows[:4]: print(f"  {q[1]:>4s} бал {q[0]:5.2f} пом {q[2]:.2f} живість {q[3]:.1f} впевн {q[4]:.2f} тиша {q[5]:.1f} темп {q[6]:.1f} F0 {q[7]:.0f} | {q[8]}")
    (B / "para_pick.json").write_text(json.dumps(best)); print(json.dumps(best))
else:
    pick = json.loads((B / "para_pick.json").read_text()) if (B / "para_pick.json").exists() else {}; pick.update(a.split("=") for a in sys.argv[3:]); (B / "para_pick.json").write_text(json.dumps(pick)); (B / "voice").mkdir(exist_ok=True); TP = G.get("tempo", {})
    (B / "script.json").write_text(json.dumps({"items": [{"id": i, "text": L[i][1]} for i in L]}, ensure_ascii=False))
    for g in GR:
        x, sr = _read_wav(B / "para" / f"{name(g)}_{pick[name(g)]}.wav"); x = _resample(x, sr, SR); who = L[g[0]][0]; words = [SAY[i].split() for i in g]
        cuts = [0.0]
        if len(g) > 1:
            al = align_words([w for ws in words for w in ws], x, SR); k = 0; h = int(.01 * SR); e = np.array([np.sqrt(np.mean(x[a:a + h] ** 2)) for a in range(0, len(x) - h, h)]); e = np.convolve(e, np.ones(5) / 5, "same")
            for ws in words[:-1]:
                k += len(ws); a, b = int(max(0, al[k - 1]["e"] - .15) * 100), int((al[k]["s"] + .15) * 100); cuts.append((a + int(np.argmin(e[a:max(b, a + 1)]))) * .01)
        cuts.append(len(x) / SR); fr = [np.sqrt(np.mean(x[a:a + 480] ** 2)) for a in range(0, len(x) - 480, 480)]; fr = np.array(fr); gn = .11 / np.sqrt(np.mean(fr[fr > .06 * np.percentile(fr, 95)] ** 2)); t = TP.get(name(g), TP.get(who, 1.0)); pt = G.get("pitch", {}).get(who, 1.0)
        for i, a, b in zip(g, cuts, cuts[1:]):
            y = x[int(a * SR):int(b * SR)].copy(); n = min(len(y) // 4, int(.008 * SR)); y[:n] *= np.linspace(0, 1, n); y[-n:] *= np.linspace(1, 0, n); tmp = B / "voice" / f"{i}.raw.wav"; _write_wav(tmp, y, SR)
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(tmp), "-af", f"highpass=f=65,volume={gn:.4f}," + (f"rubberband=tempo={t}:pitch={pt}:pitchq=quality:formant=preserved," if t != 1 or pt != 1 else "") + "alimiter=limit=.95:level=0", "-ar", str(SR), "-c:a", "pcm_s16le", str(B / "voice" / f"{i}.wav")], check=True)
            print(i, who, pick[name(g)], f"{b - a:.2f} с ×{gn:.2f}")
