"""Звук лонга «Профессии, которых больше нет»: голоса (build/voice.wav) + PD-записи музыки по главам (с «подныриванием» под голос)
+ синтезированные эффекты по событиям таймлайна (build/events.json) и по словам реплик.
python3 mix_jobs.py [VIDEO.mp4 OUT.mp4] → build/mix.wav"""
import json, os, re, sys, wave
from pathlib import Path
import numpy as np
from scipy.signal import butter, sosfilt
P = Path(__file__).resolve().parent; B = P / "build"; M = P.parent / "tesla3d/build/music"; sys.path.insert(0, str(P.parent / "engine"))
import sfx
from sfx import SR, load, put, noise, norm, env, whoosh, tone, shimmer, pop, thud, ding, slide_whistle, beep, buzzer, creak, splash, gulp, squish, clang
D = json.loads((B / "data.json").read_text()); X = json.loads((B / "events.json").read_text()); DUR = D["dur"]; N = int(DUR * SR) + SR; IT = D["items"]; CARD = {c["id"]: c for c in D["cards"]}; rng = np.random.default_rng(5)
bp = lambda x, lo, hi, o=2: sosfilt(butter(o, [lo, hi], btype="band", fs=SR, output="sos"), x).astype(np.float32)
lp = lambda x, fc, o=2: sosfilt(butter(o, fc, btype="low", fs=SR, output="sos"), x).astype(np.float32)
T = lambda d: np.arange(int(d * SR)) / SR
S = lambda i: IT[i]["s"]; Ee = lambda i: IT[i]["e"]
def W(i, rx, d=0.0):
    w = next((w for w in D["cap"] if w["line"] == i and re.search(rx, w["w"].lower())), None)
    if not w: print("нет слова", i, rx)
    return w["s"] if w else S(i) + d
def fade(x, a=.3, b=.6):
    x = x.copy(); na, nb = min(len(x), int(a * SR)), min(len(x), int(b * SR))
    if na: x[:na] *= np.linspace(0, 1, na)
    if nb: x[-nb:] *= np.linspace(1, 0, nb)
    return x
