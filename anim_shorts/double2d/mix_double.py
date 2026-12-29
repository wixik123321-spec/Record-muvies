"""Звук шорта «100 000 $ или 50 центов»: диктор + PD-музыка (Григ, «В пещере горного короля»: крадётся, а с дня 18 — в полную силу)
+ синтезированные эффекты: монеты, касса, листание календаря, мотор, вечеринка, моль, дождь.
python3 mix_double.py VIDEO.mp4 OUT.mp4 MUSIC_FILE DROP_AT   (DROP_AT — секунда записи, где вступает громкая часть; попадает на начало n11)"""
import json, os, re, subprocess, sys
from pathlib import Path
import numpy as np
from scipy.signal import lfilter

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "engine"))
from sfx import *  # noqa

P = Path(__file__).resolve().parent
video_f, out_f, music_f, drop_at = sys.argv[1:5]
DUR = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", video_f], capture_output=True, text=True).stdout)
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
T = lambda d: np.arange(int(d * SR)) / SR
fx = np.zeros(N, np.float32)

q = {k: A(*v) for k, v in {
    "cents": (r"пятьдесят", "n01"), "dbl": (r"удваива", "n01"), "which": (r"^что", "n01"), "grab": (r"забрал", "n02"), "coin": (r"пятьдесят", "n02"),
    "thirty": (r"тридцать", "n03"), "regret": (r"пожалеет", "n03"), "car": (r"спортивную", "n04"), "gum": (r"^а$", "n04"), "gumw": (r"жвачку", "n04"), "wait": (r"^он$", "n04"),
    "watch": (r"золотые", "n05"), "one": (r"один", "n05"), "party": (r"устраивает", "n06"), "l6": (r"^у$", "n06"), "two": (r"^два", "n06"),
    "t32": (r"32|тридцать", "n07"), "pizza": (r"^«?на$", "n07"), "laugh": (r"сме[её]тся", "n07"), "v256": (r"256|двести", "n08"), "cent": (r"цента", "n08"),
    "last": (r"последний", "n09"), "eight": (r"больше", "n09"), "best": (r"самое", "n10"), "sell": (r"прода[её]т", "n11"), "v65": (r"65|шестьдесят", "n11"),
    "v131": (r"131|сто", "n12"), "more": (r"^это", "n12"), "mill": (r"миллионер", "n13"), "v8": (r"восемь", "n14"), "v67": (r"67|шестьдесят", "n15"), "v268": (r"268|двести", "n16"), "dol": (r"миллионов", "n16"),
    "half": (r"половина", "n17"), "wal": (r"пустой", "n18"), "think": (r"думает", "n18"), "c50": (r"пятьдесят", "n18"), "you": (r"^вы\?", "n19")}.items()}


def clink(f=None, d=.32):  # монета
    f = f or 3300 + 900 * rng.random(); t = T(d)
    return norm(sum(a * np.sin(2 * np.pi * f * k * t) * np.exp(-t * r) for k, a, r in ((1, 1, 16), (1.47, .7, 21), (2.09, .5, 28), (2.76, .3, 36))) + bp(noise(d), 4000, 12000) * np.exp(-t * 160))
def coins(n, d, f=None):
    x = np.zeros(int((d + .4) * SR), np.float32)
    for k in range(n): put(x, clink(f), d * (k + .4 * rng.random()) / max(1, n), .5 + .5 * rng.random())
    return norm(x)
def register():  # касса: щелчок, ящик, звонок
    x = np.zeros(int(1.0 * SR), np.float32); t = T(.05); put(x, bp(noise(.05), 900, 5000) * np.exp(-t * 90), 0, 1); t = T(.14); put(x, bp(noise(.14), 300, 2600) * np.sin(np.pi * t / .14), .06, .45)
    t = T(.75); put(x, (np.sin(2 * np.pi * 2093 * t) + .6 * np.sin(2 * np.pi * 2637 * t) + .3 * np.sin(2 * np.pi * 4186 * t)) * np.exp(-t * 5.5), .17, .42); return norm(x)
def page():  # лист календаря
    t = T(.13); return norm(bp(noise(.13), 1200, 7500) * np.sin(np.pi * np.minimum(1, t / .13)) ** 1.5 * (1 + .6 * np.sin(2 * np.pi * 60 * t)))
def rev(d=1.4):  # мотор спорткара
    t = T(d); f = 55 + 85 * np.exp(-((t - .35) / .22) ** 2) + 100 * np.exp(-((t - .95) / .26) ** 2); ph = np.cumsum(f) / SR; s = (ph % 1) * 2 - 1 + .6 * (((ph * 2) % 1) * 2 - 1)
    return norm(lp(s.astype(np.float32), 900) * np.minimum(1, t / .06) * np.clip((d - t) / .4, 0, 1))
