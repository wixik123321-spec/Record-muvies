"""Звук 3D-шорта «Строим машину»: диктор + PD-марш (Суза, «The Washington Post», оркестр морской пехоты США)
+ синтезированные эффекты: тарахтение мотора (обороты по сценам), удары, пружины, тормоза, дождь, дворники, кашель, гудок.
python3 mix_motor.py VIDEO.mp4 OUT.mp4 MUSIC_FILE MUSIC_FROM"""
import json, re, subprocess, sys
from pathlib import Path
import numpy as np
from scipy.signal import lfilter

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


def A(rx, i, d=0.0):  # слово диктора по регулярке внутри реплики i (как NWA в сцене)
    w = next((w for w in D["cap"] if S(i) - .05 <= w["s"] <= Ee(i) + .05 and re.search(rx, w["w"].lower())), None)
    return w["s"] if w else S(i) + d


voice = np.zeros(N, np.float32)
narr = load(str(P / "build/voice.wav")); voice[:min(N, len(narr))] = narr[:N]
vr = np.sqrt(np.mean(voice[np.abs(voice) > .01] ** 2))
lp = lambda x, fc: lfilter([1 - np.exp(-2 * np.pi * fc / SR)], [1, -np.exp(-2 * np.pi * fc / SR)], x).astype(np.float32)
bp = lambda x, lo, hi: lp(x, hi) - lp(x, lo)

# ---------- мотор: «пук-пук» с частотой вспышек f(t) ----------
rpm = np.zeros(N, np.float32)   # частота вспышек, Гц (0 — заглушен)
eg = np.zeros(N, np.float32)    # громкость


def seg_set(a, b, f0, f1, g=1.0):
    i, j = int(a * SR), min(N, int(b * SR))
    if j <= i: return
    k = np.linspace(0, 1, j - i, dtype=np.float32); rpm[i:j] = f0 + (f1 - f0) * k; eg[i:j] = g


q = {k: A(*v) for k, v in {
    "motor": (r"мотор", "n01"), "board": (r"доска", "n01"), "none": (r"ничего", "n01"),
    "put": (r"ставите", "n02"), "wheels": (r"колеса|колёса", "n02"),
    "start": (r"заводится", "n03"), "straight": (r"прямо", "n03"), "fence": (r"забор", "n03"),
    "steer": (r"руль", "n04"), "bump": (r"кочке", "n05"), "teeth": (r"зубы", "n05"),
    "springs": (r"пружины", "n06"), "smooth": (r"почти", "n06"), "fast": (r"быстрее", "n07"), "stop": (r"остановиться", "n07"),
    "brakes": (r"тормоза", "n09"), "pedal": (r"педаль", "n09"), "stopped": (r"останавливаетесь", "n09"),
    "hill": (r"горке", "n10"), "weak": (r"тянет", "n10"), "stall": (r"глохнет", "n10"),
    "gear": (r"коробку", "n11"), "low": (r"низкой", "n11"), "over": (r"позади", "n11"),
    "rain": (r"дождь", "n12"), "roof": (r"крышу", "n12"), "glass": (r"стекло", "n12"),
    "blind": (r"видно", "n13"), "wipers": (r"дворники", "n13"), "dark": (r"темнеет", "n14"), "lights": (r"фары", "n14"),
    "face": (r"лицо", "n15"), "pipe": (r"трубу", "n15"), "muff": (r"глушитель", "n15"),
    "hard": (r"торможении", "n16"), "belt": (r"ремень", "n16"),
    "friends": (r"друзья", "n17"), "longer": (r"удлиняете", "n17"), "seats": (r"сиденья", "n17"),
    "seed": (r"рассаду", "n18"), "trunk": (r"багажник", "n18"), "car": (r"автомобиль", "n19")}.items()}
