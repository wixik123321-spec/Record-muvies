#!/usr/bin/env python3
"""Сборка лонга 1920x1080 из script.json: озвучка (build/voice/*.wav) + фрагменты фильмов 4:3 + музыка.

    python3 -I render_long.py PROJECT_DIR [stage...]
stages: align (слова озвучки через faster-whisper) · plan (таймлайн, chapters.json, srt, кадры) ·
        sheet (контактный лист кадров) · clips · audio · final · all (по умолчанию)

script.json: items — narr (text с '|' на сменах кадра, shots[i] = [фильм, секунда]), quote (оригинальный звук
t0..t1 + ru-субтитры на экране), gap (dur, overlay title/endscreen). style.json — папки, паузы, музыка, громкость.
Фильм 4:3 по центру (1440x1080), по бокам — размытый тот же кадр."""
import hashlib, json, os, re, subprocess, sys
from difflib import SequenceMatcher
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

P = os.path.abspath(sys.argv[1]); B = f"{P}/build"
STAGES = sys.argv[2:] or ["all"]
S = json.load(open(f"{P}/script.json", encoding="utf-8"))
ST = json.load(open(f"{P}/style.json", encoding="utf-8"))
FILMS = ST["films_dir"]; SR = 48000; FPS = 30
W, H = 1920, 1080
FONT = "/usr/share/fonts/opentype/inter/"
def font(name, size): return ImageFont.truetype(FONT + name, size)
SERIF_I = "/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf"
for d in ("align", "clips", "ov", "aud"): os.makedirs(f"{B}/{d}", exist_ok=True)

def run(cmd, **kw): return subprocess.run(cmd, check=True, **kw)
UA = "WhatIfLabBot/1.0 (educational video research)"
def film(src):
    """Путь к источнику: файл FILMS/src.mp4 или прямая ссылка из style.json (src_url) — тогда ffmpeg читает по HTTP с поиском."""
    return ST.get("src_url", {}).get(src) or f"{FILMS}/{src}.mp4"
def inp(src):
    f = film(src)
    return (["-user_agent", UA] if f.startswith("http") else []) + ["-i", f]
def dur_of(f): return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f],
                                           capture_output=True, text=True).stdout)
def load(f, sr=SR, ch=1, ss=None, t=None, af=None):
    cmd = ["ffmpeg", "-v", "error"] + (["-ss", str(ss)] if ss is not None else []) + \
          (["-user_agent", "WhatIfLabBot/1.0 (educational video research)"] if f.startswith("http") else []) + ["-i", f] + (["-t", str(t)] if t else [])
    cmd += (["-af", af] if af else []) + ["-ac", str(ch), "-ar", str(sr), "-f", "f32le", "-"]
    x = np.frombuffer(run(cmd, capture_output=True).stdout, np.float32)
    return x.reshape(-1, ch) if ch > 1 else x
def save(f, x, sr=SR):
    ch = 1 if x.ndim == 1 else x.shape[1]
    run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ac", str(ch), "-ar", str(sr), "-i", "-", f], input=x.astype(np.float32).tobytes())
def lufs(x, sr=SR):
    """Интегральная громкость через ebur128 ffmpeg."""
    ch = 1 if x.ndim == 1 else x.shape[1]
    r = subprocess.run(["ffmpeg", "-hide_banner", "-f", "f32le", "-ac", str(ch), "-ar", str(sr), "-i", "-", "-af", "ebur128", "-f", "null", "-"],
                       input=x.astype(np.float32).tobytes(), capture_output=True).stderr.decode()
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", r)[-1])

narr = [it for it in S["items"] if it["kind"] == "narr"]
def words_of(text):
    return re.findall(r"[\w]+(?:-[\w]+)*", text.replace("|", " "))
def norm(w): return re.sub(r"[^\w]", "", w.lower().replace("ё", "е"))