voice = load(str(B / "voice.wav")); voice = np.pad(voice, (0, max(0, N - len(voice))))[:N]
# ---------- музыка ----------
def agc(m, db, win=2.0):
    hop = int(.1 * SR); n = max(1, len(m) // hop); r = np.sqrt(np.array([np.mean(m[i * hop:(i + 1) * hop] ** 2) for i in range(n)]) + 1e-10); k = int(win / .1); rs = np.convolve(r, np.ones(k) / k, mode="same")
    g = np.clip(10 ** (db / 20) / np.maximum(rs, 10 ** (-48 / 20)), .15, 5); g = np.convolve(g, np.ones(k) / k, mode="same"); ge = np.repeat(g, hop); return (m * np.pad(ge, (0, len(m) - len(ge)), mode="edge")).astype(np.float32)
def track(name, ss, d):
    m = load(str(next(M.glob(f"{name}.*"))), ss)
    while len(m) < int(d * SR): c = int(2 * SR); m = np.concatenate([m[:-c], m[-c:] * np.linspace(1, 0, c) + m[:c] * np.linspace(0, 1, c), m[c:]])
    return m[:int(d * SR)]
c = {k: v["s"] for k, v in CARD.items()}
PLAN = [(0, c["1"], "entertainer", 0), (c["1"], c["2"], "morning", 0), (c["2"], c["3"], "gymnopedie", 0), (c["3"], c["4"], "washington_post", 0), (c["4"], c["5"], "maple", 0), (c["5"], c["6"], "mountain_king", 0),
        (c["6"], c["7"], "entertainer", 75), (c["7"], c["8"], "gymnopedie", 75), (c["8"], c["end"], "maple", 62), (c["end"], DUR, "washington_post", 62)]
music = np.zeros(N, np.float32)
for a, b, name, ss in PLAN: put(music, fade(agc(track(name, ss, b - a + 1.2), -20), .5 if a else .05, 1.4), max(0, a - .3))
hop = int(.05 * SR); nf = N // hop; vr = np.sqrt(np.array([np.mean(voice[i * hop:(i + 1) * hop] ** 2) for i in range(nf)]) + 1e-10); act = np.convolve((vr > 10 ** (-42 / 20)).astype(np.float32), np.ones(11) / 11, mode="same") > .05
gdb = np.where(act, -10.5, -3.0)
for k in CARD.values(): gdb[int(k["s"] / .05):int(k["e"] / .05)] = 2.5
g = np.zeros(nf); s = gdb[0]
for i in range(nf): s += (gdb[i] - s) * (.35 if gdb[i] < s else .08); g[i] = s
ge = np.repeat(10 ** (g / 20), hop); music *= np.pad(ge, (0, N - len(ge)), mode="edge").astype(np.float32) * .55; e1 = int((DUR - 1.2) * SR); music[e1:int(DUR * SR)] *= np.linspace(1, 0, int(DUR * SR) - e1); music[int(DUR * SR):] = 0
# ---------- эффекты ----------
fx = np.zeros(N, np.float32); amb = np.zeros(N, np.float32)
click = lambda: norm(tone(.02, 2400, 1800, .004) + bp(noise(.02), 2000, 8000) * .3)
def page(): t = T(.13); return norm(bp(noise(.13), 1200, 7500) * np.sin(np.pi * t / .13) ** 1.5)
def coin(f=None): f = f or 3300 + 900 * rng.random(); t = T(.32); return norm(sum(a * np.sin(2 * np.pi * f * k * t) * np.exp(-t * r) for k, a, r in ((1, 1, 16), (1.47, .7, 21), (2.09, .5, 28))))
def coins(n, d):
    x = np.zeros(int((d + .4) * SR), np.float32)
    for k in range(n): put(x, coin(), d * (k + .4 * rng.random()) / n, .4 + .5 * rng.random())
    return norm(x)
def knock(f=900): t = T(.09); return norm(bp(noise(.09), 600, 3800) * np.exp(-t * 70) + np.sin(2 * np.pi * f * t) * np.exp(-t * 55) * .7)
def bell(d=.9): t = T(d); return norm((np.sin(2 * np.pi * 2350 * t) + .7 * np.sin(2 * np.pi * 3170 * t)) * (np.abs(np.sin(2 * np.pi * 15 * t)) > .35) * np.clip((d - t) / .1, 0, 1))
def crack(): t = T(.3); return norm(bp(noise(.3), 700, 6000) * np.exp(-t * 30) + bp(noise(.3), 200, 1200) * np.exp(-t * 14) * .8)
def saw(d=.35): t = T(d); return norm(bp(noise(d), 900, 4200) * (.55 + .45 * np.sin(2 * np.pi * 34 * t)) * np.sin(np.pi * t / d))
def step(): t = T(.12); return norm(np.sin(2 * np.pi * (75 + 60 * np.exp(-t * 40)) * t) * np.exp(-t * 34) + bp(noise(.12), 700, 3500) * np.exp(-t * 60) * .5)
def hoof(): t = T(.09); return norm(np.sin(2 * np.pi * (420 + 200 * np.exp(-t * 60)) * t) * np.exp(-t * 60) + bp(noise(.09), 500, 2500) * np.exp(-t * 70) * .4)
def motor(d, f=70): t = T(d); ph = np.cumsum(f * (1 + .03 * np.sin(2 * np.pi * 1.3 * t))) / SR; return norm(lp(((ph % 1) * 2 - 1).astype(np.float32), 700) + lp(noise(d), 500) * .4)
def buzz(d=1.0): t = T(d); f = 190 + 22 * np.sin(2 * np.pi * 2.3 * t) + 10 * np.sin(2 * np.pi * 9 * t); ph = np.cumsum(f) / SR; return norm(lp(((ph % 1) * 2 - 1).astype(np.float32), 2600))
def boo(d=1.6): t = T(d); return norm(bp(noise(d), 250, 1300) * (1 + .5 * np.sin(2 * np.pi * 5.1 * t)) * np.minimum(1, t / .2) * np.clip((d - t) / .5, 0, 1))
def chirp(): t = T(.16); f = 3200 + 900 * np.sin(2 * np.pi * 14 * t); return norm(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / .16) ** 2)
def relay(): return norm(np.concatenate([click(), np.zeros(int(.03 * SR), np.float32), click() * .6]))
def AMB(kind, d):
    n = noise(d); t = np.arange(len(n)) / SR
    if kind == "wind": return norm(bp(n, 250, 1300) * (.6 + .4 * np.sin(2 * np.pi * .23 * t) * np.sin(2 * np.pi * .07 * t + 1)))
    if kind == "sea": return norm(lp(n, 700) * (.4 + .6 * np.sin(2 * np.pi * .15 * t) ** 2))
    if kind == "crowd": return norm(bp(n, 300, 1500) * (1 + .4 * np.sin(2 * np.pi * 4.7 * t) * np.sin(2 * np.pi * 1.3 * t)))
    if kind == "hum": return norm(lp(n, 180) + tone(d, 60, 60, 99) * .4)
    if kind == "birds":
        x = np.zeros(len(n), np.float32); k = .3
        while k < d - .3: put(x, chirp(), k, .4 + .5 * rng.random()); k += .25 + 1.1 * rng.random()
        return norm(x)
    if kind == "office":
        x = np.zeros(len(n), np.float32); k = .1
        while k < d - .1: put(x, click(), k, .3 + .5 * rng.random()); k += .09 + .25 * rng.random()
        return norm(x)
    if kind == "exch":
        x = np.zeros(len(n), np.float32); k = .1
        while k < d - .2: put(x, relay(), k, .4 + .4 * rng.random()); k += .3 + .8 * rng.random()
        return norm(x)
