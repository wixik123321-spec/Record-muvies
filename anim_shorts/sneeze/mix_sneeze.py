"""Звук мультшорта «чихнуть с открытыми глазами»: диктор + реплики персонажей + PD-музыка + синтезированные эффекты.
python3 mix_lick.py VIDEO.mp4 OUT.mp4 MUSIC_FILE MUSIC_FROM"""
import json, re, subprocess, sys
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "engine"))
from sfx import *  # noqa

P = Path(__file__).resolve().parent
video_f, out_f, music_f, music_from = sys.argv[1:5]
DUR = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", video_f],
                           capture_output=True, text=True).stdout)
N = int(DUR * SR)
D = json.loads((P / "build/data.json").read_text())
S = lambda i: D["items"][i]["s"]
Ee = lambda i: D["items"][i]["e"]
LW = lambda i, k: S(i) + D["lines"][i]["words"][min(k, len(D["lines"][i]["words"]) - 1)]["s"]


def NW(rx, d=0):
    w = next((w for w in D["cap"] if w["who"] == "narr" and re.search(rx, w["w"].lower())), None)
    return w["s"] if w else d


# голоса: диктор (с паузами под реплики) + персонажи, выровненные по громкости диктора
voice = np.zeros(N, np.float32)
narr = load(str(P / "build/voice.wav")); voice[:min(N, len(narr))] = narr[:N]
vr = np.sqrt(np.mean(voice[np.abs(voice) > .01] ** 2))
for i, it in D["items"].items():
    if it["who"] == "narr": continue
    x = load(str(P / f"build/chars/{i}.wav")); xr = np.sqrt(np.mean(x[np.abs(x) > .01] ** 2))
    put(voice, x * (vr / xr) * .95, it["s"])


def ice_crack():  # хруст льда: короткие щелчки + звон
    x = np.zeros(int(.5 * SR), np.float32)
    for k in range(7):
        c = noise(.012) * env(.012, .001, .011); i0 = int((k * .035 + rng.random() * .02) * SR); x[i0:i0 + len(c)] += c * (1 - k * .1)
    return norm(onepole(x, 6000) * .4 + x * .6 + shimmer(.5)[:len(x)] * .3)


def pour(d):  # струя воды: шум с «бульканьем»
    n = noise(d); t = np.arange(len(n)) / SR
    return norm(onepole(n, 1800 + 600 * np.sin(t * 23)) * env(d, .08, .3, 1.0) * (1 + .3 * np.sin(t * 40)))


def breath(d=.6):
    return norm(onepole(noise(d), 900) * env(d, .2, .35, 1.5))



def sneeze_fx(d=.32):  # «чих»: короткий вдох + шумовой взрыв
    a = onepole(noise(.35), 1200) * env(.35, .3, .05, 1.0) * .35
    b = onepole(noise(d), 4200) * env(d, .005, .25, 1.0)
    x = np.zeros(len(a) + len(b), np.float32); x[:len(a)] += a; x[len(a):] += b
    return norm(x)


def spray(d=1.0):  # брызги: шипение + капли
    x = onepole(noise(d), 5000) * env(d, .02, .7, 1.0) * .5
    for k in range(10):
        c = pop()[:int(.05 * SR)] * .25; i0 = int(rng.random() * (d - .1) * SR); x[i0:i0 + len(c)] += c[:len(x) - i0]
    return norm(x)


