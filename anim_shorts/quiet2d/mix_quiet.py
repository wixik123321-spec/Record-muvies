"""Звук шорта «Самая тихая комната»: звук по-настоящему исчезает вместе с картинкой.
python3 mix_quiet.py VIDEO.mp4 OUT.mp4 MUSIC_FILE [START]   (build/plan.json — якоря времени из window.PLAN())
улица (машины, гул, глухая музыка) → дверь 1: музыка в полный звук → дверь 2: только шаги и эхо (у диктора тоже эхо) → дверь 3: сухой голос → сердце, дыхание, живот, моргание → ровно ноль → всё возвращается."""
import json, os, subprocess, sys, tempfile
from pathlib import Path
import numpy as np
from scipy.signal import fftconvolve, lfilter
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "engine"))
from sfx import *  # noqa
P = Path(__file__).resolve().parent; video_f, out_f, music_f = sys.argv[1:4]; m0 = float(sys.argv[4]) if len(sys.argv) > 4 else 0.0
DUR = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", video_f], capture_output=True, text=True).stdout); N = int(DUR * SR)
D = json.loads((P / "build/data.json").read_text()); Q = json.loads((P / "build/plan.json").read_text()); S = lambda i: D["items"][i]["s"]; Ee = lambda i: D["items"][i]["e"]
lp = lambda x, fc: lfilter([1 - np.exp(-2 * np.pi * fc / SR)], [1, -np.exp(-2 * np.pi * fc / SR)], x).astype(np.float32)
bp = lambda x, lo, hi: lp(x, hi) - lp(x, lo)
T = lambda d: np.arange(int(d * SR)) / SR; tt = np.arange(N) / SR
def ramp(pts):  # огибающая по точкам (время, уровень)
    a, b = zip(*pts); return np.interp(tt, a, b).astype(np.float32)
def room(x, d, wet, dark=3200):  # реверберация: шумовой хвост
    n = int(d * SR); ir = noise(d) * np.exp(-np.arange(n) / SR * 6.9 / d); ir = lp(ir, dark); ir[: int(.012 * SR)] = 0; ir /= np.sqrt(np.sum(ir ** 2)); return (fftconvolve(x, ir)[: len(x)] * wet).astype(np.float32)
s1, s2, s3, z0, z1 = (Q[k] for k in ("slam1", "slam2", "slam3", "sil0", "sil1"))
raw = load(str(P / "build/voice.wav")); voice = np.zeros(N, np.float32); voice[: min(N, len(raw))] = raw[:N]; vr = np.sqrt(np.mean(voice[np.abs(voice) > .01] ** 2))
# эхо диктора: растёт в коридоре и обрывается третьей дверью
echo = ramp([(0, 0), (s1, 0), (s1 + .3, .10), (s2, .16), (s2 + .5, .42), (s3 - .03, .5), (s3 + .1, 0), (DUR, 0)]); vv = voice + room(voice, 1.5, 1.0) * echo
fx = np.zeros(N, np.float32); dry = np.zeros(N, np.float32)
# ---------- улица ----------
def carpass(d=2.6, f=95):
    t = T(d); dop = 1 + .09 * np.tanh((d / 2 - t) * 3); ph = np.cumsum(f * dop) / SR; e = np.exp(-((t - d / 2) / (d * .2)) ** 2); return norm((lp(((ph % 1) * 2 - 1).astype(np.float32), 420) * 1.2 + lp(noise(d), 1500) * 1.4) * e)
def horn(d=.32): t = T(d); return norm(lp(np.sign(np.sin(2 * np.pi * 415 * t)) + np.sign(np.sin(2 * np.pi * 523 * t)), 2200) * np.minimum(1, t / .02) * np.clip((d - t) / .06, 0, 1))
def crowd(d): t = T(d); return norm(bp(noise(d), 300, 1500) * (1 + .45 * np.sin(2 * np.pi * 4.7 * t) * np.sin(2 * np.pi * 1.3 * t + 1) + .3 * np.sin(2 * np.pi * 7.1 * t)))
def street(a, b):
    buf = np.zeros(int((b - a) * SR), np.float32); put(buf, lp(noise(b - a), 500), 0, .5)
    k = -.6
    while k < b - a: put(buf, carpass(2.4 + rng.random(), 80 + 50 * rng.random()), max(0, k), .75); k += 1.05 + .5 * rng.random()
    put(buf, crowd(b - a), 0, .16); return buf