A_ = {"london": [("wind", .05)], "pond": [("birds", .035)], "prussia": [("crowd", .035), ("birds", .015)], "lake": [("wind", .08)], "tropic": [("sea", .1)], "exch": [("exch", .05)], "coast": [("sea", .10), ("wind", .03)], "office": [("office", .035)], "lift": [("hum", .10)], "palace": [("hum", .04)]}
for q in X["sets"]:
    d = q["t1"] - q["t0"]
    for kind, gn in A_.get(q["set"], []):
        if d > .6: put(amb, fade(AMB(kind, d + .3), .2, .3), q["t0"], gn)
G = lambda x, t, v: put(fx, x, max(0, t), v)
last = -9
for e in X["events"]:
    t, ty, k = e["t"], e["type"], e["key"]
    if ty == "stamp" and k == "УВОЛЕН" and t > c["end"] and t < CARD["end"]["e"] + .5: G(thud(.3), t + .1, .3); continue
    if ty == "stamp": G(thud(.5), t + .1, .5)
    elif ty == "board":
        if re.fullmatch(r"[\d ]+ \$", k) and k not in ("100 000 $", "0 $"): G(page(), t, .12); continue
        if t - last > .15: G(pop(), t + .04, .22); G(whoosh(.25, 500, 2500), t - .05, .07); last = t
    elif ty == "speech": G(pop(), t + .03, .2)
    elif ty == "comic":
        if k.startswith("ТУК"): continue
        if k.startswith("КРАК"): G(crack(), t, .4)
        elif k.startswith("ЩЁЛК"): G(relay(), t, .5)
        else: G(pop(), t, .16)
    elif ty == "cross": G(buzzer(.25), t, .10)
    elif ty == "check": G(ding(1568, .6), t, .16)
# карточки-лифт
prev = 2026
for k, q in CARD.items():
    if k in "12345678": y = q["s"]; G(AMB("hum", 1.1) * .8, y, .35); [G(click(), y + .12 + .045 * i, .12) for i in range(20)]; G(ding(1318, 1.0), y + 1.05, .3); G(ding(1046, 1.0), y + 1.22, .22); [G(pop(), y + .8 + .4 * i, .12) for i in range(2)]; G(whoosh(.5, 300, 2200), y + .1, .16)
    elif k == "title": [G(pop(), q["s"] + .2 + i * .09, .16) for i in range(8)]; G(thud(.5), q["s"] + .35, .35); G(thud(.5), q["s"] + .6, .35); G(shimmer(1.2), q["s"] + .7, .16)
    else: [G(pop(), q["s"] + .1 + i * .08, .14) for i in range(8)]
