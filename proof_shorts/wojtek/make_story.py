"""Собрать src/story.mp4 из фото: медленный наезд/панорама («Кен Бёрнс»), пульс на каждую бочку,
белая вспышка на склейке, зерно и виньетка — монтаж в темп музыки (BPM из music.json, склейки по тактам).

BPM=$(python3 -c "import json;print(json.load(open('music.json'))['bpm'])") VH=1060 python3 make_story.py [--sheet]   (--sheet: контактный лист первых кадров каждого плана)
"""
import os
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

D = Path(__file__).resolve().parent
VW, VH, FPS = 1080, int(os.environ.get("VH", 1060)), 30   # VH = высота окна видео в шортсе
BPM = float(os.environ.get("BPM", 130))
BAR = FPS * 240 / BPM                       # кадров в такте (дробное: склейки округляются до ближайшего кадра)
KICKS = (0, BAR / 2)                        # пульс на 1-ю и 3-ю доли — совпадает с любым трендовым треком 4/4

# план: (фото, тактов, (cx, cy, ширина) старт, (cx, cy, ширина) финиш) — доли ширины/высоты фото
SHOTS = [
    ("iran",     2, (0.50, 0.46, 1.00), (0.62, 0.40, 0.64)),     # солдат и медвежонок на цепочке
    ("sitting",  2, (0.50, 0.50, 1.00), (0.64, 0.46, 0.74)),     # Войтек сидит перед солдатом (IWM)
    ("wrestle",  1, (0.40, 0.52, 0.69), (0.52, 0.62, 0.50)),     # борьба с сослуживцем, рота смотрит
    ("plaque",   1, (0.54, 0.30, 0.68), (0.50, 0.56, 1.00)),     # эмблема роты: медведь со снарядом
    ("winfield", 2, (0.34, 0.40, 0.58), (0.50, 0.50, 1.00)),     # Войтек после войны, Шотландия
]


def ease(x):
    return x * x * (3 - 2 * x)


def crop(im, cx, cy, wf):
    W, H = im.size
    w = wf * W
    h = w * VH / VW
    if h > H:                                # не вылезать за фото по высоте
        h = H
        w = h * VW / VH
    x0 = min(max(cx * W - w / 2, 0), W - w)
    y0 = min(max(cy * H - h / 2, 0), H - h)
    return im.resize((VW, VH), Image.BICUBIC, box=(x0, y0, x0 + w, y0 + h))


def vignette():
    y, x = np.mgrid[0:VH, 0:VW]
    r = np.hypot((x - VW / 2) / (VW / 2), (y - VH / 2) / (VH / 2))
    return np.clip(1.08 - 0.42 * r ** 2, 0.45, 1)[..., None]


def frames():
    rng = np.random.default_rng(3)
    vig = vignette()
    imgs = {}
    bar0 = 0
    for name, bars, a, b in SHOTS:
        if name not in imgs:
            im = Image.open(D / "src" / f"{name}.jpg").convert("RGB")
            imgs[name] = im
        im = imgs[name]
        g0, g1 = round(bar0 * BAR), round((bar0 + bars) * BAR)
        bar0 += bars
        n = g1 - g0
        for i in range(n):
            k = ease(i / (n - 1))
            cx, cy, wf = (a[j] + (b[j] - a[j]) * k for j in range(3))
            # пульс: на сильные доли картинка «вздрагивает» (+4 %, затухание ≈ 4 кадра)
            pos = (g0 + i) % BAR
            pulse = sum(0.04 * np.exp(-(pos - kk) / 4) for kk in KICKS if pos >= kk - 0.5)
            fr = np.asarray(crop(im, cx, cy, wf / (1 + pulse)), np.float32)
            gray = fr.mean(axis=2, keepdims=True)
            fr = gray + (fr - gray) * 0.55                         # приглушённый цвет, как в фонк-эдитах
            fr = (fr - 128) * 1.18 + 128                            # контраст
            fr = fr * vig + rng.normal(0, 7, (VH, VW, 1))           # виньетка + зерно
            if i < 6:                                               # вспышка на склейке
                fr = fr + (255 - fr) * (0.85 * np.exp(-i / 1.6))
            yield np.clip(fr, 0, 255).astype(np.uint8)


def main():
    if "--sheet" in sys.argv:
        out, starts, t = [], [], 0
        for name, bars, a, b in SHOTS:
            g0, g1 = round(t * BAR), round((t + bars) * BAR)
            starts += [g0 + 8, g1 - 1]
            t += bars
        for idx, fr in enumerate(frames()):
            if idx in starts:
                out.append(Image.fromarray(fr).resize((360, 353)))
        s = Image.new("RGB", (360 * 5, 353 * 2))
        for j, im in enumerate(out):
            s.paste(im, ((j // 2) * 360, (j % 2) * 353))
        s.save(D / "build" / "story_sheet.jpg", quality=85)
        print(D / "build" / "story_sheet.jpg")
        return
    enc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{VW}x{VH}",
                            "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "16",
                            "-pix_fmt", "yuv420p", str(D / "src" / "story.mp4")], stdin=subprocess.PIPE)
    n = 0
    for fr in frames():
        enc.stdin.write(fr.tobytes())
        n += 1
    enc.stdin.close()
    enc.wait()
    print("story.mp4:", n, "кадров =", n / FPS, "с")


if __name__ == "__main__":
    main()
