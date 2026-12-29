"""Звук ролика-знакомства: реплики персонажей + PD-музыка + синтезированные эффекты.
python3 mix_cast.py VIDEO.mp4 OUT.mp4 MUSIC_FILE MUSIC_FROM"""
import json, subprocess, sys
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "engine"))
from sfx import *  # noqa

P = Path(__file__).resolve().parent
video_f, out_f, music_f, music_from = sys.argv[1:5]
DUR = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", video_f], capture_output=True, text=True).stdout)
N = int(DUR * SR)
TL = json.loads((P / "build/timeline.json").read_text()); S = TL["segs"]; LN = {l["id"]: l for l in TL["lines"]}
WT = lambda sg, i: sg["ta"] + LN[sg["id"]]["words"][min(i, len(LN[sg["id"]]["words"]) - 1)]["s"]

voice = np.zeros(N, np.float32)
for sg in S: put(voice, load(str(P / f"build/voices/{sg['id']}.wav")), sg["ta"])
vr = np.sqrt(np.mean(voice[np.abs(voice) > .01] ** 2))

fx = np.zeros(N, np.float32)
put(fx, pop(), .1, .5); put(fx, pop(), .45, .45)                                     # заголовки
for tc in [S[0]["t0"]] + [sg["t1"] for sg in S]: put(fx, whoosh(.45, 300, 3200, .6), tc - .32, .45)
for sg in S: put(fx, pop(), sg["ta"] - .35, .4)                                       # табличка с именем
t0 = S[0]["t0"]
for k in range(10): put(fx, thud(.12) * .5, t0 + k * .0625 * 1.2, .18)               # Тёма бежит
put(fx, whoosh(.3, 800, 2500, .3), t0 + .7, .25)                                      # торможение
put(fx, thud(), S[1]["t0"] + .55, .8); put(fx, splash(.4), S[1]["t0"] + .55, .15)     # Аня приземлилась
for k in range(6): put(fx, thud(.1) * .4, S[2]["t0"] + k * .35, .15)                  # шаги профессора
put(fx, ding(1568), WT(S[2], 2), .3); put(fx, shimmer(1.0), WT(S[2], 2) + .05, .3)
for k in range(6): put(fx, thud(.1) * .4, S[3]["t0"] + k * .31, .13)                  # шаги бабы Зины
put(fx, thud(.35), WT(S[3], 4), .6)
for k in range(3): put(fx, tone(.3, 300, 700, .12), S[4]["t0"] + k / 3 * .95, .35)    # прыжки Колбика
put(fx, slide_whistle(.6, 500, 1400), WT(S[4], 3), .25); put(fx, gulp(), WT(S[4], 8), .5)
for i in range(5): put(fx, pop(), TL["final"] + i * .08 + .3, .3)
put(fx, shimmer(1.4), TL["final"] + .55, .4)

mus = load(music_f, float(music_from), DUR + .2)[:N]
music = np.zeros(N, np.float32); music[:len(mus)] = mus
music /= (np.sqrt(np.mean(music ** 2)) + 1e-9)
t = np.arange(N) / SR
fade = np.minimum(1, t / .3) * np.clip((DUR - t) / 1.2, 0, 1)
mix = voice + music * vr * 10 ** (-16 / 20) * fade + fx * vr * 1.2
finish(mix, video_f, out_f)
print("ok", out_f, round(DUR, 2), "s")