# увольнения: «вниз»
for i in ("c18", "c29", "c38", "c48", "c58", "c68", "c77", "c8b"): G(thud(.6), Ee(i) + .2, .4); G(slide_whistle(.75, 560, 150), Ee(i) + .5, .13)
# по словам
for i in range(3): G(pop(), S("a01") + .25 + i * .66, .14); G(knock(1500), S("a01") + .45 + i * .66, .12)
G(squish(.4), W("a01", "присосутся|пиявки"), .2); G(coins(16, 1.2), W("a02", "платили"), .13); G(shimmer(1.4), S("a03") + .5, .12); G(slide_whistle(.5, 300, 700), W("a03", "кое-кому"), .08)
G(coins(12, .8), W("b01", "тысяч"), .13); G(creak(.5), W("b01", "потратил") + .2, .1); G(ding(1760, .7), W("b05", "лифт"), .14); G(relay(), Ee("b05") - .2, .4); [G(pop(), W("b06", "восемь") + i * .14, .12) for i in range(8)]; G(whoosh(.7, 200, 1200), Ee("b06") + .3, .2); G(thud(.5), Ee("b06") + .8, .4); G(shimmer(.8), W("b03", "старые"), .08)
def every(a, b, st, f, v):
    k = a
    while k < b: G(f(), k, v * (.8 + .4 * rng.random())); k += st
every(S("c11"), Ee("c11"), .42, step, .14); p = W("c12", "стучит"); every(p, Ee("c12") + .3, .35, knock, .24); every(S("c13"), W("c13", "просн[уё]"), .39, knock, .26); G(bell(.7), S("c14"), .05); every(S("c15"), W("c15", "знаменитая") - .2, .39, knock, .16)
for i in range(6): G(coin(), W("c15", "^шесть") + i * .12, .18)
every(W("c15", "знаменитая") + .3, W("c15", "^шесть") - .8, .667, lambda: knock(1600), .13); G(whoosh(1.0, 200, 900), W("c17", "отсыпались") - .3, .14); [G(bell(.5), S("c18") + .3 + i * .45, .05) for i in range(4)]
G(splash(.8), W("c25", "входил"), .22); G(squish(.4), W("c25", "присасывалась"), .3); G(squish(.35), W("c22", "лечили"), .16); [G(pop(), W("c22", "^одна$") + i * .06, .07) for i in range(28)]; G(slide_whistle(.9, 700, 200), W("c27", "рухнул"), .1); G(shimmer(1.0), W("c28", "спасать|пришитые"), .14); every(W("c29", "ноги", 1), Ee("c29") + .5, .14, step, .18); G(splash(1.0), W("c29", "ноги", 1) + .7, .22)
def sniffs(a, b):
    k = a
    while k < b: G(bp(noise(.16), 900, 4200) * np.sin(np.pi * T(.16) / .16), k, .07); k += .55
