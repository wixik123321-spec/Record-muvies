"""Звук шорта «Из доски — в самолёт»: диктор + PD-музыка (замолкает вместе с мотором на «Тишина») + синтезированные
эффекты: гул пропеллера, ветер, хлопанье, сено, «боиньк», бульканье топлива, приборы, шипение воздуха, банки.
[STYLE=2d] python3 mix_plane.py VIDEO.mp4 OUT.mp4 MUSIC_FILE MUSIC_FROM   (2d: + аэропортовый гонг, щелчки табло, штамп)"""
import json, os, re, subprocess, sys
from pathlib import Path
import numpy as np
from scipy.signal import lfilter

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "engine"))
from sfx import *  # noqa

P = Path(__file__).resolve().parent
TT = os.environ.get("STYLE") == "2d"
video_f, out_f, music_f, music_from = sys.argv[1:5]
DUR = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", video_f],
                           capture_output=True, text=True).stdout)
N = int(DUR * SR)
D = json.loads((P / "build/data.json").read_text())
S = lambda i: D["items"][i]["s"]
Ee = lambda i: D["items"][i]["e"]


def A(rx, i, d=0.0):
    w = next((w for w in D["cap"] if S(i) - .05 <= w["s"] <= Ee(i) + .05 and re.search(rx, w["w"].lower())), None)
    if not w: print("нет слова", rx, i)
    return w["s"] if w else S(i) + d


voice = np.zeros(N, np.float32)
narr = load(str(P / "build/voice.wav")); voice[:min(N, len(narr))] = narr[:N]
vr = np.sqrt(np.mean(voice[np.abs(voice) > .01] ** 2))
lp = lambda x, fc: lfilter([1 - np.exp(-2 * np.pi * fc / SR)], [1, -np.exp(-2 * np.pi * fc / SR)], x).astype(np.float32)
bp = lambda x, lo, hi: lp(x, hi) - lp(x, lo)

q = {k: A(*v) for k, v in {
    "board": (r"доска", "n01"), "prop": (r"пропеллером", "n01"), "none": (r"ничего", "n01"),
    "wheels": (r"колеса|колёса", "n02"), "rush": (r"несется|несётся", "n02"), "nofly": (r"взлетает", "n02"),
    "wings": (r"крылья", "n03"), "down": (r"вниз", "n03"), "push": (r"толкает", "n03"), "up": (r"вверх", "n03"),
    "fly": (r"летите", "n04"), "spin": (r"крутит", "n04"), "tail": (r"хвост", "n06"), "even": (r"ровно", "n06"), "feather": (r"перья", "n06"), "arrow": (r"стрелу", "n06"),
    "only": (r"только", "n07"), "mnt": (r"гора", "n07"), "rud": (r"рули", "n08"), "pull": (r"себя", "n08"), "side": (r"вбок", "n08"),
    "flies": (r"мошки", "n09"), "cabin": (r"кабина", "n09"), "gear": (r"шасси", "n10"), "spr": (r"пружинами", "n10"),
    "drag": (r"тормозят", "n11"), "retr": (r"убираются", "n11"), "vil": (r"деревни", "n12"), "tanks": (r"баки", "n12"), "inw": (r"^крылья", "n12"),
    "dead": (r"глохнет", "n13"), "hush": (r"тишина", "n13"), "glide": (r"планировать", "n14"), "two": (r"^два", "n14"),
    "cloud": (r"облако", "n15"), "blind": (r"видно", "n15"), "inst": (r"приборы", "n15"), "alt": (r"высоту", "n15"), "hor": (r"^верх", "n15"),
    "breath": (r"дышать", "n16"), "seal": (r"герметичной", "n16"), "pump": (r"качаете", "n16"),
    "friends": (r"друзья", "n17"), "longer": (r"удлиняете", "n17"), "seats": (r"кресла", "n17"),
    "jars": (r"банок", "n18"), "cargo": (r"багажный", "n18"), "plane": (r"самолет|самолёт", "n19")}.items()}

