"""Звук 3D-мультшорта «куриная ферма»: диктор (голос «энергичный блогер») + PD-музыка (Григ, «В пещере горного короля») + синтезированные эффекты.
python3 mix_farm.py VIDEO.mp4 OUT.mp4 MUSIC_FILE MUSIC_FROM"""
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


def A(rx, i, d=0.0):  # первое слово диктора по регулярке начиная с реплики i
    w = next((w for w in D["cap"] if w["who"] == "narr" and w["s"] >= S(i) - .05 and re.search(rx, w["w"].lower())), None)
    return w["s"] if w else S(i) + d


voice = np.zeros(N, np.float32)
narr = load(str(P / "build/voice.wav")); voice[:min(N, len(narr))] = narr[:N]
vr = np.sqrt(np.mean(voice[np.abs(voice) > .01] ** 2))


# ---------- синтезированные звуки ----------
def knock(f=170):  # удар молотка по дереву
    t = np.arange(int(.18 * SR)) / SR
    s = np.sin(2 * np.pi * f * t) * np.exp(-t * 35) + np.sin(2 * np.pi * f * 2.7 * t) * .5 * np.exp(-t * 60)
    c = onepole(noise(.18), 3500) * np.exp(-t * 120)
    return norm(s + c * 1.5)


def cluck(n=2, f=820):  # «ко-ко»
    out = np.zeros(int((n * .13 + .12) * SR), np.float32)
    for k in range(n):
        d = .08; t = np.arange(int(d * SR)) / SR
        f0 = f * (1 + .12 * rng.random()) * np.exp(-t * 5)
        ph = 2 * np.pi * np.cumsum(f0) / SR
        s = (np.sin(ph) + .6 * np.sin(2 * ph) + .35 * np.sin(3 * ph)) * np.exp(-t * 22) * np.minimum(1, t / .004)
        i0 = int(k * .13 * SR); out[i0:i0 + len(s)] += s
    return norm(onepole(out, 3200))


def cackle():  # «ко-ко-кудах!» после яйца
    a = cluck(3, 760); b = tone(.32, 1100, 700, 5, "square") * .6
    out = np.zeros(len(a) + len(b), np.float32); out[:len(a)] += a; out[len(a) - int(.05 * SR):len(a) - int(.05 * SR) + len(b)] += onepole(b, 2500)
    return norm(out)


def band(d, lo, hi):
    n = noise(d); return onepole(n, hi) - onepole(n, lo)


def rain_loop(d):
    t = np.arange(int(d * SR)) / SR
    return norm(band(d, 700, 7000) * (1 + .15 * np.sin(t * 3)))


def wind_loop(d):
    t = np.arange(int(d * SR)) / SR
    n = noise(d); return norm(onepole(n, 350 + 250 * np.sin(t * .9)) * (.6 + .4 * np.sin(t * 1.3) ** 2))


def thunder(d=2.0):
    t = np.arange(int(d * SR)) / SR
    return norm(onepole(noise(d), 160) * np.exp(-t * 1.6) * np.minimum(1, t / .05) * (1 + .6 * np.sin(t * 17)))


def dryer_loop(d):
    t = np.arange(int(d * SR)) / SR
    hum = sum(np.sin(2 * np.pi * 190 * k * t) / k for k in (1, 2, 3, 4))
    return norm((hum * .25 + band(d, 1200, 6000) * 1.2) * np.minimum(1, t / .15) * np.minimum(1, (d - t) / .25))


def rustle(d):  # солома
    x = np.zeros(int(d * SR), np.float32)
    for k in range(int(d * 40)):
        c = band(.03, 1500, 7000) * env(.03, .003, .025); i0 = int(rng.random() * (d - .04) * SR); x[i0:i0 + len(c)] += c * (.5 + rng.random())
    return norm(x)


def scratch(d):  # копание лапами
    x = np.zeros(int(d * SR), np.float32); k = 0.0
    while k < d - .1:
        c = band(.07, 300, 2500) * env(.07, .01, .05); i0 = int(k * SR); x[i0:i0 + len(c)] += c; k += .09 + rng.random() * .05
    return norm(x)


def crunch(d=.4):
    x = np.zeros(int(d * SR), np.float32)
    for k in range(14):
        c = onepole(noise(.02), 2500) * env(.02, .002, .018); i0 = int(rng.random() * (d - .03) * SR); x[i0:i0 + len(c)] += c
    return norm(x)


