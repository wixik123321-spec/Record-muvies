"""Звук 3D-шорта «Меня придумали, а открывашку забыли»: голоса + PD-записи (Джоплин, Григ, Сати, Суза, Чайковский) + синтезированные эффекты.  python3 mix.py [VIDEO.mp4 OUT.mp4]"""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "engine"))
from mixkit import *  # noqa: F401,F403
def tin(f=640, d=.9): t = T(d); return norm(sum(a * np.sin(2 * np.pi * f * k * t) * np.exp(-t * r) for k, a, r in ((1, 1, 7), (2.32, .75, 10), (3.87, .5, 14), (5.21, .35, 19))) + bp(noise(d), 1500, 7000) * np.exp(-t * 60) * .8)
def bonk(): t = T(.5); return norm(np.sin(2 * np.pi * np.cumsum(520 * np.exp(-t * 5) + 150) / SR) * np.exp(-t * 9) + tin(420, .5) * .7)
def meow(d=.62, f=560): t = T(d); u = t / d; p = f * (1 + .55 * np.sin(np.pi * u ** .8)); ph = 2 * np.pi * np.cumsum(p) / SR; x = sum(np.sin(ph * k) / k ** .8 for k in range(1, 9)); return norm(bp(x.astype(np.float32), 500 + 0, 2600) * np.sin(np.pi * u) ** .6)
def purr(d): t = T(d); return norm(lp(noise(d), 320) * (.5 + .5 * np.sign(np.sin(2 * np.pi * 25 * t))) * (.6 + .4 * np.sin(2 * np.pi * .8 * t)))
def bugle(): x = np.zeros(int(1.3 * SR), np.float32); [put(x, fade(norm(sum(np.sin(2 * np.pi * f * k * T(L)) / k for k in range(1, 9))), .015, .05), a, .9) for f, a, L in ((392, 0, .13), (523, .15, .13), (659, .30, .13), (784, .45, .3), (659, .77, .13), (784, .92, .36))]; return norm(bp(x, 300, 4200))
def thunder(): return norm(boom(2.2) + np.pad(crack(), (0, int(2.2 * SR) - len(crack()))) * .8)
def run(d): x = np.zeros(int(d * SR), np.float32); [put(x, step(), k * .085, .4 + .5 * rng.random()) for k in range(int(d / .085) - 2)]; return norm(x)
hit = W("q01", "забыли") + .34; att = W("q05", "атаку") - .22; bay = W("q06", "штыком") + .32; rv = W("q08", "^так") - .12; sn = Ee("q13") + .38
m = bed([(0, S("q05") - .1, "entertainer", 0), (S("q05") - .1, bay, "washington_post", 0), (bay + .3, S("q07"), "gymnopedie", 14), (S("q07"), rv, "maple", 0), (rv + .1, W("q09", "банки") - .3, "mountain_king", 0), (W("q09", "банки") - .3, S("q11") - .1, "entertainer", 30), (S("q11") - .1, S("q12") - .1, "gymnopedie", 40), (S("q12") - .1, S("q14") - .1, "toys", 0), (S("q14") - .1, DUR, "entertainer", 0)], open_=[(0, .3), (att + .5, S("q06") - .1), (rv, rv + .8), (Ee("q14") + .1, DUR)], under=-11, gap=-4.5)
def amb_(a, b, f, v): d = b - a; G(fade(f(d), min(.4, d / 4), min(.5, d / 4)), a, v)
G(whoosh(.5, 300, 1500), W("q01", "открыть") - .1, .10); G(whoosh(.24, 500, 3000), hit - .17, .30); G(bonk(), hit, .42); G(shimmer(.9), hit + .12, .12)
G(ding(1046, 1), W("q02", "тысяча") + .15, .12); G(pop(), W("q02", "консервная") - .05, .2); G(ding(1568, .9), W("q02", "консервная") + .1, .12); every(W("q02", "еда"), Ee("q02"), .12, click, .10); G(shimmer(1), W("q02", "годами"), .12)
for k in (W("q03", "железные"), W("q03", "железные") + .24, W("q03", "толстые") + .05): G(tin(760), k, .26)
G(whoosh(.8, 300, 1800), W("q03", "написано") - .75, .10); G(whoosh(.35, 400, 2200), W("q04", "молоток") - .3, .12); G(whoosh(.35, 500, 2600), W("q04", "зубило") - .3, .12); [G(tin(980 + 120 * i), W("q04", "зубило") + .35 + .35 * i, .34) for i in (0, 1)]
G(clang(.6), S("q05") + .1, .08); G(bugle(), att + .28, .22); G(run(S("q06") - att), att, .16); G(whoosh(.6, 300, 2400), att - .05, .16)
G(whoosh(.25, 600, 3600), bay - .16, .26); G(tin(520), bay, .3); G(splash(.9), bay + .03, .30); G(boom(1.1), bay, .20); G(slide_whistle(.5, 500, 1500), bay + .05, .08); G(squish(.4), bay + .34, .34); [G(gulp(), bay + 1.0 + i * .27, .10) for i in range(5)]; c0 = W("q06", "потолке") + .75; G(slide_whistle(.4, 1300, 500), c0, .07); G(knock(500), c0 + .43, .22)
every(S("q07"), W("q07", "мастер") - .4, .11, click, .12); G(pop(), W("q07", "мастер") - .2, .24); G(ding(1318, .9), W("q07", "мастер"), .12); G(shimmer(1.2), W("q07", "открывашку") - .1, .18)
G(ding(1568, .8), S("q08") + .1, .12); G(whoosh(.4, 300, 2600), rv - .2, .2); G(thunder(), rv, .42); G(clang(.8), rv + .08, .16); G(boom(1.4), rv + .36, .2)
G(clang(.5), W("q09", "серп"), .12); G(clang(.6), W("q09", "штык"), .14); G(creak(.5), W("q09", "дома") - .2, .10); k0 = W("q09", "банки"); G(bell(.35), k0 - .3, .05); every(k0 + .2, Ee("q09") + .1, .42, lambda: saw(.34), .10)
every(S("q10"), Ee("q10") + .5, .35, step, .16); [G(splash(.35), S("q10") + .3 + i * .62, .14) for i in range(5)]; G(meow(.5, 600), Ee("q10") + .15, .16)
amb_(S("q11") - .1, S("q12") - .15, lambda d: AMB("wind", d), .14); G(ding(880, 1), W("q11", "арктику"), .10); every(W("q11", "открыли") - .1, W("q11", "сто") + .5, .07, click, .10); G(ding(1174, 1.2), W("q11", "сто") + .5, .15)
G(knock(700), W("q12", "мясо") + .35, .16); every(W("q12", "коту") + .25, W("q12", "понравилось") - .35, .16, gulp, .09); G(meow(.7, 520), Ee("q12") + .05, .26); amb_(W("q12", "понравилось"), S("q13") - .1, purr, .10); [G(pop(), W("q12", "понравилось") + .1 + i * .2, .09) for i in range(4)]
G(shimmer(.9), W("q13", "колечко"), .16); G(ding(1760, .7), W("q13", "просто") + .2, .10); G(creak(max(.5, sn - W("q13", "потянули") - .2)), W("q13", "потянули") + .2, .13); G(tin(1500, 1.2), sn, .40); G(boing := slide_whistle(.35, 700, 1500), sn + .04, .10); G(coin(3600), sn + .1, .14)
G(gulp(), S("q14") - .3, .10); G(whoosh(.35, 400, 2200), W("q14", "молоток") - .3, .13); G(tin(980, .5), W("q14", "зубило") + .1, .10); G(whoosh(.5, 300, 1500), Ee("q14") + .25, .14)
finish(m)
