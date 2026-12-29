"""Звук 3D-мультшорта «Строим замок»: диктор (голос «энергичный блогер») + PD-музыка (Григ, «В пещере горного короля»)
+ синтезированные эффекты (огонь, обвал, вода, скрип моста, таран, решётка, стрелы, наковальня).
python3 mix_castle.py VIDEO.mp4 OUT.mp4 MUSIC_FILE MUSIC_FROM"""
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


def band(d, lo, hi):
    n = noise(d); return onepole(n, hi) - onepole(n, lo)


def knock(f=170):  # удар молотка по дереву
    t = np.arange(int(.18 * SR)) / SR
    s = np.sin(2 * np.pi * f * t) * np.exp(-t * 35) + np.sin(2 * np.pi * f * 2.7 * t) * .5 * np.exp(-t * 60)
    return norm(s + onepole(noise(.18), 3500) * np.exp(-t * 120) * 1.5)


def crackle(d):  # костёр/пожар
    x = np.zeros(int(d * SR), np.float32)
    for k in range(int(d * 60)):
        c = band(.012, 1500, 8000) * env(.012, .001, .01); i0 = int(rng.random() * (d - .02) * SR); x[i0:i0 + len(c)] += c * (.3 + rng.random())
    roar = onepole(noise(d), 400) * .5
    t = np.arange(len(x)) / SR
    return norm((x + roar) * np.minimum(1, t / .3) * np.clip((d - t) / .4, 0, 1))


def rumble(d=1.6):  # обвал / каменная кладка
    t = np.arange(int(d * SR)) / SR
    return norm(onepole(noise(d), 180) * np.exp(-t * 2.2) * np.minimum(1, t / .03) * (1 + .5 * np.sin(t * 23)))


def scratch(d):  # копание
    x = np.zeros(int(d * SR), np.float32); k = 0.0
    while k < d - .1:
        c = band(.07, 300, 2500) * env(.07, .01, .05); i0 = int(k * SR); x[i0:i0 + len(c)] += c; k += .16 + rng.random() * .08
    return norm(x)


def step():
    return norm(onepole(noise(.08), 600) * env(.08, .005, .07))


def chain(d):  # цепь моста
    x = np.zeros(int(d * SR), np.float32); k = 0.0
    while k < d - .1:
        t = np.arange(int(.06 * SR)) / SR; c = np.sin(2 * np.pi * (2600 + 900 * rng.random()) * t) * np.exp(-t * 70)
        i0 = int(k * SR); x[i0:i0 + len(c)] += c; k += .07 + rng.random() * .05
    return norm(onepole(x, 6000))


def arrow():  # свист стрелы
    return norm(whoosh(.28, 1800, 4200, .7))


def thunk():  # стрела втыкается
    return knock(420)


def anvil():
    t = np.arange(int(.9 * SR)) / SR
    s = sum(np.sin(2 * np.pi * f * t) * np.exp(-t * dd) for f, dd in ((1250, 5), (2810, 7), (4370, 9)))
    return norm(s + onepole(noise(.9), 5000) * np.exp(-t * 80))


def wind(d):
    t = np.arange(int(d * SR)) / SR
    return norm(onepole(noise(d), 350 + 250 * np.sin(t * .9)) * (.6 + .4 * np.sin(t * 1.3) ** 2) * np.minimum(1, t / .4) * np.clip((d - t) / .5, 0, 1))


def munch():
    x = np.zeros(int(.6 * SR), np.float32)
    for k in range(3):
        c = band(.09, 400, 3000) * env(.09, .005, .08); i0 = int(k * .18 * SR); x[i0:i0 + len(c)] += c
    return norm(x)


def fill(d):  # вода набирается
    t = np.arange(int(d * SR)) / SR
    return norm(band(d, 300, 2500) * (1 + .3 * np.sin(t * 13)) * np.minimum(1, t / .3) * np.clip((d - t) / .5, 0, 1))


