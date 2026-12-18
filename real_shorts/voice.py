"""python3 voice.py PROJECT — озвучка (Vosk или нейросетевой Qwen3-TTS: "engine": "qwen") по script.json, тайминги слов (faster-whisper) → build/voice.wav, build/words.json.

Разметка предложений: {показ|произношение} — например {286|двести восемьдесят шесть};
*слова* — выделить в субтитрах цветом. Тире и кавычки в субтитры не попадают."""
import json, os, re, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "ai_shorts_ru"))
from shorts_ru.tts import VoskTTS, WhisperAligner, proportional_words, polish, _write_wav, _read_wav, _resample, SR  # noqa: E402
import hashlib, subprocess  # noqa: E402

QWEN_PY = Path(__file__).resolve().parent / ".qwen_python"  # путь к python из venv с qwen_tts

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


def squeeze(x, sr, maxp, thr=0.008):
    """Сокращает тишину длиннее maxp секунд до maxp (середина паузы вырезается)."""
    hop = int(sr * 0.01)
    env = np.sqrt(np.convolve(x ** 2, np.ones(hop) / hop, mode="same"))[::hop]
    sil = env < thr
    keep, i, n = [], 0, len(sil)
    last = 0
    while i < n:
        if sil[i]:
            j = i
            while j < n and sil[j]:
                j += 1
            if (j - i) * 0.01 > maxp and i > 0 and j < n:
                a = (i + int(maxp * 50)) * hop; b = (j - int(maxp * 50)) * hop
                keep.append(x[last:a]); last = b
            i = j
        else:
            i += 1
    keep.append(x[last:])
    return np.concatenate(keep).astype(np.float32)


def align_words(words_txt, x, sr):
    """Тайминги слов сценария по распознаванию Whisper: совпавшие слова — напрямую, несовпавшие
    («37» ↔ «тридцать семь», «из-под» ↔ «из -под») — делят время своего куска распознавания по числу букв."""
    import difflib
    al = WhisperAligner("auto")
    segs, _ = al.model.transcribe(_resample(x, sr, 16000), language="ru", word_timestamps=True, beam_size=5)
    rec = [(w.word, w.start, w.end) for sg in segs for w in (sg.words or [])]
    norm = lambda w: re.sub(r"[^\wё]", "", w.lower().replace("ё", "е"))
    a, b = [norm(w) for w in words_txt], [norm(r[0]) for r in rec]
    ln = lambda w: max(1, len(norm(w)))
    T = [None] * len(a)

    def spread(i1, i2, s0, e0):
        tot = sum(ln(words_txt[k]) for k in range(i1, i2)); t = s0
        for k in range(i1, i2):
            d = (e0 - s0) * ln(words_txt[k]) / tot
            T[k] = (t, t + d); t += d
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(a=a, b=b, autojunk=False).get_opcodes():
        if tag == "equal":
            for k in range(i2 - i1):
                T[i1 + k] = (rec[j1 + k][1], rec[j1 + k][2])
        elif tag == "replace":
            spread(i1, i2, rec[j1][1], rec[j2 - 1][2])
    k = 0
    while k < len(T):      # слова без пары — в промежуток между соседями
        if T[k] is None:
            j = k
            while j < len(T) and T[j] is None:
                j += 1
            s0 = T[k - 1][1] if k else 0.0
            e0 = T[j][0] if j < len(T) else len(x) / sr
            spread(k, j, s0, max(e0, s0 + 0.12 * (j - k)))
            k = j
        else:
            k += 1
    out = [{"w": w, "s": round(t[0], 3), "e": round(t[1], 3)} for w, t in zip(words_txt, T)]
    for i in range(1, len(out)):
        out[i]["s"] = max(out[i]["s"], out[i - 1]["s"] + 0.02)
        out[i]["e"] = max(out[i]["e"], out[i]["s"] + 0.06)
    return out