cr = q["fence"] + .05
hay = S("n08") - .1
br = q["pedal"] + .1
h1 = q["hard"] + .1
seg_set(q["start"] + .35, cr, 9, 16, 1.0)                    # n03 тарахтит прямо в забор
seg_set(S("n04") - .15, S("n07") - .15, 15, 15, .8)
seg_set(S("n07") - .15, Ee("n07") + .3, 15, 34, 1.0)       # n07 разгон
seg_set(Ee("n07") + .3, hay, 34, 36, 1.0)
seg_set(S("n09") - .15, br, 22, 20, .9); seg_set(br, br + 1.3, 20, 11, .8); seg_set(br + 1.3, Ee("n09") + .3, 11, 11, .6)
seg_set(S("n10") - .15, q["weak"], 18, 13, 1.0); seg_set(q["weak"], q["stall"] + .25, 13, 5, 1.0)   # пыхтит и глохнет
seg_set(q["low"] - .1, Ee("n11") + .3, 12, 18, 1.0)
seg_set(S("n12") - .15, S("n16") - .15, 15, 15, .75)
seg_set(S("n16") - .15, h1, 17, 12, .8); seg_set(q["belt"] + .2, Ee("n16") + .3, 13, 15, .7)
seg_set(S("n19") + .5, DUR, 14, 24, .8)
eg = lp(eg, 12)                    # сглаженные включения/выключения
rpm = np.maximum(rpm, 0)
mute_after_pipe = np.ones(N, np.float32); mute_after_pipe[int((q["muff"] + .2) * SR):] = .55   # глушитель
ph = np.cumsum(rpm) / SR
frac = ph - np.floor(ph)
puff = np.exp(-frac * 9) * (rpm > 1)
motor = bp(puff.astype(np.float32) + .15 * noise(DUR)[:N] * puff, 50, 700)
motor += .35 * bp(puff.astype(np.float32), 600, 2200) * (1 - (mute_after_pipe < 1))
motor = norm(motor) * eg * mute_after_pipe

fx = np.zeros(N, np.float32)


def knock(f=170):
    t = np.arange(int(.18 * SR)) / SR
    return norm(np.sin(2 * np.pi * f * t) * np.exp(-t * 35) + np.sin(2 * np.pi * f * 2.7 * t) * .5 * np.exp(-t * 60) + lp(noise(.18), 3500) * np.exp(-t * 120) * 1.5)


def crash(d=1.0):  # доски/дерево: удар + треск
    t = np.arange(int(d * SR)) / SR; x = lp(noise(d), 900) * np.exp(-t * 5) * 1.5
    for k in range(14):
        c = knock(150 + 90 * rng.random()); put(x, c * (.3 + .6 * rng.random()), .03 + k * .05 * (1 + rng.random()), 1)
    put(x, norm(thud(.6)), 0, 1.2); return norm(x)


def ratchet(d):  # трещотка ключа
    x = np.zeros(int(d * SR), np.float32); k = 0.0
    while k < d - .02:
        c = bp(noise(.012), 1500, 7000) * env(.012, .001, .01); put(x, c, k, 1); k += .045
    return norm(x)


def boing(d=.6, f=180):
    t = np.arange(int(d * SR)) / SR; fr = f * (1 + .35 * np.sin(2 * np.pi * 7 * t) * np.exp(-t * 4))
    return norm(np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t * 4.5) * np.minimum(1, t / .005))


def squeal(d=1.0):  # визг тормозов
    t = np.arange(int(d * SR)) / SR; f = 2300 + 180 * np.sin(2 * np.pi * 9 * t) + 300 * (1 - t / d)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) + .3 * np.sin(4 * np.pi * np.cumsum(f) / SR)
    return norm((s + .4 * bp(noise(d), 2000, 6000)) * env(d, .03, .3, 1.0))


def fluff(d=.8):  # удар в сено
    t = np.arange(int(d * SR)) / SR
    x = (bp(noise(d), 300, 3500) * np.exp(-t * 6) * np.minimum(1, t / .01)).astype(np.float32); put(x, norm(thud(.5)), 0, .6); return norm(x)