sniffs(W("a01", "третий"), Ee("a01")); sniffs(S("c34"), W("c34", "кофе") - .3); G(ding(1760, .8), W("c34", "кофе"), .18); G(boo(), W("c35", "горожане") + .3, .10); [G(squish(.3), W("c35", "горожане") + .7 + i * .5, .14) for i in range(3)]; G(coins(9, .8), W("c35", "премию"), .15); every(W("c33", "поэтому") + .1, W("c33", "поэтому") + 3.2, .5, step, .2)
every(W("c42", "озеро"), W("c42", "лошади") - .5, .45, saw, .13); every(W("c42", "лошади"), W("c42", "складывают") - .3, .22, hoof, .13); every(W("c46", "двадцать"), Ee("c46") + .2, .13, hoof, .12); [G(clang(.25), W("c42", "складывают") + .1 + i * .09, .05) for i in range(18)]
G(gulp(), W("c43", "растаял"), .2); [G(splash(.3), W("c43", "первый") + .4 + i * .7, .05) for i in range(3)]; every(W("c44", "гениальный"), Ee("c44"), .628, lambda: norm(bp(noise(.05), 700, 4000) * np.exp(-T(.05) * 80)), .16); G(AMB("sea", 6.5) * .9, W("c45", "^и$"), .12); [G(crack(), S("c47") + .1 + i * .55, .22) for i in range(6)]; G(crack(), W("c48", "^а$"), .4); G(shimmer(1.0), W("c48", "^а$") + .1, .14)
G(shimmer(1.4), S("c52") + .3, .14); G(creak(.7), W("c52", "дыркой") - .3, .14); G(clang(.5), W("c54", "таз"), .10); G(splash(.4), W("c54", "воду"), .10); G(tone(1.6, 90, 45, 1.2) * .9, W("c56", "опасной"), .4); G(clang(.9), W("c56", "казнить"), .16); every(W("c58", "засмеялся"), Ee("c58") + .1, .16, pop, .12)
G(bell(1.0), S("c62") + .9, .05); G(relay(), W("c62", "отвечает"), .3); every(W("c66", "^и$"), Ee("c66"), .2, relay, .16); G(norm(lp(noise(1.6), 300) * np.exp(-T(1.6) * 2.4)), W("c66", "гробовщик"), .4); G(coins(8, 1.4), W("c66", "отправляет"), .1); G(bell(1.0), S("c68") + .2, .04)
G(fade(motor(Ee("c72") - S("c72"), 78), .3, .6), S("c72"), .08); G(fade(motor(Ee("c73") - W("c73", "ловил"), 70), .8, .6), W("c73", "ловил"), .035); G(fade(motor(2.4, 95), .6, .2), W("c74", "летит"), .08); G(fade(buzz(1.8), .2, .5), W("c74", "^это") - .5, .07); G(whoosh(1.4, 300, 3500), S("c76") - .1, .22); every(W("c76", "радар"), Ee("c76"), .85, lambda: beep(1250, .12), .07)
every(S("c88") + .3, W("c88", "полтора"), .21, lambda: norm(bp(noise(.12), 2500, 7000) * np.sin(np.pi * T(.12) / .12)), .035); every(W("c87", "маршрут"), Ee("c87"), .13, lambda: beep(700 + 900 * rng.random(), .06), .03); r = W("c88", "только"); G(fade(norm(lp(noise(3.4), 380)), .5, 1.2), r, .3); G(shimmer(1.0), W("c89", "вместе"), .1); G(ding(1046, .8), W("c89", "слово"), .16); G(whoosh(.5, 300, 2500), Ee("c85") - .55, .2)
G(bell(.5), W("d01", "^будильник"), .05); G(thud(.3), W("d01", "^холодильник"), .2); G(beep(1250, .2), W("d01", "^радар"), .08); G(relay(), W("d01", "^компьютер"), .3); [G(pop(), W("d02", "появлялись") + i * .22, .16) for i in range(4)]; G(shimmer(1.2), W("d06", "видео") - .2, .18); G(coins(1, .1), S("d07"), .05); G(shimmer(1.4), S("d07") + .1, .14); [G(pop(), W("d08", "^и$") + .1 + i * .09, .13) for i in range(8)]; G(ding(1568, .7), W("d09", "подписывайтесь") + .5, .16); [G(page(), W("d09", "вакансий") + i * .1, .14) for i in range(9)]
vrms = np.sqrt(np.mean(voice[np.abs(voice) > .01] ** 2)); k = vrms / .11; mix = voice + (music * 1.0 + amb * .8 + fx * .62) * k
if os.environ.get("STEMS"): np.save(B / "stem_voice.npy", voice); np.save(B / "stem_bed.npy", (music + amb * .8 + fx * .62) * k)
mix = (mix[:int(DUR * SR)] / np.abs(mix).max() * .95).astype(np.float32)
with wave.open(str(B / "mix.wav"), "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype(np.int16).tobytes())
print("mix.wav", round(len(mix) / SR, 1), "с")
if len(sys.argv) > 2: sfx.finish(mix, sys.argv[1], sys.argv[2]); print("готово:", sys.argv[2])
