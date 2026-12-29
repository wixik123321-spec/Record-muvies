"""Звук 3D-пробы фермы: финал «В пещере горного короля» (Григ, Musopen, PD) + синтезированные эффекты.
python3 mix3d.py VIDEO.mp4 OUT.mp4 MUSIC_FILE MUSIC_FROM"""
import subprocess, sys
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "engine"))
from sfx import *  # noqa

video_f, out_f, music_f, music_from = sys.argv[1:5]
DUR = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", video_f],
                           capture_output=True, text=True).stdout)
N = int(DUR * SR)


def cluck(n=2, f=820):
    out = np.zeros(int((n * .13 + .12) * SR), np.float32)
    for k in range(n):
        d = .08; t = np.arange(int(d * SR)) / SR
        ph = 2 * np.pi * np.cumsum(f * (1 + .12 * rng.random()) * np.exp(-t * 5)) / SR
        s = (np.sin(ph) + .6 * np.sin(2 * ph) + .35 * np.sin(3 * ph)) * np.exp(-t * 22) * np.minimum(1, t / .004)
        i0 = int(k * .13 * SR); out[i0:i0 + len(s)] += s
    return norm(onepole(out, 3200))


def cackle():
    a = cluck(3, 760); b = onepole(tone(.32, 1100, 700, 5, "square"), 2500) * .6
    o = np.zeros(len(a) + len(b), np.float32); o[:len(a)] += a; o[len(a) - int(.05 * SR):len(a) - int(.05 * SR) + len(b)] += b
    return norm(o)


def engine(d, f=52):
    t = np.arange(int(d * SR)) / SR
    saw = ((t * f * (1 + .03 * np.sin(t * 5))) % 1) * 2 - 1
    return norm(onepole(saw + noise(d) * .3, 500))


fx = np.zeros(N, np.float32)
put(fx, cluck(2, 860), .2, .35); put(fx, cluck(3, 800), 1.05, .25)
put(fx, whoosh(1.9, 200, 1400, .45), .5, .35)
e = engine(3.6); tt = np.arange(len(e)) / SR; put(fx, e * np.exp(-((tt - 1.3) / .9) ** 2), .4, .4)
put(fx, pop(), 2.05, .4); put(fx, ding(1568, .6), 2.2, .2)
for k in range(7): put(fx, pop(), 2.85 + k * .08, .22)
for f0 in (1046, 1318, 1568): put(fx, ding(f0, 1.3), 3.15, .18)
put(fx, shimmer(1.4), 3.1, .3); put(fx, cackle(), 3.75, .3)

mus = load(music_f, float(music_from), DUR + .2)[:N]
music = np.zeros(N, np.float32); music[:len(mus)] = mus
music /= (np.sqrt(np.mean(music ** 2)) + 1e-9)
t = np.arange(N) / SR
fade = np.minimum(1, t / .25) * np.clip((DUR - t) / .5, 0, 1)
mix = music * .3 * fade + fx * .45
finish(mix, video_f, out_f)
print("ok", out_f, round(DUR, 2), "s")
