"""Звук TikTok «Девочку отправили по почте»: голоса + PD-записи (Джоплин, Суза, Григ, Сати) + синтезированные эффекты.  python3 mix.py [VIDEO.mp4 OUT.mp4]"""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "engine"))
from mixkit import *  # noqa: F401,F403
def rip(d=.34): t = T(d); return norm(bp(noise(d), 1500, 9000) * (.45 + .55 * (rng.random(len(t)) > .55)) * np.sin(np.pi * t / d) ** .6)  # рвём бумагу
def snip(): return norm(np.concatenate([bp(noise(.05), 2500, 9000) * .7, np.zeros(int(.05 * SR), np.float32), click()]))  # ножницы
def peep(n=2): t = T(.13); one = np.sin(2 * np.pi * np.cumsum(2700 + 1500 * np.sin(np.pi * t / .13)) / SR) * np.sin(np.pi * t / .13); g = np.zeros(int(.06 * SR)); return norm(np.concatenate([np.concatenate([one, g]) for _ in range(n)]).astype(np.float32))  # цыплёнок
def toot(d=1.0): t = T(d); return norm(lp(sum(np.sin(2 * np.pi * f * (1 + .004 * np.sin(2 * np.pi * 5 * t)) * t) for f in (311, 370, 415, 466)) + noise(d) * .25, 1800) * np.minimum(1, t / .06) * np.clip((d - t) / .25, 0, 1))  # гудок паровоза
stamp_ = lambda: thud(.45)
m = bed([(0, S("m03"), "maple", 0), (S("m03"), S("m04"), "morning", 6), (S("m04"), S("m06"), "entertainer", 0), (S("m06"), S("m08"), "washington_post", 8), (S("m08"), S("m10"), "maple", 34), (S("m10"), S("m12"), "entertainer", 44), (S("m12"), S("m14"), "morning", 30), (S("m14"), S("m15"), "maple", 60), (S("m15"), S("m17"), "entertainer", 20), (S("m17"), S("m18"), "mountain_king", 60), (S("m18"), S("m19"), "gymnopedie", 14), (S("m19"), DUR, "washington_post", 0)], open_=[(0, .3), (Ee("m19") + .1, DUR)], under=-10.5, gap=-4)
for i in IT:
    if i != "m01": G(page(), S(i) - .3, .16); G(whoosh(.35, 400, 1300), S(i) - .34, .05)
G(rip(), .05, .08); G(stamp_(), W("m01", "почте", 2.4), .42); G(bell(.3), W("m01", "почте", 2.4) + .12, .06)
G(pop(), S("m02") - .1, .2); G(stamp_(), W("m02", "посылка", 1.2), .3); G(ding(1568, .7), W("m02", "посылка", 1.2) + .06, .1)
G(page(), W("m03", "тысяча", .8), .24); G(stamp_(), W("m03", "четырнадцатый", 2), .24); G(shimmer(1.0), W("m03", "бабушке", 6), .11)
G(toot(.9), S("m04") + .2, .05); G(slide_whistle(.4, 1100, 420), W("m04", "дорого", 1.8), .08); every(W("m04", "большие", 5) - .2, Ee("m04"), .22, stamp_, .13)
[G(page(), S("m05") + .3 + i * .28, .2) for i in range(4)]; G(buzzer(.25), W("m05", "ни", 3.2), .08); G(ding(1760, .8), W("m05", "слова", 3.4), .13)
G(sfx.creak(.4), S("m06") + .15, .06); G(bell(.25), W("m06", "двадцать", .6), .05); G(stamp_(), W("m06", "хрупкое", 2), .32); G(stamp_(), W("m06", "не", 3), .34)
G(sfx.creak(.5), S("m07") + .3, .06); G(buzzer(.4), W("m07", "нельзя", 2.4), .11); G(stamp_(), W("m07", "нельзя", 2.4), .26)
[G(knock(500), W("m08", "марки", 0) + .1 + i * .2, .1) for i in range(4)]; G(coins(4, .3), W("m08", "цента", 1.8), .1); G(stamp_(), W("m08", "прямо", 3.4), .3)
[G(sfx.squish(), S("m09") + .05 + i * .22, .06) for i in range(3)]; G(slide_whistle(.35, 700, 1500), W("m09", "щекотно", .6), .07)
G(peep(3), W("m10", "цыпл", 3) + .5, .10); G(ding(1318, .7), W("m10", "цыпл", 3), .1); G(peep(2), S("m10") + .3, .05)
G(peep(2), Ee("m11") + .1, .10); G(sfx.squish(), W("m11", "коллега", 1), .08)
d12 = Ee("m12") - S("m12") + .4; G(fade(train_(d12), .3, .5), S("m12") - .1, .07); G(toot(1.1), S("m12") + .1, .06); G(ding(1568, .7), W("m12", "знакомый", 4.6), .1)
every(S("m13") + .2, W("m13", "прямо", 2.4), .34, step, .08); [G(knock(620), W("m13", "посылку", 1.6) + i * .16, .12) for i in range(3)]; G(shimmer(1.3), W("m13", "прямо", 2.6), .13)
G(slide_whistle(.45, 1200, 380), W("m14", "ждала", 1.6), .06); G(ding(1174, .8), W("m14", "варенье", 2.4), .11); G(sfx.squish(), W("m14", "варенье", 2.4) + .1, .07)
every(W("m15", "историки", 1.8), W("m15", "семь", 4), .24, pop, .11); G(stamp_(), W("m15", "семь", 4), .34)
G(sfx.squeak(.2) if hasattr(sfx, "squeak") else pop(), S("m16") + .5, .06); G(coins(8, .5), W("m16", "пятьдесят", 6), .13); G(stamp_(), W("m16", "долларов", 6.6), .28)
G(boom(.7), S("m17") - .05, .16); G(stamp_(), W("m17", "больше", 1.2), .42); G(crack(), W("m17", "берём", 1.8), .10)
G(stamp_(), W("m18", "запретила", 1.4), .34); G(shimmer(1.7), W("m18", "уже", 4.6), .12); G(bell(.35), W("m18", "доехала", 5), .05)
G(rip(.25), S("m19"), .1); G(stamp_(), W("m19", "почте", 1.8), .36); [G(pop(), W("m19", "признавайтесь", 2.4) + i * .14, .15) for i in range(3)]; G(ding(1318, .9), Ee("m19") + .1, .12); G(ding(1976, 1.0), Ee("m19") + .24, .11); G(peep(2), Ee("m19") + .55, .08)
finish(m)