def rain(d):
    t = np.arange(int(d * SR)) / SR; x = bp(noise(d), 800, 7000) * .4
    for k in range(int(d * 90)):
        c = bp(noise(.01), 2000, 9000) * env(.01, .001, .009); put(x, c * (.3 + rng.random()), rng.random() * (d - .02), 1)
    return norm(x * np.minimum(1, t / .6) * np.clip((d - t) / .6, 0, 1))


def swish(d=.45):  # дворник по стеклу
    t = np.arange(int(d * SR)) / SR; f = 900 + 500 * np.sin(np.pi * t / d)
    sq = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * .15
    return norm((bp(noise(d), 500, 3000) + sq) * np.sin(np.pi * t / d) ** 2)


def cough():
    x = np.zeros(int(.8 * SR), np.float32)
    for k, a in ((0, 1), (.33, .8)):
        t = np.arange(int(.22 * SR)) / SR
        c = (bp(noise(.22), 250, 2200) + .6 * np.sin(2 * np.pi * 160 * t)) * np.exp(-t * 14) * np.minimum(1, t / .008); put(x, c, k, a)
    return norm(x)


def honk(d=.45):
    t = np.arange(int(d * SR)) / SR
    s = sum(np.sign(np.sin(2 * np.pi * f * t)) for f in (392, 494))
    return norm(lp(s.astype(np.float32), 2500) * env(d, .01, .06, 1.0))


def click():
    return norm(knock(900)[:int(.06 * SR)])


def pull_start():  # дёрнуть шнур: «вжик» и пара хлопков
    x = np.zeros(int(.9 * SR), np.float32); put(x, whoosh(.3, 500, 2500, .6), 0, .6)
    for k in range(3): put(x, norm(thud(.2)), .32 + k * .12, .5)
    return norm(x)


# переходы
for i in [f"n{k:02d}" for k in range(2, 20)]:
    if i != "n08": put(fx, whoosh(.35, 400, 2600, .6), S(i) - .4, .09)
# n01–n02
put(fx, pop(), q["motor"] - .05, .3); put(fx, pop(), q["board"] - .05, .3); put(fx, slide_whistle(.45, 900, 450), q["none"], .15)
put(fx, whoosh(.4, 300, 1500, .5), q["put"] - .1, .2); put(fx, thud(.4), q["put"] + .35, .45)
for i in range(4):
    tw = q["wheels"] - .3 + (i * .2 + .1) * 1.2
    put(fx, pop(), tw, .25); put(fx, ratchet(.3), tw + .05, .12)
# n03
put(fx, pull_start(), q["start"] - .1, .45)
put(fx, crash(1.1), cr, .9); put(fx, slide_whistle(.6, 1000, 300), cr + .3, .12)
# n04
put(fx, pop(), q["steer"] - .1, .3); put(fx, ding(1318, .4), q["steer"] + .2, .12)
# n05: кочки и стук зубов
for k in range(4): put(fx, thud(.3), q["bump"] - .5 + k * .62, .35)
for k in range(10): put(fx, knock(1200 + 100 * (k % 3)), q["teeth"] + k * .07, .12)
# n06: пружины
put(fx, pop(), q["springs"] - .1, .3); put(fx, boing(.7, 170), q["springs"] + .1, .35)
for k in range(3): put(fx, boing(.45, 220 + 30 * k), q["smooth"] - .6 + k * .5, .12)
put(fx, ding(1568, .5), q["smooth"] + .2, .15)
# n07–n08: разгон и стог
put(fx, whoosh(1.4, 300, 3500, .9), q["stop"] - .8, .2)
put(fx, fluff(.9), hay, .9); put(fx, thud(.6), hay, .6)
put(fx, buzzer(.35), S("n08") + .1, .1)
# n09: тормоза
put(fx, pop(), q["brakes"] - .1, .3); put(fx, click(), br - .15, .3); put(fx, squeal(1.2), br, .28); put(fx, ding(1318, .5), q["stopped"] + .1, .15)
# n10: горка — пыхтит, глохнет
for k in range(3): put(fx, ptoo(), q["weak"] + k * .45, .25)
put(fx, slide_whistle(.7, 600, 200), q["stall"] + .1, .15)
# n11: коробка передач
put(fx, pop(), q["gear"] - .1, .3); put(fx, clang(.4), q["low"] - .2, .2); put(fx, knock(300), q["low"] - .15, .35)
put(fx, shimmer(.9), q["over"], .2); put(fx, ding(1568, .5), q["over"] + .1, .2)
# n12–n13: дождь, крыша, стекло, дворники
put(fx, rain(S("n14") - q["rain"] + .3), q["rain"] - .3, .28)
put(fx, thud(.4), q["roof"] + .25, .35); put(fx, pop(), q["roof"] - .1, .25); put(fx, ding(2093, .4), q["glass"] + .2, .18)
put(fx, buzzer(.3), q["blind"], .08)
k = q["wipers"]
while k < Ee("n13") + .3:
    put(fx, swish(.5), k, .2); k += .55