# ---------- пропеллер: частота лопастей f(t), громкость, ветер ----------
f0, eg, wd = (np.zeros(N, np.float32) for _ in range(3))


def rng_set(a, b, fa, fb, g=1.0, w=0.0):
    i, j = int(max(0, a) * SR), min(N, int(b * SR))
    if j <= i: return
    f0[i:j] = np.linspace(fa, fb, j - i); eg[i:j] = g; wd[i:j] = w


st = lambda i: S(i) - .15
crash_t = S("n05") - (.06 if TT else .13)
dead = q["dead"] - .1
rng_set(q["prop"], st("n02"), 14, 16, .35)
rng_set(q["wheels"], q["rush"] - .35, 26, 40, .7); rng_set(q["rush"] - .35, st("n03"), 40, 70, 1.0, .3)
rng_set(st("n03"), st("n04"), 62, 82, 1.0, .35); rng_set(st("n04"), q["spin"], 80, 80, .9, .6); rng_set(q["spin"], crash_t, 80, 118, 1.0, 1.0)
rng_set(q["even"] - .15, st("n09"), 74, 76, .8, .5); rng_set(q["pull"] - .1, q["pull"] + 1.6, 66, 84, .95, .6)
rng_set(st("n09"), q["cabin"] + .1, 76, 76, .8, 1.0); rng_set(q["cabin"] + .1, st("n10"), 76, 76, .5, .12)
rng_set(st("n10"), st("n11"), 60, 40, .6, .2); rng_set(st("n11"), q["retr"] + .4, 70, 70, .55, .8); rng_set(q["retr"] + .4, st("n12"), 72, 90, .6, .25)
rng_set(st("n12"), st("n13"), 76, 72, .5, .2); rng_set(st("n13"), dead, 70, 44, .8, .2); rng_set(dead, dead + .5, 40, 9, .7, .15)
rng_set(q["hush"] + .7, q["two"] + .4, 0, 0, 0, .35)
rng_set(q["two"] + .4, st("n15"), 60, 92, .8, .3); rng_set(st("n15"), st("n17"), 84, 84, .42, .3); rng_set(S("n19") - .1, DUR, 84, 96, .6, .3)
eg = lp(eg, 6); wd = lp(wd, 4)
ph = np.cumsum(f0) / SR
frac = ph - np.floor(ph)
on = (f0 > 1).astype(np.float32)
saw = (frac * 2 - 1).astype(np.float32) * on
puff = (np.exp(-frac * 6) * on).astype(np.float32)
nz = noise(DUR + .1)[:N]
hum = lp(saw, 650) * .8 + bp(puff, 60, 900) + .35 * bp(nz, 200, 1800) * (.35 + .65 * puff)
hum = norm(hum) * eg
wind = norm(bp(nz, 250, 1500) * (1 + .45 * np.sin(2 * np.pi * .9 * np.arange(N) / SR + 2 * np.sin(np.arange(N) / SR)))) * wd

fx = np.zeros(N, np.float32)
T = lambda d: np.arange(int(d * SR)) / SR


def knock(f=170):
    t = T(.18); return norm(np.sin(2 * np.pi * f * t) * np.exp(-t * 35) + np.sin(2 * np.pi * f * 2.7 * t) * .5 * np.exp(-t * 60) + lp(noise(.18), 3500) * np.exp(-t * 120) * 1.5)


def ratchet(d):
    x = np.zeros(int(d * SR), np.float32); k = 0.0
    while k < d - .02:
        put(x, bp(noise(.012), 1500, 7000) * env(.012, .001, .01), k, 1); k += .045
    return norm(x)


def boing(d=.6, f=180):
    t = T(d); fr = f * (1 + .35 * np.sin(2 * np.pi * 7 * t) * np.exp(-t * 4))
    return norm(np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t * 4.5) * np.minimum(1, t / .005))


