"""Звук мультшорта «лизнуть железо»: диктор + реплики персонажей + PD-музыка + синтезированные эффекты.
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


fx = np.zeros(N, np.float32)
# A: вопрос, язык, железо, мороз
put(fx, pop(), .15, .3)
t = NW(r"лизнуть"); put(fx, slide_whistle(.35, 600, 1100), t, .2)
t = NW(r"железо"); put(fx, shimmer(.8), t, .35); put(fx, pop(), t - .05, .3)
t = NW(r"морозе"); put(fx, pop(), t, .3); put(fx, whoosh(1.0, 200, 900, .5), t, .2)
# B: Аня бежит
a0 = S("a01") - .1
for k in range(6): put(fx, thud(.1) * .45, a0 + k * .09, .15)
put(fx, whoosh(.3, 900, 2600, .3), a0 + .5, .2)
# C: лизнул — ЧПОК, лёд, язык тянется
hit = Ee("a01") + .05 + .35
put(fx, whoosh(.3, 400, 1500, .7), hit - .3, .2); put(fx, pop(), hit, .7); put(fx, ice_crack(), hit + .02, .45)
put(fx, slide_whistle(.5, 900, 500), S("t01") + .1, .2); put(fx, pop(), S("t01") + .4, .3)
# D: Аня зовёт, окно бабы Зины
tP = LW("a02", 2)
put(fx, whoosh(.4, 300, 2800, .6), tP - .35, .4); put(fx, pop(), tP + .1, .35); put(fx, ding(1760, .5), tP + .15, .2)
# E: Колбик выпрыгивает из сугроба, лупа, «ирис» в микромир
k0 = S("k01") - .25
put(fx, splash(.4), k0, .25); put(fx, slide_whistle(.4, 500, 1300), k0, .25); put(fx, pop(), k0 + .2, .4)
put(fx, whoosh(.5, 300, 3000, .7), S("n02") - .45, .4); put(fx, shimmer(1.0), S("n02") - .15, .3)
# F: микромир
for rx in [r"слюна", r"вода", r"ледяное", r"тепло", r"быстро", r"клей"]:
    put(fx, pop(), NW(rx), .25)
t = NW(r"ледяное"); put(fx, whoosh(.8, 200, 700, .4), t, .15)
t = NW(r"замерзает"); put(fx, ice_crack(), t, .45); put(fx, ice_crack(), t + .25, .35); put(fx, shimmer(1.0), t + .1, .25)
t = NW(r"примораживает"); put(fx, clang(.5), t, .25); put(fx, thud(.15), t + .02, .35)
# G: профессор, карточки
put(fx, whoosh(.4, 300, 2800, .6), S("p01") - .45, .35); put(fx, pop(), S("p01") - .1, .3)
put(fx, buzzer(.3), S("p01") + .2, .12); put(fx, pop(), LW("p01", 2) - .15, .3); put(fx, ding(1568), LW("p01", 2) + .3, .3)
# H: не отрывать
put(fx, whoosh(.4, 300, 2800, .6), S("n05") - .4, .3)
t = NW(r"отрывать"); put(fx, buzzer(.4), t, .25); put(fx, pop(), t, .3)
t = NW(r"поранить"); put(fx, pop(), t - .1, .3)
# I: баба Зина с чайником
z0 = S("z01") - .25
put(fx, whoosh(.4, 300, 2800, .6), z0 - .2, .3)
for k in range(5): put(fx, thud(.1) * .4, z0 + k * .12, .14)
tp = LW("z01", 2); put(fx, pour(1.7), tp, .3); put(fx, splash(.6), tp + .3, .15)
# J: тёплая/горячая, лёд тает, отлип
put(fx, whoosh(.4, 300, 2800, .6), S("n06") - .4, .3)
t = NW(r"тёплая|теплая", S("n06")); put(fx, pop(), t - .15, .3); put(fx, ding(1568), t + .15, .3)
t = NW(r"горячая"); put(fx, pop(), t - .25, .3); put(fx, buzzer(.35), t, .2)
t = NW(r"растопит"); put(fx, whoosh(.5, 300, 3000, .6), t - .2, .3); put(fx, shimmer(1.2), t, .3)
t = NW(r"отлипнет"); put(fx, pop(), t - .1, .8); put(fx, thud(.3), t + .3, .45); put(fx, ding(2093, .6), t + .15, .25)
# K: подыши
put(fx, whoosh(.4, 300, 2800, .6), S("n07") - .4, .3)
t = NW(r"нет", S("n07") + .5); put(fx, pop(), t - .2, .3); put(fx, buzzer(.3), t, .18)
t = NW(r"подыши"); [put(fx, breath(.55), t + k * .62, .3) for k in range(3)]; put(fx, pop(), t, .25)
# L: финал — шапка падает на Тёму
put(fx, whoosh(.4, 300, 2800, .6), S("t02") - .5, .3)
th = LW("z02", 1); put(fx, slide_whistle(.4, 1400, 600), th - .3, .25); put(fx, thud(.2), th + .1, .35); put(fx, pop(), th + .1, .4)
te = Ee("z02") + .3
for i in range(4): put(fx, pop(), te + i * .07, .3)
put(fx, shimmer(1.4), te + .1, .35)

mus = load(music_f, float(music_from), DUR + .2)[:N]
music = np.zeros(N, np.float32); music[:len(mus)] = mus
music /= (np.sqrt(np.mean(music ** 2)) + 1e-9)
tt = np.arange(N) / SR
fade = np.minimum(1, tt / .4) * np.clip((DUR - tt) / 1.5, 0, 1)
mix = voice + music * vr * 10 ** (-17 / 20) * fade + fx * vr * 1.1
finish(mix, video_f, out_f)
print("ok", out_f, round(DUR, 2), "s")