fx = np.zeros(N, np.float32)
q = {k: A(*v) for k, v in {
    "hill": (r"холм", "n01"), "logs": (r"бр[её]вен", "n01"), "none": (r"ничего", "n01"),
    "tower": (r"башню", "n02"), "stakes": (r"кольев", "n02"),
    "bandits": (r"разбойники", "n03"), "brush": (r"хворостом", "n03"), "fire": (r"поджигают", "n03"),
    "stone": (r"камня", "n04"), "dig": (r"подкоп", "n05"), "fall": (r"обрушивается", "n05"),
    "round": (r"круглыми", "n06"), "weak": (r"угла", "n06"), "ladders": (r"лестницы", "n07"), "climb": (r"лезут", "n07"),
    "moat": (r"ров", "n08"), "water": (r"водой", "n08"), "nolad": (r"лестницу", "n08"), "nodig": (r"подкоп", "n08"),
    "jump": (r"перепрыгнуть", "n09"), "pole": (r"шестом", "n09"),
    "bridge": (r"подъ[её]мный|мост", "n11"), "day": (r"дн[её]м", "n11"), "night": (r"ночь", "n11"), "chain": (r"цепях", "n11"),
    "ram": (r"таран", "n12"), "hit": (r"бьют", "n12"), "grid": (r"решётку|решетку", "n13"), "drop": (r"падает", "n13"), "sec": (r"секунду", "n13"),
    "bows": (r"лук", "n14"), "slits": (r"бойницы", "n14"), "see": (r"видите", "n14"), "almost": (r"почти", "n14"),
    "siege": (r"окружают", "n15"), "food": (r"еда", "n15"), "wat": (r"вода", "n15"),
    "well": (r"колодец", "n16"), "barn": (r"амбары", "n16"), "month": (r"месяц", "n17"), "hungry": (r"голодно", "n17"), "leave": (r"уходят", "n17"),
    "rumor": (r"слух", "n18"), "masters": (r"мастера", "n18"), "merch": (r"купцы", "n18"),
    "houses": (r"дома", "n19"), "smith": (r"кузница", "n19"), "market": (r"рынок", "n19"),
    "wall2": (r"вторую", "n20"), "town": (r"город", "n20"), "pies": (r"пирожки", "n21"), "guards": (r"стражникам", "n21"),
    "castle": (r"замок", "n22")}.items()}

# переходы между кадрами (без вспышки у n10 и n13 — там тот же кадр)
for i in [f"n{k:02d}" for k in range(2, 23)]:
    if i not in ("n10", "n13"):
        put(fx, whoosh(.35, 400, 2600, .6), S(i) - .4, .1)
# n01–n02: холм, брёвна, башня, частокол
put(fx, pop(), q["hill"] - .05, .3); put(fx, pop(), q["logs"] - .05, .3); put(fx, slide_whistle(.45, 900, 450), q["none"], .15)
k = q["tower"] - .3
while k < Ee("n02"):
    put(fx, knock(200 + 20 * (int(k * 7) % 3)), k, .22); k += .3
