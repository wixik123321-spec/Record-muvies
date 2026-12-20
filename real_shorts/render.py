"""python3 render.py PROJECT [--still T ...] — «ріл шорт»: настоящие кадры + голос + субтитры по словам.

Кадр 1080x1920: сверху заголовок-хук, по центру видео-полоса 4:3 (1080x810) поверх размытого фона
из того же клипа, ниже — крупные субтитры по 1–2 слова (ключевые слова жёлтым).
Нужны: clips.json + src/cNN.mp4 (fetch.py), build/voice.wav + build/words.json (voice.py), style.json.
"""
import json, re, subprocess, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, FPS = 1080, 1920, 30
FONT = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
FONT_SM = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
YEL = (255, 212, 0)
SHORT = {"в", "и", "а", "у", "к", "с", "о", "на", "не", "по", "из", "за", "до", "ты", "бы", "их", "но", "то"}


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        sys.exit(r.stderr[-2000:])
    return r


# ---------- видеоряд ----------
def build_base(proj, cfg, st):
    cl = cfg["clips"]; ends = [c["at"] for c in cl[1:]] + [cfg["end"]]
    by, bh = st["band_y"], 810
    segs = []
    for i, c in enumerate(cl):
        f0, f1 = round(c["at"] * FPS), round(ends[i] * FPS)
        out = proj / "build" / f"seg{i:02d}.mp4"
        if "src_wh" in st:   # нестандартный исходник (например, вертикальный 1080x1920)
            ww, wh = map(int, st["src_wh"])
        else:
            ww = int(st.get("work_w", 1280)); wh = ww * 9 // 16   # рабочий размер кадра (1920 — для 4K/HD-исходников)
        if ww * 3 >= wh * 4:
            cw, ch = wh * 4 / 3 / c["z"], wh / c["z"]
        else:
            cw, ch = ww / c["z"], ww * 3 / 4 / c["z"]
        x0 = min(max(c["cx"] * ww - cw / 2, 0), ww - cw); y0 = min(max(c["cy"] * wh - ch / 2, 0), wh - ch)
        fc = (f"[0:v]scale={ww}:{wh}:flags=lanczos,setsar=1,split[a][b];"
              f"[a]crop={cw:.0f}:{ch:.0f}:{x0:.0f}:{y0:.0f},scale=1080:{bh}:flags=lanczos,"
              f"eq=contrast=1.04:saturation=1.08,unsharp=5:5:0.5[fg];"
              f"[b]scale={max(1080, round(1920 * ww / wh))}:{max(1920, round(1080 * wh / ww))},crop=1080:1920,gblur=sigma=38,eq=brightness=-0.16:saturation=1.15[bg];"
              f"[bg][fg]overlay=0:{by},format=yuv420p")
        key = out.with_suffix(".key"); kv = f"{fc}|{f1 - f0}|{(proj / 'src' / f'c{i:02d}.key').read_text()}"
        if not (out.exists() and key.exists() and key.read_text() == kv):
            run(["ffmpeg", "-v", "error", "-y", "-i", str(proj / "src" / f"c{i:02d}.mp4"), "-filter_complex", fc,
                 "-r", str(FPS), "-frames:v", str(f1 - f0), "-c:v", "libx264", "-crf", "12", "-preset", "fast", str(out)])
            key.write_text(kv)
        segs.append(out)
    lst = proj / "build" / "segs.txt"
    lst.write_text("".join(f"file '{p.name}'\n" for p in segs))
    run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(proj / "build" / "base.mp4")])


# ---------- текст ----------
def fit_font(text, size, maxw, path=FONT):
    while True:
        f = ImageFont.truetype(path, size)
        if f.getlength(text) <= maxw or size < 40:
            return f
        size -= 4


def draw_runs(runs, size, maxw, stroke):
    """runs: [(text, color)] в одну строку → RGBA-картинка с обводкой и тенью."""
    full = "".join(t for t, _ in runs)
    f = fit_font(full, size, maxw)
    asc, desc = f.getmetrics()
    tw = int(f.getlength(full)) + 2 * stroke + 24
    th = asc + desc + 2 * stroke + 24
    im = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    sh = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    d, ds = ImageDraw.Draw(im), ImageDraw.Draw(sh)
    x = stroke + 12
    for t, col in runs:
        ds.text((x + 4, stroke + 18), t, font=f, fill=(0, 0, 0, 150), stroke_width=stroke, stroke_fill=(0, 0, 0, 150))
        d.text((x, stroke + 12), t, font=f, fill=col + (255,), stroke_width=stroke, stroke_fill=(0, 0, 0, 255))
        x += f.getlength(t)
    sh = sh.filter(ImageFilter.GaussianBlur(6))
    return Image.alpha_composite(sh, im)


