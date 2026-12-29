"""Собрать src/story.mp4 из цветных фото каланов: медленный наезд/панорама («Кен Бёрнс»), пульс на «раз» каждого такта
вальса, белая вспышка на склейке, зерно и виньетка — монтаж под Штрауса, «На прекрасном голубом Дунае» (оркестр
Морской пехоты США) (доли и склейки — кадры из music.json).

VH=1016 python3 make_story.py [--sheet]   (--sheet: контактный лист первого и последнего кадра каждого плана)
"""
import os
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

D = Path(__file__).resolve().parent
VW, VH, FPS = 1080, int(os.environ.get("VH", 1060)), 30   # VH = высота окна видео в шортсе
import json
_M = json.loads((D / "music.json").read_text())     # пишет music_cut.py
KICKS = _M["beat_frames"][::3]              # пульс на «раз» каждого такта (вальс на 3/4, фрагмент начат с сильной доли)
CUTF = _M["cut_frames"]                     # кадры склеек

# план: (фото, (cx, cy, ширина) старт, (cx, cy, ширина) финиш) — доли ширины/высоты фото; длина — из music.json.
# Фото (Flickr): paws — каланы держатся за лапки, аквариум Ванкувера (pburka, CC BY-SA 2.0); raft — каланы
# отдыхают группой (Mike's Birds, CC BY-SA 2.0); kelp — калан среди водорослей, Монтерей (brx0, CC BY-SA 2.0);
# pocket — калан поднял лапы (NOAA's National Ocean Service, Public Domain); belly — калан лежит на спине (tylerkaraszewski,
# CC BY 2.0); fur — два южных калана (USFWS Pacific Southwest Region, CC BY 2.0).
SHOTS = [
    ("paws",   (0.70, 0.50, 0.71), (0.62, 0.50, 0.50)),   # держатся за лапки — наезд на сцепленные лапы
    ("raft",   (0.50, 0.40, 0.78), (0.48, 0.36, 0.62)),   # «плот» — лёгкий наезд
    ("kelp",   (0.50, 0.55, 1.00), (0.50, 0.33, 0.62)),   # в водорослях — наезд к голове
    ("pocket", (0.55, 0.50, 0.95), (0.62, 0.42, 0.78)),   # лапы вверх — «подмышки»
    ("belly",  (0.50, 0.55, 0.75), (0.32, 0.56, 0.45)),   # на спине, лапы на животе — наезд
    ("fur",    (0.50, 0.45, 0.70), (0.38, 0.36, 0.42)),   # пушистые морды — наезд на светлую
]
SHOTS = [(n, CUTF[i], CUTF[i + 1], a, b) for i, (n, a, b) in enumerate(SHOTS)]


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
    out = im.resize((VW, VH), Image.LANCZOS, box=(x0, y0, x0 + w, y0 + h))
    if VW / w > 1.4:                         # сильное увеличение — чуть вернуть резкость
        out = out.filter(ImageFilter.UnsharpMask(radius=2, percent=50, threshold=2))
    return out


def vignette():
    y, x = np.mgrid[0:VH, 0:VW]
    r = np.hypot((x - VW / 2) / (VW / 2), (y - VH / 2) / (VH / 2))
    return np.clip(1.05 - 0.25 * r ** 2, 0.65, 1)[..., None]


def frames():
    rng = np.random.default_rng(3)
    vig = vignette()
    imgs = {}
    for name, g0, g1, a, b in SHOTS:
        if name not in imgs:
            im = Image.open(D / "src" / f"{name}.jpg").convert("RGB")
            imgs[name] = im
        im = imgs[name]
        n = g1 - g0
        for i in range(n):
            k = ease(i / (n - 1))
            cx, cy, wf = (a[j] + (b[j] - a[j]) * k for j in range(3))
            # пульс: на сильные доли картинка «вздрагивает» (+2,5 %, затухание ≈ 4 кадра)
            pos = g0 + i
            pulse = sum(0.02 * np.exp(-(pos - kk) / 4) for kk in KICKS if 0 <= pos - kk < 20)
            fr = np.asarray(crop(im, cx, cy, wf / (1 + pulse)), np.float32)
            gray = fr.mean(axis=2, keepdims=True)
            fr = gray + (fr - gray) * 1.12                         # цвет ярче (фото цветное — оставляем цвет)
            fr = (fr - 128) * 1.06 + 128                            # лёгкий контраст
            fr = fr * vig + rng.normal(0, 2.5, (VH, VW, 1))         # мягкая виньетка + едва заметное зерно
            if i < 5:                                               # вспышка на склейке (мягче, чем в ч/б)
                fr = fr + (255 - fr) * (0.6 * np.exp(-i / 1.4))
            yield np.clip(fr, 0, 255).astype(np.uint8)


def main():
    if "--sheet" in sys.argv:
        out, starts = [], []
        for name, g0, g1, a, b in SHOTS:
            starts += [g0 + 8, g1 - 1]
        for idx, fr in enumerate(frames()):
            if idx in starts:
                out.append(Image.fromarray(fr).resize((360, 353)))
        s = Image.new("RGB", (360 * len(SHOTS), 353 * 2))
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