def slam():
    t = T(1.3); f = 46 + 70 * np.exp(-t * 16); x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 7) + lp(noise(1.3), 1100) * 3.2 * np.exp(-t * 28); y = T(.05); x[: len(y)] += bp(noise(.05), 900, 5000) * np.exp(-y * 90) * 1.2; return norm(x)
def step(): t = T(.14); return norm(np.sin(2 * np.pi * (70 + 60 * np.exp(-t * 40)) * t) * np.exp(-t * 32) + bp(noise(.14), 700, 3500) * np.exp(-t * 60) * .5)
st = street(0, S("q01") + 0 + S("q02") + 2 if False else s1 + .4); m = min(N, len(st)); amb = np.zeros(N, np.float32); amb[:m] = st[:m]
amb *= ramp([(0, 0), (S("q02") - .5, 0), (S("q02") - .1, 1), (s1 - .02, 1), (s1 + .05, .10), (s1 + .35, 0), (DUR, 0)])
b2 = street(0, DUR - z1 + .1); amb2 = np.zeros(N, np.float32); i1 = int(z1 * SR); amb2[i1:] = b2[: N - i1]; amb2 *= ramp([(0, 0), (z1, 0), (z1 + .12, 1), (S("q13") + 1.4, .55), (S("q14"), 0), (DUR, 0)])
for k in (.55, 1.5): put(dry, horn(), Q["cars"] - .2 + k * .9, .10)
put(dry, horn(), z1 + .45, .10)
# ---------- музыка ----------
mus = load(music_f, m0, DUR + 1)[:N]; music = np.zeros(N, np.float32); music[: len(mus)] = mus; w = int(1.5 * SR); r = np.sqrt(np.convolve(music ** 2, np.ones(w, np.float32) / w, mode="same") + 1e-9); music *= np.median(r) / np.maximum(r, np.median(r) * .3); music /= np.sqrt(np.mean(music ** 2))
muff = lp(lp(music, 650), 650) * 1.5; ve = np.convolve(np.abs(voice), np.ones(int(.3 * SR), np.float32) / int(.3 * SR), mode="same"); va = np.clip(ve / (ve.max() * .25), 0, 1)
clear = ramp([(0, 1), (Q["fade"] - .05, 1), (Q["fade"] + .55, 0), (Q["fade"] + 1.0, 0), (Q["fade"] + 1.25, .9), (S("q02") - .3, .9), (S("q02") - .05, .0), (s1 - .03, 0), (s1 + .12, 1.15), (s2 - .02, 1.15), (s2 + .04, 0), (z1, 0), (z1 + .06, 1.2), (DUR - .8, 1.0), (DUR - .05, 0), (DUR, 0)])
far = ramp([(0, 0), (S("q02") - .3, 0), (S("q02") - .05, 1), (s1 - .03, 1), (s1 + .1, 0), (s2 - .02, 0), (s2 + .03, .7), (s2 + .5, 0), (DUR, 0)])
mbed = (music * clear + muff * far) * (1 - .42 * va)
# ---------- двери, шаги, комната ----------
for a, g in ((s1, .85), (s2, .85), (s3, 1.0)): put(fx, whoosh(.4, 300, 1600, .8), a - .42, .16); put(fx, slam(), a - .02, g)
k = S("q02") + .3
while k < s3 + 1.2: put(fx if k < s3 else dry, step(), k, .20 if k < s3 else .12); k += .46
corr = room(fx, 1.7, 1.0) * ramp([(0, 0), (s1 - .1, 0), (s1, .35), (s2 - .1, .4), (s2, 1.0), (s3 - .05, 1.0), (s3 + .06, 0), (DUR, 0)])
put(dry, pop(), Q["phones"] - .05, .22); put(dry, shimmer(.9), Q["room"], .10)
put(dry, slide_whistle(1.5, 620, 110), Q["minus"] - .9, .045)
def beat():
    x = np.zeros(int(.75 * SR), np.float32)
    for a, g, f in ((0, 1, 58), (.26, .7, 50)): t = T(.32); y = np.sin(2 * np.pi * (f + 30 * np.exp(-t * 45)) * t) * np.exp(-t * 15) * np.minimum(1, t / .006); put(x, y + lp(noise(.32), 160) * np.exp(-t * 22) * 1.4, a, g)
    return norm(x)