def chunks(words, gap_hold=0.25, maxlen=14):
    """Слова → фразы по 1–2 «единицы». Единица: служебные слова + следующее слово, число + выделенное слово,
    название в кавычках целиком. Знак препинания на конце слова закрывает фразу."""
    def plain(w):
        return re.sub(r"[^\wЁё]", "", w["w"]).lower()

    def ends(w):
        return bool(re.search(r"[.,:;!?…—]$", w["w"].rstrip("»")))
    out = []
    bysent = {}
    for w in words:
        bysent.setdefault(w["sent"], []).append(w)
    for s, ws in sorted(bysent.items()):
        units, cur = [], []
        for k, w in enumerate(ws):
            cur.append(w)
            last = k == len(ws) - 1
            if not last and not ends(w):
                if plain(w) in SHORT:
                    continue
                if "«" in w["w"] and "»" not in w["w"]:
                    continue
                if w["hl"] and ws[k + 1]["hl"]:
                    continue
                if plain(w).isdigit():
                    continue
                if k > 0 and w["w"][:1].isupper() and ws[k + 1]["w"][:1].isupper():
                    continue
            units.append(cur); cur = []
        if cur:
            units.append(cur)
        ch = []
        for u in units:
            txt = " ".join(clean(x["w"]) for x in ch + u)
            if ch and len(txt) > maxlen:
                out.append(ch); ch = []
            ch = ch + u
            if ends(u[-1]) or len(" ".join(x["w"] for x in ch)) >= 9:
                out.append(ch); ch = []
        if ch:
            out.append(ch)
    res = []
    for k, ch in enumerate(out):
        s = ch[0]["s"]
        nxt = out[k + 1][0]["s"] if k + 1 < len(out) else None
        e = ch[-1]["e"] + gap_hold
        if nxt is not None and nxt - ch[-1]["e"] < 0.6:
            e = nxt
        res.append({"words": ch, "s": s, "e": e})
    return res


def clean(w):
    w = w.replace("«", "").replace("»", "")
    w = re.sub(r"[.,:;—]+$", "", w)
    return w.upper()


def caption_image(ch, st):
    runs = []
    for k, w in enumerate(ch["words"]):
        t = clean(w["w"]) + (" " if k < len(ch["words"]) - 1 else "")
        runs.append((t, YEL if w["hl"] else (255, 255, 255)))
    return draw_runs(runs, st.get("cap_size", 104), 980, 10)


def static_layer(st):
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(L)
    by = st["band_y"]
    # тень вокруг полосы видео
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rectangle([0, by - 6, W, by + 816], fill=(0, 0, 0, 170))
    sh = sh.filter(ImageFilter.GaussianBlur(18))
    ImageDraw.Draw(sh).rectangle([0, by, W, by + 809], fill=(0, 0, 0, 0))   # сама полоса не затемняется
    L = Image.alpha_composite(L, sh)
    # заголовок
    y = st["title_y"]
    tsize = min(fit_font("".join(t for t, _ in line), st.get("title_size", 76), 1000 - 40).size for line in st["title"])
    for line in st["title"]:
        runs = [(t, YEL if hl else (255, 255, 255)) for t, hl in line]
        im = draw_runs(runs, tsize, 1000, 8)
        L.alpha_composite(im, ((W - im.width) // 2, y))
        y += im.height - 22
    # подпись источника
    f = ImageFont.truetype(FONT_SM, 30)
    d = ImageDraw.Draw(L)
    t = st.get("credit", "")
    if t:
        d.text((24, by + 810 + 12), t, font=f, fill=(255, 255, 255, 150))
    return L


def wrap(text, f, maxw):
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if cur and f.getlength(t) > maxw:
            lines.append(cur); cur = w
        else:
            cur = t
    return lines + ([cur] if cur else [])


def quote_image(text, size=56):
    """Перевод оригинальной речи: белый текст на тёмной плашке."""
    f = ImageFont.truetype(FONT_SM, size)
    lines = wrap("«" + text + "»", f, 900)
    asc, desc = f.getmetrics(); lh = asc + desc + 8
    bw = int(max(f.getlength(l) for l in lines)) + 80; bh = lh * len(lines) + 56
    im = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, bw - 1, bh - 1], 28, fill=(10, 14, 22, 205))
    for k, l in enumerate(lines):
        d.text(((bw - f.getlength(l)) / 2, 26 + k * lh), l, font=f, fill=(255, 255, 255, 255))
    return im


