"""Собрать src/story.mp4 из цветных фото Панча: медленный наезд/панорама («Кен Бёрнс»), мягкие растворы между
планами (без вспышек и «пульса» — ролик-прощание), тёплый тон, лёгкое зерно и виньетка. Склейки — кадры из
music.json (по фразам «Coventry Carol»).

VH=970 python3 make_story.py [--sheet]   (--sheet: контактный лист первого и последнего кадра каждого плана)
"""
import json
import os
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

D = Path(__file__).resolve().parent
VW, VH, FPS = 1080, int(os.environ.get("VH", 970)), 30   # VH = высота окна видео в шортсе
_M = json.loads((D / "music.json").read_text())
CUTF = _M["cut_frames"]
DISSOLVE = 14                                           # длина раствора, кадров (≈ 0,47 с)

# план: (фото, (cx, cy, ширина) старт, (cx, cy, ширина) финиш) — доли ширины/высоты фото.
# Все фото — Daiei Onoguchi, «Punch the Monkey Ichikawa City Zoo 2026 …», Wikimedia Commons, CC BY-SA 4.0.
SHOTS = SHOTS_DEFAULT = [
    ("alone",  (0.55, 0.55, 1.00), (0.42, 0.58, 0.55)),   # маленький Панч один среди веток — наезд
    ("look",   (0.50, 0.50, 1.00), (0.52, 0.36, 0.62)),   # смотрит в камеру, рядом орангутан — наезд к лицу
    ("climb",  (0.50, 0.50, 1.00), (0.52, 0.45, 0.66)),   # забрался на игрушку
    ("branch", (0.50, 0.55, 1.00), (0.48, 0.66, 0.60)),   # сидит на орангутане среди веток
    ("hold",   (0.50, 0.50, 1.00), (0.50, 0.50, 0.70)),   # с игрушкой
    ("hug",    (0.52, 0.55, 1.00), (0.60, 0.45, 0.55)),   # обнимает орангутана — медленный наезд до конца
]
if (D / "shots.json").exists():                          # уточнённые кадрирования после контактного листа
    SHOTS = [(n, tuple(a), tuple(b)) for n, a, b in json.loads((D / "shots.json").read_text())]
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


IMGS = {}


def shot_frame(k, i):
    """Кадр i плана k (i может выйти за конец плана — тогда держим последнее положение)."""
    name, g0, g1, a, b = SHOTS[k]
    if name not in IMGS:
        IMGS[name] = Image.open(D / "src" / f"{name}.jpg").convert("RGB")
    n = g1 - g0
    t = ease(min(max(i / (n - 1), 0), 1))
    cx, cy, wf = (a[j] + (b[j] - a[j]) * t for j in range(3))
    return np.asarray(crop(IMGS[name], cx, cy, wf), np.float32)


def frames():
    rng = np.random.default_rng(3)
    vig = vignette()
    warm = np.array([1.04, 1.0, 0.94], np.float32)               # тёплый тон
    total = CUTF[-1]
    for f in range(total):
        k = max(j for j in range(len(SHOTS)) if SHOTS[j][1] <= f)
        g0 = SHOTS[k][1]
        fr = shot_frame(k, f - g0)
        if k > 0 and f - g0 < DISSOLVE:                          # раствор из предыдущего плана
            prev = shot_frame(k - 1, f - SHOTS[k - 1][1])
            al = ease((f - g0 + 1) / (DISSOLVE + 1))
            fr = prev * (1 - al) + fr * al
        gray = fr.mean(axis=2, keepdims=True)
        fr = gray + (fr - gray) * 1.05
        fr = fr * warm
        fr = fr * vig + rng.normal(0, 2.2, (VH, VW, 1))
        if f < 8:                                                # мягкое появление из тёмного
            fr = fr * (0.35 + 0.65 * ease(f / 7))
        tail = total - 1 - f
        if tail < 24:                                            # в конце — лёгкое затемнение
            fr = fr * (0.55 + 0.45 * ease(tail / 23))
        yield np.clip(fr, 0, 255).astype(np.uint8)


def main():
    if "--sheet" in sys.argv:
        out, want = [], []
        for name, g0, g1, a, b in SHOTS:
            want += [g0 + DISSOLVE, g1 - 1]
        for idx, fr in enumerate(frames()):
            if idx in want:
                out.append(Image.fromarray(fr).resize((360, int(360 * VH / VW))))
        h = out[0].size[1]
        s = Image.new("RGB", (360 * len(SHOTS), h * 2))
        for j, im in enumerate(out):
            s.paste(im, ((j // 2) * 360, (j % 2) * h))
        (D / "build").mkdir(exist_ok=True)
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
