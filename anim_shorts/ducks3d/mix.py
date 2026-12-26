"""Звук 3D-шорта «28 000 игрушек сбежали в океан»: голоса + PD-записи (Сати, Григ, Джоплин, Суза) + синтезированные эффекты.  python3 mix.py [VIDEO.mp4 OUT.mp4]"""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "engine"))
from mixkit import *  # noqa: F401,F403
def sea(d, v=1.0): t = T(d); return norm(lp(noise(d), 520) * (.55 + .45 * np.sin(2 * np.pi * .19 * t) ** 2) + bp(noise(d), 900, 3200) * .10 * (np.sin(2 * np.pi * .19 * t + .8) ** 4)) * v
def storm(d): t = T(d); return norm(lp(noise(d), 380) * (.6 + .4 * np.sin(2 * np.pi * .33 * t)) + bp(noise(d), 300, 1100) * (.22 + .18 * np.sin(2 * np.pi * .21 * t + 1)))
def quack(f=430): d = .16; t = T(d); return norm(np.sign(np.sin(2 * np.pi * (f - 380 * t) * t)) * .5 + np.sin(2 * np.pi * 2 * (f - 380 * t) * t)) * np.hanning(len(t)) ** .5
def sq(): return sfx.squish(.16)
m = bed([(0, S("q03") - .1, "entertainer", 0), (S("q03") - .1, S("q04"), "mountain_king", 30), (S("q04"), S("q07"), "maple", 0), (S("q07"), S("q08"), "morning", 8), (S("q08"), S("q12"), "entertainer", 44), (S("q12"), S("q13"), "maple", 30), (S("q13"), S("q14"), "washington_post", 0), (S("q14"), S("q16"), "maple", 60), (S("q16"), S("q18"), "gymnopedie", 14), (S("q18"), DUR, "morning", 24)], open_=[(0, .3), (Ee("q18") + .1, DUR)], under=-10.5, gap=-4)
def amb(a, b, f, v): d = b - a; G(fade(f(d), min(.4, d / 4), min(.5, d / 4)), a, v)
amb(0, S("q03") - .1, sea, .07); amb(S("q03") - .15, S("q05") - .1, storm, .15); amb(S("q05") - .1, S("q07") - .1, storm, .07); amb(S("q07") - .1, S("q08"), sea, .09); amb(S("q16") - .1, S("q18"), sea, .07); amb(S("q18"), W("q18", "куда"), sea, .06); G(fade(AMB("birds", S("q08") - S("q07")), .4, .4), S("q07"), .035); G(fade(AMB("wind", S("q13") - S("q12")), .3, .3), S("q12"), .07)
G(whoosh(.7, 300, 1800), .02, .13); [G(sq(), .25 + i * .33, .10) for i in range(4)]; a = W("q01", "океан"); G(splash(1.1), a - .1, .20); G(ding(1046, .9), a + .1, .12)
G(quack(), S("q02") - .12, .10); G(quack(480), S("q02") + .02, .08); every(S("q02") + .1, Ee("q02"), .36, sq, .06)
G(boom(1.6), S("q03") + .2, .20); G(boom(1.4), W("q03", "шторм") - .1, .28); G(sfx.creak(.7), W("q03", "контейнеры") - .3, .09); f = W("q03", "упали") - .35; [G(clang(.6), f + i * .26, .13) for i in range(3)]; [G(splash(1.1), f + .45 + i * .3, .17) for i in range(3)]; G(thud(.6), f + .4, .3)
G(sfx.creak(.5), S("q04"), .08); [(G(pop(), W("q04", w) - .12, .24), G(sq(), W("q04", w) + .02, .08)) for w in ("утки", "бобр", "черепахи", "лягушки")]
G(slide_whistle(.5, 500, 900), S("q05") - .1, .05); G(gulp(), Ee("q05") + .05, .13); G(quack(520), S("q06") - .1, .09); G(boom(.8), W("q06", "ванной"), .10)
[(G(splash(.6), W("q07", "пляж") - .3 + i * .35, .09), G(sq(), W("q07", "пляж") + i * .35, .10)) for i in range(3)]; G(ding(1318, .8), W("q07", "первые"), .13)
G(ding(1568, .7), W("q08", "течения"), .10); v = W("q08", "вдруг"); G(whoosh(.5, 300, 2600), v - .2, .13); [G(pop(), v + .25 + i * .11, .13) for i in range(9)]; G(shimmer(1.4), W("q08", "помощников") - .2, .16)
G(page(), S("q09") + .1, .2); G(quack(), W("q09", "уточки") - .12, .13); G(pop(), W("q09", "уточки") - .3, .2)
every(S("q10") + .3, W("q10", "вода"), .5, lambda: beep(1150, .05), .05); [G(beep(1250 + 170 * i, .07), W("q10", "компьютер") + i * .12, .07) for i in range(4)]; G(ding(1760, .9), W("q10", "следующий") - .1, .14)
G(whoosh(1.4, 300, 900), W("q11", "кругу") - .9, .10); G(whoosh(.8, 400, 1800), W("q11", "унесло") - .1, .12); [G(crack(), W("q11", "лёд") - .1 + i * .13, .14) for i in range(3)]; G(shimmer(.8), W("q11", "лёд"), .10)
[G(knock(1700), S("q12") + i * .085, .06) for i in range(8)]; G(ding(2093, .6), Ee("q12") + .05, .07)
G(whoosh(1.2, 250, 1600), W("q13", "проползли") - .2, .10); G(ding(1318, .8), W("q13", "ледовитый"), .11); G(coins(5, .3), W("q13", "атлантику"), .06); G(shimmer(1.2), W("q13", "атлантику") - .05, .16); G(ding(1568, 1.0), W("q13", "атлантику") + .15, .12)
G(page(), S("q14") - .05, .4); G(coins(18, 1.4), W("q14", "сто") - .1, .16)
G(slide_whistle(.35, 400, 1100), S("q15") - .15, .08); every(S("q15") + .4, Ee("q15"), .42, sq, .07); G(coins(8, .6), S("q15") + .2, .09)
G(boom(1.4), S("q16"), .10); G(ding(880, 1.4), W("q16", "исчезает"), .07); G(pop(), W("q17", "ванну") - .15, .14); G(ding(988, 1.2), Ee("q17") + .05, .08)
G(sq(), W("q18", "утёнка"), .12); h = W("q18", "домой") - .3; G(whoosh(.5, 400, 2600), h, .13); every(h + .3, W("q18", "куда"), .22, gulp, .05); G(splash(.7), h + .4, .12); G(shimmer(1.3), W("q18", "куда") - .1, .14); G(quack(), Ee("q18") + .1, .12); G(ding(1046, 1.0), Ee("q18") + .3, .12); G(ding(1568, 1.0), Ee("q18") + .45, .10)
finish(m)