def qwen_take(cfg, build, name, text, seed):
    """Один вызов Qwen3-TTS (кэш по тексту/описанию/сиду) → обработка как у основного дубля: темп, 44.1 кГц, паузы, полировка."""
    wav = build / f"{name}.wav"
    job = {"text": text, "instruct": cfg["instruct"], "seed": int(seed), "out": str(wav.resolve())}
    key = hashlib.sha1(json.dumps(job, ensure_ascii=False, sort_keys=True).encode()).hexdigest()
    meta = build / f"{name}.key"
    if not wav.exists() or not meta.exists() or meta.read_text() != key:
        (build / f"{name}_job.json").write_text(json.dumps(job, ensure_ascii=False), encoding="utf-8")
        py = os.environ.get("QWEN_PY") or QWEN_PY.read_text().strip()
        subprocess.run([py, "-I", str(Path(__file__).resolve().parent / "qwen_gen.py"), str(build / f"{name}_job.json")], check=True)
        meta.write_text(key)
    x, sr = _read_wav(wav)
    tempo = float(cfg.get("tempo", 1.0))
    if abs(tempo - 1) > 1e-3:
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(wav), "-af", f"atempo={tempo}",
                              "-ac", "1", "-f", "f32le", "-"], capture_output=True, check=True).stdout
        x = np.frombuffer(raw, np.float32).copy()
    x = _resample(x, sr, SR)
    if cfg.get("max_pause"):
        x = squeeze(x, SR, float(cfg["max_pause"]))
    if cfg.get("polish", True):
        x = polish(x)
    return x


def qwen_main(proj, cfg, build):
    """Весь текст одним вызовом Qwen3-TTS (единый голос), затем тайминги слов Whisper и паузы по предложениям.
    Отдельные предложения не переозвучиваются: VoiceDesign каждый раз создаёт голос заново (может выйти даже другой пол),
    поэтому при ошибке в слове перегенерируется весь текст с другим "seed"."""
    parsed = [parse(s) for s in cfg["sentences"]]
    full = " ".join(t for t, _ in parsed)
    x = qwen_take(cfg, build, "qwen_raw", full, cfg.get("seed", 7))
    words_txt = full.split()
    words = align_words(words_txt, x, SR)
    # границы предложений → режем по самой тихой точке между ними и задаём паузы
    spans, k = [], 0
    for text, _ in parsed:
        n = len(text.split()); spans.append((k, k + n)); k += n
    hop = int(SR * 0.01)
    env = np.sqrt(np.convolve(x ** 2, np.ones(hop) / hop, mode="same"))
    cuts = []
    for i in range(len(spans) - 1):
        e, s2 = words[spans[i][1] - 1]["e"], words[spans[i + 1][0]]["s"]
        a, b = int(min(e, s2) * SR), int(max(e, s2) * SR)
        c = a + int(np.argmin(env[a:b + 1])) if b > a else a
        cuts.append(c)
    lead = 0.12
    a0 = max(0, int((words[0]["s"] - 0.06) * SR)); bN = min(len(x), int((words[-1]["e"] + 0.25) * SR))
    bounds = [a0] + cuts + [bN]
    parts, out, t = [np.zeros(int(lead * SR), np.float32)], [], lead
    for i, (text, toks) in enumerate(parsed):
        seg = x[bounds[i]:bounds[i + 1]].copy()
        shift = t - bounds[i] / SR
        ws = words[spans[i][0]:spans[i][1]]
        f = min(len(seg) // 4, int(0.015 * SR))
        if f:
            seg[:f] *= np.linspace(0, 1, f); seg[-f:] *= np.linspace(1, 0, f)
        kk = 0
        for tk in toks:
            w = ws[kk:kk + tk["n"]]; kk += tk["n"]
            if not re.search(r"[\wЁё]", tk["disp"]):
                continue
            out.append({"w": tk["disp"], "s": round(w[0]["s"] + shift, 3), "e": round(w[-1]["e"] + shift, 3), "hl": tk["hl"], "sent": i})
        extra = float(cfg.get("gaps", {}).get(str(i), 0.0))
        if i == len(parsed) - 1:
            extra = 0.9
        print(f"{i}: {t:6.2f}–{t + len(seg) / SR:6.2f}  {text}")
        parts += [seg, np.zeros(int(extra * SR), np.float32)]
        t += len(seg) / SR + extra
    v = np.concatenate(parts)
    _write_wav(build / "voice.wav", v)
    (build / "words.json").write_text(json.dumps({"dur": round(len(v) / SR, 3), "words": out}, ensure_ascii=False, indent=1), encoding="utf-8")
    print("dur", round(len(v) / SR, 2), "words", len(out))


def main(proj):
    proj = Path(proj)
    cfg = json.loads((proj / "script.json").read_text(encoding="utf-8"))
    build = proj / "build"; build.mkdir(exist_ok=True)
    if cfg.get("engine") == "qwen":
        return qwen_main(proj, cfg, build)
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
