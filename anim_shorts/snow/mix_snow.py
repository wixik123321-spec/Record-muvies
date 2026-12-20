"""Звук мультшорта «съесть снег»: диктор + реплики персонажей + PD-музыка + синтезированные эффекты.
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



def crunch(d=.4):  # хруст снега
    x = np.zeros(int(d * SR), np.float32)
    for k in range(14):
        c = onepole(noise(.02), 2500) * env(.02, .002, .018); i0 = int(rng.random() * (d - .03) * SR); x[i0:i0 + len(c)] += c
    return norm(x)


def sip(d=.5):
    return norm(onepole(noise(d), 1500) * env(d, .1, .3, 1.0) * (1 + .5 * np.sin(np.arange(int(d * SR)) / SR * 50)))


fx = np.zeros(N, np.float32)
MUSIC_DB = 18
put(fx, pop(), .15, .3)
t = NW(r"съесть"); put(fx, slide_whistle(.4, 600, 1100), t, .18)
t = NW(r"снег"); put(fx, shimmer(.8), t, .3)
# t01: белый, пробую
put(fx, crunch(.5), S("t01") - .2, .4)
put(fx, shimmer(.8), LW("t01", 1), .3)
t = LW("t01", 3); put(fx, slide_whistle(.3, 800, 1400), t, .15)
# a01: Аня вбегает — «Фу!»
a0 = S("a01") - .35
for k in range(6): put(fx, crunch(.08) * .6, a0 + k * .09, .3)
put(fx, buzzer(.3), S("a01"), .15); put(fx, pop(), LW("a01", 3), .3)
# k01: Колбик из сугроба, ирис
k0 = S("k01") - .3
put(fx, crunch(.4), k0, .4); put(fx, slide_whistle(.4, 500, 1300), k0, .25); put(fx, pop(), k0 + .2, .4)
put(fx, whoosh(.5, 300, 3000, .7), S("n02") - .45, .4); put(fx, shimmer(1.0), S("n02") - .15, .3)
# n02: снежинка растёт вокруг пылинки
t = NW(r"растёт|растет"); put(fx, shimmer(1.6), t, .3)
t = NW(r"пылинки"); put(fx, pop(), t, .35); put(fx, ding(1760, .5), t + .1, .2)
# n03: сажа, грязь
put(fx, whoosh(.4, 300, 2800, .6), S("n03") - .4, .3)
t = NW(r"собирает"); put(fx, whoosh(1.0, 200, 700, .4), t, .15)
for rx in [r"сажу", r"грязь"]: put(fx, pop(), NW(rx), .3)
# p01: город, машины
put(fx, whoosh(.4, 300, 2800, .6), S("p01") - .45, .35); put(fx, pop(), S("p01") - .1, .3)
put(fx, onepole(noise(2.5), 300) * env(2.5, .5, .8, 1.0) * .5, S("p01") + .2, .25)
put(fx, pop(), LW("p01", 2), .25); put(fx, buzzer(.25), LW("p01", 8), .12)
# n04: только кажется чистым — лупа
put(fx, whoosh(.4, 300, 2800, .6), S("n04") - .4, .3)
put(fx, shimmer(.8), NW(r"белый"), .3)
t = NW(r"кажется"); put(fx, whoosh(.4, 400, 2500, .5), t - .2, .3); put(fx, pop(), t, .35); put(fx, buzzer(.3), t + .3, .12)
# n05: охлаждает изнутри — брррр
put(fx, whoosh(.4, 300, 2800, .6), S("n05") - .4, .3)
t = NW(r"охлаждает"); put(fx, whoosh(1.2, 200, 900, .4), t, .2); put(fx, pop(), t, .3)
t = NW(r"растопить"); put(fx, shimmer(1.0), t, .25)
t = NW(r"тепла"); put(fx, slide_whistle(.5, 1200, 400), t, .18)
# n06: жёлтый снег, собака
put(fx, whoosh(.4, 300, 2800, .6), S("n06") - .4, .3)
for k in range(8): put(fx, crunch(.06) * .5, S("n06") - .2 + k * .14, .25)
t = NW(r"жёлтый|желтый"); put(fx, slide_whistle(.4, 1300, 500), t, .2)
t = NW(r"думай"); put(fx, buzzer(.35), t, .2); put(fx, pop(), t - .1, .3)
# z01: баба Зина с чаем
z0 = S("z01") - .35
put(fx, whoosh(.4, 300, 2800, .6), z0 - .2, .3)
for k in range(5): put(fx, crunch(.08) * .6, z0 + k * .12, .3)
put(fx, buzzer(.25), LW("z01", 2), .12)
t = LW("z01", 4); put(fx, pop(), t - .1, .3); put(fx, ding(1568, .5), t + .1, .25)
# t02: «С чаем вкуснее!»
put(fx, whoosh(.4, 300, 2800, .6), S("t02") - .5, .3)
put(fx, sip(.5), S("t02") - .5, .25)
te = Ee("t02") + .4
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