# n14: фары
put(fx, click(), q["lights"] + .05, .35); put(fx, shimmer(.7), q["lights"] + .1, .15)
# n15: дым в лицо, труба, глушитель
put(fx, cough(), q["face"] + .1, .45)
put(fx, pop(), q["pipe"] - .1, .3); put(fx, ratchet(.4), q["pipe"] + .2, .12); put(fx, pop(), q["muff"] - .1, .3)
# n16: резкое торможение, ремень
put(fx, squeal(.6), h1, .25); put(fx, thud(.4), h1 + .2, .4); put(fx, slide_whistle(.35, 500, 1200), h1 + .15, .1)
put(fx, click(), q["belt"] + .05, .45); put(fx, click(), q["belt"] + .16, .35); put(fx, ding(1568, .4), q["belt"] + .3, .12)
put(fx, squeal(.4), q["belt"] + .9, .15)
# n17: друзья, удлинение, сиденья
for k in range(6): put(fx, norm(lp(noise(.08), 600) * env(.08, .005, .07)), q["friends"] - .3 + k * .25, .18)
put(fx, creak(.8), q["longer"] - .1, .25); put(fx, ratchet(.5), q["longer"] + .3, .12); put(fx, pop(), q["seats"] - .1, .3)
# n18: рассада, багажник
put(fx, pop(), q["seed"] - .1, .25); put(fx, creak(.5), q["trunk"], .25)
for i in range(3): put(fx, whoosh(.3, 500, 2000, .5), q["trunk"] + .3 + i * .25, .12); put(fx, thud(.25), q["trunk"] + .75 + i * .25, .25)
put(fx, thud(.3), Ee("n18") - .1, .25)
# n19: финал
for k in range(6): put(fx, pop(), q["car"] - .5 + k * .12, .22)
put(fx, shimmer(1.6), S("n19"), .3)
for f0 in (1046, 1318, 1568): put(fx, ding(f0, 1.2), q["car"] + .1, .18)
put(fx, honk(.3), q["car"] + .5, .35); put(fx, honk(.5), q["car"] + .9, .35)

# ---------- музыка ----------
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
MUSIC_DB = float(__import__("os").environ.get("MUSIC_DB", 12))
mix = voice + music * vr * 10 ** (-MUSIC_DB / 20) * fade * duck + fx * vr * 1.9 + motor * vr * .6 * duck
if __import__("os").environ.get("STEMS"):
    np.save(P / "build/stem_voice.npy", voice); np.save(P / "build/stem_bed.npy", (mix - voice).astype(np.float32))
finish(mix, video_f, out_f)
print("ok", out_f, round(DUR, 2), "s")