def flap(d=.35):  # хлопанье крыльями
    x = np.zeros(int(d * SR), np.float32)
    for k in range(int(d / .06)):
        c = band(.05, 200, 1800) * env(.05, .01, .04); i0 = int(k * .06 * SR); x[i0:i0 + len(c)] += c
    return norm(x)


def engine(d, f=55):
    t = np.arange(int(d * SR)) / SR
    saw = ((t * f * (1 + .03 * np.sin(t * 5))) % 1) * 2 - 1
    return norm(onepole(saw + noise(d) * .3, 500) * np.minimum(1, t / .3) * np.minimum(1, (d - t) / .4))


def tick():
    return norm(tone(.025, 2400, 2400, 120))


def step():
    return norm(onepole(noise(.08), 600) * env(.08, .005, .07))


fx = np.zeros(N, np.float32)
q = {}
q["two"] = A(r"две", "n01"); q["fence"] = A(r"забор", "n01"); q["none"] = A(r"ничего", "n01")
q["peck"] = A(r"клюют", "n02"); q["egg"] = A(r"яйцу", "n02")
q["rain"] = A(r"ливень", "n03"); q["shiver"] = A(r"дрожат", "n03")
q["roof"] = A(r"крышу", "n04"); q["dry"] = A(r"капает", "n05"); q["wind"] = A(r"ветер", "n05")
q["plank"] = A(r"досками", "n06"); q["house"] = A(r"домик", "n06"); q["coop"] = A(r"курятник", "n06")
q["winter"] = A(r"зима", "n07"); q["cold"] = A(r"холодно", "n07"); q["dryer"] = A(r"феном", "n08")
q["straw0"] = A(r"насыпать|пол", "n10"); q["straw"] = A(r"соломы", "n10"); q["warm"] = A(r"тепло", "n10")
q["perch"] = A(r"жёрдочку|жердочку", "n11")
q["egg1"] = A(r"соломе", "n12"); q["egg2"] = A(r"углу", "n12"); q["egg3"] = A(r"насестом", "n12"); q["crush"] = A(r"раздавлена", "n12")
q["nests"] = A(r"гн[её]зда", "n13"); q["box"] = A(r"ящики", "n13"); q["lay"] = A(r"укромном", "n13")
q["dig"] = A(r"копает", "n14"); q["fox"] = A(r"лиса", "n14")
q["mesh"] = A(r"сетку", "n15"); q["door"] = A(r"дверцу", "n15"); q["leave"] = A(r"уходит", "n15")
q["more1"] = A(r"ещ[её]", "n16"); q["more2"] = A(r"потом", "n16")
q["tight"] = A(r"тесно", "n17"); q["fight"] = A(r"клевать", "n17")
q["big"] = A(r"большой", "n18"); q["run"] = A(r"загон", "n18")
q["hund"] = A(r"сотни", "n19"); q["fam"] = A(r"семь[её]й", "n19")
q["table"] = A(r"столик", "n20"); q["fresh"] = A(r"свежие", "n20"); q["neigh"] = A(r"соседка", "n20")
q["hour"] = A(r"час", "n21"); q["city"] = A(r"города", "n21")
q["shop"] = A(r"магазином", "n22"); q["morning"] = A(r"утро", "n22"); q["truck"] = A(r"грузовик", "n22"); q["farm"] = A(r"ферму", "n23")

# переходы между кадрами
for i in [f"n{k:02d}" for k in range(2, 24)]:
    put(fx, whoosh(.35, 400, 2600, .6), S(i) - .4, .12)