# ---------- align ----------
def stage_align():
    from faster_whisper import WhisperModel
    m = None
    for it in narr:
        out = f"{B}/align/{it['id']}.json"; wav = f"{B}/voice/{it['id']}.wav"
        if os.path.exists(out) and os.path.getmtime(out) > os.path.getmtime(wav): continue
        m = m or WhisperModel("medium", device="cpu", compute_type="int8", cpu_threads=4)
        x = load(wav, 16000)
        segs, _ = m.transcribe(x, language="ru", beam_size=5, word_timestamps=True)
        ws = [[round(w.start, 3), round(w.end, 3), w.word.strip()] for s in segs for w in s.words]
        json.dump({"words": ws, "dur": len(x) / 16000}, open(out, "w", encoding="utf-8"), ensure_ascii=False)
        sw = [norm(w) for w in words_of(it["text"])]; aw = [norm(w[2]) for w in ws]
        sm = SequenceMatcher(None, sw, aw, autojunk=False)
        bad = [(sw[a:b], aw[c:d]) for t, a, b, c, d in sm.get_opcodes() if t != "equal"]
        print(it["id"], f"{len(x)/16000:.1f}s", "OK" if not bad else f"DIFF {bad}", flush=True)

def word_times(it):
    """Для каждого слова сценария — (start, end) по ASR; несовпавшие интерполируются."""
    a = json.load(open(f"{B}/align/{it['id']}.json", encoding="utf-8"))
    sw = words_of(it["text"]); ws = a["words"]
    sm = SequenceMatcher(None, [norm(w) for w in sw], [norm(w[2]) for w in ws], autojunk=False)
    t = [None] * len(sw)
    for blk in sm.get_matching_blocks():
        for k in range(blk.size): t[blk.a + k] = (ws[blk.b + k][0], ws[blk.b + k][1])
    # интерполяция пропусков
    known = [i for i, v in enumerate(t) if v]
    for i in range(len(sw)):
        if t[i]: continue
        p = max([k for k in known if k < i], default=None); n = min([k for k in known if k > i], default=None)
        t0 = t[p][1] if p is not None else 0.0; t1 = t[n][0] if n is not None else a["dur"]
        lo = p if p is not None else -1; hi = n if n is not None else len(sw)
        m, r = hi - lo - 1, i - lo - 1
        t[i] = (t0 + (t1 - t0) * r / m, t0 + (t1 - t0) * (r + 1) / m)
    return sw, t, a["dur"]

# ---------- plan ----------
def trim_bounds(wav):
    x = load(wav, SR); env = np.convolve(np.abs(x), np.ones(480) / 480, "same")
    idx = np.where(env > 10 ** (-42 / 20))[0]
    a = max(0, idx[0] / SR - 0.06); b = min(len(x) / SR, idx[-1] / SR + 0.12)
    return a, b