def crowd(d):  # гул вечеринки + хлопушка
    t = T(d); x = bp(noise(d), 350, 1900) * (1 + .35 * np.sin(2 * np.pi * 5.3 * t) * np.sin(2 * np.pi * 1.7 * t)); return norm(x * np.minimum(1, t / .25) * np.clip((d - t) / .4, 0, 1))
def popper():
    t = T(.5); return norm(bp(noise(.5), 500, 8000) * np.exp(-t * 22) + .35 * bp(noise(.5), 3000, 11000) * np.exp(-t * 7) * (t > .04))
def flutter(d=.7): t = T(d); return norm(bp(noise(d), 900, 4500) * np.abs(np.sin(2 * np.pi * 13 * t)) ** 3 * np.sin(np.pi * t / d))
def tick(): t = T(.04); return norm(bp(noise(.04), 1500, 6000) * np.exp(-t * 130) + .5 * np.sin(2 * np.pi * 1900 * t) * np.exp(-t * 120))
def bills(d=.7):
    x = np.zeros(int((d + .15) * SR), np.float32); k = 0.0
    while k < d: put(x, page(), k, .5 + .5 * rng.random()); k += .045
    return norm(x)
def sub(d=1.6, f0=95, f1=34): t = T(d); f = f1 + (f0 - f1) * np.exp(-t * 4); return norm(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 2.4) * np.minimum(1, t / .008))
def riser(d): t = T(d); return norm(bp(noise(d), 500, 6500) * (t / d) ** 2.4 + .35 * np.sin(2 * np.pi * np.cumsum(180 * 4 ** (t / d)) / SR) * (t / d) ** 2)


lead = .14
iris = ["n02", "n03", "n04", "n10", "n11", "n12", "n13", "n14", "n17", "n18", "n19"]
for i in iris: put(fx, whoosh(.45, 400, 3000, .6), S(i) - lead - .05, .16)
DAYS = {"n04": 1, "n05": 2, "n06": 3, "n07": 7, "n08": 10, "n09": 15, "n11": 18, "n12": 19, "n13": 22, "n14": 25, "n15": 28, "n16": 30}
prev = 0
for i, d in DAYS.items():
    n = d - prev; span = min(1.1, .22 * n); prev = d
    for k in range(n): put(fx, page(), S(i) - .1 + span * k / n, .2)
# n01
put(fx, sub(1.2, 80, 40), 0.0, .3); put(fx, shimmer(.9), .05, .12); put(fx, clink(3500, .5), q["cents"], .22)
for k, m in enumerate((1, 2, 4)): put(fx, coins(m, .1), q["dbl"] + k * .3, .18 + .03 * k)
put(fx, pop(), q["which"], .24)
# n02
put(fx, whoosh(.4, 400, 2400, .6), q["grab"] - .45, .18); put(fx, thud(.35), q["grab"] + .05, .42); put(fx, bills(.6), q["grab"] + .1, .13); put(fx, register(), q["grab"] + .12, .14)
put(fx, clink(3300, .5), q["coin"] + .72, .26); put(fx, clink(3700, .4), q["coin"] + .86, .12)
# n03
for k in range(16): put(fx, page(), S("n03") - .1 + k * .085, .16)
put(fx, sub(1.5), q["thirty"] - .05, .45); put(fx, sub(1.8, 70, 30), q["regret"] - .25, .5)
# n04
put(fx, rev(), S("n04") + .15, .2); put(fx, register(), q["car"] + .1, .16); put(fx, pop(), q["gum"] - .1, .2); put(fx, buzzer(.28), q["gumw"] + .1, .06)
for k in range(5): put(fx, tick(), q["wait"] + .15 + k * .24, .2)
# n05–n06
put(fx, shimmer(.9), q["watch"] - .1, .16); put(fx, register(), q["watch"] + .15, .15); put(fx, clink(3400, .5), q["one"] + .3, .24); put(fx, clink(3800, .4), q["one"] + .38, .14)
put(fx, crowd(max(.8, q["l6"] - S("n06") + .1)), S("n06") - .1, .075); put(fx, popper(), S("n06") + .05, .2); put(fx, popper(), q["party"] + .8, .16); put(fx, register(), q["party"] + .1, .13); put(fx, coins(2, .12), q["two"] + .05, .2)
# n07–n09
put(fx, coins(9, .55), q["t32"] - .1, .17); put(fx, pop(), q["pizza"] - .05, .26); put(fx, slide_whistle(.35, 700, 500), q["laugh"] + .1, .05)
put(fx, bills(.5), q["v256"], .14); put(fx, ding(1568, .5), q["cent"] - .1, .1)
put(fx, slide_whistle(.7, 520, 170), q["last"] + .05, .1); put(fx, clink(2700, .5), q["last"] + .35, .12); put(fx, flutter(.9), q["last"] + .5, .1); put(fx, bills(.7), q["eight"] - .1, .16); put(fx, register(), q["eight"] + .1, .12)
# n10: разгон к вступлению оркестра
put(fx, riser(max(.7, S("n11") - q["best"] - .12)), q["best"], .2)
put(fx, sub(1.6), S("n11") - .1, .6)
# n11–n16
put(fx, register(), q["sell"] + .45, .13); put(fx, bills(.6), q["v65"] - .2, .16); put(fx, whoosh(1.1, 300, 2600, .85), q["v131"] - .3, .2); put(fx, thud(.4), q["v131"] + 1.05, .35); put(fx, ding(1318, .6), q["more"], .13); put(fx, ding(1760, .7), q["more"] + .1, .13)
put(fx, popper(), q["mill"], .24); put(fx, coins(12, .7), q["mill"] + .05, .17); put(fx, shimmer(1.1), q["mill"], .18)
for i, k, g in (("n14", "v8", .3), ("n15", "v67", .36), ("n16", "v268", .42)):
    put(fx, whoosh(1.0, 250, 2200, .8), S(i) - .15, .16); put(fx, bills(1.0), S(i), .12); put(fx, sub(1.5), q[k] - .03, g); put(fx, coins(10, .7), q[k], .11)