# n01: две курицы, забор
put(fx, pop(), q["two"] - .05, .35); put(fx, pop(), q["two"] + .1, .35); put(fx, cluck(2), q["two"] + .3, .3)
for k in range(15): put(fx, knock(200 + 10 * (k % 3)), q["fence"] - .15 + k * .7 / 15 * .7 + .05, .12)
put(fx, slide_whistle(.45, 900, 450), q["none"], .15)
# n02: клюют, яйцо
for k in range(7): put(fx, tick(), q["peck"] + k * .21, .12)
put(fx, cluck(2, 900), S("n02") + .3, .25)
put(fx, pop(), q["egg"], .4); put(fx, ding(1568, .7), q["egg"] + .05, .25); put(fx, cackle(), q["egg"] + .35, .3)
# n03–n06: ливень, крыша, ветер, доски
rain_from, rain_to = q["rain"] - .2, S("n07") - .15
r = rain_loop(rain_to - rain_from)
walls_done = q["house"] + .1
rg = np.ones(len(r), np.float32); tt = np.arange(len(r)) / SR + rain_from
rg *= np.minimum(1, (tt - rain_from) / .4) * np.clip((rain_to - tt) / .3, 0, 1); rg *= np.where(tt > walls_done, .45, 1)
put(fx, r * rg, rain_from, .22)
put(fx, thunder(2.2), q["rain"], .55); put(fx, thunder(1.6), q["rain"] + .4, .3)
put(fx, cluck(3, 700), q["shiver"] + .1, .2)
p0, p1 = S("n04") + .1, q["roof"] - .25
for k in range(4): put(fx, knock(150), p0 + (p1 - p0) * (k + 1) / 4 - .05, .3)
k = p0
while k < p1: put(fx, knock(240), k, .1); k += .42
put(fx, whoosh(.4, 2000, 400, .6), q["roof"] - .2, .3); put(fx, thud(.6), q["roof"] + .12, .6); put(fx, ding(1046, .5), q["roof"] + .5, .15)
put(fx, ding(1318, .5), q["dry"], .2)
wf, wt = q["wind"] - .2, S("n07") - .15
put(fx, wind_loop(wt - wf) * np.clip(np.minimum(np.arange(int((wt - wf) * SR)) / SR / .4, (wt - wf - np.arange(int((wt - wf) * SR)) / SR) / .4), 0, 1), wf, .35)
put(fx, cluck(2, 780), q["wind"] + .6, .22)
pl0, pl1 = q["plank"] - .1, q["house"] + .1
for k in range(11): put(fx, knock(180 + 15 * (k % 4)), pl0 + (pl1 - pl0) * k / 11 + .02, .26)
put(fx, shimmer(1.0), q["coop"], .3)
# n07: зима
put(fx, shimmer(1.2), q["winter"], .25); put(fx, wind_loop(2.5) * env(2.5, .5, 1.0, 1.0), S("n07"), .15)
put(fx, slide_whistle(.5, 1000, 500), q["cold"], .12)
# n08–n09: фен
df, dt = q["dryer"] - .25, S("n09") + .35
put(fx, dryer_loop(dt - df), df, .35); put(fx, slide_whistle(.4, 700, 200), dt - .1, .2)
put(fx, whoosh(.6, 500, 3000, .5), q["dryer"] + .3, .3); put(fx, cluck(4, 1000), q["dryer"] + .5, .3)
put(fx, buzzer(.4), S("n09") - .05, .2); put(fx, cluck(2, 1100), S("n09") + .4, .4)
# n10: солома
put(fx, rustle(1.3), q["straw0"], .35); put(fx, ding(1568, .6), q["warm"], .2)
# n11: насест
put(fx, knock(220), q["perch"] - .15, .3); put(fx, knock(240), q["perch"] + .05, .3)
for i in range(2): put(fx, flap(.35), q["perch"] + .35 + i * .3, .25)
put(fx, slide_whistle(.8, 500, 300), q["perch"] + 1.4, .08)
# n12: яйца везде
for kk in ("egg1", "egg2", "egg3"): put(fx, pop(), q[kk] - .05, .35); put(fx, ding(1760, .35), q[kk], .12)
put(fx, crunch(.35), q["crush"], .6); put(fx, squish(.3), q["crush"] + .05, .3); put(fx, cluck(2, 1000), q["crush"] + .3, .25)
# n13: гнёзда
for i in range(2): put(fx, thud(.35), q["nests"] - .1 + (i * .3 + .7) * .4, .35)
put(fx, rustle(.6), q["box"], .3); put(fx, flap(.4), q["box"] + .2, .25)
put(fx, pop(), q["lay"] + .3, .35); put(fx, cackle(), q["lay"] + .5, .35)
# n14–n15: лиса
put(fx, scratch(q["mesh"] + .35 - S("n14")), S("n14") + .1, .3)
put(fx, pop(), q["dig"], .25); put(fx, pop(), q["dig"] + .2, .25)
put(fx, slide_whistle(.6, 1400, 300), q["fox"] - .05, .2); put(fx, buzzer(.35), q["fox"] + .05, .15); put(fx, cluck(4, 1100), q["fox"] + .3, .3)
put(fx, whoosh(.4, 2500, 300, .6), q["mesh"] - .1, .3); put(fx, thud(.4), q["mesh"] + .25, .35); put(fx, clang(.9), q["mesh"] + .35, .3)
put(fx, whoosh(.25, 2000, 600, .5), q["door"] - .05, .2); put(fx, thud(.3), q["door"] + .2, .4)
put(fx, slide_whistle(.8, 600, 250), q["leave"] + .1, .2)
for k in range(6): put(fx, step() * .6, q["leave"] + .8 + k * .25, .15)
# n16: кур всё больше
for i in range(2, 12):
    tp = q["more1"] + (i - 2) * .12 if i < 6 else q["more2"] + (i - 6) * .09
    put(fx, pop(), tp, .25)
