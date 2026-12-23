"""Звук шорта «Он продал Эйфелеву башню»: голос + PD-записи (регтайм, Сати) + синтезированные эффекты.  python3 mix.py [VIDEO.mp4 OUT.mp4] → build/mix.wav"""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "engine"))
from mixkit import *  # noqa: F401,F403
m = bed([(0, S("s09"), "entertainer", 0), (S("s09"), S("s11"), "gymnopedie", 6), (S("s11"), S("s13"), "maple", 0), (S("s13"), S("s14"), "gymnopedie", 20), (S("s14"), DUR, "entertainer", 0)], open_=[(Ee("s14") + .1, DUR)], under=-10, gap=-4)
last = -9
for e in X["events"]:
    t, ty, k = e["t"], e["type"], e["key"]
    if ty == "stamp": G(thud(.5), t + .08, .4)
    elif ty in ("tag", "plate"):
        if t - last > .15: G(pop(), t + .03, .2); G(whoosh(.25, 500, 2500), t - .05, .07); last = t
    elif ty == "check": G(ding(1568, .5), t, .13)
    elif ty == "comic":
        if k.startswith("СВИСТ"): G(police(.9), t, .09)
        elif k.startswith("ХРУСТЬ"): G(crack(), t, .34); G(creak(.6), t + .1, .12)
        else: G(pop(), t, .13)
G(page(), S("s02") + .4, .16); G(page(), W("s02", "читает"), .18); G(creak(.7), W("s02", "ржавеет"), .09); G(clang(.4), W("s02", "ржавеет") + .35, .04)
G(ding(1760, .8), W("s03", "рождается"), .16); G(shimmer(.9), W("s03", "наглый"), .10)
for i in range(3): G(page(), W("s04", "печатает") + i * .32, .15); G(thud(.25), W("s04", "печатает") + .1 + i * .32, .16)
every(W("s04", "зов[её]т") + .1, Ee("s04"), .3, step, .10); G(fade(AMB("crowd", Ee("s06") - W("s04", "отель")), .5, .8), W("s04", "отель"), .025)
G(page(), S("s07") + .2, .1); G(coins(6, .5), W("s07", "взятку"), .13); G(shimmer(.8), W("s08", "настоящий"), .10)
G(coins(14, .9), S("s09") + .1, .13); G(fade(train_(W("s09", "^а$") - W("s09", "люстиг") + .2), .1, .4), W("s09", "люстиг"), .13); G(slide_whistle(.6, 300, 900), W("s09", "люстиг") - .1, .05); G(slide_whistle(.8, 520, 150), W("s09", "башни"), .11)
for i in range(4): G(page(), S("s10") + .2 + i * .45, .13)
G(train_(1.2), W("s11", "возвращается"), .08)
every(W("s12", "мошенник"), W("s12", "америку") - .1, .19, step, .15); G(clang(.7), W("s12", "поймали"), .12); G(page(), W("s12", "фальшивых"), .15)
for i, w in enumerate(range(9)): G(click(), W("s13", "ученик") + i * .075, .22)
G(thud(.7), S("s13") + .05, .25); G(ding(1046, .9), Ee("s14") + .15, .14); G(ding(1318, .9), Ee("s14") + .3, .12)
finish(m)
