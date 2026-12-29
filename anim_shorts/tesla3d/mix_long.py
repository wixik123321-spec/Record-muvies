"""Звук лонга: голоса (build/dialogue.wav) + настоящие PD-записи музыки (по главам, с выравниванием громкости и «подныриванием» под голос)
+ синтезированные шумовые эффекты (не музыка) по событиям из build/events.json. Итог: build/mix.wav; с VIDEO OUT — склейка (-14 LUFS).
python3 -I mix_long.py [VIDEO.mp4 OUT.mp4]"""
import json, sys
from pathlib import Path
import numpy as np
from scipy.signal import butter, sosfilt
P = Path(__file__).resolve().parent; B = P / "build"
sys.path.insert(0, str(P.parent / "engine"))
import sfx
from sfx import SR, load, put, noise, norm, env, whoosh, tone, shimmer, pop, thud, ding, slide_whistle, beep, buzzer

D = json.load(open(B / "data.json", encoding="utf-8")); EV = json.load(open(B / "events.json", encoding="utf-8"))
DUR = D["dur"]; N = int(DUR * SR) + SR
IT = {it["id"]: it for it in D["items"]}
rng = np.random.default_rng(11)


def bp(x, lo, hi, order=2):
    return sosfilt(butter(order, [lo, hi], btype="band", fs=SR, output="sos"), x).astype(np.float32)


def lp(x, fc, order=2):
    return sosfilt(butter(order, fc, btype="low", fs=SR, output="sos"), x).astype(np.float32)


def fade(x, a=.3, b=.6):
    x = x.copy(); na, nb = min(len(x), int(a * SR)), min(len(x), int(b * SR))
    if na: x[:na] *= np.linspace(0, 1, na)
    if nb: x[-nb:] *= np.linspace(1, 0, nb)
    return x


# ---------- голос ----------
voice = load(str(B / "dialogue.wav")); voice = np.pad(voice, (0, max(0, N - len(voice))))[:N]