def stage_plan():
    films_dur = {}
    def fdur(src):
        if src not in films_dur: films_dur[src] = dur_of(film(src))
        return films_dur[src]
    items = S["items"]; t = 0.0; item_t = {}; shots = []; voice = []; quotes = []; overlays = []; chapters = []; subs = []
    for k, it in enumerate(items):
        nxt = items[k + 1] if k + 1 < len(items) else None
        ch = it.get("chapter")
        start = t; item_t[it["id"]] = round(start, 3)
        if ch is not None:
            if ch["n"] >= 1: t += ST["preroll"]
            chapters.append({"n": ch["n"], "title": ch["title"], "t": 0.0 if ch["n"] == 0 else round(start, 2), **({"film": ch["film"], "film_ru": ch["film_ru"], "year": ch["year"]} if "film" in ch else {})})
            if ch["n"] >= 1 and "film" in ch: overlays.append({"kind": "chapter", "ch": ch, "t0": start + 0.15, "t1": start + 0.15 + 5.0})
            elif ch["n"] >= 1: overlays.append({"kind": "chapter", "ch": ch, "t0": start + 0.15, "t1": start + 0.15 + 3.6})
        if it["kind"] == "narr":
            wav = f"{B}/voice/{it['id']}.wav"; a, b = trim_bounds(wav)
            sw, wt, _ = word_times(it)
            pause = ST["pause"]
            if nxt and nxt["kind"] == "quote": pause = ST["pause_before_quote"]
            if nxt and nxt.get("chapter"): pause = ST["pause_chapter_end"]
            vs = t; ve = t + (b - a)
            voice.append({"id": it["id"], "t": vs, "a": a, "b": b})
            # смены кадра: номер слова перед каждым '|'
            segs = it["text"].split("|"); cuts = [start]; wi = 0
            for sg in segs[:-1]:
                wi += len(words_of(sg)); cuts.append(vs + wt[wi][0] - a - 0.12)
            end = ve + pause
            for j, (src, st0, *rest) in enumerate(it["shots"]):
                c0 = cuts[j]; c1 = cuts[j + 1] if j + 1 < len(cuts) else end
                shots.append({"src": src, "t": st0, "start": c0, "dur": c1 - c0, "item": it["id"], **({"sp": rest[0]} if rest else {})})
            # субтитры: предложения → куски ≤ 84 символов
            plain = re.sub(r"\s*\|\s*", " ", it["text"]).strip()
            for sent in re.findall(r"[^.!?…]+[.!?…]*[»]?", plain):
                sent = sent.strip()
                if not sent: continue
                parts = split_sub(sent)
                for p in parts:
                    n = len(words_of(p))
                    if n == 0: continue
                    i0 = sum(len(words_of(q)) for q in subs_before(plain, p, subs, it["id"]))
                    s0 = vs + wt[i0][0] - a; s1 = vs + wt[i0 + n - 1][1] - a
                    subs.append({"item": it["id"], "text": p, "t0": s0, "t1": s1})
            t = end
        elif it["kind"] == "quote":
            d = it["t1"] - it["t0"]
            # vt: другой момент фильма для картинки (голос диктора за кадром — синхрон губ не нужен)
            shots.append({"src": it["src"], "t": it.get("vt", it["t0"]), "start": start, "dur": (t - start) + d + ST["pause_after_quote"], "item": it["id"]})
            qs = t
            quotes.append({"id": it["id"], "src": it["src"], "t": qs, "ss": it["t0"], "dur": d})
            overlays.append({"kind": "quote", "text": it["ru"], "year": ST.get("years", {}).get(it["src"]), "label": it.get("label"), "t0": qs, "t1": qs + d + 0.25, "first": k == 0})
            t = qs + d + ST["pause_after_quote"]
        elif it["kind"] == "gap":
            n = len(it["shots"]); d = it["dur"]
            for j, (src, st0, *rest) in enumerate(it["shots"]):
                shots.append({"src": src, "t": st0, "start": start + (t - start + d) * j / n if j else start,
                              "dur": (t - start + d) / n, "item": it["id"]})
            overlays.append({"kind": it["overlay"], "t0": t, "t1": t + d})
            t += d
    total = t
    # проверка источников и слишком коротких кадров
    for s in shots:
        s["dur"] = round(s["dur"], 3); s["start"] = round(s["start"], 3)
        lim = fdur(s["src"]) - 0.2
        if s["t"] + s["dur"] * s.get("sp", 1) > lim:
            print("WARN shot past film end, shifting", s); s["t"] = max(0, lim - s["dur"])
        if s["dur"] < 0.9 and not s["item"].startswith("q"): print("WARN short shot", s["item"], s["src"], s["t"], round(s["dur"], 2))
    # склейка: следующий кадр того же фильма, продолжающий предыдущий — объединяем в один
    merged = []
    for s in shots:
        if merged and merged[-1]["src"] == s["src"] and "sp" not in s and "sp" not in merged[-1] and abs(merged[-1]["t"] + merged[-1]["dur"] - s["t"]) < 0.05:
            merged[-1]["dur"] = round(merged[-1]["dur"] + s["dur"], 3); continue
        merged.append(dict(s))
    # границы в кадрах — без накопления ошибки округления
    for s in merged:
        f0 = round(s["start"] * FPS); f1 = round((s["start"] + s["dur"]) * FPS); s["nf"] = max(1, f1 - f0)
    plan = {"total": round(total, 3), "item_t": item_t, "shots": merged, "voice": voice, "quotes": quotes, "overlays": overlays, "chapters": chapters}
    json.dump(plan, open(f"{B}/plan.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    write_srt(subs, f"{P}/subtitles_ru.srt")
    json.dump(chapters, open(f"{P}/chapters.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"total {total:.1f}s = {int(total // 60)}:{total % 60:04.1f}; shots {len(merged)}; subs {len(subs)}")
    for c in chapters: print(f"  {fmt_tc(c['t'])} {c['title']}")

def subs_before(plain, p, subs, iid):
    """Куски субтитров этого же абзаца, уже добавленные до p (для индекса первого слова)."""
    return [s["text"] for s in subs if s["item"] == iid]

def split_sub(sent, lim=84):
    if len(sent) <= lim: return [sent]
    # режем по запятой/тире/двоеточию ближе к середине
    best = None
    for m in re.finditer(r"[,:;—]\s", sent):
        cut = m.end(); score = abs(cut - len(sent) / 2)
        if 12 < cut < len(sent) - 8 and (best is None or score < best[0]): best = (score, cut)
    if not best:
        sp = [m.start() for m in re.finditer(" ", sent)]; c = min(sp, key=lambda i: abs(i - len(sent) / 2)); best = (0, c + 1)
    a, b = sent[:best[1]].strip(), sent[best[1]:].strip()
    return split_sub(a, lim) + split_sub(b, lim)

def wrap2(text, maxc=42):
    """Две строки: разрыв ближе к середине, лучше после запятой/тире, не после предлога/союза."""
    if len(text) <= maxc: return text
    def score(i):
        prev = text[:i].split(" ")[-1]
        sc = abs(i - len(text) / 2)
        if len(prev) <= 2 and prev.isalpha(): sc += 14
        if prev.endswith((",", ":", ";")): sc -= 7
        if text[i + 1:i + 2] == "—": sc += 10
        return sc
    c = min((m.start() for m in re.finditer(" ", text)), key=score)
    return text[:c] + "\n" + text[c + 1:]

def fmt_t(x):
    ms = int(round(x * 1000)); h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"
def fmt_tc(x): x = int(x); return f"{x // 60}:{x % 60:02d}"

def write_srt(subs, path):
    out = []
    for i, s in enumerate(subs):
        t1 = s["t1"] + 0.25
        if i + 1 < len(subs): t1 = min(t1, subs[i + 1]["t0"] - 0.04)
        t0 = max(0.0, s["t0"])
        out.append(f"{i + 1}\n{fmt_t(t0)} --> {fmt_t(max(t1, t0 + 0.8))}\n{wrap2(s['text'])}\n")
    open(path, "w", encoding="utf-8").write("\n".join(out))

# ---------- overlays (PNG) ----------
def text_w(d, txt, f): return d.textlength(txt, font=f)
def wrap_px(d, txt, f, maxw):
    lines = []; cur = ""
    for part in txt.split("\n"):
        cur = ""
        for w in part.split(" "):
            t2 = (cur + " " + w).strip()
            if text_w(d, t2, f) <= maxw: cur = t2
            else: lines.append(cur); cur = w
        lines.append(cur)
    return lines

def ov_quote(o, path):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    f = font("Inter-SemiBold.otf", 46)
    lines = wrap_px(d, o["text"], f, 1240)
    lh = 60; bh = lh * len(lines) + 34; y0 = H - 70 - bh
    bw = max(text_w(d, l, f) for l in lines) + 64
    d.rounded_rectangle([W / 2 - bw / 2, y0, W / 2 + bw / 2, y0 + bh], 18, fill=(10, 10, 12, 175))
    for i, l in enumerate(lines):
        d.text((W / 2, y0 + 17 + i * lh + lh / 2), l, font=f, fill=(255, 255, 255, 255), anchor="mm")
    lab = o.get("label") or (f"учебный фильм, {o['year']}" if o.get("first") else f"оригинальный звук · {o['year']}")
    fl = font("Inter-Bold.otf", 26); lw = text_w(d, lab.upper(), fl) + 36
    d.rounded_rectangle([270, 34, 270 + lw, 82], 24, fill=(242, 196, 64, 235))
    d.text((270 + lw / 2, 58), lab.upper(), font=fl, fill=(25, 20, 10, 255), anchor="mm")
    im.save(path)

def ov_chapter(o, path):
    ch = o["ch"]; im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    grad = Image.new("L", (1, 380)); grad.putdata([int(215 * (i / 379) ** 1.4) for i in range(380)])
    im.paste(Image.new("RGBA", (W, 380), (8, 8, 10, 255)), (0, H - 380), grad.resize((W, 380)))
    d = ImageDraw.Draw(im); x = 120
    if ch["n"] <= 9:
        fl = font("Inter-Bold.otf", 30); lab = f"{ST.get('chapter_word', 'ГЛАВА')} {ch['n']}"; lw = text_w(d, lab, fl) + 34
        d.rounded_rectangle([x, H - 300, x + lw, H - 254], 23, fill=(242, 196, 64, 240))
        d.text((x + lw / 2, H - 277), lab, font=fl, fill=(25, 20, 10, 255), anchor="mm")
    ft = font("InterDisplay-Black.otf", 84)
    d.text((x - 3, H - 160), ch["title"], font=ft, fill=(0, 0, 0, 120), anchor="ls")
    d.text((x, H - 164), ch["title"], font=ft, fill=(255, 255, 255, 255), anchor="ls")
    if "sub" in ch:
        fs = ImageFont.truetype(SERIF_I, 38)
        d.text((x + 2, H - 96), ch["sub"], font=fs, fill=(235, 228, 210, 255), anchor="ls")
    if "film" in ch:
        fs = ImageFont.truetype(SERIF_I, 36)
        d.text((x + 2, H - 96), f"«{ch['film_ru']}» · {ch['film']}, {ch['year']}", font=fs, fill=(235, 228, 210, 255), anchor="ls")
    im.save(path)

def ov_title(o, path):
    if "title_ov" in ST: return ov_title_cfg(ST["title_ov"], path)
    im = Image.new("RGBA", (W, H), (0, 0, 0, 120)); d = ImageDraw.Draw(im)
    f1 = font("Inter-Bold.otf", 34); f2 = font("InterDisplay-Black.otf", 150); f3 = ImageFont.truetype(SERIF_I, 44)
    d.text((W / 2, 360), "ЧТО ЕСЛИ ЛАБ ПРЕДСТАВЛЯЕТ", font=f1, fill=(242, 196, 64, 255), anchor="mm")
    for dy, col in ((6, (0, 0, 0, 150)), (0, (255, 255, 255, 255))):
        d.text((W / 2 + dy, 520 + dy), "КАК В 50-Х", font=f2, fill=col, anchor="mm")
        d.text((W / 2 + dy, 670 + dy), "УЧИЛИ ЖИТЬ", font=f2, fill=col, anchor="mm")
    d.text((W / 2, 800), "по настоящим учебным фильмам 1947–1957", font=f3, fill=(235, 228, 210, 255), anchor="mm")
    im.save(path)

def ov_title_cfg(c, path):
    """Заставка из style.json: {"kicker": "...", "lines": ["...", "..."], "sub": "..."}."""
    im = Image.new("RGBA", (W, H), (0, 0, 0, 120)); d = ImageDraw.Draw(im)
    f1 = font("Inter-Bold.otf", 34); f3 = ImageFont.truetype(SERIF_I, 44)
    size = 150
    while size > 70 and max(text_w(d, l, font("InterDisplay-Black.otf", size)) for l in c["lines"]) > W - 160: size -= 6
    f2 = font("InterDisplay-Black.otf", size); lh = int(size * 1.0); y0 = 540 - lh * (len(c["lines"]) - 1) / 2
    d.text((W / 2, y0 - lh / 2 - 90), c.get("kicker", ""), font=f1, fill=(242, 196, 64, 255), anchor="mm")
    for i, l in enumerate(c["lines"]):
        col = (242, 196, 64, 255) if i in c.get("hl", []) else (255, 255, 255, 255)
        for dy, cc in ((6, (0, 0, 0, 150)), (0, col)):
            d.text((W / 2 + dy, y0 + i * lh + dy), l, font=f2, fill=cc, anchor="mm")
    if c.get("sub"):
        d.text((W / 2, y0 + (len(c["lines"]) - 1) * lh + lh / 2 + 70), c["sub"], font=f3, fill=(235, 228, 210, 255), anchor="mm")
    im.save(path)

def ov_endscreen(o, path):
    if "end_ov" in ST:
        c = ST["end_ov"]; im = Image.new("RGBA", (W, H), (6, 6, 8, 165)); d = ImageDraw.Draw(im)
        d.text((W / 2, 150), c["h"], font=font("InterDisplay-Black.otf", 88), fill=(255, 255, 255, 255), anchor="mm")
        d.text((W / 2, 245), c["sub"], font=font("Inter-Medium.otf", 40), fill=(242, 196, 64, 255), anchor="mm")
        return im.save(path)
    im = Image.new("RGBA", (W, H), (6, 6, 8, 165)); d = ImageDraw.Draw(im)
    d.text((W / 2, 150), "Спасибо за просмотр!", font=font("InterDisplay-Black.otf", 88), fill=(255, 255, 255, 255), anchor="mm")
    d.text((W / 2, 245), "Какой совет из 50-х понравился вам? Пишите в комментариях", font=font("Inter-Medium.otf", 40),
           fill=(242, 196, 64, 255), anchor="mm")
    im.save(path)

def make_overlays(plan):
    for i, o in enumerate(plan["overlays"]):
        path = f"{B}/ov/{i:02d}_{o['kind']}.png"; o["png"] = path
        {"quote": ov_quote, "chapter": ov_chapter, "title": ov_title, "endscreen": ov_endscreen}[o["kind"]](o, path)

# ---------- clips ----------
VF = ("fps=30,hqdn3d=1.5:1.2:4:3,split[a][b];"
      "[a]scale=1440:1080:flags=lanczos,unsharp=5:5:0.45:5:5:0,setsar=1[fg];"
      "[b]scale=480:360,crop=480:270,boxblur=10:2,scale=1920:1080:flags=bicubic,eq=brightness=-0.10:saturation=0.75,setsar=1[bg];"
      "[bg][fg]overlay=240:0,format=yuv420p")
def vf_for(src):
    """Фильтр кадра: 4:3 (по умолчанию 1440 px по центру на размытом фоне) или широкий источник (fgw >= 1920)."""
    pre = ST.get("pre", {}).get(src, "")
    return pre + vf_base(src)
def vf_base(src):
    fgw = ST.get("fgw", {}).get(src, 1440)
    if fgw >= 1920:
        return "fps=30,hqdn3d=1.2:1:3:2,scale=1920:1080:flags=lanczos,unsharp=5:5:0.35:5:5:0,setsar=1,format=yuv420p"
    if fgw == 1440: return VF
    x = (1920 - fgw) // 2
    return VF.replace("scale=1440:1080", f"scale={fgw}:1080").replace("overlay=240:0", f"overlay={x}:0")
def clip_path(s):
    k = hashlib.sha1(f"{s['src']}|{s['t']:.3f}|{s['nf']}|{vf_for(s['src'])}{'|sp%s' % s['sp'] if 'sp' in s else ''}".encode()).hexdigest()[:12]
    return f"{B}/clips/{k}.mp4"
def stage_clips():
    plan = json.load(open(f"{B}/plan.json", encoding="utf-8"))
    from concurrent.futures import ThreadPoolExecutor
    def one(s):
        out = clip_path(s)
        if os.path.exists(out): return
        nf = s["nf"]
        sp = s.get("sp", 1)  # sp < 1 — замедление (кадр короче, чем нужно по озвучке)
        run(["ffmpeg", "-v", "error", "-y", "-ss", f"{s['t']:.3f}", *inp(s['src']), "-t", f"{s['dur'] + 0.5:.3f}",
             "-an", "-filter_complex", f"[0:v]{'' if sp == 1 else f'setpts=PTS/{sp},'}{vf_for(s['src'])}", "-frames:v", str(nf), "-c:v", "libx264", "-preset", "veryfast", "-crf", str(ST.get("clip_crf", 15)),
             "-threads", "2", out + ".tmp.mp4"]); os.replace(out + ".tmp.mp4", out)
    with ThreadPoolExecutor(2) as ex: list(ex.map(one, plan["shots"]))
    # кадры по числу кадров: накопленная ошибка округления компенсируется
    lst = f"{B}/clips.txt"
    with open(lst, "w") as fh:
        for s in plan["shots"]: fh.write(f"file '{clip_path(s)}'\n")
    run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", f"{B}/base.mp4"])
    print("base", round(dur_of(f"{B}/base.mp4"), 2), "plan", plan["total"])

# ---------- audio ----------
def place(buf, x, i, mark=None, val=None):
    """Прибавить x в buf с позиции i (с обрезкой по краям); mark[...] = val на том же отрезке."""
    if i < 0: x = x[-i:]; i = 0
    x = x[:len(buf) - i]; buf[i:i + len(x)] += x
    if mark is not None: mark[i:i + len(x)] = np.maximum(mark[i:i + len(x)], val)

def stage_audio():
    plan = json.load(open(f"{B}/plan.json", encoding="utf-8")); N = int((plan["total"] + 0.5) * SR)
    vo = np.zeros(N, np.float32); act = np.zeros(N, np.float32)  # 1 = речь, 2 = цитата
    for v in plan["voice"]:
        x = load(f"{B}/voice/{v['id']}.wav", SR)[int(v["a"] * SR):int(v["b"] * SR)]
        x = x * 10 ** ((ST["voice_lufs"] - lufs(x)) / 20)
        fade = int(0.02 * SR); x[:fade] *= np.linspace(0, 1, fade); x[-fade:] *= np.linspace(1, 0, fade)
        place(vo, x, int(v["t"] * SR), act, 1)
    for q in plan["quotes"]:
        x = load(ST.get("audio_src", {}).get(q["src"]) or film(q["src"]), SR, ss=q["ss"] - 0.05, t=q["dur"] + 0.1,
                 af="highpass=f=90,lowpass=f=8000,afftdn=nf=-30")
        x = x * 10 ** ((ST["quote_lufs"] - lufs(x)) / 20)
        fade = int(0.06 * SR); x[:fade] *= np.linspace(0, 1, fade); x[-fade:] *= np.linspace(1, 0, fade)
        place(vo, x, int((q["t"] - 0.05) * SR), act, 2)
    # музыка по главам
    mus = np.zeros((N, 2), np.float32)
    secs = sorted(((plan["item_t"][m["from"]], m) for m in ST["music"]), key=lambda z: z[0])
    for j, (t0, m) in enumerate(secs):
        t1 = secs[j + 1][0] if j + 1 < len(secs) else plan["total"]
        fi, fo = 1.0, 1.3
        a = max(0, t0 - 0.2); b = min(plan["total"] + 0.5, t1 + fo)
        # подложка: выравниваем динамику классики (тихие места не проваливаются)
        x = load(f"{ST['music_dir']}/{m['track']}", SR, ch=2, ss=m["offset"], t=b - a,
                 af="dynaudnorm=f=500:g=31:p=0.7:m=8:s=12")
        if len(x) < (b - a) * SR - SR: print("WARN music too short", m["track"], len(x) / SR, b - a)
        x = x * 10 ** ((ST["music_lufs"] - lufs(x)) / 20)
        n = len(x); env = np.ones(n, np.float32)
        k = int(fi * SR); env[:k] = np.linspace(0, 1, k) ** 2
        k = int(fo * SR); env[-k:] = np.minimum(env[-k:], np.linspace(1, 0, k) ** 2)
        place(mus, x * env[:, None], int(a * SR))
    # дакинг по активности голоса (атака 0.15 с, отпускание 0.6 с)
    target = np.where(act == 2, ST["duck_quote_db"], np.where(act == 1, ST["duck_narr_db"], 0)).astype(np.float32)
    hop = 480; tg = target[::hop]; g = np.zeros_like(tg); cur = 0.0
    for i, v in enumerate(tg):
        coef = 0.3 if v < cur else 0.015
        cur += (v - cur) * coef; g[i] = cur
    gain = 10 ** (np.repeat(g, hop)[:N] / 20)
    # смотрим на будущее: начинаем приглушать за 0.2 с до речи
    sh = int(0.2 * SR); gain = np.minimum(gain, np.concatenate([gain[sh:], np.ones(sh, np.float32)]))
    mix = mus * gain[:, None] + vo[:, None]
    save(f"{B}/aud/mix_raw.wav", mix)
    # финальная громкость: двухпроходный loudnorm
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", f"{B}/aud/mix_raw.wav", "-af",
                        f"loudnorm=I={ST['final_lufs']}:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr
    js = json.loads(r[r.rindex("{"):r.rindex("}") + 1])
    run(["ffmpeg", "-v", "error", "-y", "-i", f"{B}/aud/mix_raw.wav", "-af",
         f"loudnorm=I={ST['final_lufs']}:TP=-1.5:LRA=11:measured_I={js['input_i']}:measured_TP={js['input_tp']}:"
         f"measured_LRA={js['input_lra']}:measured_thresh={js['input_thresh']}:offset={js['target_offset']}:linear=true,aresample=48000",
         "-ar", "48000", f"{B}/aud/mix.wav"])
    print("audio done; input I", js["input_i"])

# ---------- final ----------
def stage_final():
    plan = json.load(open(f"{B}/plan.json", encoding="utf-8")); make_overlays(plan)
    ins = ["-i", f"{B}/base.mp4", "-i", f"{B}/aud/mix.wav"]; fc = []; last = "0:v"
    for i, o in enumerate(plan["overlays"]):
        d = o["t1"] - o["t0"]
        ins += ["-loop", "1", "-framerate", "30", "-t", f"{d:.3f}", "-i", o["png"]]
        fd = 0.35 if o["kind"] != "quote" else 0.18
        fc.append(f"[{i + 2}:v]format=rgba,fade=t=in:st=0:d={fd}:alpha=1,fade=t=out:st={d - fd:.3f}:d={fd}:alpha=1,"
                  f"setpts=PTS+{o['t0']:.3f}/TB[o{i}]")
        fc.append(f"[{last}][o{i}]overlay=0:0:eof_action=pass:enable='between(t,{o['t0']:.3f},{o['t1']:.3f})'[v{i}]"); last = f"v{i}"
    fc.append(f"[{last}]format=yuv420p[vout]")
    open(f"{B}/final_fc.txt", "w").write(";\n".join(fc))
    out = f"{B}/video_1080p_HQ.mp4"
    run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex_script", f"{B}/final_fc.txt", "-map", "[vout]", "-map", "1:a",
         "-c:v", "libx264", "-preset", "slow", "-crf", "21", "-maxrate", ST.get("hq_maxrate", "2200k"), "-bufsize", ST.get("hq_bufsize", "4400k"), "-profile:v", "high",
         "-pix_fmt", "yuv420p", "-r", "30", "-g", "60", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", out])
    lite = f"{B}/video_1080p_lite.mp4"
    run(["ffmpeg", "-v", "error", "-y", "-i", out, "-c:v", "libx264", "-preset", "slow", "-crf", "25", "-maxrate", "1500k",
         "-bufsize", "3000k", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", lite])
    for f in (out, lite): print(f, round(os.path.getsize(f) / 1e6, 1), "MB", round(dur_of(f), 2), "s")

def stage_sheet():
    """Первый кадр каждого кадра плана с подписью — проверить, что выбраны нужные моменты."""
    plan = json.load(open(f"{B}/plan.json", encoding="utf-8")); th = []
    for s in plan["shots"]:
        raw = run(["ffmpeg", "-v", "error", "-ss", f"{s['t'] + min(0.4, s['dur'] / 2):.2f}", *inp(s['src']), "-frames:v", "1",
                   "-vf", "scale=240:180", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
        im = Image.frombytes("RGB", (240, 180), raw); d = ImageDraw.Draw(im)
        d.rectangle([0, 0, 240, 22], fill=(0, 0, 0)); d.text((3, 3), f"{s['item']} {s['src'][:8]}@{s['t']:.0f} {s['dur']:.1f}s",
                                                              font=font("Inter-Medium.otf", 14), fill=(255, 230, 80))
        th.append(im)
    cols = 8; rows = (len(th) + cols - 1) // cols
    for part in range(0, rows, 9):
        sheet = Image.new("RGB", (cols * 240, min(9, rows - part) * 180))
        for i, im in enumerate(th[part * cols:(part + 9) * cols]): sheet.paste(im, ((i % cols) * 240, (i // cols) * 180))
        sheet.save(f"{B}/shots_{part // 9}.jpg", quality=80)
    print("sheets", (rows + 8) // 9)

for st in (["align", "plan", "clips", "audio", "final"] if STAGES == ["all"] else STAGES):
    {"align": stage_align, "plan": stage_plan, "sheet": stage_sheet, "clips": stage_clips, "audio": stage_audio, "final": stage_final}[st]()
