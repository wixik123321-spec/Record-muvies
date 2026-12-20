"""python3 cover.py — обложка «ріл шорта» про «Прайватир»: сверху вертолёт MH-60 над судном у скал (DVIDS 884892, 2:21.5),
снизу то же судно, разбитое о скалы (DVIDS 884516, 0:53.4), между ними красная плашка «ЗА 30 СЕКУНД».
Оба видео — Береговая охрана США, Public Domain → preview_1080x1920.png."""
import importlib.util, subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("leo_cover", HERE.parent / "leo" / "cover.py")
lc = importlib.util.module_from_spec(spec); spec.loader.exec_module(lc)
W, H = 1080, 1920
YEL, RED, WHITE = (255, 212, 0), (228, 32, 38), (255, 255, 255)


def frame(src, t, out):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(t), "-i", str(HERE / "src" / src), "-frames:v", "1", str(out)],
                   check=True, timeout=300)
    return Image.open(out).convert("RGB")


def band(im, h, cx):
    """Кадр 1920x1080 → полоса 1080 x h вокруг точки cx (доля ширины)."""
    im = im.resize((round(im.width * h / im.height), h), Image.LANCZOS)
    x0 = min(max(0, round(cx * im.width - W / 2)), im.width - W)
    return im.crop((x0, 0, x0 + W, h))


def main():
    b = HERE / "build"; b.mkdir(exist_ok=True)
    split = 960
    top = lc.pop(frame("crew.mp4", 141.5, b / "cover_heli.png"), 1.2, 1.12, sharp=True)
    bot = lc.pop(frame("rescue.mp4", 53.4, b / "cover_smash.png"), 1.25, 1.12, sharp=True)
    cv = Image.new("RGBA", (W, H), (8, 14, 28, 255))
    cv.paste(band(top, split, 0.46), (0, 0))
    cv.paste(band(bot, H - split, 0.63), (0, split))
    grad = Image.new("L", (1, 256)); grad.putdata([int(255 * (i / 255) ** 1.6) for i in range(256)])
    sh = Image.new("RGBA", (W, 330), (0, 0, 0, 255))
    sh.putalpha(grad.resize((W, 330)).transpose(Image.FLIP_TOP_BOTTOM).point(lambda v: v * 0.8))
    cv.alpha_composite(sh, (0, 0))
    sh2 = Image.new("RGBA", (W, 420), (0, 0, 0, 255)); sh2.putalpha(grad.resize((W, 420)).point(lambda v: v * 0.7))
    cv.alpha_composite(sh2, (0, H - 420))

    lc.paste_c(cv, lc.pill("АЛЯСКА  •  ДЕКАБРЬ 2022", 46, (29, 78, 216)), W / 2, 92)
    lc.paste_c(cv, lc.text_img("СПАСЛИ СОБАКУ", 104, WHITE, stroke=9), W / 2, 215)
    lc.paste_c(cv, lc.banner("ЗА 30 СЕКУНД", 84, RED, WHITE, 3.0), W / 2, split + 2)
    lc.paste_c(cv, lc.text_img("ДО КРУШЕНИЯ!", 110, YEL, stroke=10), W / 2, 1705)

    f = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Bold.otf", 32)
    tx = "РЕАЛЬНАЯ ИСТОРИЯ  •  КАДРЫ БЕРЕГОВОЙ ОХРАНЫ США"
    ImageDraw.Draw(cv).text(((W - f.getlength(tx)) / 2, 1856), tx, font=f, fill=(255, 255, 255, 220))
    out = HERE / "preview_1080x1920.png"
    cv.convert("RGB").save(out)
    print(out)


if __name__ == "__main__":
    main()