# ---------- музыка ----------
def agc(m, target_db, win=2.0):
    hop = int(.1 * SR); n = max(1, len(m) // hop)
    r = np.sqrt(np.array([np.mean(m[i * hop:(i + 1) * hop] ** 2) for i in range(n)]) + 1e-10)
    k = max(1, int(win / .1)); rs = np.convolve(r, np.ones(k) / k, mode="same")
    g = np.clip(10 ** (target_db / 20) / np.maximum(rs, 10 ** (-48 / 20)), .15, 5)
    g = np.convolve(g, np.ones(k) / k, mode="same"); ge = np.repeat(g, hop); ge = np.pad(ge, (0, len(m) - len(ge)), mode="edge")
    return (m * ge).astype(np.float32)


def track(name, ss, d):
    f = next(B.glob(f"music/{name}.*")); m = load(str(f), ss)
    while len(m) < int(d * SR):  # петля с перекрёстным затуханием
        x = int(2 * SR); a = m[-x:] * np.linspace(1, 0, x) + m[:x] * np.linspace(0, 1, x); m = np.concatenate([m[:-x], a, m[x:]])
    return m[:int(d * SR)]


cards = {k: IT[k] for k in ["0", "1", "2", "3", "4", "5", "end"]}
t35 = IT["p035"]["t0"] - 1.5
PLAN = [(0, cards["0"]["t0"], "maple", 0), (cards["0"]["t0"], cards["1"]["t0"], "entertainer", 0), (cards["1"]["t0"], cards["2"]["t0"], "gymnopedie", 0),
        (cards["2"]["t0"], cards["3"]["t0"], "morning", 0), (cards["3"]["t0"], cards["4"]["t0"], "washington_post", 0), (cards["4"]["t0"], t35, "mountain_king", 0),
        (t35, cards["5"]["t0"], "gymnopedie", 70), (cards["5"]["t0"], DUR, "entertainer", 90)]
music = np.zeros(N, np.float32)
for a, b, name, ss in PLAN:
    m = agc(track(name, ss, b - a + 1.5), -20); m = fade(m, .8 if a else .05, 1.6); put(music, m, max(0, a - .6))
# подныривание под голос + подъём на заставках
hop = int(.05 * SR); nf = N // hop
vr = np.sqrt(np.array([np.mean(voice[i * hop:(i + 1) * hop] ** 2) for i in range(nf)]) + 1e-10)
act = (vr > 10 ** (-42 / 20)).astype(np.float32)
act = np.convolve(act, np.ones(9) / 9, mode="same") > .05  # «держим» между словами
gdb = np.where(act, -10.0, -1.5)
for c in cards.values():
    i0, i1 = int(c["t0"] / .05), int(c["t1"] / .05); gdb[i0:i1] = np.maximum(gdb[i0:i1], 4.0)
g = np.zeros(nf); s = gdb[0]
for i in range(nf):  # атака 0.12 с, отпускание 0.7 с
    s += (gdb[i] - s) * (.35 if gdb[i] < s else .07); g[i] = s
ge = np.repeat(10 ** (g / 20), hop); ge = np.pad(ge, (0, N - len(ge)), mode="edge").astype(np.float32)
music *= ge * .55
end_t = cards["end"]["t1"]; music[int((end_t - .3) * SR):] *= np.linspace(1, 0, len(music) - int((end_t - .3) * SR))

# ---------- шумовые эффекты ----------
fx = np.zeros(N, np.float32)
def zap(d=.5):
    n = noise(d); t = np.arange(len(n)) / SR; gate = (rng.random(int(d * 60) + 1) > .45).repeat(int(SR / 60) + 1)[:len(n)]
    return norm(bp(n, 1500, 9000) * gate * np.exp(-t * 3) + tone(d, 120, 110, 99, wave="square") * .25 * np.exp(-t * 4))
def power(d, f0, f1):
    t = np.arange(int(d * SR)) / SR; s = lp(tone(d, f0, f1, 99, wave="square"), 900) * env(d, .02, .3, 1.0); return norm(s)
def chalk(d=.7):
    n = noise(d); t = np.arange(len(n)) / SR; return norm(bp(n, 2200, 6000) * (.55 + .45 * np.sin(2 * np.pi * 17 * t)) * env(d, .03, .1, 1.0))
def click(): return norm(tone(.02, 2400, 1800, .004) + bp(noise(.02), 2000, 8000) * .3)
def shutter(): a = np.zeros(int(.35 * SR), np.float32); put(a, click(), 0); put(a, bp(noise(.25), 2500, 6000) * env(.25, .02, .1) * .5, .08); return norm(a)
def amb(kind, d):
    n = noise(d); t = np.arange(len(n)) / SR
    if kind == "water": return norm(lp(n, 900)) * .9
    if kind == "wind": return norm(bp(n, 250, 1400) * (.6 + .4 * np.sin(2 * np.pi * .23 * t) * np.sin(2 * np.pi * .07 * t + 1)))
    if kind == "sea": return norm(lp(n, 600) * (.45 + .55 * np.sin(2 * np.pi * .16 * t) ** 2))
    if kind == "chug": return norm(lp(n, 1500) * (np.sin(2 * np.pi * 3.2 * t) > .6) * 1.0 + lp(n, 120) * .6)
    if kind == "crackle": return norm(bp(n, 2000, 9000) * (rng.random(len(n)) > .9993).astype(np.float32).cumsum() % 2 * .6 + tone(d, 60, 60, 99) * .2)
    if kind == "hum": return norm(tone(d, 100, 100, 99) + tone(d, 200, 200, 99) * .4)
    if kind == "crowd": return norm(lp(n, 500) * (.6 + .4 * np.sin(2 * np.pi * .4 * t + np.sin(t))))
    if kind == "ratchet": return norm(bp(n, 2000, 7000) * (np.sin(2 * np.pi * 8 * t) > .9))
    if kind == "beeps": return norm(tone(d, 1250, 1250, 99) * ((t % 1.2) < .08))
    return np.zeros(len(n), np.float32)
AMB = {"train": ("chug", .2), "nia_falls": ("water", .22), "nia_line": ("water", .07), "stage": ("crackle", .1), "colo_bolts": ("crackle", .12), "colo_double": ("crackle", .06),
       "ship": ("sea", .16), "nyc_street": ("wind", .2), "c31_win": ("wind", .08), "phono_0": ("ratchet", .1), "phono_1": ("ratchet", .07), "chi_west": ("crowd", .07),
       "chi_wide": ("crowd", .04), "chi_egg": ("crowd", .05), "pool": ("beeps", .06), "exp_mind": ("hum", .03), "exp_motor": ("hum", .06), "exp_tf": ("hum", .04), "exp_tf2": ("hum", .04)}
for e in EV:
    t, ty = e["t"], e["type"]
    if ty in ("tr_wipe", "tr_whip"): put(fx, whoosh(.6, 400, 3500), t - .3, .22 if ty == "tr_wipe" else .3)
    elif ty == "tr_iris": put(fx, whoosh(.7, 200, 1400), t - .35, .16)
    elif ty in ("tr_flash", "tr_screen"): put(fx, shimmer(1.1), t - .2, .18); put(fx, whoosh(.6, 300, 2000), t - .3, .1)
    elif ty == "card": put(fx, whoosh(.8, 300, 3000), t - .15, .3); put(fx, zap(.35), t + .35, .2); put(fx, ding(1046, .9), t + .5, .2)
    elif ty == "spark": put(fx, zap(.5), t, .55)
    elif ty == "blackout": put(fx, power(1.1, 240, 35), t - .1, .3); put(fx, thud(.5), t, .26)
    elif ty == "match": put(fx, bp(noise(.3), 800, 5000) * env(.3, .005, .2) , t - .3, .25); put(fx, whoosh(.5, 200, 900), t - .1, .12)
    elif ty == "click": put(fx, click(), t, .3)
    elif ty == "projector": put(fx, click(), t - .1, .3); put(fx, fade(amb("hum", 2.2) * .6 + bp(noise(2.2), 300, 2000) * .3, .3, .8), t, .1)
    elif ty == "lightson": put(fx, power(.9, 40, 260), t - .3, .11); put(fx, ding(1568, .8), t + .05, .1)
    elif ty == "score": put(fx, chalk(.7), t - .7, .18); put(fx, ding(1568, .7), t, .3)
    elif ty == "photo": put(fx, shutter(), t, .22)
    elif ty.startswith("set_"):
        k = ty[4:]
        if k in AMB:
            kind, gn = AMB[k]; d = e["t1"] - t + .6; put(fx, fade(amb(kind, d), .5, .8), t - .3, gn)
        if k == "bench_fail":
            d = e["t1"] - t
            for i in range(9): put(fx, pop(), t + d * (.06 + i * .095) + 1.05, .25)
        if k == "ditch":
            for j in range(int((e["t1"] - t) / 1.9) + 1): put(fx, bp(noise(.25), 400, 3000) * env(.25, .01, .15), t + j * 1.9 + .95, .14)
        if k == "train": put(fx, fade(tone(1.0, 680, 690, 99, vib=.01) + tone(1.0, 860, 870, 99) * .6, .05, .3), t + .4, .07)
        if k == "ship": put(fx, fade(lp(tone(1.6, 160, 158, 99, wave="square"), 700), .1, .5), t + .6, .12)
        if k == "colo_double":
            d = e["t1"] - t
            for kk in (.34, .67): put(fx, shutter(), t + d * kk, .25)
        if k == "c31_off":
            d = e["t1"] - t; put(fx, power(1.2, 200, 40), t + d * .26, .12); put(fx, power(.9, 40, 200), t + d * .9, .1)
        if k in ("nyc_lit", "chi_lights"): put(fx, shimmer(1.4), t + (e["t1"] - t) * .3, .14)
        if k == "chi_egg": put(fx, fade(tone(3.0, 300, 520, 99, vib=.05, vf=9), .3, .8), t + 1.0, .06)
def at(lid, frac=0.0): it = IT[lid]; return it["t0"] + (it["t1"] - it["t0"]) * frac
k7 = IT["k007"]; d7 = k7["t1"] - k7["t0"]; put(fx, slide_whistle(1.1, 380, 1500), k7["t0"] + .2, .22); put(fx, thud(.5), k7["t0"] + d7 * .55 + .3, .35)
put(fx, buzzer(.35), at("z009", 1.0) + .12, .15); put(fx, buzzer(.35), at("z009", 1.0) + .55, .15)
put(fx, thud(.5), at("p026") - .12 + .5, .38)
d23 = IT["t023"]["t1"] - IT["t023"]["t0"]
for i in range(3): put(fx, whoosh(.45, 500, 3000), IT["t023"]["t0"] - .12 + d23 * (.08 + i * .25), .2)
for j in range(int((IT["k006"]["t1"] - IT["k006"]["t0"]) * 4)): put(fx, beep(1100 if j % 2 else 880, .06), IT["k006"]["t0"] + j * .25, .06)
put(fx, zap(.4), at("t034", .9), .06)

import os
if os.environ.get("STEMS"): np.save(B / "stem_music.npy", music); np.save(B / "stem_fx.npy", fx * .9)
mix = voice * 1.0 + music + fx * .9
pk = np.abs(mix).max(); mix = (mix / max(pk, 1e-6) * .95).astype(np.float32)
import wave
with wave.open(str(B / "mix.wav"), "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype(np.int16).tobytes())
print("mix.wav", len(mix) / SR, "с; музыка RMS", float(np.sqrt(np.mean(music ** 2))), "голос RMS", float(np.sqrt(np.mean(voice ** 2))))
if len(sys.argv) > 2: sfx.finish(mix, sys.argv[1], sys.argv[2]); print("готово:", sys.argv[2])