put(fx, popper(), q["v268"], .17); put(fx, popper(), q["dol"], .16); put(fx, shimmer(1.5), q["dol"], .2)
# n17–n19
for k in range(4): put(fx, pop(), S("n17") + .05 + k * .09, .16)
put(fx, whoosh(1.0, 300, 2800, .85), q["half"] - .1, .2); put(fx, thud(.45), q["half"] + .85, .42); put(fx, register(), q["half"] + .55, .14)
rs, re_ = S("n18") - .2, S("n19") - .1
r = bp(noise(re_ - rs), 700, 6500); t = np.arange(len(r)) / SR; r *= np.minimum(1, t / .4) * np.clip((re_ - rs - t) / .35, 0, 1); put(fx, norm(r), rs, .16)
put(fx, flutter(.8), q["wal"], .07); put(fx, pop(), q["think"] - .05, .22); put(fx, clink(3300, .6), q["c50"] + .05, .24)
put(fx, shimmer(.9), S("n19"), .12); put(fx, pop(), S("n19") + .2, .2); put(fx, pop(), S("n19") + .32, .2); put(fx, ding(1568, .6), q["you"], .12); put(fx, pop(), Ee("n19") + .12, .24)

# ---------- музыка: одна непрерывная запись, громкое вступление — на начало n11 ----------
start = float(drop_at) - (S("n11") - .1)
if start < 0: sys.exit("записи не хватает начала")
mus = load(music_f, start, DUR + .2)[:N]; music = np.zeros(N, np.float32); music[:len(mus)] = mus
tt = np.arange(N) / SR; win = int(1.2 * SR); r = np.sqrt(np.convolve(music ** 2, np.ones(win, np.float32) / win, mode="same") + 1e-9)
i11 = int((S("n11") - .1) * SR); lvl = np.where(tt < S("n11") - .1, .95, 1.0); lvl = np.where(tt > S("n18") - .3, .6, lvl); lvl = np.where(tt > S("n19") - .1, .85, lvl); lvl = lp(lvl.astype(np.float32), 5)
loud = np.median(r[i11:]); music = music * np.minimum(40, (loud / r)) ** .85 * lvl; music /= np.sqrt(np.mean(music[i11:] ** 2)) + 1e-9
ve = np.convolve(np.abs(voice), np.ones(int(.3 * SR), np.float32) / int(.3 * SR), mode="same"); duck = 1 - .4 * np.clip(ve / (ve.max() * .25), 0, 1)
fade = np.minimum(1, tt / .25) * np.clip((DUR - tt) / .5, 0, 1)
MUSIC_DB = float(os.environ.get("MUSIC_DB", 11))
bed = music * vr * 10 ** (-MUSIC_DB / 20) * fade * duck + fx * vr * 1.8 * (1 - .15 * np.clip(ve / (ve.max() * .25), 0, 1))
if os.environ.get("STEMS"): np.save(P / "build/stem_voice.npy", voice); np.save(P / "build/stem_bed.npy", bed.astype(np.float32))
finish((voice + bed).astype(np.float32), video_f, out_f)
print("ok", out_f, round(DUR, 2), "s; музыка с", round(start, 2))