for i in range(4): put(fx, thud(.35), q["tower"] - .3 + i * .25, .25)
put(fx, thud(.5), q["tower"] + .65, .4)
for i in range(12): put(fx, knock(260 + 15 * (i % 4)), q["stakes"] - .35 + i * (Ee("n02") + .1 - q["stakes"] + .35) / 12, .1)
# n03: разбойники, хворост, пожар (до каменных стен)
for i in range(8): put(fx, step(), S("n03") + .1 + i * .22, .18)
put(fx, scratch(.6) * .5, q["brush"], .2)
put(fx, whoosh(.6, 200, 1500, .4), q["fire"] - .05, .45)
fire_to = A(r"камня", "n04")
put(fx, crackle(fire_to - q["fire"] + .3), q["fire"], .45)
# n04: каменные стены растут
for i in range(7): put(fx, thud(.4), q["stone"] - .2 + i * .22, .35)
put(fx, rumble(1.4), q["stone"], .3); put(fx, ding(1318, .5), q["stone"] + 1.0, .2); put(fx, shimmer(.9), q["stone"] + 1.1, .2)
# n05: подкоп и обвал
put(fx, scratch(q["fall"] - q["dig"] + .2), q["dig"] - .2, .3)
put(fx, rumble(2.2), q["fall"], .9); put(fx, thud(.7), q["fall"] + .05, .7)
# n06: круглые башни
for i in range(6): put(fx, thud(.35), q["round"] - .1 + i * .15, .3)
put(fx, shimmer(1.0), q["round"] + .5, .25); put(fx, buzzer(.3), q["weak"] - .15, .12); put(fx, ding(1568, .5), q["weak"] + .15, .25)
# n07: лестницы
for i in range(3): put(fx, knock(140), q["ladders"] + .1 + i * .2, .35)
for i in range(10): put(fx, knock(320) * .5, q["climb"] - .5 + i * .3, .1)
# n08: ров, вода, лестницы падают в воду
put(fx, scratch(1.0), q["moat"] - .25, .3)
for i in range(3): put(fx, splash(.9), q["moat"] + .2 + i * .18, .45)
put(fx, fill(1.5), q["water"] - .25, .35)
put(fx, buzzer(.3), q["nolad"], .12); put(fx, buzzer(.3), q["nodig"], .12)
# n09–n10: прыжок с шестом и «плюх»
for i in range(4): put(fx, step(), q["jump"] - .45 + i * .14, .25)
put(fx, slide_whistle(.9, 300, 1300), q["pole"], .3)
put(fx, slide_whistle(.35, 1300, 300), S("n10") - .3, .3); put(fx, splash(1.2), S("n10"), 1.0)
# n11: мост опускается днём и поднимается ночью
put(fx, pop(), q["bridge"] - .05, .3)
put(fx, chain(1.0), q["day"] - .2, .35); put(fx, creak(.8), q["day"] - .1, .4); put(fx, thud(.5), q["day"] + .7, .45)
for i in range(6): put(fx, step(), q["day"] + .7 + i * .3, .2)
put(fx, chain(1.6), q["night"] + .2, .35); put(fx, creak(1.0), q["night"] + .3, .35); put(fx, thud(.4), A(r"цепях", "n11") + .4, .35)
# n12: таран
put(fx, rumble(1.2) * .6, S("n12") - .1, .3)
for h in (q["hit"], q["hit"] + .6, q["hit"] + 1.2): put(fx, thud(.7), h, .9); put(fx, knock(90), h, .5)
# n13: решётка
put(fx, whoosh(.25, 2000, 400, .5), q["drop"] - .1, .3); put(fx, clang(.9), q["drop"] + .1, .6)
put(fx, clang(.7), q["sec"], .55); put(fx, ding(2093, .6), q["sec"] + .02, .2)
for i in range(2): put(fx, thud(.4), q["sec"] + .35 + i * .1, .35)
# n14: стрелы и бойницы
for i in range(9):
    t0 = q["bows"] - .2 + i * .42; put(fx, arrow(), t0, .2); put(fx, thunk(), t0 + .45, .25)
for i in range(6): put(fx, pop(), q["slits"] - .15 + i * .1, .15)
put(fx, ding(1760, .4), q["see"], .15)
# n15: осада
for i in range(9): put(fx, pop(), q["siege"] - .3 + i * .1, .18)
put(fx, crackle(Ee("n15") - q["siege"]) * .5, q["siege"], .15)
for i in range(4): put(fx, beep(440 - i * 40, .15), q["food"] + i * .35, .1)
# n16: колодец, зерно
put(fx, thud(.5), q["well"], .4); put(fx, splash(.5), q["well"] + .5, .25)
for i in range(8): put(fx, thud(.25), q["barn"] + .05 + i * .07, .2)
# n17: месяц проходит, враги уходят
for i in range(int((q["hungry"] - S("n17")) / .1)): put(fx, beep(1400, .03), S("n17") + i * .1, .06)
put(fx, wind(Ee("n17") - S("n17") + .4), S("n17"), .3)
for i in range(10): put(fx, step(), q["leave"] + i * .25, .18)
put(fx, ding(1318, .6), q["leave"] + .2, .2)
# n18–n19: город, кузница, рынок
for i in range(14): put(fx, pop(), q["rumor"] + i * (Ee("n18") - q["rumor"] + .3) / 14, .15)
for i in range(3): put(fx, anvil(), q["smith"] + .3 + i * .5, .3)
for i in range(3): put(fx, pop(), q["market"] - .1 + i * .2, .25)
# n20: вторая стена
for i in range(12): put(fx, thud(.3), q["wall2"] - .2 + i * .12, .25)
put(fx, rumble(1.2), q["wall2"], .2)
# n21: пирожки
put(fx, pop(), q["pies"] - .05, .3); put(fx, munch(), q["guards"] + .2, .45)
# n22: поздравляю!
put(fx, shimmer(1.6), S("n22"), .4)
for k in range(8): put(fx, pop(), S("n22") + .05 + k * .09, .25)
for f0 in (1046, 1318, 1568): put(fx, ding(f0, 1.2), q["castle"] + .1, .2)

# ---------- музыка: «В пещере горного короля» (финальный аккорд на «Поздравляю») ----------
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
MUSIC_DB = 19
mix = voice + music * vr * 10 ** (-MUSIC_DB / 20) * fade * duck + fx * vr * 1.1
finish(mix, video_f, out_f)
print("ok", out_f, round(DUR, 2), "s")
