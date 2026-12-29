"""Общая звуковая кухня роликов (from mixkit import * из ПАПКА/mix.py): таймлайн, PD-музыка с «подныриванием» под голос, эффекты, сведение.
Папка ролика — та, где лежит запущенный скрипт. Нужны build/data.json, build/voice.wav, build/events.json."""
import json, os, re, sys, wave
from pathlib import Path
import numpy as np
from scipy.signal import butter, sosfilt
P = Path(sys.argv[0]).resolve().parent; B = P / "build"; M = P.parent / "tesla3d/build/music"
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
def agc(m, db, win=2.0):
    hop = int(.1 * SR); n = max(1, len(m) // hop); r = np.sqrt(np.array([np.mean(m[i * hop:(i + 1) * hop] ** 2) for i in range(n)]) + 1e-10); k = int(win / .1); rs = np.convolve(r, np.ones(k) / k, mode="same")
    g = np.clip(10 ** (db / 20) / np.maximum(rs, 10 ** (-48 / 20)), .15, 5); g = np.convolve(g, np.ones(k) / k, mode="same"); ge = np.repeat(g, hop); return (m * np.pad(ge, (0, len(m) - len(ge)), mode="edge")).astype(np.float32)
def track(name, ss, d):
    m = load(str(next(M.glob(f"{name}.*"))), ss)
    while len(m) < int(d * SR): c = int(2 * SR); m = np.concatenate([m[:-c], m[-c:] * np.linspace(1, 0, c) + m[:c] * np.linspace(0, 1, c), m[c:]])
    return m[:int(d * SR)]
def bed(PLAN, open_=(), under=-10.5, gap=-3.0, level=.55):
    """PLAN: (от, до, запись, с какой секунды); open_: участки (от, до), где музыка выходит вперёд."""
    m = np.zeros(N, np.float32)
    for a, b, name, ss in PLAN: put(m, fade(agc(track(name, ss, b - a + 1.2), -20), .5 if a else .05, 1.4), max(0, a - .3))
    hop = int(.05 * SR); nf = N // hop; vr = np.sqrt(np.array([np.mean(voice[i * hop:(i + 1) * hop] ** 2) for i in range(nf)]) + 1e-10); act = np.convolve((vr > 10 ** (-42 / 20)).astype(np.float32), np.ones(11) / 11, mode="same") > .05
    gdb = np.where(act, under, gap)
    for a, b in open_: gdb[int(a / .05):int(b / .05)] = 2.5
    g = np.zeros(nf); s = gdb[0]
    for i in range(nf): s += (gdb[i] - s) * (.35 if gdb[i] < s else .08); g[i] = s
    ge = np.repeat(10 ** (g / 20), hop); m *= np.pad(ge, (0, N - len(ge)), mode="edge").astype(np.float32) * level; e1 = int((DUR - 1.2) * SR); m[e1:int(DUR * SR)] *= np.linspace(1, 0, int(DUR * SR) - e1); m[int(DUR * SR):] = 0
    return m
# ---------- эффекты ----------
fx = np.zeros(N, np.float32); amb = np.zeros(N, np.float32)
G = lambda x, t, v: put(fx, x, max(0, t), v)
def every(a, b, st, f, v):
    k = a
    while k < b: G(f(), k, v * (.8 + .4 * rng.random())); k += st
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
def motor(d, f=70): t = T(d); ph = np.cumsum(f * (1 + .03 * np.sin(2 * np.pi * 1.3 * t))) / SR; return norm(lp(((ph % 1) * 2 - 1).astype(np.float32), 700) + lp(noise(d), 500) * .4)
def boom(d=1.8): t = T(d); return norm(lp(noise(d), 260) * np.exp(-t * 2.6) + np.sin(2 * np.pi * (38 + 50 * np.exp(-t * 9)) * t) * np.exp(-t * 3) * .8 + bp(noise(d), 300, 2500) * np.exp(-t * 9) * .35)
def boo(d=1.6): t = T(d); return norm(bp(noise(d), 250, 1300) * (1 + .5 * np.sin(2 * np.pi * 5.1 * t)) * np.minimum(1, t / .2) * np.clip((d - t) / .5, 0, 1))
def gasp(d=.5): t = T(d); return norm(bp(noise(d), 500, 2600) * np.sin(np.pi * t / d) ** 1.4)
def police(d=1.0): t = T(d); return norm((np.sin(2 * np.pi * 2650 * t) + np.sin(2 * np.pi * 2760 * t)) * (.6 + .4 * np.sign(np.sin(2 * np.pi * 26 * t))) * np.minimum(1, t / .03) * np.clip((d - t) / .06, 0, 1))
def chirp(): t = T(.16); f = 3200 + 900 * np.sin(2 * np.pi * 14 * t); return norm(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / .16) ** 2)
def relay(): return norm(np.concatenate([click(), np.zeros(int(.03 * SR), np.float32), click() * .6]))
def rocketS(d): t = T(d); return norm(lp(noise(d), 420) * (.8 + .2 * np.sin(2 * np.pi * 11 * t)) + bp(noise(d), 500, 2000) * .25)
def shutter(): return norm(np.concatenate([click(), bp(noise(.05), 1500, 7000) * .5, click()]))
def hiss(d=1.2): t = T(d); return norm(bp(noise(d), 2500, 9000) * np.minimum(1, t / .08) * np.clip((d - t) / .5, 0, 1))
def train_(d, v=.62):  # перестук колёс
    x = np.zeros(int(d * SR), np.float32); k = 0
    while k < d - .3: put(x, step(), k, .9); put(x, step(), k + .13, .6); k += v
    return norm(x + lp(noise(d)[:len(x)], 260) * .25)
