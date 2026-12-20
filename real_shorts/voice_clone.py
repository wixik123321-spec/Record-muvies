"""python3 voice_clone.py PROJECT [gen|build|all] — озвучка «ріл шорта» клоном голоса (Qwen3-TTS Base) с вставками
оригинального звука.

script.json: {"engine": "clone", "pause": 0.3, "items": [
    {"id": "s01", "text": "Фраза с *выделением* и {155|сто пятьдесят пять}.", "seed": 7},
    {"id": "q1", "kind": "quote", "src": "src/x.mp4", "ss": 41.6, "dur": 4.35, "sub": "Перевод", "label": "ОРИГИНАЛЬНЫЙ ЗВУК"}]}
gen   — каждая фраза отдельным вызовом клона (голос один и тот же — образец build/ref.wav); готовые файлы не трогаются,
        чтобы переозвучить фразу, удалите build/voice/<id>.wav (и при желании задайте ей "seed").
build — тайминги слов (faster-whisper), паузы, тишина под цитаты → build/voice.wav, build/words.json
        (words — для субтитров по словам, quotes — где и что звучит в оригинале)."""
import json, os, re, subprocess, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
from voice import parse, squeeze, align_words, polish, _read_wav, _write_wav, _resample, SR, QWEN_PY  # noqa: E402

HERE = Path(__file__).resolve().parent
CLONE = HERE.parent / "real_longs" / "qwen_clone.py"
REF_TEXT = ("Внизу — узкий пляж, куда просто так не спуститься. Пожарные уже готовились лезть вниз на верёвках, "
            "но начинало темнеть. И тогда прилетел вертолёт береговой охраны.")


def gen(proj, cfg):
    b = proj / "build"; (b / "voice").mkdir(parents=True, exist_ok=True)
    items = []
    for it in cfg["items"]:
        if it.get("kind") == "quote":
            continue
        spoken, _ = parse(it["text"])
        spoken = spoken.replace("«", "").replace("»", "").replace("…", "...")
        items.append({"text": spoken, "out": str((b / "voice" / f"{it['id']}.wav").resolve()),
                      **({"seed": it["seed"]} if "seed" in it else {})})
    job = {"ref_audio": str((b / "ref.wav").resolve()), "ref_text": cfg.get("ref_text", REF_TEXT),
           "seed": int(cfg.get("seed", 7)), "threads": 4, "items": items}
    (b / "job.json").write_text(json.dumps(job, ensure_ascii=False, indent=1), encoding="utf-8")
    py = os.environ.get("QWEN_PY") or QWEN_PY.read_text().strip()
    subprocess.run([py, "-I", str(CLONE), str(b / "job.json")], check=True)


def trim(x, thr=0.006):
    hop = int(SR * 0.01)
    env = np.sqrt(np.convolve(x ** 2, np.ones(hop) / hop, mode="same"))
    idx = np.where(env > thr)[0]
    if not len(idx):
        return x
    a, z = max(0, idx[0] - int(0.04 * SR)), min(len(x), idx[-1] + int(0.08 * SR))
    return x[a:z]


def build(proj, cfg, vdir="voice"):
    b = proj / "build"
    pause = float(cfg.get("pause", 0.3)); gaps = cfg.get("gaps", {})
    lead = 0.12
    parts, t, words, quotes = [np.zeros(int(lead * SR), np.float32)], lead, [], []
    items = cfg["items"]
    for i, it in enumerate(items):
        nxt = items[i + 1] if i + 1 < len(items) else None
        if it.get("kind") == "quote":
            d = float(it["dur"])
            quotes.append({"t": round(t, 3), "dur": d, "src": str((proj / it["src"]).resolve()), "ss": float(it["ss"]),
                           "sub": it["sub"], "label": it.get("label", "ОРИГИНАЛЬНЫЙ ЗВУК")})
            g = float(gaps.get(it["id"], 0.35))
            parts.append(np.zeros(int((d + g) * SR), np.float32)); t += d + g
            print(f"{it['id']}: {quotes[-1]['t']:6.2f}–{t - g:6.2f}  [цитата] {it['sub']}")
            continue
        x, sr = _read_wav(b / vdir / f"{it['id']}.wav")
        x = _resample(x, sr, SR)
        x = trim(squeeze(x, SR, float(cfg.get("max_pause", 0.35))))
        if cfg.get("polish", True):
            x = polish(x)
        spoken, toks = parse(it["text"])
        wt = spoken.split()
        ws = align_words(wt, x, SR)
        k = 0
        for tk in toks:
            w = ws[k:k + tk["n"]]; k += tk["n"]
            if not re.search(r"[\wЁё]", tk["disp"]):
                continue
            words.append({"w": tk["disp"], "s": round(w[0]["s"] + t, 3), "e": round(w[-1]["e"] + t, 3), "hl": tk["hl"], "sent": i})
        print(f"{it['id']}: {t:6.2f}–{t + len(x) / SR:6.2f}  {spoken}")
        g = float(gaps.get(it["id"], 0.25 if nxt and nxt.get("kind") == "quote" else pause))
        if nxt is None:
            g = 0.9
        parts += [x, np.zeros(int(g * SR), np.float32)]
        t += len(x) / SR + g
    v = np.concatenate(parts)
    _write_wav(b / "voice.wav", v)
    (b / "words.json").write_text(json.dumps({"dur": round(len(v) / SR, 3), "words": words, "quotes": quotes},
                                             ensure_ascii=False, indent=1), encoding="utf-8")
    print("dur", round(len(v) / SR, 2), "words", len(words), "quotes", len(quotes))


if __name__ == "__main__":
    proj = Path(sys.argv[1]); step = sys.argv[2] if len(sys.argv) > 2 else "all"
    cfg = json.loads((proj / "script.json").read_text(encoding="utf-8"))
    if step in ("gen", "all"):
        gen(proj, cfg)
    if step in ("build", "all"):
        build(proj, cfg)
