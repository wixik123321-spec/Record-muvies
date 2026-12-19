"""python3 cover.py — обложка «ріл шорта» про остров Пикелот: сверху остров из самолёта Береговой охраны (2020),
снизу надпись HELP из пальмовых листьев (2024), между ними красная плашка «ИХ СПАСЛА НАДПИСЬ».
Кадры: src/sos2020.mp4 (DVIDS 762032) и src/ph/8328472.jpg (DVIDS 8328472), оба Public Domain → preview_1080x1920.png."""
import importlib.util, subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("leo_cover", HERE.parent / "leo" / "cover.py")
lc = importlib.util.module_from_spec(spec); spec.loader.exec_module(lc)
W, H = 1080, 1920
YEL, RED, WHITE = (255, 212, 0), (228, 32, 38), (255, 255, 255)


def main():
    b = HERE / "build"; b.mkdir(exist_ok=True)
    fr = b / "cover_island.png"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "11.6", "-i", str(HERE / "src" / "sos2020.mp4"), "-frames:v", "1", str(fr)],
                   check=True, timeout=300)
    cv = Image.new("RGBA", (W, H), (8, 14, 28, 255))
    split = 1000
    grad = Image.new("L", (1, 256)); grad.putdata([int(255 * (i / 255) ** 1.6) for i in range(256)])

    # верх: остров-кольцо из самолёта (кадр 1920x1080 → окно 1080x1000 вокруг острова)
    isl = lc.pop(Image.open(fr).convert("RGB"), 1.2, 1.08, sharp=True)
    isl = isl.resize((round(1920 * 1000 / 1080), 1000), Image.LANCZOS)
    x0 = (isl.width - W) // 2 + 40
    cv.paste(isl.crop((x0, 0, x0 + W, 1000)), (0, 0))
    sh = Image.new("RGBA", (W, 380), (0, 0, 0, 255))
    sh.putalpha(grad.resize((W, 380)).transpose(Image.FLIP_TOP_BOTTOM).point(lambda v: v * 0.75))
    cv.alpha_composite(sh, (0, 0))

    # низ: HELP из пальмовых листьев (фото 2000x1125, окно 1340x1125 с x=160)
    hp = lc.pop(Image.open(HERE / "src" / "ph" / "8328472.jpg").convert("RGB"), 1.0, 1.3, sharp=True)
    hp = hp.crop((160, 0, 1500, 1125)).resize((W, round(1125 * W / 1340)), Image.LANCZOS)
    cv.paste(hp.crop((0, hp.height - (H - split), W, hp.height)), (0, split))
    sh2 = Image.new("RGBA", (W, 300), (0, 0, 0, 255)); sh2.putalpha(grad.resize((W, 300)).point(lambda v: v * 0.55))
    cv.alpha_composite(sh2, (0, H - 300))

    lc.paste_c(cv, lc.pill("МИКРОНЕЗИЯ  •  2020 И 2024", 46, (29, 78, 216)), W / 2, 100)
    lc.paste_c(cv, lc.text_img("НЕОБИТАЕМЫЙ", 104, WHITE, stroke=9), W / 2, 230)
    lc.paste_c(cv, lc.text_img("ОСТРОВ", 104, WHITE, stroke=9), W / 2, 345)
    lc.paste_c(cv, lc.banner("ИХ СПАСЛА НАДПИСЬ", 74, RED, WHITE, 3.0), W / 2, split + 2)
    lc.paste_c(cv, lc.text_img("ДВАЖДЫ!", 170, YEL, stroke=12), W / 2, 1225)

    f = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Bold.otf", 32)
    tx = "РЕАЛЬНАЯ ИСТОРИЯ  •  КАДРЫ БЕРЕГОВОЙ ОХРАНЫ США"
    ImageDraw.Draw(cv).text(((W - f.getlength(tx)) / 2, 1856), tx, font=f, fill=(255, 255, 255, 220))
    out = HERE / "preview_1080x1920.png"
    cv.convert("RGB").save(out)
    print(out)


if __name__ == "__main__":
    main()
