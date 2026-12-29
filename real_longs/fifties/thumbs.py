"""Три обложки 1280x720 из цветных кадров фильмов (A/B/C). python3 -I thumbs.py FILMS_DIR OUT_DIR"""
import subprocess, sys
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

FILMS, OUT = sys.argv[1], sys.argv[2]
INTER = "/usr/share/fonts/opentype/inter/"
def f(name, size): return ImageFont.truetype(INTER + name, size)
YEL, WHITE, INK = (255, 207, 51), (255, 255, 255), (12, 10, 8)

def frame(src, t):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t), "-i", f"{FILMS}/{src}.mp4", "-frames:v", "1",
                          "-vf", "hqdn3d=1.5:1.2:4:3", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    im = Image.frombytes("RGB", (640, 480), raw)
    im = ImageEnhance.Color(im).enhance(1.35); im = ImageEnhance.Contrast(im).enhance(1.12)
    return im

def fit(im, w, h, cy=0.45):
    """Заполнить w x h с обрезкой, cy — вертикальный центр кадра (0..1)."""
    s = max(w / im.width, h / im.height); im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x = (im.width - w) // 2; y = min(max(0, round(im.height * cy - h / 2)), im.height - h)
    return im.crop((x, y, x + w, y + h)).filter(ImageFilter.UnsharpMask(2, 60, 2))

def stroke_text(d, xy, txt, font, fill, sw=8, anchor="la"):
    d.text(xy, txt, font=font, fill=fill, anchor=anchor, stroke_width=sw, stroke_fill=INK)

def left_panel(im, frac=0.62):
    g = Image.new("L", (im.width, 1)); w = im.width
    g.putdata([int(235 * max(0, 1 - (x / (w * frac))) ** 1.2) for x in range(w)])
    im.paste(Image.new("RGB", im.size, INK), (0, 0), g.resize(im.size))

def pill(d, x, y, txt, font, bg=YEL, fg=INK, pad=22):
    w = d.textlength(txt, font=font) + pad * 2; h = font.size + 22
    d.rounded_rectangle([x, y, x + w, y + h], h // 2, fill=bg); d.text((x + pad, y + h / 2), txt, font=font, fill=fg, anchor="lm")
    return w

def thumb_a():
    im = Image.new("RGB", (1280, 720)); ph = fit(frame("RelaxedW1957", 300), 820, 720, 0.42); im.paste(ph, (460, 0))
    left_panel(im, 0.55); d = ImageDraw.Draw(im)
    pill(d, 56, 70, "НАСТОЯЩИЕ ШКОЛЬНЫЕ ФИЛЬМЫ", f("Inter-ExtraBold.otf", 30))
    stroke_text(d, (52, 150), "КАК В", f("InterDisplay-Black.otf", 130), WHITE)
    stroke_text(d, (52, 278), "50-Х", f("InterDisplay-Black.otf", 165), YEL)
    stroke_text(d, (52, 452), "УЧИЛИ", f("InterDisplay-Black.otf", 112), WHITE)
    stroke_text(d, (52, 567), "ЖИТЬ", f("InterDisplay-Black.otf", 112), WHITE)
    return im

def thumb_b():
    im = Image.new("RGB", (1280, 720)); ph = fit(frame("DatingDo1949", 332), 860, 720, 0.40); im.paste(ph, (420, 0))
    left_panel(im, 0.56); d = ImageDraw.Draw(im)
    pill(d, 56, 70, "1949 ГОД · УЧЕБНЫЙ ФИЛЬМ", f("Inter-ExtraBold.otf", 30))
    stroke_text(d, (52, 170), "ПРАВИЛА", f("InterDisplay-Black.otf", 128), WHITE)
    stroke_text(d, (52, 305), "СВИДАНИЙ", f("InterDisplay-Black.otf", 128), YEL)
    stroke_text(d, (52, 440), "ИЗ 50-Х", f("InterDisplay-Black.otf", 128), WHITE)
    d.text((58, 610), "и другие странные советы", font=f("Inter-Bold.otf", 40), fill=(235, 228, 210))
    return im

def thumb_c():
    im = Image.new("RGB", (1280, 720))
    im.paste(fit(frame("DatingDo1949", 300), 640, 720, 0.36), (0, 0)); im.paste(fit(frame("RelaxedW1957", 316), 640, 720, 0.42), (640, 0))
    d = ImageDraw.Draw(im); d.rectangle([636, 0, 644, 720], fill=YEL)
    band = Image.new("L", (1, 720)); band.putdata([int(220 * max(0, (y - 380) / 340)) for y in range(720)])
    im.paste(Image.new("RGB", (1280, 720), INK), (0, 0), band.resize((1280, 720))); d = ImageDraw.Draw(im)
    stroke_text(d, (640, 470), "ЭТОМУ УЧИЛИ", f("InterDisplay-Black.otf", 112), WHITE, anchor="mm")
    stroke_text(d, (640, 590), "В ШКОЛЕ?!", f("InterDisplay-Black.otf", 112), YEL, anchor="mm")
    ft = f("Inter-ExtraBold.otf", 30); pill(d, 640 - (d.textlength("1947–1957", font=ft) + 44) / 2, 660, "1947–1957", ft)
    return im

for name, fn in (("A", thumb_a), ("B", thumb_b), ("C", thumb_c)):
    fn().save(f"{OUT}/thumbnail_{name}_1280x720.png", optimize=True)
print("ok")
