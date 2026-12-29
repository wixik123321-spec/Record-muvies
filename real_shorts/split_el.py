"""python3 split_el.py PROJECT FULL_AUDIO — одна сплошная запись диктора (например, ElevenLabs) → куски по фразам
script.json (build/voice_el/<id>.wav) → сборка как в voice_clone.py build (тайминги слов, цитаты, паузы).
Паузы между фразами берутся из самой записи (естественный темп диктора), но не короче 0,18 и не длиннее 0,6 с."""
import json, subprocess, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
from voice import parse, align_words, _write_wav, SR  # noqa: E402
import voice_clone  # noqa: E402


def main(proj, audio):
    proj = Path(proj)
    cfg = json.loads((proj / "script.json").read_text(encoding="utf-8"))
    x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(audio), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                                     capture_output=True, check=True).stdout, np.float32).copy()
    items = [it for it in cfg["items"] if it.get("kind") != "quote"]
    spans, words = [], []
    for it in items:
        sp, _ = parse(it["text"])
        w = sp.split(); spans.append((len(words), len(words) + len(w))); words += w
    al = align_words(words, x, SR)
    se = [(al[a]["s"], al[b - 1]["e"]) for a, b in spans]
    out = proj / "build" / "voice_el"; out.mkdir(parents=True, exist_ok=True)
    gaps = dict(cfg.get("gaps", {}))
    for k, it in enumerate(items):
        s, e = se[k]
        a = max(0.0, s - 0.12) if k == 0 else max(s - 0.12, (se[k - 1][1] + s) / 2)
        b = len(x) / SR if k == len(items) - 1 else min(e + 0.25, (e + se[k + 1][0]) / 2)
        _write_wav(out / f"{it['id']}.wav", x[int(a * SR):int(b * SR)])
        full = cfg["items"]; nxt = full[full.index(it) + 1] if full.index(it) + 1 < len(full) else None
        if k + 1 < len(items) and it["id"] not in gaps and not (nxt and nxt.get("kind") == "quote"):
            gaps[it["id"]] = round(min(0.6, max(0.18, se[k + 1][0] - e - 0.12)), 3)
        print(f"{it['id']}: {s:6.2f}–{e:6.2f}  пауза после {gaps.get(it['id'], '-')}")
    cfg["gaps"] = gaps
    voice_clone.build(proj, cfg, vdir="voice_el")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