def fluff(d=.8):
    t = T(d); x = (bp(noise(d), 300, 3500) * np.exp(-t * 6) * np.minimum(1, t / .01)).astype(np.float32); put(x, norm(thud(.5)), 0, .6); return norm(x)


def flapw(): t = T(.16); return norm(bp(noise(.16), 200, 1600) * np.sin(np.pi * t / .16) ** 2)      # взмах рук
def buzz_fly(d=.5):
    t = T(d); f = 190 + 40 * np.sin(2 * np.pi * 3 * t); return norm(lp(np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)).astype(np.float32), 2500) * np.sin(np.pi * t / d) ** 2)
def cough_motor():
    t = T(.2); return norm((bp(noise(.2), 80, 1200) * 1.4 + np.sin(2 * np.pi * 70 * t)) * np.exp(-t * 18) * np.minimum(1, t / .006))
def cricket():
    x = np.zeros(int(.5 * SR), np.float32)
    for k in range(3):
        t = T(.05); put(x, np.sin(2 * np.pi * 4300 * t) * np.sin(np.pi * t / .05) ** 2, k * .085, 1)
    return norm(x)
def glug():
    x = np.zeros(int(1.0 * SR), np.float32)
    for k in range(6):
        t = T(.11); f = 260 + 60 * k + 900 * t; put(x, np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / .11), k * .13, 1)
    return norm(x)
def hiss(d=.9): t = T(d); return norm(bp(noise(d), 2500, 9000) * np.minimum(1, t / .08) * np.clip((d - t) / .3, 0, 1))
def servo(d=.9): t = T(d); return norm((np.sin(2 * np.pi * np.cumsum(310 + 90 * t / d) / SR) + .4 * bp(noise(d), 800, 3000)) * env(d, .04, .08, 1.0))
def jar(): t = T(.25); f = 2100 + 900 * rng.random(); return norm((np.sin(2 * np.pi * f * t) + .5 * np.sin(2 * np.pi * f * 1.52 * t)) * np.exp(-t * 28))
def click(): return norm(knock(900)[:int(.06 * SR)])
def chime(notes, step=.42, d=1.5):  # гонг аэропорта
    x = np.zeros(int((step * len(notes) + d) * SR), np.float32)
    for k, f in enumerate(notes):
        t = T(d); put(x, (np.sin(2 * np.pi * f * t) + .3 * np.sin(4 * np.pi * f * t) + .12 * np.sin(6 * np.pi * f * t)) * np.exp(-t * 3.2) * np.minimum(1, t / .008), k * step, 1)
    return norm(x)
def flapboard(d=.55):  # перекидное табло
    x = np.zeros(int((d + .05) * SR), np.float32); k = 0.0
    while k < d:
        put(x, bp(noise(.014), 900, 5200) * env(.014, .001, .012), k, .5 + .5 * rng.random()); k += .016 + .014 * rng.random()
    return norm(x)


for i in [f"n{k:02d}" for k in range(2, 20)]:
    if i != "n05": put(fx, whoosh(.35, 400, 2600, .6), S(i) - .4, .09)