def AMB(kind, d):
    n = noise(d); t = np.arange(len(n)) / SR
    if kind == "wind": return norm(bp(n, 250, 1300) * (.6 + .4 * np.sin(2 * np.pi * .23 * t) * np.sin(2 * np.pi * .07 * t + 1)))
    if kind == "sea": return norm(lp(n, 700) * (.4 + .6 * np.sin(2 * np.pi * .15 * t) ** 2))
    if kind == "river": return norm(bp(n, 300, 2200) * (.8 + .2 * np.sin(2 * np.pi * .5 * t)))
    if kind == "crowd": return norm(bp(n, 300, 1500) * (1 + .4 * np.sin(2 * np.pi * 4.7 * t) * np.sin(2 * np.pi * 1.3 * t)))
    if kind == "hum": return norm(lp(n, 180) + tone(d, 60, 60, 99)[:len(n)] * .4)
    if kind == "bubbles":
        x = np.zeros(len(n), np.float32); k = .2
        while k < d - .3: f = 300 + 500 * rng.random(); put(x, tone(.09, f, f * 1.7, .05), k, .3 + .5 * rng.random()); k += .12 + .4 * rng.random()
        return norm(x + lp(n, 220) * .2)
    if kind == "birds":
        x = np.zeros(len(n), np.float32); k = .3
        while k < d - .3: put(x, chirp(), k, .4 + .5 * rng.random()); k += .25 + 1.1 * rng.random()
        return norm(x)
    if kind == "comp":
        x = np.zeros(len(n), np.float32); k = .1
        while k < d - .1: put(x, beep(700 + 900 * rng.random(), .05) if rng.random() < .3 else relay(), k, .3 + .4 * rng.random()); k += .12 + .35 * rng.random()
        return norm(x)
def ambience(A_):
    for q in X.get("sets", []):
        d = q["t1"] - q["t0"]
        for kind, gn in A_.get(q["set"], []):
            if d > .6: put(amb, fade(AMB(kind, d + .3), .2, .3), q["t0"], gn)
def finish(music, k_amb=.8, k_fx=.62):
    vrms = np.sqrt(np.mean(voice[np.abs(voice) > .01] ** 2)); k = vrms / .11; ef = amb * k_amb + fx * k_fx
    # эффекты под словами приглушаются так, чтобы голос оставался минимум на 8 дБ громче (не сильнее чем на 14 дБ)
    h = int(.05 * SR); nf = N // h; rms = lambda a: np.sqrt(np.array([np.mean(a[i * h:(i + 1) * h] ** 2) for i in range(nf)]) + 1e-10); rv, re_ = rms(voice), rms(ef * k)
    from scipy.ndimage import maximum_filter1d, minimum_filter1d; rv2, re2 = np.sqrt(np.convolve(rv ** 2, np.ones(5) / 5, mode="same")), maximum_filter1d(re_, 3); g = np.where(rv2 > 10 ** (-34 / 20), np.clip(rv2 * 10 ** (-8 / 20) / re2, .2, 1), 1); g = np.convolve(minimum_filter1d(g, 3), np.ones(3) / 3, mode="same")
    ge = np.interp(np.arange(N), np.arange(nf) * h + h / 2, g).astype(np.float32); bd = (music + ef * ge) * k; mix = voice + bd
    # проверка: где эффекты громче голоса больше чем на −7 дБ
    hop = int(.2 * SR); n = N // hop; r = lambda a: 20 * np.log10(np.sqrt(np.array([np.mean(a[i * hop:(i + 1) * hop] ** 2) for i in range(n)])) + 1e-6); v, b = r(voice), r(bd); L = [round(i * .2, 1) for i in range(n) if v[i] > -25 and b[i] > v[i] - 7]
    LN = lambda t: next((k for k, q in IT.items() if q["s"] <= t <= q["e"] + .1), "-"); W_ = sorted(((round(float(b[i] - v[i]), 1), round(i * .2, 1)) for i in range(n) if v[i] > -25), reverse=True)[:24]; print("громче всего:", " ".join(f"{LN(t)}@{t - (S(LN(t)) if LN(t) != '-' else 0):.1f}:{d}" for d, t in W_))
    print("подложка ближе 7 дБ к голосу:", len(L), L[:40])
    mix = (mix[:int(DUR * SR)] / np.abs(mix).max() * .95).astype(np.float32)
    with wave.open(str(B / "mix.wav"), "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype(np.int16).tobytes())
    print("mix.wav", round(len(mix) / SR, 1), "с")
    if len(sys.argv) > 2: sfx.finish(mix, sys.argv[1], sys.argv[2]); print("готово:", sys.argv[2])