fx = np.zeros(N, np.float32)
MUSIC_DB = 18
put(fx, pop(), .15, .3)
t = NW(r"чихнуть"); put(fx, slide_whistle(.5, 500, 1200), t, .18)
t = NW(r"открытыми"); put(fx, pop(), t, .3); put(fx, ding(1568, .4), t + .1, .15)
# t01: держит веки
put(fx, whoosh(.3, 400, 2000, .4), S("t01") - .15, .2); put(fx, slide_whistle(.3, 700, 1300), S("t01"), .15)
put(fx, pop(), LW("t01", 4) - .1, .3)
# a01: Аня вбегает, пружинки-глазки
a0 = S("a01") - .25
for k in range(6): put(fx, thud(.1) * .45, a0 + k * .09, .15)
tv = LW("a01", 2); put(fx, pop(), tv - .1, .3)
for k in range(3): put(fx, slide_whistle(.25, 300 + k * 200, 1200 + k * 200), tv + .1 + k * .35, .18)
# k01: Колбик выпрыгивает, ирис
k0 = S("k01") - .3
put(fx, slide_whistle(.4, 500, 1300), k0, .25); put(fx, pop(), k0 + .2, .4)
put(fx, whoosh(.5, 300, 3000, .7), S("n02") - .45, .4); put(fx, shimmer(1.0), S("n02") - .15, .3)
# n02–n03: кость, чашка, мышцы
put(fx, ding(1760, .4), S("n02") + .1, .2)
t = NW(r"костяной"); put(fx, thud(.2), t, .4); put(fx, pop(), t, .25)
t = NW(r"чашке"); put(fx, ding(2093, .5), t, .2)
t0, t1 = NW(r"держат"), NW(r"мышц")
for k in range(6): put(fx, pop(), t0 - .3 + (t1 + .2 - t0 + .3) * (k / 6 + .1), .25)
put(fx, ding(1568, .5), t1 + .3, .25)
# n04: чих — воздух через нос и рот
put(fx, whoosh(.4, 300, 2800, .6), S("n04") - .4, .3)
t = NW(r"чихе"); put(fx, sneeze_fx(), t - .4, .5); put(fx, spray(1.0), t + .05, .3)
t = NW(r"нос"); put(fx, pop(), t, .3)
t = next(w["s"] for w in D["cap"] if w["who"] == "narr" and w["s"] >= S("n04") and re.search(r"глаза", w["w"].lower())); put(fx, ding(1760, .5), t, .25)
# p01: профессор, глаз закрывается, брызги отскакивают
put(fx, whoosh(.4, 300, 2800, .6), S("p01") - .45, .35); put(fx, pop(), S("p01") - .1, .3)
put(fx, slide_whistle(.3, 1200, 600), LW("p01", 1) - .05, .15)
put(fx, pop(), LW("p01", 2) - .1, .3)
tb = LW("p01", 8)
for k in range(6): put(fx, pop(), tb - .2 + k * .08, .18)
# n05: чихает не моргая — всё в порядке
put(fx, whoosh(.4, 300, 2800, .6), S("n05") - .4, .3)
t = NW(r"моргая"); put(fx, sneeze_fx(), t - .4, .5); put(fx, spray(.8), t, .25)
t = NW(r"порядке"); put(fx, ding(2093, .6), t, .3); put(fx, pop(), t - .1, .3)
# n06: облако брызг на несколько метров
put(fx, whoosh(.4, 300, 2800, .6), S("n06") - .4, .3)
t = NW(r"брызги"); put(fx, sneeze_fx(), t - .45, .55); put(fx, spray(2.2), t, .35)
t = NW(r"несколько"); put(fx, slide_whistle(.9, 400, 1400), t - .2, .2)
t = NW(r"метров"); put(fx, pop(), t, .35); put(fx, buzzer(.3), t + .1, .12)
# z01: баба Зина
z0 = S("z01") - .35
put(fx, whoosh(.4, 300, 2800, .6), z0 - .2, .3)
for k in range(5): put(fx, thud(.1) * .4, z0 + k * .12, .14)
t = LW("z01", 3); put(fx, pop(), t - .1, .3); put(fx, ding(1568, .5), t + .2, .25)
# t02 + a02: чих в локоть — «Будь здоров!»
put(fx, whoosh(.4, 300, 2800, .6), S("t02") - .5, .3)
put(fx, sneeze_fx(.25), S("t02") - .3, .3)
te = Ee("a02") + .3
for i in range(4): put(fx, pop(), te + i * .07, .3)
put(fx, shimmer(1.4), te + .1, .35)

mus = load(music_f, float(music_from), DUR + .2)[:N]
music = np.zeros(N, np.float32); music[:len(mus)] = mus
music /= (np.sqrt(np.mean(music ** 2)) + 1e-9)
tt = np.arange(N) / SR
fade = np.minimum(1, tt / .4) * np.clip((DUR - tt) / 1.5, 0, 1)
mix = voice + music * vr * 10 ** (-MUSIC_DB / 20) * fade + fx * vr * 1.1
finish(mix, video_f, out_f)
print("ok", out_f, round(DUR, 2), "s")