def pill_image(text, size=30, fg=(0, 0, 0), bg=YEL):
    f = ImageFont.truetype(FONT, size)
    asc, desc = f.getmetrics()
    bw, bh = int(f.getlength(text)) + 40, asc + desc + 18
    im = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, bw - 1, bh - 1], bh // 2, fill=bg + (240,))
    d.text((20, 9), text, font=f, fill=fg + (255,))
    return im


def fade(im, a):
    if a >= 1:
        return im
    im = im.copy(); im.putalpha(im.getchannel("A").point(lambda v: int(v * a))); return im


def blend(frame, im, x, y):
    """frame: HxWx3 uint8; im: RGBA PIL — наложение с клиппингом."""
    a = np.asarray(im, dtype=np.float32)
    h, w = a.shape[:2]
    x0, y0 = max(x, 0), max(y, 0); x1, y1 = min(x + w, W), min(y + h, H)
    if x1 <= x0 or y1 <= y0:
        return
    sub = a[y0 - y:y1 - y, x0 - x:x1 - x]
    al = sub[..., 3:4] / 255
    fr = frame[y0:y1, x0:x1].astype(np.float32)
    frame[y0:y1, x0:x1] = (fr * (1 - al) + sub[..., :3] * al).astype(np.uint8)


def overlay_pass(proj, cfg, st, words, out, stills=None, quotes=()):
    L = static_layer(st)
    by = st["band_y"]
    qimgs = [(q, quote_image(q["sub"])) for q in quotes]
    pills = [(p, pill_image(p["text"], p.get("size", 30))) for p in cfg.get("pills", [])]
    pills += [({"s": q["t"] - 0.15, "e": q["t"] + q["dur"] + 0.1, "y": p_y}, pill_image(q["label"], 30))
              for q in quotes for p_y in [by + 24]]
    Lb = L.getbbox()
    Lc = L.crop(Lb)
    caps = chunks(words)
    imgs = [caption_image(c, st) for c in caps]
    cy = st["cap_y"]
    n = round(cfg["end"] * FPS)
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", str(proj / "build" / "base.mp4"), "-f", "rawvideo",
                            "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    enc = None
    if stills is None:
        enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                                "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "16", "-preset", "medium",
                                "-pix_fmt", "yuv420p", str(out)], stdin=subprocess.PIPE)
    want = {round(t * FPS): t for t in (stills or [])}
    for fi in range(n):
        buf = dec.stdout.read(W * H * 3)
        if len(buf) < W * H * 3:
            break
        if stills is not None and fi not in want:
            continue
        fr = np.frombuffer(buf, np.uint8).reshape(H, W, 3).copy()
        blend(fr, Lc, Lb[0], Lb[1])
        t = fi / FPS
        for p, im in pills:
            if p["s"] <= t < p["e"]:
                a = min(1.0, (t - p["s"]) * 6, (p["e"] - t) * 6)
                blend(fr, fade(im, a), W - im.width - 24 if p.get("right") else p.get("x", 24), p.get("y", by + 24))
        for q, im in qimgs:
            if q["t"] - 0.1 <= t < q["t"] + q["dur"] + 0.15:
                a = min(1.0, (t - q["t"] + 0.1) * 5, (q["t"] + q["dur"] + 0.15 - t) * 5)
                blend(fr, fade(im, a), (W - im.width) // 2, st["cap_y"] - im.height // 2 + st.get("quote_dy", 0))
        for c, im in zip(caps, imgs):
            if c["s"] - 0.02 <= t < c["e"]:
                k = (t - c["s"]) * FPS
                sc = 1.0 if k >= 4 else 0.82 + 0.18 * (1 - (1 - k / 4) ** 2) + (0.04 * np.sin(np.pi * k / 4) if k > 1 else 0)
                im2 = im if sc == 1.0 else im.resize((max(1, int(im.width * sc)), max(1, int(im.height * sc))), Image.BILINEAR)
                blend(fr, im2, (W - im2.width) // 2, cy - im2.height // 2)
                break
        if stills is not None:
            Image.fromarray(fr).save(proj / "build" / f"still_{want[fi]:05.2f}.png")
        else:
            enc.stdin.write(fr.tobytes())
    dec.stdout.close(); dec.wait()
    if enc:
        enc.stdin.close(); enc.wait()


# ---------- звук ----------
def quote_audio(q, sr):
    x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-ss", str(q["ss"]), "-t", str(q["dur"]), "-i", q["src"], "-ac", "1",
                                      "-ar", str(sr), "-af", "highpass=f=110,lowpass=f=7500,afade=t=in:d=0.04,"
                                      f"afade=t=out:st={q['dur'] - 0.08:.3f}:d=0.08", "-f", "f32le", "-"],
                                     capture_output=True).stdout, np.float32).copy()
    hop = sr // 50
    env = np.array([np.sqrt(np.mean(x[i:i + hop] ** 2)) for i in range(0, len(x) - hop, hop)])
    loud = env[env > np.percentile(env, 40)]
    return x * (10 ** (-16.5 / 20) / (np.sqrt(np.mean(loud ** 2)) + 1e-9))


