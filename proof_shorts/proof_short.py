"""Shorts «факт + видеодоказ»: сверху карточка-пост (аватар, имя, текст факта с выделенными словами),
под ней настоящее видео-доказательство с оригинальным звуком, русскими субтитрами, красной стрелкой
и замедленным повтором; фон — размытое это же видео. Пока зритель читает текст, ролик идёт и
зацикливается, поэтому финал склеен без затемнения.

python3 proof_short.py ПАПКА            → ПАПКА/short_final.mp4 (+ build/)
python3 proof_short.py ПАПКА --stills   → кадры для проверки в build/still_*.jpg
python3 proof_short.py ПАПКА --cover T  → ПАПКА/preview_1080x1920.png (кадр на секунде T)

ПАПКА/config.py:
  CLIP = "src/video.webm"                       видео-источник (PD / CC0 / CC BY)
  CROP = (x, y, w, h)                           кадрирование источника (соотношение = VIDEO_AR)
  SEGMENTS = [(начало, конец, скорость, (x, y, w, h) | None, "ПЛАШКА" | None), ...]  в секундах источника
  TEXT = "текст, [[выделенные слова]] жёлтым"   эмодзи можно
  CAPTION = "подпись под видео"
  SUBS = [(начало, конец, "перевод реплики"), ...]  в секундах источника, только для сегментов со скоростью 1
  REPLAY_SUBS = [(номер_сегмента, "подпись"), ...]
  ARROWS = [(сегмент, начало, конец, (x_остриё, y_остриё), (x_хвост, y_хвост)), ...]  время и точки — в источнике
  MOOD, MUSIC_DB                                фоновая музыка (своя, синтез) и её уровень под речью
  MUSIC_FILE = "src/phonk.wav"                  необязательно: свой трек вместо MOOD (зацикливается; phonk.py — фонк-бит)
  AMBIENT = {сегмент: (гул, каменный дождь[, ветер, скрип металла])}  необязательно: звук для немого видео (0..1)
  HITS = [(сегмент, время источника, "boom" | "splash")]  необязательно: удары в нужные моменты
  NAME, HANDLE, AVATAR                          шапка поста
  STYLE = "card" | "know"                        "know": чёрный экран, зелёный заголовок «ЗНАЛИ ЛИ ВЫ?»,
                                                 видео на всю ширину до низа кадра, водяной знак @HANDLE
  HEADLINE = "ЗНАЛИ ЛИ ВЫ?"                      заголовок для STYLE="know"
  STYLE = "legend"                               белая плашка с текстом (первая строка HEADLINE — красная),
                                                 короткое видео ниже, водяной знак @HANDLE внизу видео
  LABEL_BG = {"ПОСЛЕ": (30, 160, 70)}            необязательно: цвет плашек сегментов
  TAGS = [(сегмент, "ТЕКСТ", (r, g, b), [(время источника, x, y), ...])]  необязательно: подпись-мем справа
                                                 от движущегося предмета (координаты — трек в источнике)
  WATERMARK = "top-right"                        необязательно: водяной знак вверху справа (по умолчанию внизу)
"""
from __future__ import annotations

import importlib.util
import json
import re
import subprocess
import sys
import wave
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "ai_shorts_ru"))

W, H, FPS = 1080, 1920, 30
FONT = "/usr/share/fonts/opentype/inter/"
EMOJI_FONT = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"
YEL = (255, 214, 40)
RED = (235, 35, 45)
EMOJI_RE = re.compile("[\U0001F300-\U0001FAFF☀-➿⭐✅‼⁉]️?")


def F(name, size):
    return ImageFont.truetype(FONT + name + ".otf", int(size))