k = Q["beat0"]; n = 0
while k < z0 - .75: put(dry, beat(), k, .62 * min(1, .45 + n * .2)); k += Q["PER"]; n += 1
def breath(d, up): t = T(d); return norm(bp(noise(d), 500 if up else 280, 2600 if up else 1500) * np.sin(np.pi * t / d) ** 1.4)
b = Q["lungs"] - .45; put(dry, breath(.95, True), b, .17); put(dry, breath(1.15, False), b + 1.05, .15)
def belly(d=1.5):
    t = T(d); f = 70 + 45 * np.sin(2 * np.pi * 2.3 * t + 2 * np.sin(2 * np.pi * .9 * t)); s_ = np.sin(2 * np.pi * np.cumsum(f) / SR) * (.4 + .6 * np.abs(np.sin(2 * np.pi * 9 * t + 3 * np.sin(2 * np.pi * 1.7 * t)))) ; return norm((lp(np.tanh(3 * s_).astype(np.float32), 420)) * np.sin(np.pi * t / d) ** .6)
put(dry, belly(), Q["belly"] - .1, .34)
def lid(): t = T(.05); return norm(bp(noise(.05), 900, 3800) * np.exp(-t * 95) + .4 * np.sin(2 * np.pi * 240 * t) * np.exp(-t * 70))
for d in (-.05, .2, .62, .86): put(dry, lid(), Q["blink"] + d, .24)
put(dry, thud(.3), Q["off"], .30); put(dry, creak(.5), Q["stool"] - .1, .07); put(dry, whoosh(1.2, 180, 500, .5), Q["tilt"] - .1, .07)
# ---------- возвращение ----------
put(dry, whoosh(.5, 300, 5000, .7), z1 - .02, .28); put(dry, shimmer(1.2), z1 + .05, .16); put(dry, ding(1568, .7), Q["you"], .13); put(dry, thud(.45), Q["myth"] + .05, .42); put(dry, pop(), Q["refute"], .2)
put(dry, pop(), Q["yes"], .24); put(dry, pop(), Q["no"], .24)
MDB = float(os.environ.get("MUSIC_DB", 11)); bed = mbed * vr * 10 ** (-MDB / 20) + (amb + amb2) * vr * .62 * (1 - .35 * va) + (fx + corr * .55 + dry) * vr * 1.9
gate = ramp([(0, 0), (.03, 1), (z0 - .04, 1), (z0, 0), (z1 - .001, 0), (z1, 1), (DUR - .02, 1), (DUR, 0)])
mix = ((vv + bed) * gate).astype(np.float32)
# громкость: линейное усиление до −14 LUFS + лимитер (без сжатия динамики — тишина остаётся тишиной)
raw_f = tempfile.mktemp(suffix=".wav"); mix *= .7 / np.abs(mix).max()
subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-c:a", "pcm_f32le", raw_f], input=mix.tobytes(), check=True)
def lufs(af):
    e = subprocess.run(["ffmpeg", "-v", "info", "-i", raw_f, "-af", af + "loudnorm=print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr; return float(json.loads(e[e.rindex("{"): e.rindex("}") + 1])["input_i"])
g = -14 - lufs("")
for _ in range(3): af = f"volume={g:.2f}dB,alimiter=limit=.8:attack=3:release=60:level=0,"; e = -14 - lufs(af); g += e
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", video_f, "-i", raw_f, "-filter:a", f"volume={g:.2f}dB,alimiter=limit=.8:attack=3:release=60:level=0,aresample=48000", "-ac", "2", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-shortest", "-movflags", "+faststart", out_f], check=True); os.remove(raw_f)
if os.environ.get("STEMS"): np.save(P / "build/stem_voice.npy", vv); np.save(P / "build/stem_bed.npy", bed)
print("ok", out_f, round(DUR, 2), "s; усиление", round(g, 1), "дБ; тишина", round(z0, 2), "–", round(z1, 2))