# n01
if TT: put(fx, chime((784, 988, 1175)), 0.0, .28); put(fx, whoosh(.4, 400, 2400, .6), 1.7, .16)
put(fx, pop(), q["board"] - .05, .3); put(fx, pop(), q["prop"] - .05, .3); put(fx, slide_whistle(.45, 900, 450), q["none"], .13)
# n02: колёса, разгон, машет руками
for k in range(3): put(fx, pop(), q["wheels"] - .2 + k * .14, .24)
put(fx, ratchet(.4), q["wheels"], .12)
for k in range(8): put(fx, flapw(), q["nofly"] - .9 + k * .18, .32)
put(fx, buzzer(.35), q["nofly"] + .1, .09)
# n03: крылья, воздух
put(fx, pop(), q["wings"] - .1, .32); put(fx, thud(.35), q["wings"] + .12, .3); put(fx, whoosh(.7, 1800, 350, .4), q["down"] - .15, .2); put(fx, whoosh(1.0, 300, 2600, .8), q["push"], .22)
put(fx, shimmer(.8), q["up"] - .1, .16)
# n04–n05: кувырком и в стог
put(fx, ding(1568, .5), q["fly"], .13); put(fx, slide_whistle(max(.8, crash_t - q["spin"] - .1), 1300, 260), q["spin"], .2)
put(fx, fluff(.95), crash_t, .95); put(fx, thud(.6), crash_t, .7); put(fx, slide_whistle(.4, 500, 900), crash_t + .75, .06)
for k in range(3): put(fx, ding(2093 + 200 * k, .25), crash_t + .4 + k * .14, .06)
# n06–n08: хвост, стрела, гора, рули
put(fx, pop(), q["tail"] - .1, .32); put(fx, ratchet(.35), q["tail"] + .1, .12); put(fx, whoosh(.3, 900, 3500, .3), q["feather"], .18); put(fx, knock(260), q["arrow"] + .25, .35); put(fx, ding(1568, .4), q["arrow"] + .3, .1)
put(fx, buzzer(.3), q["only"], .07); put(fx, slide_whistle(.4, 500, 1100), q["mnt"], .14)
put(fx, pop(), q["rud"] - .1, .32); put(fx, creak(.4), q["pull"], .16); put(fx, whoosh(1.2, 300, 3000, .6), q["pull"] + .2, .22); put(fx, whoosh(.9, 2200, 500, .5), q["side"] - .1, .2)
# n09: мошки, кабина
for k in range(5): put(fx, buzz_fly(.4), S("n09") + .5 + k * .27, .1)
put(fx, ptoo(), q["flies"] + .3, .22); put(fx, ptoo(), q["flies"] + .7, .2); put(fx, pop(), q["cabin"] - .1, .32); put(fx, thud(.35), q["cabin"] + .3, .4)
# n10: козлит на посадке, пружины
b = st("n10")
for dt, g, fr in ((.52, .5, 150), (1.27, .4, 175), (1.97, .28, 200)):
    if b + dt < q["gear"] - .2: put(fx, boing(.55, fr), b + dt, g); put(fx, thud(.25), b + dt, g * .7)
put(fx, pop(), q["gear"] - .1, .3); put(fx, boing(.8, 120), q["spr"] + .12, .32); put(fx, ding(1318, .4), q["spr"] + .4, .1)
# n11: колёса убираются
put(fx, servo(.9), q["retr"] - .1, .15); put(fx, click(), q["retr"] + .85, .4); put(fx, whoosh(.8, 400, 3400, .5), q["retr"] + .75, .2)
# n12: топливо
for k in range(3): put(fx, beep(880, .1), q["vil"] - .3 + k * .22, .07)
put(fx, whoosh(.5, 400, 1800, .5), q["tanks"] - .2, .18); put(fx, thud(.35), q["inw"] + .2, .35); put(fx, glug(), q["inw"] + .1, .16)
# n13: чихает, глохнет, тишина
for k in range(4): put(fx, cough_motor(), st("n13") + .25 + k * .24, .4)
put(fx, cough_motor(), dead + .05, .5); put(fx, slide_whistle(.7, 420, 150), dead + .1, .08)
put(fx, cricket(), q["hush"] + .42, .035)
# n14: планирует → два мотора
put(fx, whoosh(1.3, 500, 1300, .5), q["glide"] - .3, .14); put(fx, pop(), q["two"] - .2, .3); put(fx, pop(), q["two"], .3)
for k in range(3): put(fx, cough_motor(), q["two"] + .15 + k * .12, .35)
# n15: облако и приборы
put(fx, whoosh(1.0, 300, 1500, .5), q["cloud"] - .3, .16); put(fx, slide_whistle(.5, 500, 350), q["blind"], .08)
put(fx, click(), q["inst"] + .05, .35); put(fx, click(), q["inst"] + .22, .35); put(fx, beep(990, .12), q["alt"], .07); put(fx, ding(1568, .4), q["hor"] + .3, .1)
# n16: воздух
for k in range(3): put(fx, norm(bp(noise(.3), 500, 2200) * np.sin(np.pi * T(.3) / .3) ** 2), q["breath"] - .8 + k * .5, .1)
put(fx, pop(), q["seal"] - .1, .3); put(fx, thud(.35), q["seal"] + .25, .35); put(fx, hiss(1.1), q["pump"] - .1, .12); put(fx, ding(1568, .5), q["pump"] + .7, .12)
# n17–n18: друзья, кресла, огурцы
for k in range(5): put(fx, norm(lp(noise(.08), 600) * env(.08, .005, .07)), q["friends"] - .3 + k * .25, .18)
put(fx, creak(.8), q["longer"] - .1, .24); put(fx, ratchet(.5), q["longer"] + .3, .1); put(fx, pop(), q["seats"] - .1, .3); put(fx, thud(.3), q["seats"] + .2, .3)
for k in range(9): put(fx, jar(), q["jars"] - .5 + k * .07, .06)
put(fx, creak(.4), q["cargo"], .2)
for k in range(6):
    put(fx, whoosh(.25, 500, 2000, .5), q["cargo"] + .4 + k * .14, .08); put(fx, thud(.2), q["cargo"] + .8 + k * .14, .22); put(fx, jar(), q["cargo"] + .82 + k * .14, .07)