def audio(proj, cfg, st, out, quotes=()):
    sr = 48000; tot = cfg["end"]; N = int(tot * sr)
    voice = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(proj / "build" / "voice.wav"), "-ac", "1", "-ar",
                                          str(sr), "-f", "f32le", "-"], capture_output=True).stdout, np.float32)
    m = st["music"]
    mus = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-ss", str(m["from"]), "-t", f"{tot + 1:.2f}", "-i", m["file"],
                                        "-ac", "2", "-ar", str(sr), "-f", "f32le", "-"], capture_output=True).stdout,
                        np.float32).reshape(-1, 2)
    vo = np.zeros(N, np.float32); vo[:min(N, len(voice))] = voice[:N]
    vrms = np.sqrt(np.mean(vo[vo != 0] ** 2)) + 1e-9
    vo = vo * (10 ** (-16 / 20) / vrms)
    for q in quotes:
        qa = quote_audio(q, sr); a = int(q["t"] * sr); b = min(N, a + len(qa))
        vo[a:b] += qa[:b - a]
    mu = np.zeros((N, 2), np.float32); mu[:min(N, len(mus))] = mus[:N]
    # огибающая голоса → приглушение музыки (атака 40 мс, спад 350 мс)
    hop = sr // 100
    env = np.array([np.sqrt(np.mean(vo[i:i + hop] ** 2)) for i in range(0, N, hop)])
    act = (env > 0.01).astype(np.float32)
    g = np.zeros_like(act); cur = 0.0
    for i, a in enumerate(act):
        k = 0.45 if a > cur else 0.035
        cur += (a - cur) * k; g[i] = cur
    duck_db = m.get("under_voice_db", -15.0) * g + m.get("free_db", -7.0) * (1 - g)
    gain = 10 ** (np.repeat(duck_db, hop)[:N] / 20)
    fi, fo = int(m.get("fade_in", 0.3) * sr), int(m.get("fade_out", 1.2) * sr)
    gain[:fi] *= np.linspace(0, 1, fi); gain[N - fo:] *= np.linspace(1, 0, fo)
    # музыка к уровню ~-20 dBFS RMS до приглушения
    rms = np.sqrt(np.mean(mu ** 2)) + 1e-9
    mu = mu * (10 ** (m.get("level_db", -20) / 20) / rms)
    mix = mu * gain[:, None] + vo[:, None]
    raw = proj / "build" / "mix.f32"
    mix.astype(np.float32).tofile(raw)
    run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(sr), "-ac", "2", "-i", str(raw),
         "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000", "-c:a", "pcm_s16le", str(out)])


def main():
    proj = Path(sys.argv[1])
    cfg = json.loads((proj / "clips.json").read_text(encoding="utf-8"))
    st = json.loads((proj / "style.json").read_text(encoding="utf-8"))
    wj = json.loads((proj / "build" / "words.json").read_text(encoding="utf-8"))
    words, quotes = wj["words"], wj.get("quotes", [])
    if "--still" in sys.argv:
        ts = [float(x) for x in sys.argv[sys.argv.index("--still") + 1:]]
        overlay_pass(proj, cfg, st, words, None, stills=ts, quotes=quotes)
        return
    if "--skip-base" not in sys.argv:
        build_base(proj, cfg, st)
    vid = proj / "build" / "video.mp4"
    overlay_pass(proj, cfg, st, words, vid, quotes=quotes)
    aud = proj / "build" / "mix.wav"
    audio(proj, cfg, st, aud, quotes)
    run(["ffmpeg", "-v", "error", "-y", "-i", str(vid), "-i", str(aud), "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
         "-shortest", "-movflags", "+faststart", str(proj / "real_short.mp4")])
    print(proj / "real_short.mp4")


if __name__ == "__main__":
    main()
