"""Звук 3D-мультика «Дід на рибалці»: голоси + PD-записи (Джоплін, Гріг, Саті, Герберт, Суза) + синтезовані ефекти.  python3 mix.py [VIDEO.mp4 OUT.mp4]"""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "engine"))
from mixkit import *  # noqa: F401,F403
PRE = {'r06': 1.35, 'r08': 0.95}; S0 = S; S = lambda i: S0(i) - PRE.get(i, 0)  # noqa: E731
def tap(f=1500): return knock(f)
def clink(): t = T(.7); return norm(sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t * r) for f, a, r in ((2650, 1, 9), (4120, .6, 13), (5870, .35, 18))))
def frog(): t = T(.42); g = np.where(t < .15, np.sin(np.pi * np.clip(t / .15, 0, 1)), np.sin(np.pi * np.clip((t - .19) / .23, 0, 1)) * (t > .19)); return norm(bp(np.sign(np.sin(2 * np.pi * np.cumsum(62 + 45 * t) / SR)).astype(np.float32), 350, 1900) * g)
def snore(): t = T(2.0); a = np.clip(np.sin(np.pi * np.clip(t / 1.0, 0, 1)), 0, 1) ** .8 * (t < 1); b = np.clip(np.sin(np.pi * np.clip((t - 1.15) / .8, 0, 1)), 0, 1) * (t > 1.15); saw_ = (np.cumsum(np.full(len(t), 38.)) / SR % 1) * 2 - 1; return norm(bp(saw_.astype(np.float32), 90, 900) * a + bp(noise(2.0), 500, 1600)[:len(t)] * b * .25)
def crow(): t = T(.45); f = 520 - 160 * t / .45; ph = np.cumsum(f) / SR % 1; return norm(bp((ph * 2 - 1).astype(np.float32) + noise(.45)[:len(t)] * .5, 700, 3000) * np.sin(np.pi * t / .45) ** .6)
def cricket(d):
    x = np.zeros(int(d * SR) + SR, np.float32); k = .1
    while k < d - .3:
        for j in range(3): t = T(.03); put(x, norm(np.sin(2 * np.pi * 4300 * t) * np.sin(np.pi * t / .03)), k + j * .045, .8)
        k += .42 + .1 * rng.random()
    return x[:int(d * SR)]
