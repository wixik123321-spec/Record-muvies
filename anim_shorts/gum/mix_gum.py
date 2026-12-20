"""Звук шорта «жвачка»: диктор + реплики детей + PD-музыка + синтезированные эффекты под тайминги сцены.
python3 mix_gum.py VIDEO.mp4 OUT.mp4 MUSIC_FILE MUSIC_FROM"""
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
D = json.loads((P / "build/data.json").read_text()); I = D["items"]
words = json.loads((P / "build/words.json").read_text())["words"]
S = lambda k: I[k]["s"]; E_ = lambda k: I[k]["e"]


def wt(rx, d, key="s"):
    for w in words:
        if re.search(rx, w["w"].lower()): return w[key]
    return d


# те же моменты, что и в scene.html
POP, GULP, tMif = E_("n01") - .25, E_("n01") + .08, wt("миф", S("n02") + .4)
scB, scC, scD, scE1, scE2, scF = E_("n02") + .3, S("n04") - .15, S("n05") - .1, S("n06") - .15, S("n07") - .12, S("n08") - .15
tf = wt("ферменты", 99); tAtk = wt("берут", tf - 1.5); tKis = wt("кислота", 99)
tDays = wt("пару", S("n05") + .8); tp = wt("постоянно", 99); tk = wt("комок", 99); tb = wt("перекрыла", 99)
tSp = wt("выплюнуть", S("n08") + 1.5); tThrow = max(tSp + .7, E_("n08") - .2); tBin = tThrow + .55

fx = np.zeros(N, np.float32)
put(fx, inflate(POP - .35), .35, .25)
put(fx, pop(), POP, .7)
put(fx, gulp(), GULP, .8)
put(fx, whoosh(.45, 500, 3000, .5), E_("k02") - .35, .18)            # облако-мысль
put(fx, thud(), tMif, .9)                                             # штамп «МИФ»
for t0, d in [(scB, .55), (scC, .45), (scE1, .45), (scE2, .4), (scF, .45)]:
    put(fx, whoosh(d + .15, 250, 2600, .7), t0 - .05, .3)
put(fx, splash(.7), scB + .7, .45)                                    # плюх в желудок
r = np.random.default_rng(7)
for i in range(9): put(fx, blip(r.uniform(300, 700)), tKis + i * .13 + r.uniform(0, .05), .22)
for i in range(3):
    for k in range(-1, 4):
        b = (k + .5 - i * .33) / 3
        if 0 <= b <= 1: put(fx, ding(1568 * (1 + .12 * i)), tAtk + 3.2 * b, .32)
put(fx, whoosh(scD - scC, 150, 1200, .5), scC + .1, .25)              # горка
put(fx, slide_whistle(.7, 500, 1500), wt("горке", 99) - .35, .22)
put(fx, creak(), scD + .8, .25)
put(fx, ding(1046, .5), tDays - .1, .3); put(fx, ding(1318, .5), tDays + .5, .3)
put(fx, pop(), scD + 1.75, .3)
k = 0
while scE1 + .1 + k * .628 < scE2 - .1:
    put(fx, beep(880 if k % 2 == 0 else 660), scE1 + .1 + k * .628, .12); k += 1
for i in range(7): put(fx, blip(900 + 80 * i, .06), tp + i * .08, .18)
put(fx, squish(), tk - .2, .6)
put(fx, buzzer(), tb, .35)
put(fx, ptoo(), tSp, .6)
put(fx, whoosh(.5, 600, 3000, .5), tThrow, .3)
put(fx, clang(), tBin, .5)
put(fx, shimmer(1.3), S("k03") + .2, .35)

v = load(str(P / "build/voice.wav"))[:N]
voice = np.zeros(N, np.float32); voice[:len(v)] = v
vr = np.sqrt(np.mean(voice[np.abs(voice) > .01] ** 2))
for kid in ["k01", "k02", "k03"]:
    a = load(str(P / f"build/kids/{kid}.wav"))
    ar = np.sqrt(np.mean(a[np.abs(a) > .01] ** 2))
    put(voice, a, S(kid), vr / ar * 1.05)
mus = load(music_f, float(music_from), DUR + .2)[:N]
music = np.zeros(N, np.float32); music[:len(mus)] = mus
music /= (np.sqrt(np.mean(music ** 2)) + 1e-9)
t = np.arange(N) / SR
fade = np.minimum(1, t / .3) * np.clip((DUR - t) / 1.0, 0, 1)
mix = voice + music * vr * 10 ** (-17 / 20) * fade + fx * vr * 1.4
finish(mix, video_f, out_f)
print("ok", out_f, round(DUR, 2), "s")
