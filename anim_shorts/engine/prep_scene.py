"""Готовит build/data.json для мульт-сцены с персонажами.
items: время каждой реплики (диктор — по словам из words.json, персонажи — по цитатам);
lines: для реплик персонажей — слова с таймингами (faster-whisper, относительно начала реплики) и огибающая 30 к/с для рта;
cap: общий список слов для субтитров (диктор + персонажи, абсолютное время, кто говорит, выделение).
python3 -I prep_scene.py PROJECT_DIR"""
import json, re, subprocess, sys
from pathlib import Path
import numpy as np

P = Path(sys.argv[1]).resolve()
items = json.loads((P / "script.json").read_text())["items"]
wj = json.loads((P / "build/words.json").read_text())
SR = 48000


def rd(f, sr):
    return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(f), "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"],
                                        capture_output=True).stdout, np.float32).copy()


from faster_whisper import WhisperModel
m = WhisperModel("small", device="cpu", compute_type="int8")
out, lines, cap, qi = {}, {}, [], 0
for i, it in enumerate(items):
    if it.get("kind") == "quote":
        q = wj["quotes"][qi]; qi += 1; t0 = q["t"]
        out[it["id"]] = {"s": t0, "e": round(t0 + q["dur"], 3), "who": it.get("who")}
        a = rd(P / it["src"], SR)
        segs, _ = m.transcribe(rd(P / it["src"], 16000), language="ru", word_timestamps=True, beam_size=5)
        asr = []
        for s in segs:
            for w in s.words:
                tw = w.word.strip()
                if not any(ch.isalpha() for ch in tw): continue
                if tw.startswith("-") and asr: asr[-1]["w"] += tw; asr[-1]["e"] = round(w.end, 3); continue
                asr.append({"w": tw, "s": round(w.start, 3), "e": round(w.end, 3)})
        toks = it["sub"].split()
        if len(toks) == len(asr): words = [{"w": t, "s": w["s"], "e": w["e"]} for t, w in zip(toks, asr)]
        else:  # раскладываем слова текста равномерно по длительности речи
            s0, s1 = (asr[0]["s"], asr[-1]["e"]) if asr else (0, len(a) / SR)
            L = [len(re.sub(r"\W", "", t)) + 1 for t in toks]; tot = sum(L); acc = 0; words = []
            for t, l in zip(toks, L):
                words.append({"w": t, "s": round(s0 + (s1 - s0) * acc / tot, 3), "e": round(s0 + (s1 - s0) * (acc + l) / tot, 3)}); acc += l
        hop = SR // 30; env = np.array([np.sqrt(np.mean(a[k:k + hop] ** 2)) for k in range(0, len(a), hop)])
        env = np.convolve(np.clip(env / (np.percentile(env, 90) + 1e-6), 0, 1.2), [.25, .5, .25], "same")
        lines[it["id"]] = {"who": it.get("who"), "words": words, "env": [round(float(v), 3) for v in env]}
        cap += [{"w": w["w"], "s": round(t0 + w["s"], 3), "e": round(t0 + w["e"], 3), "who": it.get("who"), "hl": False, "line": it["id"]} for w in words]
        print(f"{it['id']:4s} {t0:6.2f}–{t0 + q['dur']:6.2f} [{it.get('who')}] {' '.join(w['w'] for w in asr)}")
    else:
        ws = [w for w in wj["words"] if w["sent"] == i]
        out[it["id"]] = {"s": ws[0]["s"], "e": ws[-1]["e"], "who": "narr"}
        cap += [{"w": w["w"], "s": w["s"], "e": w["e"], "who": "narr", "hl": w["hl"], "line": it["id"]} for w in ws]
        print(f"{it['id']:4s} {ws[0]['s']:6.2f}–{ws[-1]['e']:6.2f} {' '.join(w['w'] for w in ws)}")
(P / "build/data.json").write_text(json.dumps({"items": out, "lines": lines, "cap": cap, "dur": wj["dur"]}, ensure_ascii=False))
print("dur", wj["dur"])
