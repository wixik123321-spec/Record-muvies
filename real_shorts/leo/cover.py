"""python3 cover.py — обложка «ріл шорта» про Лео: скалы побережья Орегона из кабины вертолёта →
красная плашка «СОРВАЛСЯ СО СКАЛЫ…» → «90 МЕТРОВ!» и Лео на камнях в жёлтом круге.
Кадры берутся из видео Береговой охраны США (src/uscg_leo.webm, 1080x1920, полезная картинка 1080x1224 с y=348)
→ build/cover_*.png, итог → preview_1080x1920.png."""
import subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
BUILD = HERE / "build"
SRC = HERE / "src" / "uscg_leo.webm"
W, H = 1080, 1920
BLACK = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
YEL, RED, WHITE = (255, 212, 0), (228, 32, 38), (255, 255, 255)
FRAMES = {"cliff": 34.2, "leo": 13.2}


def frame(key):
    out = BUILD / f"cover_{key}.png"
    if not out.exists():
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(FRAMES[key]), "-i", str(SRC), "-frames:v", "1",
                        "-vf", "crop=1080:1224:0:348", str(out)], check=True, timeout=300)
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
    split = 780
    grad = Image.new("L", (1, 256))
    grad.putdata([int(255 * (i / 255) ** 1.6) for i in range(256)])

    # низ: Лео на камнях (кадр с камеры на шлеме спасателя), окно 1080x1140 из полезной картинки 1080x1224
    leo = pop(frame("leo"), 1.15, 1.08, sharp=True)
    bh = H - split
    y0 = 1224 - bh
    cv.paste(leo.crop((0, y0, W, 1224)), (0, split))
    sh = Image.new("RGBA", (W, 360), (0, 0, 0, 255)); sh.putalpha(grad.resize((W, 360)).point(lambda v: v * 0.7))
    cv.alpha_composite(sh, (0, H - 360))

    # верх: скалы и лес над океаном из кабины вертолёта (окно 1000x722 → 1080x780)
    cl = pop(frame("cliff"), 1.15, 1.1, sharp=True)
    cl = cl.crop((80, 0, 1080, 722)).resize((W, split), Image.LANCZOS)
    cv.paste(cl, (0, 0))
    sh2 = Image.new("RGBA", (W, 300), (0, 0, 0, 255)); sh2.putalpha(grad.resize((W, 300)).transpose(Image.FLIP_TOP_BOTTOM).point(lambda v: v * 0.6))
    cv.alpha_composite(sh2, (0, 0))

    p = pill("1 ЯНВАРЯ  •  ОРЕГОН, США", 48, (29, 78, 216))
    paste_c(cv, p, W / 2, 110)

    # жёлтый круг вокруг Лео (координаты в полезной картинке → обложка)
    def m(x, y): return x, split + (y - y0)
    (a0, b0), (a1, b1) = m(200, 560), m(760, 1130)
    ring = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    box = [a0, b0, a1, b1]
    ImageDraw.Draw(ring).ellipse([box[0] + 4, box[1] + 6, box[2] + 4, box[3] + 6], outline=(0, 0, 0, 140), width=14)
    ring = ring.filter(ImageFilter.GaussianBlur(4))
    ImageDraw.Draw(ring).ellipse(box, outline=YEL + (255,), width=12)
    cv.alpha_composite(ring)
    lab = pill("ЛЕО", 52, YEL, (20, 20, 20))
    cv.alpha_composite(lab, (int(box[2] - lab.width + 30), int(box[1] + 10)))

    t90 = text_img("90 МЕТРОВ!", 150, YEL, stroke=11)
    paste_c(cv, t90, W / 2, split + 230)

    b = banner("СОРВАЛСЯ СО СКАЛЫ…", 72, RED, WHITE, 3.0)
    paste_c(cv, b, W / 2, split + 4)

    f = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Bold.otf", 32)
    tx = "РЕАЛЬНАЯ ИСТОРИЯ  •  КАДРЫ БЕРЕГОВОЙ ОХРАНЫ США"
    ImageDraw.Draw(cv).text(((W - f.getlength(tx)) / 2, 1850), tx, font=f, fill=(255, 255, 255, 210))

    out = HERE / "preview_1080x1920.png"
    cv.convert("RGB").save(out)
    print(out)


if __name__ == "__main__":
    main()