def fit_box(box, ar):
    """Подрезать (x, y, w, h) по центру до соотношения ar = w / h."""
    x, y, w, h = box
    if w / h > ar:
        nw = int(round(h * ar))
        return (x + (w - nw) // 2, y, nw, h)
    nh = int(round(w / ar))
    return (x, y + (h - nh) // 2, w, nh)


# ---------- текст с выделением и эмодзи ----------

_emoji_cache: dict = {}


def emoji_img(ch: str, size: int) -> Image.Image:
    key = (ch, size)
    if key not in _emoji_cache:
        f = ImageFont.truetype(EMOJI_FONT, 109)
        im = Image.new("RGBA", (160, 160), (0, 0, 0, 0))
        ImageDraw.Draw(im).text((80, 80), ch, font=f, embedded_color=True, anchor="mm")
        bb = im.getbbox() or (0, 0, 160, 160)
        im = im.crop(bb)
        s = size / max(im.size)
        _emoji_cache[key] = im.resize((max(1, round(im.size[0] * s)), max(1, round(im.size[1] * s))), Image.LANCZOS)
    return _emoji_cache[key]


def tokens(text: str):
    """[(слово, выделено?)] — [[...]] выделяет, эмодзи — отдельные токены."""
    out = []
    for k, part in enumerate(re.split(r"\[\[|\]\]", text)):
        hi = k % 2 == 1
        glue = k > 0 and not hi and part[:1] not in ("", " ")   # «]].» — знак препинания без пробела
        for w in [x for x in re.split(r"[ \n\t]+", part) if x]:    # неразрывный пробел не делим
            pieces = [p for p in EMOJI_RE.split(w)]
            emos = EMOJI_RE.findall(w)
            for j, p in enumerate(pieces):
                if p:
                    out.append((p, hi, False, glue))
                    glue = False
                if j < len(emos):
                    out.append((emos[j], hi, True, False))
    return out


def rich_block(text, font, max_w, line_h, color=(255, 255, 255), hi=YEL, align="center"):
    """RGBA-картинка абзаца: перенос по словам, жёлтое выделение, цветные эмодзи."""
    toks = tokens(text)
    sp = font.getlength(" ")
    lines, cur, cw = [], [], 0.0
    for t in toks:
        tw = font.size * 1.05 if t[2] else font.getlength(t[0].replace("\u00a0", " "))
        if t[3] and cur:                                  # приклеить к предыдущему слову
            (pt, ptw) = cur[-1]
            cur[-1] = (((pt[0], pt[1], pt[2], False), ptw), (t, tw))
            cw += tw
            continue
        glue = sp if cur else 0
        if cur and cw + glue + tw > max_w:
            lines.append((cur, cw))
            cur, cw = [], 0.0
            glue = 0
        cur.append((t, tw))
        cw += glue + tw
    if cur:
        lines.append((cur, cw))
    img = Image.new("RGBA", (int(max_w), int(line_h * len(lines) + font.size * 0.4)), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    for i, (ln, lw) in enumerate(lines):
        x = (max_w - lw) / 2 if align == "center" else 0
        y = i * line_h
        for item in ln:
            parts = item if isinstance(item[0][0], tuple) else (item,)   # склеенные токены
            for (t, tw) in parts:
                word, h, emo, _g = t
                if emo:
                    e = emoji_img(word, int(font.size * 1.05))
                    img.alpha_composite(e, (int(x), int(y + font.size * 0.02)))
                else:
                    d.text((x, y), word.replace("\u00a0", " "), font=font, fill=hi if h else color)
                x += tw
            x += sp
    return img


# ---------- графика ----------

def pill(text, font, fg=(255, 255, 255), bg=RED, pad=(22, 10)):
    tw = font.getlength(text)
    im = Image.new("RGBA", (int(tw + pad[0] * 2), int(font.size * 1.25 + pad[1] * 2)), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, im.size[0] - 1, im.size[1] - 1), radius=im.size[1] // 2, fill=bg)
    d.text((im.size[0] / 2, im.size[1] / 2), text, font=font, fill=fg, anchor="mm")
    return im


def sub_img(text, font, max_w):
    """Субтитр: белый жирный с чёрной обводкой, до двух строк."""
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if cur and font.getlength(t) > max_w:
            lines.append(cur)
            cur = w
        else:
            cur = t
    lines.append(cur)
    lh = int(font.size * 1.22)
    im = Image.new("RGBA", (int(max_w + 40), lh * len(lines) + 30), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for i, ln in enumerate(lines):
        d.text((im.size[0] / 2, 15 + i * lh + lh / 2), ln, font=font, fill=(255, 255, 255), anchor="mm",
               stroke_width=7, stroke_fill=(0, 0, 0))
    return im


class Proof:
    def __init__(self, folder: Path):
        self.dir = folder
        spec = importlib.util.spec_from_file_location("cfg", folder / "config.py")
        c = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(c)
        self.c = c
        self.build = folder / "build"
        self.build.mkdir(exist_ok=True)
        self.style = getattr(c, "STYLE", "card")
        if self.style == "know":
            self.layout_know()
        elif self.style == "legend":
            self.layout_legend()
        else:
            self.vw = W - 2 * 30
            cx, cy, cw, ch = c.CROP
            self.vh = int(round(self.vw * ch / cw / 2) * 2)
            self.layout()

    # --- статичные слои ---
    def layout(self):
        c = self.c
        card_x, top = 30, 150
        static = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        # шапка
        av = Image.open(ROOT / c.AVATAR).convert("RGBA").resize((96, 96), Image.LANCZOS)
        m = Image.new("L", (96, 96), 0)
        ImageDraw.Draw(m).ellipse((0, 0, 95, 95), fill=255)
        av.putalpha(m)
        fn, fh = F("Inter-Bold", 38), F("Inter-Regular", 30)
        gw = 96 + 22 + max(fn.getlength(c.NAME), fh.getlength(c.HANDLE))
        gx = (W - gw) / 2
        hy = top + 34
        parts = [(av, (int(gx), hy))]
        d = ImageDraw.Draw(static)
        # текст
        body = rich_block(c.TEXT, F("Inter-Bold", 45), W - 2 * card_x - 50, 59)
        ty = hy + 96 + 26
        vy = ty + body.size[1] + 18
        cap = rich_block(c.CAPTION, F("Inter-SemiBold", 33), W - 2 * card_x - 70, 43,
                         color=(225, 225, 225)) if c.CAPTION else None
        cy = vy + self.vh + 22
        bottom = cy + (cap.size[1] + 14 if cap else 0)
        # карточка
        d.rounded_rectangle((card_x, top, W - card_x, bottom), radius=34, fill=(8, 8, 12, 205))
        for im, pos in parts:
            static.alpha_composite(im, pos)
        d.text((gx + 96 + 22, hy + 30), c.NAME, font=fn, fill=(255, 255, 255), anchor="lm")
        d.text((gx + 96 + 22, hy + 70), c.HANDLE, font=fh, fill=(150, 150, 158), anchor="lm")
        static.alpha_composite(body, ((W - body.size[0]) // 2, ty))
        if cap:
            static.alpha_composite(cap, ((W - cap.size[0]) // 2, cy))
        self.static = np.asarray(static).astype(np.float32)
        self.static_a = self.static[..., 3:4] / 255
        self.vx, self.vy = card_x, vy
        self.card_bottom = bottom
        print(f"карточка: верх {top}, видео {vy}–{vy + self.vh}, низ {bottom} (кадр {H})", flush=True)

    def layout_know(self):
        """Формат «ЗНАЛИ ЛИ ВЫ?»: чёрный фон, шапка канала, зелёный заголовок, текст, видео до низа."""
        c = self.c
        static = Image.new("RGBA", (W, H), (0, 0, 0, 255))
        d = ImageDraw.Draw(static)
        top = 118
        av_s = 118
        av = Image.open(ROOT / c.AVATAR).convert("RGBA").resize((av_s, av_s), Image.LANCZOS)
        m = Image.new("L", (av_s, av_s), 0)
        ImageDraw.Draw(m).ellipse((0, 0, av_s - 1, av_s - 1), fill=255)
        av.putalpha(m)
        fn, fh = F("Inter-Bold", 54), F("Inter-Regular", 38)
        gw = av_s + 24 + max(fn.getlength(c.NAME), fh.getlength(c.HANDLE))
        gx = (W - gw) / 2
        static.alpha_composite(av, (int(gx), top))
        d.text((gx + av_s + 24, top + 38), c.NAME, font=fn, fill=(255, 255, 255), anchor="lm")
        d.text((gx + av_s + 24, top + 88), c.HANDLE, font=fh, fill=(150, 150, 158), anchor="lm")
        hl = getattr(c, "HEADLINE", "ЗНАЛИ ЛИ ВЫ?")
        fhl = F("Inter-Black", 86)
        hy = top + av_s + 30
        d.text((W / 2, hy), hl, font=fhl, fill=(70, 220, 40), anchor="mt", stroke_width=4, stroke_fill=(6, 50, 4))
        body = rich_block(c.TEXT, F("Inter-Medium", 44), W - 70, 56)
        ty = hy + 86 + 30
        static.alpha_composite(body, ((W - body.size[0]) // 2, ty))
        vy = ty + body.size[1] + 22
        self.static = np.asarray(static).astype(np.float32)
        self.static_a = self.static[..., 3:4] / 255
        self.vw, self.vx, self.vy = W, 0, vy
        self.vh = (H - vy) // 2 * 2
        self.card_bottom = vy
        self.safe_bottom = 1560                      # ниже — подпись и кнопки YouTube Shorts
        print(f"«знали ли вы»: текст {ty}–{ty + body.size[1]}, видео {vy}–{vy + self.vh} ({self.vw}x{self.vh})",
              flush=True)

    def layout_legend(self):
        """Формат «история»: шапка канала на чёрном, белая плашка с текстом (красная первая фраза),
        под ней короткое видео; пока зритель читает длинный текст, ролик успевает прокрутиться несколько раз."""
        c = self.c
        static = Image.new("RGBA", (W, H), (0, 0, 0, 255))
        d = ImageDraw.Draw(static)
        av_s, top = 132, 44
        av = Image.open(ROOT / c.AVATAR).convert("RGBA").resize((av_s, av_s), Image.LANCZOS)
        m = Image.new("L", (av_s, av_s), 0)
        ImageDraw.Draw(m).ellipse((0, 0, av_s - 1, av_s - 1), fill=255)
        av.putalpha(m)
        fn = F("Inter-ExtraBoldItalic", 60)
        ring = 8
        gw = av_s + 2 * ring + 26 + fn.getlength(c.NAME)
        gx = int((W - gw) / 2)
        for k, col in enumerate([(120, 84, 20), (226, 182, 72), (250, 220, 130), (196, 148, 46)]):
            r = ring - k * 2
            d.ellipse((gx + ring - r - 1, top + ring - r - 1, gx + ring + av_s + r, top + ring + av_s + r), fill=col)
        static.alpha_composite(av, (gx + ring, top + ring))
        d.text((gx + av_s + 2 * ring + 26, top + ring + av_s / 2), c.NAME, font=fn, fill=(255, 255, 255), anchor="lm")
        box_top = top + av_s + 2 * ring + 34
        inner = W - 60
        head = rich_block(c.HEADLINE, F("Inter-SemiBold", 39), inner, 48, color=(205, 18, 30), hi=(205, 18, 30)) \
            if getattr(c, "HEADLINE", "") else None
        body = rich_block(c.TEXT, F("Inter-Medium", 36), inner, 45, color=(18, 18, 18), hi=(205, 18, 30))
        y = box_top + 24
        hy = y
        if head:
            y += head.size[1] - 8
        by = y
        box_bottom = by + body.size[1] + 14
        d.rectangle((0, box_top, W, box_bottom), fill=(255, 255, 255))
        if head:
            static.alpha_composite(head, ((W - head.size[0]) // 2, hy))
        static.alpha_composite(body, ((W - body.size[0]) // 2, by))
        vy = box_bottom + 36
        bottom = getattr(c, "VIDEO_BOTTOM", 1700)
        self.static = np.asarray(static).astype(np.float32)
        self.static_a = self.static[..., 3:4] / 255
        self.vw, self.vx, self.vy = W, 0, vy
        self.vh = (bottom - vy) // 2 * 2
        self.card_bottom = vy
        self.safe_bottom = 1600
        print(f"«история»: плашка {box_top}–{box_bottom}, видео {vy}–{vy + self.vh} ({self.vw}x{self.vh})", flush=True)

    # --- видео-сегменты ---
    def prepare(self):
        c = self.c
        cx, cy, cw, ch = c.CROP
        self.segs = []
        t_out = 0.0
        for k, (s0, s1, speed, box, label) in enumerate(c.SEGMENTS):
            out = self.build / f"vseg_{k}.mp4"
            x, y, w, h = crop = fit_box(box if box else (cx, cy, cw, ch), self.vw / self.vh)
            vf = f"crop={w}:{h}:{x}:{y},scale={self.vw}:{self.vh}:flags=lanczos,setsar=1"
            if speed != 1:
                vf += f",setpts=PTS/{speed},minterpolate=fps={FPS}:mi_mode=blend,unsharp=5:5:0.6"
            vf += f",fps={FPS}"
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{s0}", "-t", f"{s1 - s0}", "-i",
                            str(self.dir / c.CLIP), "-vf", vf, "-an", "-c:v", "libx264", "-crf", "14",
                            "-pix_fmt", "yuv420p", str(out)], check=True)
            n = int(round((s1 - s0) / speed * FPS))
            self.segs.append(dict(k=k, s0=s0, s1=s1, speed=speed, box=box, crop=crop, label=label, t0=t_out, n=n,
                                  file=out))
            t_out += n / FPS
        self.dur = t_out
        print(f"длительность: {self.dur:.2f} с", flush=True)

    def src_time(self, seg, i):
        return seg["s0"] + i / FPS * seg["speed"]

    def to_plate(self, seg, x, y):
        cx, cy, cw, ch = seg["crop"]
        return ((x - cx) / cw * self.vw, (y - cy) / ch * self.vh)

    # --- кадр ---
    def frame(self, vid: np.ndarray, seg, i) -> np.ndarray:
        c = self.c
        st = self.src_time(seg, i)
        if self.style in ("know", "legend"):
            canvas = self.static[..., :3].copy()
            canvas[self.vy:self.vy + self.vh, self.vx:self.vx + self.vw] = vid.astype(np.float32)
            return self.overlay(canvas, seg, st)
        small = cv2.resize(vid, (W // 10, int(W // 10 * self.vh / self.vw)), interpolation=cv2.INTER_AREA)
        sc = max(W / small.shape[1], H / small.shape[0])
        bg = cv2.resize(small, (int(small.shape[1] * sc) + 2, int(small.shape[0] * sc) + 2), interpolation=cv2.INTER_LINEAR)
        oy, ox = (bg.shape[0] - H) // 2, (bg.shape[1] - W) // 2
        bg = bg[oy:oy + H, ox:ox + W]
        bg = cv2.GaussianBlur(bg, (0, 0), 22).astype(np.float32) * 0.42
        canvas = bg * (1 - self.static_a) + self.static[..., :3] * self.static_a
        canvas[self.vy:self.vy + self.vh, self.vx:self.vx + self.vw] = vid.astype(np.float32)
        return self.overlay(canvas, seg, st)

    def overlay(self, canvas, seg, st):
        c = self.c
        img = Image.fromarray(np.clip(canvas, 0, 255).astype(np.uint8)).convert("RGBA")
        plate = Image.new("RGBA", (self.vw, self.vh), (0, 0, 0, 0))
        # стрелки
        for sk, a0, a1, head, tail in getattr(c, "ARROWS", []):
            if sk == seg["k"] and a0 <= st <= a1:
                hx, hy = self.to_plate(seg, *head)
                tx, ty = self.to_plate(seg, *tail)
                v = np.array([hx - tx, hy - ty])
                u = v / (np.linalg.norm(v) + 1e-6)
                b = (np.sin((st - a0) * 2 * np.pi * 1.6) * 0.5 + 0.5) * 16
                hx, hy, tx, ty = hx - u[0] * b, hy - u[1] * b, tx - u[0] * b, ty - u[1] * b
                k = self.vw / 1020
                draw_arrow(plate, (hx, hy), (tx, ty), 16 * k, 50 * k)
        know = self.style == "know"
        if know:                                     # водяной знак, как у оригинальных роликов формата
            wm = Image.new("RGBA", plate.size, (0, 0, 0, 0))
            ImageDraw.Draw(wm).text((30, 26), c.HANDLE, font=F("Inter-SemiBold", 36), fill=(255, 255, 255, 105))
            plate.alpha_composite(wm)
        elif self.style == "legend":                 # водяной знак внизу по центру
            wm = Image.new("RGBA", plate.size, (0, 0, 0, 0))
            wd = ImageDraw.Draw(wm)
            if getattr(c, "WATERMARK", "bottom") == "top-right":   # когда низ кадра занят важным
                wx, wy, an = self.vw - 28, 46, "rm"
            else:
                wx, wy, an = self.vw / 2, min(self.vh, self.safe_bottom - self.vy) - 52, "mm"
            wd.text((wx + 2, wy + 2), c.HANDLE, font=F("Inter-SemiBold", 40), fill=(0, 0, 0, 90), anchor=an)
            wd.text((wx, wy), c.HANDLE, font=F("Inter-SemiBold", 40), fill=(255, 255, 255, 175), anchor=an)
            plate.alpha_composite(wm)
        # мем-подписи, привязанные к предмету в кадре: плашка справа от точки + «носик» к ней
        for sk, text, bg, track in getattr(c, "TAGS", []):
            if sk != seg["k"]:
                continue
            tt, tx, ty = zip(*track)
            px, py = self.to_plate(seg, np.interp(st, tt, tx), np.interp(st, tt, ty))
            p = pill(text, F("Inter-Black", 34), bg=bg)
            x0, y0 = px + 46, py - p.size[1] / 2
            ImageDraw.Draw(plate).polygon([(px + 16, py), (x0 + 4, py - 15), (x0 + 4, py + 15)], fill=bg)
            plate.alpha_composite(p, (int(x0), int(round(y0))))
        # плашка сегмента
        if seg["label"]:
            p = pill(seg["label"], F("Inter-Black", 34), bg=getattr(c, "LABEL_BG", {}).get(seg["label"], RED))
            plate.alpha_composite(p, (self.vw - p.size[0] - 24, 22) if know else (24, 22))
        # субтитры
        sf = F("Inter-ExtraBold", 46 if self.style == "know" else 40)
        txt = None
        if seg["speed"] == 1:
            for s0, s1, t in getattr(c, "SUBS", []):
                if s0 <= st < s1:
                    txt = t
        else:
            for k_, t in getattr(c, "REPLAY_SUBS", []):
                if k_ == seg["k"]:
                    txt = t
        if txt:
            s = sub_img(txt, sf, self.vw - 90)
            sb = min(self.vh, getattr(self, "safe_bottom", H) - self.vy)
            plate.alpha_composite(s, ((self.vw - s.size[0]) // 2, sb - s.size[1] - 12))
        img.alpha_composite(plate, (self.vx, self.vy))
        return np.asarray(img.convert("RGB"))

    def frames(self):
        for seg in self.segs:
            p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", str(seg["file"]), "-f", "rawvideo",
                                  "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE,
                                 stderr=subprocess.DEVNULL)
            sz = self.vw * self.vh * 3
            last = None
            for i in range(seg["n"]):
                buf = p.stdout.read(sz)
                if len(buf) == sz:
                    last = np.frombuffer(buf, np.uint8).reshape(self.vh, self.vw, 3)
                yield seg, i, last
            p.stdout.close()
            p.wait()

    # --- звук ---
    def ambience(self, SR, n):
        """AMBIENT = {сегмент: (гул 0..1, каменный дождь 0..1)}, HITS = [(сегмент, время источника, "boom"), ...]."""
        from shorts_ru import audio as A
        from scipy.signal import butter, sosfilt
        c = self.c
        amb_cfg, hits = getattr(c, "AMBIENT", {}), getattr(c, "HITS", [])
        out = np.zeros(n)
        if not amb_cfg and not hits:
            return out
        rng = np.random.default_rng(5)
        lp = butter(4, 140, "low", fs=SR, output="sos")
        rumble = sosfilt(lp, np.cumsum(rng.standard_normal(n)) * 0.02)
        rumble = rumble / (np.abs(rumble).max() + 1e-9)
        rumble *= 0.75 + 0.25 * np.sin(2 * np.pi * np.arange(n) / SR * 0.37)
        bp = butter(2, [900, 6500], "band", fs=SR, output="sos")
        lvl_r, lvl_d, lvl_w, lvl_c = np.zeros(n), np.zeros(n), np.zeros(n), np.zeros(n)
        for seg in self.segs:
            r, d, wnd, cr = (tuple(amb_cfg.get(seg["k"], ())) + (0, 0, 0, 0))[:4]
            j, m = int(seg["t0"] * SR), int(seg["n"] / FPS * SR)
            lvl_r[j:j + m], lvl_d[j:j + m] = r, d * min(seg["speed"], 2.5) ** 0.5
            lvl_w[j:j + m], lvl_c[j:j + m] = wnd, cr * (0.6 if seg["speed"] < 1 else 1)
        k = int(0.15 * SR)
        lvl_r = np.convolve(lvl_r, np.ones(k) / k, mode="same")
        lvl_d = np.convolve(lvl_d, np.ones(k) / k, mode="same")
        lvl_w = np.convolve(lvl_w, np.ones(k) / k, mode="same")
        lvl_c = np.convolve(lvl_c, np.ones(k) / k, mode="same")
        tt = np.arange(n) / SR
        if lvl_w.any():                              # ветер: полосовой шум с порывами
            gust = 0.55 + 0.25 * np.sin(2 * np.pi * 0.21 * tt) + 0.2 * np.sin(2 * np.pi * 0.53 * tt + 1.3)
            wind = sosfilt(butter(2, [180, 1400], "band", fs=SR, output="sos"), rng.standard_normal(n))
            whistle = sosfilt(butter(2, [700, 1100], "band", fs=SR, output="sos"), rng.standard_normal(n))
            wind = wind / (np.abs(wind).max() + 1e-9) + whistle / (np.abs(whistle).max() + 1e-9) * 0.35 * gust
            out += wind * gust * lvl_w * 0.5
        if lvl_c.any():                              # скрип стали: импульсы «прилипания-срыва» с плавающей частотой
            f = 38 + 26 * np.sin(2 * np.pi * 0.33 * tt) ** 2 + 8 * np.sin(2 * np.pi * 1.7 * tt)
            ph = np.cumsum(f / SR)
            pulses = (np.diff(np.floor(ph), prepend=0) > 0).astype(float) * rng.uniform(0.5, 1, n)
            groan = sosfilt(butter(2, [260, 2400], "band", fs=SR, output="sos"),
                            np.convolve(pulses, np.exp(-np.arange(int(0.004 * SR)) / (0.001 * SR)), mode="same"))
            swell = np.clip(np.sin(2 * np.pi * 0.33 * tt), 0, 1) ** 1.5
            out += groan / (np.abs(groan).max() + 1e-9) * swell * lvl_c * 0.42
        clicks = np.zeros(n)
        rate = 140 * lvl_d / SR                     # ударов в секунду при уровне 1
        pos = np.nonzero(rng.random(n) < rate)[0]
        clicks[pos] = rng.uniform(0.2, 1.0, len(pos)) * rng.choice([-1, 1], len(pos))
        tail = np.exp(-np.arange(int(0.012 * SR)) / (0.0025 * SR))
        debris = sosfilt(bp, np.convolve(clicks, tail, mode="same"))
        debris = debris / (np.abs(debris).max() + 1e-9)
        out += rumble * lvl_r * 0.55 + debris * 0.45
        for sk, st, kind in hits:
            seg = self.segs[sk]
            t = seg["t0"] + (st - seg["s0"]) / seg["speed"]
            if kind == "splash":                     # обрушение в воду: удар + долгий шумовой «вал»
                m = int(3.2 * SR)
                env = np.exp(-np.arange(m) / (0.9 * SR)) * np.minimum(1, np.arange(m) / (0.05 * SR))
                s = sosfilt(butter(2, [90, 5000], "band", fs=SR, output="sos"), rng.standard_normal(m)) * env
                s = s / (np.abs(s).max() + 1e-9) * 0.8 + np.pad(A.sfx("boom"), (0, m))[:m]
            else:
                s = A.sfx(kind)
            j = int(t * SR)
            out[j:j + len(s)] += s[: max(0, n - j)] * 0.9
        return out

    def audio(self):
        from shorts_ru import audio as A
        c = self.c
        SR = A.SR
        n = int(self.dur * SR)
        speech = np.zeros(n)
        replay = np.zeros(n)
        has_audio = bool(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries",
                                         "stream=index", "-of", "csv=p=0", str(self.dir / c.CLIP)],
                                        capture_output=True, text=True).stdout.strip())
        for seg in self.segs:
            j = int(seg["t0"] * SR)
            m = int(seg["n"] / FPS * SR)
            if seg["speed"] == 1 and has_audio:
                raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{seg['s0']}", "-t", f"{seg['s1'] - seg['s0']}",
                                      "-i", str(self.dir / c.CLIP), "-ac", "1", "-ar", str(SR), "-af",
                                      "highpass=f=120,lowpass=f=7000", "-f", "f32le", "-"],
                                     capture_output=True, check=True).stdout
                a = np.frombuffer(raw, np.float32).astype(np.float64)[:m]
                speech[j:j + len(a)] += a
            if seg["speed"] < 1:
                replay[j:j + m] = 1.0
        amb = self.ambience(SR, n)                  # для немых видео: гул + «каменный дождь» + удары
        ref = speech if np.abs(speech).max() > 0.02 else amb
        if getattr(c, "MUSIC_FILE", None):          # свой трек (например, phonk.py), зацикливается до длины ролика
            raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(self.dir / c.MUSIC_FILE), "-ac", "1", "-ar",
                                  str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
            mus = np.frombuffer(raw, np.float32).astype(np.float64)
            mus = np.tile(mus, n // len(mus) + 1)[:n]
        else:
            mus = A.music(c.MOOD, self.dur + 0.3, seed=11, fade_out=0.01)[:n]
            mus = np.pad(mus, (0, n - len(mus)))
        act = np.abs(ref) > 0.02
        rms_s = np.sqrt(np.mean(ref[act] ** 2)) if act.any() else 0.1
        g = rms_s / (np.sqrt(np.mean(mus ** 2)) + 1e-9) * 10 ** (c.MUSIC_DB / 20)
        k = int(0.25 * SR)
        env = np.convolve(replay, np.ones(k) / k, mode="same")
        mix = speech + amb + mus * g * (1 + env * 1.8)
        wh = A.sfx("whoosh")
        for seg in self.segs:
            if seg["speed"] < 1:
                j = int(seg["t0"] * SR)
                mix[j:j + len(wh)] += wh[: n - j] * 0.35
        mix = np.tanh(mix * 0.98)
        raw_p = self.build / "mix_raw.wav"
        with wave.open(str(raw_p), "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(SR)
            w.writeframes((np.clip(mix, -1, 1) * 32767).astype("<i2").tobytes())
        def measure(path):
            first = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(path), "-af",
                                    "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
                                   capture_output=True, text=True).stderr
            return json.loads(first[first.rindex("{"):first.rindex("}") + 1])
        mm = measure(raw_p)
        if float(mm["input_tp"]) - float(mm["input_i"]) > 12.5:
            # резкие пики (удары, «каменный дождь») не дают поднять громкость — мягко сжимаем их
            comp = self.build / "mix_comp.wav"
            gain = -14 - float(mm["input_i"]) + 1.5
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(raw_p), "-af",
                            f"volume={gain:.1f}dB,alimiter=limit=0.79:attack=1:release=40:level=false",
                            str(comp)], check=True)
            raw_p = comp
            mm = measure(raw_p)
        af = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={mm['input_i']}:measured_TP={mm['input_tp']}:"
              f"measured_LRA={mm['input_lra']}:measured_thresh={mm['input_thresh']}:offset={mm['target_offset']}:linear=true")
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(raw_p), "-af", af, "-ar", "48000", "-ac", "2",
                        str(self.build / "mix.wav")], check=True)

    def render(self):
        enc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                                "-r", str(FPS), "-i", "-", "-i", str(self.build / "mix.wav"), "-map", "0:v", "-map", "1:a",
                                "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p",
                                "-profile:v", "high", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart",
                                str(self.dir / "short_final.mp4")], stdin=subprocess.PIPE)
        for seg, i, vid in self.frames():
            enc.stdin.write(self.frame(vid, seg, i).tobytes())
        enc.stdin.close()
        enc.wait()
        print("готово:", self.dir / "short_final.mp4", flush=True)


def draw_arrow(img: Image.Image, head, tail, width, head_len):
    hx, hy = head
    tx, ty = tail
    v = np.array([hx - tx, hy - ty], np.float64)
    u = v / (np.linalg.norm(v) + 1e-6)
    n = np.array([-u[1], u[0]])
    base = np.array([hx, hy]) - u * head_len
    for col, grow in (((255, 255, 255, 255), 6), (RED + (255,), 0)):
        w2 = width / 2 + grow
        hl = head_len * 0.62 + grow * 1.6
        tip = np.array([hx, hy]) + u * grow * 1.8
        b = base - u * grow * 0.4
        d = ImageDraw.Draw(img)
        d.polygon([tuple(tip), tuple(b + n * hl), tuple(b - n * hl)], fill=col)
        t0 = np.array([tx, ty]) - u * grow
        d.polygon([tuple(t0 + n * w2), tuple(b + u * 2 + n * w2), tuple(b + u * 2 - n * w2), tuple(t0 - n * w2)], fill=col)


def main():
    folder = Path(sys.argv[1]).resolve()
    p = Proof(folder)
    p.prepare()
    if "--stills" in sys.argv:
        want = [float(x) for x in sys.argv[sys.argv.index("--stills") + 1:] if re.match(r"^[\d.]+$", x)] or \
               [1, p.dur * 0.3, p.dur * 0.5, p.dur * 0.7, p.dur - 1]
        for seg, i, vid in p.frames():
            t = seg["t0"] + i / FPS
            for wt in want:
                if abs(t - wt) < 0.5 / FPS:
                    Image.fromarray(p.frame(vid, seg, i)).save(p.build / f"still_{t:05.1f}.jpg", quality=90)
        return
    if "--cover" in sys.argv:
        wt = float(sys.argv[sys.argv.index("--cover") + 1])
        for seg, i, vid in p.frames():
            if abs(seg["t0"] + i / FPS - wt) < 0.5 / FPS:
                Image.fromarray(p.frame(vid, seg, i)).save(folder / "preview_1080x1920.png")
                print("обложка:", folder / "preview_1080x1920.png")
                return
    p.audio()
    if "--audio-only" in sys.argv:          # пересвести звук и подменить его в готовом ролике
        fin = folder / "short_final.mp4"
        tmp = p.build / "remux.mp4"
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(fin), "-i", str(p.build / "mix.wav"), "-map", "0:v",
                        "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest",
                        "-movflags", "+faststart", str(tmp)], check=True)
        tmp.replace(fin)
        print("звук обновлён:", fin)
        return
    p.render()
    (p.build / "timing.json").write_text(json.dumps({"duration": p.dur, "segments": [
        {k: (str(v) if isinstance(v, Path) else v) for k, v in s.items()} for s in p.segs]}, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
