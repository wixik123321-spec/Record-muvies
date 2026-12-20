"""Обложки 1280x720 (A/B/C) из кадров береговой охраны США. python3 -I thumbs.py FILMS_DIR OUT_DIR"""
import io, subprocess, sys
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

FILMS, OUT = sys.argv[1], sys.argv[2]
INTER = "/usr/share/fonts/opentype/inter/"
def f(name, size): return ImageFont.truetype(INTER + name, size)
YEL, WHITE, INK, RED = (255, 207, 51), (255, 255, 255), (12, 10, 8), (226, 38, 38)

def frame(src, t, col=1.25):
    png = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t), "-i", f"{FILMS}/{src}.mp4", "-frames:v", "1",
                          "-vf", "hqdn3d=1.5:1.2:4:3", "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True, check=True).stdout
    im = Image.open(io.BytesIO(png)).convert("RGB")
    im = ImageEnhance.Color(im).enhance(col); im = ImageEnhance.Contrast(im).enhance(1.1)
    return im

def fit(im, w, h, cx=0.5, cy=0.5):
    s = max(w / im.width, h / im.height); im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x = min(max(0, round(im.width * cx - w / 2)), im.width - w); y = min(max(0, round(im.height * cy - h / 2)), im.height - h)
    return im.crop((x, y, x + w, y + h)).filter(ImageFilter.UnsharpMask(2, 60, 2))

def st(d, xy, txt, font, fill, sw=8, anchor="la"):
    d.text(xy, txt, font=font, fill=fill, anchor=anchor, stroke_width=sw, stroke_fill=INK)

def shade(im, fn):
    g = Image.new("L", im.size); g.putdata([fn(x, y) for y in range(im.height) for x in range(im.width)])
    im.paste(Image.new("RGB", im.size, INK), (0, 0), g)

def pill(d, x, y, txt, font, bg=YEL, fg=INK, pad=22):
    w = d.textlength(txt, font=font) + pad * 2; h = font.size + 22
    d.rounded_rectangle([x, y, x + w, y + h], h // 2, fill=bg); d.text((x + pad, y + h / 2), txt, font=font, fill=fg, anchor="lm")
    return w

def thumb_a():   # спасатель на тросе над льдиной + крупный текст слева
    im = fit(frame("erie", 58), 1560, 878).crop((0, 100, 1280, 820))
    shade(im, lambda x, y: int(235 * max(0, 1 - x / 820) ** 1.1)); d = ImageDraw.Draw(im)
    pill(d, 52, 60, "НАСТОЯЩИЕ СЪЁМКИ", f("Inter-ExtraBold.otf", 32), bg=RED, fg=WHITE)
    st(d, (46, 140), "7", f("InterDisplay-Black.otf", 250), YEL)
    st(d, (50, 405), "НЕВЕРОЯТНЫХ", f("InterDisplay-Black.otf", 84), WHITE)
    st(d, (50, 500), "СПАСЕНИЙ", f("InterDisplay-Black.otf", 120), YEL)
    d.text((56, 650), "снятых на камеру", font=f("Inter-Bold.otf", 40), fill=(240, 236, 225))
    return im

def thumb_b():   # «до/после»: спасатель на палубе и судно на скалах
    im = Image.new("RGB", (1280, 720))
    im.paste(fit(frame("alc", 172), 640, 720, 0.42, 0.45), (0, 0)); im.paste(fit(frame("alr", 53.0), 640, 720, 0.72, 0.4), (640, 0))
    d = ImageDraw.Draw(im); d.rectangle([636, 0, 644, 720], fill=YEL)
    shade(im, lambda x, y: int(215 * max(0, (y - 400) / 320)) if not 636 <= x <= 644 else 0); d = ImageDraw.Draw(im)
    st(d, (640, 520), "ЗА 30 СЕКУНД", f("InterDisplay-Black.otf", 104), WHITE, anchor="mm")
    st(d, (640, 630), "ДО КРУШЕНИЯ", f("InterDisplay-Black.otf", 104), YEL, anchor="mm")
    ft = f("Inter-ExtraBold.otf", 30); pill(d, 40, 40, "7 НЕВЕРОЯТНЫХ СПАСЕНИЙ", ft, bg=RED, fg=WHITE)
    return im

def thumb_c():   # сетка 2x2 из четырёх историй
    im = Image.new("RGB", (1280, 720))
    for (src, t, cx, cy), (x, y) in zip([("hawaii", 92, 0.6, 0.45), ("erie", 56, 0.5, 0.45), ("sharks", 90, 0.5, 0.4), ("alr", 53.0, 0.72, 0.4)],
                                        [(0, 0), (640, 0), (0, 360), (640, 360)]):
        im.paste(fit(frame(src, t), 640, 360, cx, cy), (x, y))
    d = ImageDraw.Draw(im); d.rectangle([636, 0, 644, 720], fill=YEL); d.rectangle([0, 356, 1280, 364], fill=YEL)
    d.rounded_rectangle([290, 245, 990, 475], 28, fill=INK, outline=YEL, width=6)
    st(d, (640, 322), "7 СПАСЕНИЙ", f("InterDisplay-Black.otf", 92), YEL, sw=0, anchor="mm")
    d.text((640, 420), "СНЯТЫХ НА КАМЕРУ", font=f("Inter-ExtraBold.otf", 50), fill=WHITE, anchor="mm")
    return im

for name, fn in (("A", thumb_a), ("B", thumb_b), ("C", thumb_c)):
    fn().save(f"{OUT}/thumbnail_{name}_1280x720.png", optimize=True)
print("ok")
