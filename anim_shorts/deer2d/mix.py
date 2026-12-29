"""Звук TikTok «Олени Санты — девочки»: голоса + PD-запись «Jingle Bells» (биг-бэнд) + синтезированные эффекты.  python3 mix.py [VIDEO.mp4 OUT.mp4]"""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "engine"))
from mixkit import *  # noqa: F401,F403
def sbells(d, f=5.2):
    x = np.zeros(int(d * SR), np.float32); k = 0
    while k < d - .1:
        t = T(.16); q = sum(np.sin(2 * np.pi * fr * (1 + .02 * rng.random()) * t) * np.exp(-t * (26 + 10 * rng.random())) for fr in (4100, 5230, 6170, 7350)); put(x, norm(q), k, .5 + .4 * rng.random()); k += 1 / f
    return norm(x)
needles = lambda: norm(np.concatenate([knock(1900) * .8, np.zeros(int(.03 * SR), np.float32), knock(2300)]))  # спицы: щёлк-щёлк
m = bed([(0, S("r05"), "jingle", 0), (S("r05"), S("r06"), "bells", 16), (S("r06"), S("r09"), "jingle", 24), (S("r09"), S("r10"), "bells", 28), (S("r10"), S("r11"), "jingle", 60), (S("r11"), S("r12"), "bells", 16), (S("r12"), DUR, "jingle", 84)], open_=[(0, .3), (Ee("r12") + .1, DUR)], under=-10.5, gap=-4)
for i in IT:
    if i not in ("r01", "r09"): G(needles(), S(i) - .13, .22); G(whoosh(.24, 500, 2600), S(i) - .15, .08)
G(fade(sbells(W("r01", "странного") - .5), .1, .4), 0, .11); G(pop(), .3, .16); [G(pop(), W("r01", "странного") - .4 + i * .13, .17) for i in range(3)]
G(ding(1568, .8), W("r02", "рога"), .13); G(slide_whistle(.35, 900, 260), W("r02", "сбрасывают"), .10); G(knock(700), W("r02", "сбрасывают") + .5, .32); G(knock(620), W("r02", "сбрасывают") + .66, .28); G(thud(.5), W("r02", "рождества"), .22)
G(shimmer(1.0), W("r03", "самки") - .05, .13); G(ding(1760, .9), W("r03", "самки"), .12); G(fade(sbells(Ee("r04") - S("r04")), .2, .3), S("r04"), .08); G(ding(1318, .8), W("r04", "девочки"), .13); G(ding(1976, .8), W("r04", "девочки") + .12, .11); G(coins(5, .4), W("r04", "девочки") + .1, .05)
G(bell(.35) if False else ding(2349, .4), S("r05") - .05, .09); G(pop(), W("r06", "золотые"), .15); G(ding(1046, .7), W("r06", "золотые"), .09); G(whoosh(.5, 300, 3000), W("r06", "зимой") - .2, .12); G(shimmer(.9), W("r06", "синими") - .1, .12); G(boom(1.0), W("r06", "темноте") - .4, .13)
for i in range(3): G(sfx.squish(), S("r07") + .2 + i * .35, .08)
G(beep(1200, .08), W("r07", "тепловой"), .08); G(beep(1700, .12), W("r07", "тепловой") + .15, .08); G(fade(tone(.8, 500, 1100, .5), .1, .3), W("r07", "светится"), .065)
every(S("r08") + .1, W("r08", "спать") - .1, .35, sfx.squish, .10); G(slide_whistle(.9, 700, 300), W("r08", "спать"), .07); G(thud(.45), S("r09") - .15, .24); G(ding(2349, .4), S("r09") - .05, .08)
G(fade(AMB("wind", Ee("r10") - S("r10")), .3, .3), S("r10"), .03); every(S("r10"), Ee("r10"), .22, step, .055); G(pop(), W("r10", "мороз"), .10); G(pop(), W("r10", "тяж[её]лые"), .10)
G(thud(.5), W("r11", "есть"), .24); G(pop(), W("r11", "морковка") - .3, .18); G(crack(), Ee("r11") + .1, .18)
G(fade(sbells(DUR - S("r12") - .2), .2, .6), S("r12"), .10); G(whoosh(.5, 400, 3000), S("r12") + .45, .12); G(crack(), W("r12", "тащит") + .3, .10); G(ding(1568, .9), Ee("r12") + .15, .13); G(ding(2093, .9), Ee("r12") + .28, .11)
finish(m)
