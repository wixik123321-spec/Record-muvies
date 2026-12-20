"""python3 cover.py — обложка «ріл шорта» про Старлайнер: «ПЛАН: 8 ДНЕЙ» (экипаж до старта) →
плашка «ЗАСТРЯЛИ В КОСМОСЕ» → «ФАКТ: 286 ДНЕЙ» (капсула в океане и дельфины в красном круге).
Кадры берутся из видео NASA поиском по HTTP (без скачивания целиком) → build/cover_*.png, итог → preview_1080x1920.png."""
import subprocess, urllib.parse
from pathlib import Path
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
BUILD = HERE / "build"
UA = "WhatIfLabBot/1.0 (educational video research)"
W, H = 1080, 1920
BLACK = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
YEL, RED, GREEN, WHITE = (255, 212, 0), (228, 32, 38), (22, 163, 74), (255, 255, 255)

FRAMES = {
    "crew": ("KSC-20240504-MH-KLS01-0003-Boeing_CFT_Rollout_for_Launch_Butch_and_Suni_WON_M6212", 39.5),
    "dolphins": ("jsc2025m000023_NASA’s_SpaceX_Crew-9_Deorbit_and_Splashdown_250318", 5746.5),
}


def frame(key):
    nid, t = FRAMES[key]
    out = BUILD / f"cover_{key}.png"
    if not out.exists():
        q = urllib.parse.quote(nid)
        url = f"https://images-assets.nasa.gov/video/{q}/{q}~orig.mp4"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-user_agent", UA, "-ss", str(t), "-i", url, "-frames:v", "1",
                        str(out)], check=True, timeout=300)
    return Image.open(out).convert("RGB")


def pop(im, sat=1.18, con=1.08, sharp=False):
    im = ImageEnhance.Color(im).enhance(sat)
    im = ImageEnhance.Contrast(im).enhance(con)
    if sharp:
        im = im.filter(ImageFilter.UnsharpMask(radius=2.2, percent=90, threshold=2))
    return im


def text_img(text, size, fill, stroke=10, shadow=True):
    f = ImageFont.truetype(BLACK, size)
    l, t, r, b = f.getbbox(text, stroke_width=stroke)
    pad = 30
    im = Image.new("RGBA", (r - l + 2 * pad, b - t + 2 * pad), (0, 0, 0, 0))
    if shadow:
        sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
        ImageDraw.Draw(sh).text((pad - l + 6, pad - t + 10), text, font=f, fill=(0, 0, 0, 190),
                                stroke_width=stroke, stroke_fill=(0, 0, 0, 190))
        im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(8)))
    ImageDraw.Draw(im).text((pad - l, pad - t), text, font=f, fill=fill + (255,), stroke_width=stroke,
                            stroke_fill=(0, 0, 0, 255))
    return im


def pill(text, size, bg, fg=WHITE):
    f = ImageFont.truetype(BLACK, size)
    l, t, r, b = f.getbbox(text)
    px, py = int(size * 0.45), int(size * 0.28)
    im = Image.new("RGBA", (r - l + 2 * px, b - t + 2 * py), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, im.width - 1, im.height - 1], radius=im.height // 2, fill=bg + (255,))
    d.text((px - l, py - t), text, font=f, fill=fg)
    return im


def banner(text, size, bg, fg, angle):
    f = ImageFont.truetype(BLACK, size)
    l, t, r, b = f.getbbox(text)
    px, py = 46, 26
    im = Image.new("RGBA", (r - l + 2 * px, b - t + 2 * py), bg + (255,))
    ImageDraw.Draw(im).text((px - l, py - t), text, font=f, fill=fg)
    big = Image.new("RGBA", (im.width + 40, im.height + 40), (0, 0, 0, 0))
    sh = Image.new("RGBA", big.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rectangle([26, 34, 26 + im.width, 34 + im.height], fill=(0, 0, 0, 170))
    big = Image.alpha_composite(big, sh.filter(ImageFilter.GaussianBlur(10)))
    big.alpha_composite(im, (20, 20))
    return big.rotate(angle, resample=Image.BICUBIC, expand=True)


def paste_c(canvas, im, cx, cy):
    canvas.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))


