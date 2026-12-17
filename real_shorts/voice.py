"""python3 voice.py PROJECT — озвучка Vosk по script.json, тайминги слов (faster-whisper) → build/voice.wav, build/words.json.

Разметка предложений: {показ|произношение} — например {286|двести восемьдесят шесть};
*слова* — выделить в субтитрах цветом. Тире и кавычки в субтитры не попадают."""
import json, re, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "ai_shorts_ru"))
from shorts_ru.tts import VoskTTS, WhisperAligner, proportional_words, polish, _write_wav, SR  # noqa: E402

SEP = "\x01"


def parse(sentence):
    """→ (spoken_text, tokens[{disp, n, hl}]) ; n — сколько произносимых слов покрывает токен."""
    s = re.sub(r"\{([^|}]*)\|([^}]*)\}", lambda m: "{" + m.group(1).replace(" ", SEP) + "|" + m.group(2).replace(" ", SEP) + "}", sentence)
    spoken, toks, hl = [], [], False
    for raw in s.split():
        start = raw.startswith("*") or raw.startswith("«*")
        end = raw.rstrip("»").endswith("*") or bool(re.search(r"\*[.,!?:;…»]*$", raw))
        r = raw.replace("*", "")
        if start:
            hl = True
        m = re.fullmatch(r"(.*)\{([^|}]*)\|([^}]*)\}(.*)", r)
        if m:
            pre, d, sp, post = m.groups()
            disp = pre + d.replace(SEP, " ") + post
            words = (pre + sp.replace(SEP, " ") + post).split()
        else:
            disp, words = r, [r]
        spoken += words
        toks.append({"disp": disp, "n": len(words), "hl": hl})
        if end:
            hl = False
    return " ".join(spoken), toks


def main(proj):
    proj = Path(proj)
    cfg = json.loads((proj / "script.json").read_text(encoding="utf-8"))
    build = proj / "build"; build.mkdir(exist_ok=True)
    tts = VoskTTS(cfg.get("voice", "male_1"), float(cfg.get("speed", 1.0)), cfg.get("stress"))
    al = WhisperAligner("auto")
    lead, pause = 0.12, float(cfg.get("pause", 0.3))
    parts, t, out = [np.zeros(int(lead * SR), np.float32)], lead, []
    for i, sent in enumerate(cfg["sentences"]):
        text, toks = parse(sent)
        miss = tts.audit(text)
        if miss:
            print("  нет в словаре:", miss)
        x, wts = tts.synth(text, build / f"s{i:02d}.wav", float(cfg.get("rates", {}).get(str(i), 1.0)))
        x = polish(x)
        words = proportional_words(text, wts, x, SR, t)
        words = al.refine(words, x, SR, t)
        k = 0
        for tk in toks:
            ws = words[k:k + tk["n"]]; k += tk["n"]
            if not re.search(r"[\wЁё]", tk["disp"]):
                continue
            out.append({"w": tk["disp"], "s": ws[0]["s"], "e": ws[-1]["e"], "hl": tk["hl"], "sent": i})
        end = t + len(x) / SR
        print(f"{i}: {t:6.2f}–{end:6.2f}  {text}")
        gap = float(cfg.get("gaps", {}).get(str(i), pause + (0.25 if i == 0 else 0) + (0.2 if text.endswith("?") else 0)))
        if i == len(cfg["sentences"]) - 1:
            gap = 0.9
        parts += [x, np.zeros(int(gap * SR), np.float32)]
        t = end + gap
    v = np.concatenate(parts)
    _write_wav(build / "voice.wav", v)
    (build / "words.json").write_text(json.dumps({"dur": round(len(v) / SR, 3), "words": out}, ensure_ascii=False, indent=1), encoding="utf-8")
    print("dur", round(len(v) / SR, 2), "words", len(out))


if __name__ == "__main__":
    main(sys.argv[1])