def rustle(d=.6): t = T(d); return norm(bp(noise(d), 1800, 7500) * np.sin(np.pi * t / d) * (.5 + .5 * np.abs(np.sin(2 * np.pi * 9 * t))))
def sizzle(d): t = T(d); return norm(bp(noise(d), 3000, 9500) * (.7 + .3 * lp(noise(d), 40)) * np.minimum(1, t / .1) * np.clip((d - t) / .4, 0, 1))
bald = W("r03", "шпаківня"); two = W("r04", "два"); cut6 = W("r06", "заправку") - .35; yb = W("r09", "бахнемо"); one, dva = W("r10", "раз"), [w["s"] for w in D["cap"] if w["line"] == "r10" and w["w"].lower().startswith("два")][0]; blue = W("r10", "сині"); cat = W("r11", "ловлю"); hit = W("r13", "хильнув"); hot = W("r14", "нагріло"); trip = W("r15", "перечепився"); fell = W("r17", "впав") + .12; f2 = W("r21", "впав") + .42
m = bed([(0, S("r02") - .1, "entertainer", 0), (S("r02") - .1, two - .1, "mountain_king", 0), (two - .1, cut6, "washington_post", 0), (cut6, S("r08"), "maple", 0), (S("r08"), S("r09"), "morning", 0), (S("r09"), S("r12"), "entertainer", 21), (S("r12"), S("r14"), "toys", 0), (S("r14"), fell, "mountain_king", 60), (fell + .8, S("r19"), "gymnopedie", 0), (S("r19"), f2, "washington_post", 40), (f2 + .7, S("r23"), "gymnopedie", 30), (S("r23"), S("r25"), "maple", 40), (S("r25"), DUR, "entertainer", 0)], open_=[(0, .25), (fell, fell + .7), (f2, f2 + .6), (Ee("r25") + .1, DUR)], under=-11, gap=-4.5)
def at(a, b, f, v): d = b - a; d > .3 and G(fade(f(d), min(.3, d / 4), min(.4, d / 4)), a, v)
def walk(a, b, st, v=.11): every(a, b, st, step, v)
AM = lambda k: (lambda d: AMB(k, d))
# ніч, двір
at(0, S("r02"), AM("river"), .03); at(0, S("r02"), AM("birds"), .035); [G(pop(), .15 + .2 * i, .10) for i in (0, 1)]; G(shimmer(.9), .7, .10)
at(S("r02") - .1, S("r06"), cricket, .035); at(S("r02") - .15, S("r02") + 1.9, lambda d: motor(d, 62), .10); G(creak(.35), S("r02") + 1.85, .10)
G(creak(.7), S("r03") - .1, .16); walk(W("r03", "виходить") + .25, W("r03", "лисий"), .42); G(whoosh(.35, 300, 1800), bald - .4, .08); G(ding(2093, 1.2), bald, .16); G(shimmer(1.2), bald, .14); G(ding(1760, .9), W("r03", "блищить") - .05, .10)
walk(S("r04"), S("r04") + .8, .4); G(whoosh(.7, 300, 1600), two - .75, .08); G(boom(1.2), two, .17); G(clink(), two, .13); G(clink(), two + .25, .12); G(clink(), S("r05") + .02, .10)
# дорога, заправка
at(S("r06") - .1, cut6, lambda d: motor(d, 78), .10); G(bell(.5), cut6 + .05, .05); walk(cut6 + .1, W("r06", "узяв"), .3); at(cut6, S("r08"), AM("hum"), .03); G(ding(1318, .9), W("r06", "ще"), .13); G(clink(), W("r06", "ще") + .15, .11); G(clink(), W("r06", "ще") + .4, .10); G(clink(), S("r07") + .1, .10); G(pop(), S("r07") + .35, .15)
# озеро
at(S("r08") - .1, S("r12"), AM("birds"), .035); at(S("r08") - .1, S("r12"), AM("river"), .03); walk(S("r08"), S("r08") + 1.5, .42); G(sfx.creak(.5), W("r08", "вудочки") + .1, .10); G(slide_whistle(.5, 900, 420), W("r08", "закидував"), .05); G(tap(900), S("r09") + .1, .10); G(ding(1046, 1), yb, .12); G(clink(), yb + .1, .09)
for u in (one, dva): G(clink(), u - .02, .20); G(clink(), u + .03, .12); [G(gulp(), u + .32 + .2 * k, .13) for k in range(2)]
G(slide_whistle(.9, 1200, 300), blue - .15, .06); at(blue, Ee("r10") + .3, AM("bubbles"), .10)
G(pop(), W("r11", "один"), .14); G(splash(.8), cat - .1, .18); G(whoosh(.4, 400, 2200), cat - .1, .10); G(ding(1568, 1.1), cat + .12, .14); every(cat + .3, S("r12") - .2, .16, lambda: squish(.08), .07)
# дорога, чекунець, сонце
at(S("r12") - .1, S("r16"), AM("birds"), .03); walk(S("r12"), S("r13") - .1, .36); G(boing() if "boing" in globals() else pop(), W("r12", "захотів"), .12); walk(S("r13"), S("r14") - .1, .44); G(sfx.creak(.2), hit - .5, .08); [G(gulp(), hit + .1 + .26 * k, .20) for k in range(4)]; G(gasp(.5), W("r13", "чекунця"), .10)
at(hot - .5, S("r15"), sizzle, .07); G(whoosh(.8, 200, 1200), hot - .5, .10); G(squish(), hot, .16)
G(ding(1174, .8), W("r15", "кювет"), .10); walk(S("r15"), trip, .4); G(thud(.5), trip, .32); G(slide_whistle(.9, 500, 1300), trip + .1, .06); G(slide_whistle(1.0, 1300, 380), S("r16"), .05); at(S("r16") - .1, fell, AM("wind"), .05)
# кювет
G(splash(1.4), fell, .42); G(thud(.6), fell, .30); G(splash(.8), fell + .35, .16); at(fell + .2, S("r20"), AM("river"), .075); at(W("r17", "лежить"), S("r19"), AM("bubbles"), .06); G(shimmer(1), W("r17", "лисині") + .1, .12); G(whoosh(.4, 400, 1500), S("r18") + .15, .08); G(squish(), S("r18") + .52, .14); G(frog(), Ee("r18") + .02, .26); G(frog(), Ee("r18") + .5, .18) if S("r19") - Ee("r18") > .9 else None
G(sfx.creak(.5), W("r19", "витягую") - .1, .10); G(splash(.7), W("r19", "витягую"), .09); every(W("r19", "витягую") + .3, S("r21"), .23, lambda: tone(.05, 1500, 900, .02), .035); G(whoosh(.7, 300, 1700), W("r19", "кукурудза") - .7, .08); G(ding(1318, .9), W("r19", "кукурудза"), .11); walk(S("r20"), S("r21"), .42); G(buzzer(.3), Ee("r20") - .1, .06)
walk(S("r21") - .1, f2 - .55, .3); G(slide_whistle(.4, 900, 350), f2 - .42, .07); G(rustle(.7), f2 - .25, .22); G(thud(.7), f2, .42); G(rustle(.5), f2 + .3, .12)
# день у кукурудзі, додому
at(S("r22"), S("r23"), lambda d: rustle(d) * .8, .035); walk(S("r22"), S("r22") + 1.6, .42, .08); [G(snore(), S("r22") + 1.6 + 2.1 * k, .13) for k in range(int(max(1, (S("r23") - S("r22") - 1.6) // 2.1)))]; every(S("r22") + 1.4, Ee("r22") + .2, .11, click, .05); G(crow(), W("r22", "день") + .25, .13); G(crow(), Ee("r22") + .05, .11)
at(S("r23") - .1, S("r25") - .1, lambda d: motor(d, 72), .085); at(S("r23") - .1, DUR, cricket, .02); G(bell(.3) * .6, S("r23") + .2, .04); G(rustle(.4), S("r24") - .05, .09); G(pop(), S("r24") + .02, .18); G(ding(1568, 1), W("r24", "клює"), .12)
at(S("r25") - .1, DUR, AM("river"), .03); no = W("r25", "ловив"); G(page(), no - .5, .3); [G(tap(1300 + 150 * k), no - .3 + k * .1, .10) for k in range(4)]; G(buzzer(.4), no + .1, .06); e = Ee("r25"); G(ding(1046, 1.4), e + .25, .16); G(ding(1568, 1.4), e + .45, .15); G(shimmer(1.4), e + .7, .16)
finish(m)