put(fx, thud(.3), Ee("n18") + .12, .28)
# n19: финал
put(fx, shimmer(1.6), S("n19"), .28)
for f in (1046, 1318, 1568): put(fx, ding(f, 1.2), q["plane"] + .1, .15)
if TT:
    put(fx, thud(.5), q["plane"] + .3, .7); put(fx, chime((784, 988, 1175), .28, 1.2), Ee("n19") + .3, .16)
    words = json.loads(os.popen(f"node {P.parent}/plane2d/board_times.js {P}/build/data.json").read())
    for t0 in words: put(fx, flapboard(), t0, .13)

# ---------- музыка: обрывается вместе с мотором, возвращается с двумя моторами ----------
back = q["two"] + .35
mus = load(music_f, float(music_from), DUR + .2)[:N]
music = np.zeros(N, np.float32); music[:len(mus)] = mus
win = int(1.5 * SR); kern = np.ones(win, np.float32) / win
rms = np.sqrt(np.convolve(music ** 2, kern, mode="same") + 1e-9)
music *= (rms / rms.max()) ** -.6 / ((rms / rms.max()) ** -.6).max()
music /= (np.sqrt(np.mean(music ** 2)) + 1e-9)
ve = np.convolve(np.abs(voice), np.ones(int(.3 * SR), np.float32) / int(.3 * SR), mode="same")
duck = 1 - .35 * np.clip(ve / (ve.max() * .25), 0, 1)
tt = np.arange(N) / SR
fade = np.minimum(1, tt / .4) * np.clip((DUR - tt) / 1.2, 0, 1)
gate = np.where(tt < dead + .05, 1, np.where(tt < back, np.clip(1 - (tt - dead - .05) / .35, 0, 1), np.clip((tt - back) / .5, 0, 1)))
MUSIC_DB = float(os.environ.get("MUSIC_DB", 12))
mix = voice + music * vr * 10 ** (-MUSIC_DB / 20) * fade * gate * duck + fx * vr * 1.9 + (hum * .42 + wind * .5) * vr * duck * np.clip((DUR - tt) / .8, 0, 1)
if os.environ.get("STEMS"):
    np.save(P / "build/stem_voice.npy", voice); np.save(P / "build/stem_bed.npy", (mix - voice).astype(np.float32))
finish(mix.astype(np.float32), video_f, out_f)
print("ok", out_f, round(DUR, 2), "s")
