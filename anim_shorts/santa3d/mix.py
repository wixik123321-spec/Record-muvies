"""Звук 3D-шорта «Телефон Санты»: голоса + PD-записи (Герберт «March of the Toys», «Greensleeves/Carol of the Bells») + синтезированные эффекты.  python3 mix.py [VIDEO.mp4 OUT.mp4]"""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "engine"))
from mixkit import *  # noqa: F401,F403
def ring(d=.85):  # механический звонок телефона
    t = T(d); a = (np.abs(np.sin(2 * np.pi * 11 * t)) > .3).astype(np.float32); a = np.convolve(a, np.ones(200) / 200, mode="same")
    return norm((np.sin(2 * np.pi * 1180 * t) + .8 * np.sin(2 * np.pi * 1490 * t) + .35 * np.sin(2 * np.pi * 3120 * t)) * (.35 + .65 * a) * np.minimum(1, t / .01) * np.clip((d - t) / .25, 0, 1))
def sbells(d, f=5.2):  # бубенцы упряжки
    x = np.zeros(int(d * SR), np.float32); k = 0
    while k < d - .1:
        t = T(.16); q = sum(np.sin(2 * np.pi * fr * (1 + .02 * rng.random()) * t) * np.exp(-t * (26 + 10 * rng.random())) for fr in (4100, 5230, 6170, 7350)); put(x, norm(q), k, .5 + .4 * rng.random()); k += 1 / f
    return norm(x)
chalk = lambda: norm(bp(noise(.16), 2400, 7000) * np.sin(np.pi * T(.16) / .16) ** .7)
pick = lambda: norm(np.concatenate([click(), np.zeros(int(.05 * SR), np.float32), clang(.12) * .5, click() * .5]))
sq = lambda d=.22: norm(bp(noise(d), 900, 3800) * np.clip((d - T(d)) / .08, 0, 1))  # щелчок рации
m = bed([(0, S("s02"), "toys", 52), (S("s02"), S("s08"), "bells", 1), (S("s08"), S("s12"), "toys", 100), (S("s12"), S("s15"), "bells", 30), (S("s15"), S("s18"), "toys", 172), (S("s18"), S("s19"), "bells", 14), (S("s19"), DUR, "toys", 196)], open_=[(0, .3), (Ee("s19") + .1, DUR)], under=-10.5, gap=-4)
G(fade(sbells(W("s01", "^а$") - .1), .2, .5), 0, .11); G(whoosh(1.0, 300, 2400), .1, .09); G(beep(1300, .07), .9, .06); G(beep(1300, .07), 1.5, .06); G(beep(1750, .12), W("s01", "сантой"), .08)
G(ring(1.0), W("s01", "всё"), .13); G(ring(.8), W("s01", "номера") + .5, .11)
G(fade(AMB("hum", S("s05") - S("s02")), .4, .4), S("s02"), .05); G(relay(), S("s02") + .4, .12); G(thud(.5), W("s02", "секретный"), .22); G(ring(1.1), W("s02", "звонит") - .2, .12); G(ring(.9), Ee("s02") + .05, .22)
G(pop(), W("s03", "генерал"), .16); G(pop(), W("s03", "полковник"), .16); G(ring(.8), W("s03", "значит") - .2, .09); G(boom(1.2), W("s03", "очень"), .14)
G(pick(), S("s04") - .3, .4); G(sq(), S("s05") - .22, .10); G(shimmer(.8), W("s05", "санта"), .10); G(thud(.8), S("s06") - .05, .3); G(slide_whistle(.35, 700, 260), S("s06") - .3, .07)
G(whoosh(.4, 300, 1800), S("s07") - .2, .12); G(sfx.creak(.5), W("s07", "разозлиться"), .06); G(ding(1318, .9), W("s07", "понял"), .12); G(shimmer(1.1), W("s07", "настоящий"), .10)
G(sbells(1.1), S("s08"), .06); G(ding(1568, .9), Ee("s08") + .05, .13); G(ding(2093, .9), Ee("s08") + .17, .10)
G(page(), S("s09") + .1, .22); G(page(), W("s09", "газете"), .16); G(buzzer(.4) if "buzzer" in globals() else thud(.4), W("s09", "ошиблись"), .09); G(thud(.8), W("s09", "ошиблись") + .1, .32); G(ring(.6), W("s09", "номер"), .10)
for i in range(6): G(ring(.38), S("s10") + .05 + i * .38, .075 + .01 * (i % 3))
G(pop(), W("s10", "посадил"), .16); G(pick(), W("s10", "отвечать"), .2)
G(pick(), S("s11") - .25, .3); G(sq(), Ee("s11") + .02, .12); G(ding(1760, .5), W("s11", "санта"), .08)
for i in range(int((Ee("s12") - W("s12", "солдаты")) / .2)): G(chalk(), W("s12", "солдаты") + i * .2, .10)
G(thud(.7), S("s13") - .1, .3); G(slide_whistle(.45, 420, 900), S("s13") - .35, .07); G(gulp(), S("s14") - .15, .2); every(W("s14", "сотр[её]м"), Ee("s14") + .1, .14, chalk, .09)
G(sfx.tone(.9, 196, 196, .5), W("s15", "карту"), .12); G(pick(), W("s15", "позвонил"), .28); G(ding(988, .7), W("s15", "карту") + .5, .08)
G(sq(.3), S("s16") - .3, .14); G(beep(900, .1), S("s16") - .1, .07); G(fade(sbells(1.6), .1, .5), W("s16", "сани"), .10); G(boom(1.0), W("s16", "неопознанный"), .10); G(slide_whistle(.5, 500, 1300), W("s16", "сани") - .1, .06)
G(whoosh(.7, 250, 2600), S("s17") - .15, .14); G(shimmer(1.0), S("s17") + .1, .10); every(W("s17", "звонков"), Ee("s17"), .42, lambda: ring(.3), .06)
for i in range(7): G(page(), W("s18", "писали") + i * .27, .07)
G(fade(AMB("wind", Ee("s18") - S("s18")), .4, .5), S("s18"), .012); G(clang(.35), W("s18", "запертом"), .12); G(click(), W("s18", "запертом") + .2, .3); G(thud(.7), W("s18", "секретные") + .05, .28)
for k in np.arange(S("s18"), Ee("s18"), .33): G(click(), k + .2 * rng.random(), .035)  # треск камина
G(fade(sbells(DUR - S("s19") - .1), .3, .8), S("s19"), .07); G(pop(), S("s19") + .3, .12); G(ding(1046, 1.0), Ee("s19") + .15, .13); G(ding(1568, 1.0), Ee("s19") + .3, .11)
finish(m)
