"""Готовит реплики персонажей: обрезка тишины, нормализация, тайминги слов (faster-whisper), огибающая для рта.
python3 prep.py  → build/voices/cN.wav + build/cast.json"""
import json, subprocess, sys
from pathlib import Path
import numpy as np

P = Path(__file__).resolve().parent; V = P / "build/voices"
items = json.loads((V / "cast.json").read_text())["items"]
SR = 48000


def rd(f, sr=SR):
    return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(f), "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"],
                                        capture_output=True).stdout, np.float32).copy()


from faster_whisper import WhisperModel
m = WhisperModel("small", device="cpu", compute_type="int8")
out = []
for i, it in enumerate(items, 1):
    a = rd(V / f"c{i}_raw.wav")
    fr = 480; e = np.array([np.sqrt(np.mean(a[k:k + fr] ** 2)) for k in range(0, len(a) - fr, fr)])
    on = np.where(e > .012)[0]; s0, s1 = max(0, on[0] * fr - 2400), min(len(a), on[-1] * fr + fr + 7200)
    a = a[s0:s1]; a = a / (np.abs(a).max() + 1e-9) * .9
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", str(V / f"c{i}.wav")], input=a.astype(np.float32).tobytes(), check=True)
    a16 = rd(V / f"c{i}.wav", 16000)
    segs, _ = m.transcribe(a16, language="ru", word_timestamps=True, beam_size=5)
    asr = [{"w": w.word.strip(), "s": round(w.start, 3), "e": round(w.end, 3)} for s in segs for w in s.words]
    clean = []
    for w in asr:  # убрать «слова» без букв, склеить «по -научному»
        if not any(ch.isalpha() for ch in w["w"]): continue
        if w["w"].startswith("-") and clean: clean[-1]["w"] += w["w"]; clean[-1]["e"] = w["e"]; continue
        clean.append(dict(w))
    asr = clean
    toks = it["text"].split()
    words = [{"w": t, "s": w["s"], "e": w["e"]} for t, w in zip(toks, asr)] if len(toks) == len(asr) else asr
    hop = SR // 30; env = np.array([np.sqrt(np.mean(a[k:k + hop] ** 2)) for k in range(0, len(a), hop)])
    env = np.convolve(np.clip(env / (np.percentile(env, 90) + 1e-6), 0, 1.2), [.25, .5, .25], "same")
    out.append({"id": f"c{i}", "text": it["text"], "words": words, "env": [round(float(v), 3) for v in env], "dur": round(len(a) / SR, 3),
                "asr": " ".join(w["w"] for w in asr)})
    print(f"c{i} {len(a) / SR:.2f}s | {out[-1]['asr']}")
(P / "build/cast.json").write_text(json.dumps(out, ensure_ascii=False))