def main():
    BUILD.mkdir(exist_ok=True)
    cv = Image.new("RGBA", (W, H), (8, 14, 28, 255))
    split = 860                                    # граница «до» и «после»

    # низ: капсула и дельфины (кадр 1280x720, масштаб 1.4, верх источника y=60 → y=split)
    s = 1.4
    dol = pop(frame("dolphins"), 1.15, 1.10, sharp=True)
    dol = dol.crop((0, 60, int(W / s), 720)).resize((W, int(660 * s)), Image.LANCZOS)
    cv.paste(dol, (0, split))
    grad = Image.new("L", (1, 256))
    grad.putdata([int(255 * (i / 255) ** 1.6) for i in range(256)])
    g = grad.resize((W, 260))
    dark = Image.new("RGBA", (W, 260), (8, 14, 28, 255)); dark.putalpha(g)
    cv.alpha_composite(dark, (0, split + int(660 * s) - 200))

    # верх: Бутч и Сунита улыбаются у ракеты (кадр 1920x1080)
    crew = pop(frame("crew"), 1.12, 1.06)
    k = 0.889
    crew = crew.crop((280, 0, 280 + int(W / k), int(split / k))).resize((W, split), Image.LANCZOS)
    cv.paste(crew, (0, 0))
    # лёгкое затемнение снизу верхнего кадра под надпись
    g2 = grad.resize((W, 360)); sh2 = Image.new("RGBA", (W, 360), (0, 0, 0, 255)); sh2.putalpha(g2.point(lambda v: v * 0.55))
    cv.alpha_composite(sh2, (0, split - 360))

    # подписи «ПЛАН» / «8 ДНЕЙ»
    p = pill("ПЛАН", 46, GREEN)
    cv.alpha_composite(p, (60, 530))
    t8 = text_img("8 ДНЕЙ", 150, WHITE, stroke=11)
    cv.alpha_composite(t8, (60 - 30, 580))

    # красный круг вокруг дельфинов (источник x 10–260, y 510–580)
    cx0, cy0 = 10 * s, split + (510 - 60) * s
    cx1, cy1 = 262 * s, split + (585 - 60) * s
    ring = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dr = ImageDraw.Draw(ring)
    box = [cx0 - 40, cy0 - 55, cx1 + 40, cy1 + 55]
    dr.ellipse([box[0] + 4, box[1] + 6, box[2] + 4, box[3] + 6], outline=(0, 0, 0, 140), width=14)
    ring = ring.filter(ImageFilter.GaussianBlur(4))
    ImageDraw.Draw(ring).ellipse(box, outline=RED + (255,), width=12)
    cv.alpha_composite(ring)
    lab = pill("ДЕЛЬФИНЫ!", 44, RED)
    cv.alpha_composite(lab, (int(box[0] + 70), int(box[1] - lab.height - 18)))

    # подписи «ФАКТ» / «286 ДНЕЙ»
    t286 = text_img("286 ДНЕЙ", 150, YEL, stroke=11)
    p2 = pill("ФАКТ", 46, RED)
    cv.alpha_composite(p2, (W - p2.width - 60, split + 118))
    cv.alpha_composite(t286, (W - t286.width - 60 + 30, split + 164))

    # плашка на стыке
    b = banner("ЗАСТРЯЛИ В КОСМОСЕ", 74, RED, WHITE, 3.5)
    paste_c(cv, b, W / 2, split + 6)

    f = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Bold.otf", 34)
    tx = "РЕАЛЬНАЯ ИСТОРИЯ  •  КАДРЫ NASA"
    ImageDraw.Draw(cv).text(((W - f.getlength(tx)) / 2, 1846), tx, font=f, fill=(255, 255, 255, 200))

    out = HERE / "preview_1080x1920.png"
    cv.convert("RGB").save(out)
    print(out)


if __name__ == "__main__":
    main()
