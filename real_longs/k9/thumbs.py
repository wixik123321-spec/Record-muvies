"""Обложки 1280x720 (A/B/C) — кадры DVIDS (по ссылкам из style.json) и фото щенка. python3 -I thumbs.py OUT_DIR"""
import io, json, os, subprocess, sys
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = sys.argv[1]
ST = json.load(open(f"{HERE}/style.json", encoding="utf-8"))
UA = "WhatIfLabBot/1.0 (educational video research)"
INTER = "/usr/share/fonts/opentype/inter/"
def f(name, size): return ImageFont.truetype(INTER + name, size)
YEL, WHITE, INK, RED = (255, 207, 51), (255, 255, 255), (12, 10, 8), (226, 38, 38)
IMG = "/tmp/claude-0/-home-user-Record-muvies/8aa72292-0a31-50de-b1a1-6a44f8aad31c/scratchpad/k9/img"

def frame(src, t, col=1.2):
    png = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t), "-user_agent", UA, "-i", ST["src_url"][src], "-frames:v", "1",
                          "-vf", "hqdn3d=1.5:1.2:4:3", "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True, check=True).stdout
    im = Image.open(io.BytesIO(png)).convert("RGB")
    im = ImageEnhance.Color(im).enhance(col); return ImageEnhance.Contrast(im).enhance(1.08)
def photo(name, col=1.15):
    im = Image.open(f"{IMG}/{name}").convert("RGB"); return ImageEnhance.Color(im).enhance(col)
def fit(im, w, h, cx=0.5, cy=0.5):
    s = max(w / im.width, h / im.height); im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x = min(max(0, round(im.width * cx - w / 2)), im.width - w); y = min(max(0, round(im.height * cy - h / 2)), im.height - h)
    return im.crop((x, y, x + w, y + h)).filter(ImageFilter.UnsharpMask(2, 60, 2))
def st(d, xy, txt, font, fill, sw=8, anchor="la"):
    d.text(xy, txt, font=font, fill=fill, anchor=anchor, stroke_width=sw, stroke_fill=INK)
def shade(im, fn):
    g = Image.new("L", im.size); g.putdata([fn(x, y) for y in range(im.height) for x in range(im.width)])
    im.paste(Image.new("RGB", im.size, INK), (0, 0), g)
def pill(d, x, y, txt, font, bg=YEL, fg=INK, pad=22, anchor_center=False):
    w = d.textlength(txt, font=font) + pad * 2; h = font.size + 22
    if anchor_center: x = x - w / 2
    d.rounded_rectangle([x, y, x + w, y + h], h // 2, fill=bg); d.text((x + pad, y + h / 2), txt, font=font, fill=fg, anchor="lm")
    return w

def thumb_a():   # щенок → взрослая служебная собака (Боги)
    im = Image.new("RGB", (1280, 720))
    im.paste(fit(photo("p7105740.jpg"), 640, 720, 0.42, 0.5), (0, 0))
    im.paste(fit(frame("bogi", 6.0), 640, 720, 0.5, 0.4), (640, 0))
    d = ImageDraw.Draw(im); d.rectangle([636, 0, 644, 720], fill=YEL)
    shade(im, lambda x, y: int(225 * max(0, (y - 380) / 340)) if not 636 <= x <= 644 else 0); d = ImageDraw.Draw(im)
    st(d, (320, 560), "ОТ ЩЕНКА", f("InterDisplay-Black.otf", 92), WHITE, anchor="mm")
    st(d, (960, 560), "ДО ГЕРОЯ", f("InterDisplay-Black.otf", 92), YEL, anchor="mm")
    d.polygon([(600, 530), (680, 560), (600, 590)], fill=YEL)
    pill(d, 640, 640, "НАСТОЯЩИЕ СЪЁМКИ АРМИИ США", f("Inter-ExtraBold.otf", 28), bg=RED, fg=WHITE, anchor_center=True)
    return im

def thumb_b():   # Джолли с медалью: «звание выше, чем у хозяина»
    im = fit(frame("jolly", 5.0), 1280, 720, 0.5, 0.45)
    im = Image.new("RGB", (1280, 720), INK); src = frame("jolly", 5.0).crop((420, 0, 1500, 1080))
    im.paste(fit(src, 720, 720, 0.5, 0.45), (560, 0))
    shade(im, lambda x, y: int(255 * max(0, min(1, (700 - x) / 200))) if x < 700 else 0); d = ImageDraw.Draw(im)
    pill(d, 48, 60, "СЛУЖЕБНЫЕ СОБАКИ", f("Inter-ExtraBold.otf", 30), bg=RED, fg=WHITE)
    st(d, (46, 150), "ЗВАНИЕ", f("InterDisplay-Black.otf", 120), WHITE)
    st(d, (46, 290), "ВЫШЕ,", f("InterDisplay-Black.otf", 120), YEL)
    st(d, (50, 440), "ЧЕМ У", f("InterDisplay-Black.otf", 76), WHITE)
    st(d, (50, 535), "ХОЗЯИНА", f("InterDisplay-Black.otf", 76), WHITE)
    return im

def thumb_c():   # собака в вертолёте
    im = fit(frame("huey", 46.0), 1280, 720, 0.4, 0.5)
    shade(im, lambda x, y: int(230 * max(0, (y - 360) / 360))); d = ImageDraw.Draw(im)
    st(d, (640, 520), "КАК РАСТЯТ", f("InterDisplay-Black.otf", 96), WHITE, anchor="mm")
    st(d, (640, 630), "СЛУЖЕБНЫХ СОБАК", f("InterDisplay-Black.otf", 96), YEL, anchor="mm")
    pill(d, 40, 40, "ОТ ЩЕНКА ДО ГЕРОЯ", f("Inter-ExtraBold.otf", 30), bg=RED, fg=WHITE)
    return im

for name, fn in (("A", thumb_a), ("B", thumb_b), ("C", thumb_c)):
    fn().save(f"{OUT}/thumbnail_{name}_1280x720.png", optimize=True)
print("ok")