put(fx, cluck(3, 850), q["more1"] + .5, .25); put(fx, cluck(3, 950), q["more2"] + .6, .25)
# n17: тесно, клюют друг друга
for k in range(10): put(fx, cluck(2 + k % 3, 700 + 60 * k), q["tight"] + k * .32, .22)
put(fx, flap(.6), q["fight"], .3); put(fx, flap(.5), q["fight"] + .6, .25)
# n18: большой курятник и загон
put(fx, whoosh(.9, 300, 1500, .5), S("n18"), .25)
put(fx, thud(.5), q["big"] - .2 + .55 * 1.4 * .6, .4); put(fx, whoosh(.4, 2000, 400, .6), q["big"] + .85, .25); put(fx, thud(.7), q["big"] + 1.2, .6)
nposts = int(np.ceil((2450 - 1900) / 110)) + 1
for i in range(nposts): put(fx, knock(200), q["run"] - .2 + 1.1 * (i + 1) / nposts - .05, .18)
put(fx, cluck(3, 800), q["run"] + 1.0, .25)
# n19: сотни яиц
for k in range(12): put(fx, pop(), S("n19") + k * (q["hund"] + .8 - S("n19")) / 12, .12)
put(fx, shimmer(1.0), q["hund"], .25); put(fx, slide_whistle(.5, 300, 900), q["fam"], .2)
# n20: столик, соседка
put(fx, pop(), q["table"] - .1, .35); put(fx, pop(), q["fresh"] - .05, .35)
for k in range(5): put(fx, step(), q["neigh"] - .6 + k * .24, .25)
put(fx, ding(2093, .5), q["neigh"] + 1.0, .25)
# n21: за час, из города
for k in range(int((q["city"] - .4 - S("n21")) / .25)): put(fx, tick(), S("n21") + k * .25, .2)
put(fx, engine(1.4, 70), q["city"] - .3, .3); put(fx, beep(660, .18), q["city"] + .9, .2); put(fx, beep(660, .18), q["city"] + 1.1, .2)
# n22: магазин, грузовик
put(fx, pop(), q["shop"] - .1, .35); put(fx, ding(1568, .6), q["shop"] + .25, .25); put(fx, shimmer(.8), q["morning"], .2)
put(fx, engine(Ee("n22") + .5 - q["truck"] + .3, 50), q["truck"] - .3, .45)
# n23: поздравляю!
put(fx, shimmer(1.6), S("n23"), .4)
for k in range(8): put(fx, pop(), S("n23") + .05 + k * .09, .25)
for f0 in (1046, 1318, 1568): put(fx, ding(f0, 1.2), q["farm"] + .1, .2)
put(fx, cackle(), q["farm"] + .9, .3)

# ---------- музыка: «В пещере горного короля» нарастает вместе с фермой ----------
mus = load(music_f, float(music_from), DUR + .2)[:N]
music = np.zeros(N, np.float32); music[:len(mus)] = mus
# уменьшаем динамику: громкость по окнам 1.5 с, компрессия 60 %
win = int(1.5 * SR); kern = np.ones(win, np.float32) / win
rms = np.sqrt(np.convolve(music ** 2, kern, mode="same") + 1e-9)
music *= (rms / rms.max()) ** -.6 / ((rms / rms.max()) ** -.6).max()
music /= (np.sqrt(np.mean(music ** 2)) + 1e-9)
# мягкий дакинг под голос
ve = np.convolve(np.abs(voice), np.ones(int(.3 * SR), np.float32) / int(.3 * SR), mode="same")
duck = 1 - .35 * np.clip(ve / (ve.max() * .25), 0, 1)
tt = np.arange(N) / SR
fade = np.minimum(1, tt / .4) * np.clip((DUR - tt) / 1.2, 0, 1)
MUSIC_DB = 19
mix = voice + music * vr * 10 ** (-MUSIC_DB / 20) * fade * duck + fx * vr * 1.1
finish(mix, video_f, out_f)
print("ok", out_f, round(DUR, 2), "s")
