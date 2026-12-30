"""Звук шорта «Салют» (общий для 3D и 2D: залпы и слова стоят на одних секундах): голоса + PD-записи (Джоплин, Григ, Суза, Сати) + синтезированные эффекты.  python3 mix.py [VIDEO.mp4 OUT.mp4]"""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "engine"))
from mixkit import *  # noqa: F401,F403
def fizz(d=1.5, n=46):  # потрескивание огоньков
    x = np.zeros(int((d + .4) * SR), np.float32)
    for k in range(n): put(x, crack()[:int(.05 * SR)] * np.linspace(1, 0, int(.05 * SR)), d * rng.random() ** .8, .15 + .5 * rng.random())
    return norm(bp(x, 1500, 9000))
def whistle(d=.8, a=900, b=2300): t = T(d); f = np.linspace(a, b, len(t)) * (1 + .012 * np.sin(2 * np.pi * 23 * t)); return norm((np.sin(2 * np.pi * np.cumsum(f) / SR) * .6 + bp(noise(d), 1500, 6000)[:len(t)] * .25) * np.minimum(1, t / .08) * np.clip((d - t) / .12, 0, 1))
def meow(d=.62, f=560): t = T(d); u = t / d; p = f * (1 + .55 * np.sin(np.pi * u ** .8)); ph = 2 * np.pi * np.cumsum(p) / SR; x = sum(np.sin(ph * k) / k ** .8 for k in range(1, 9)); return norm(bp(x.astype(np.float32), 500, 2600) * np.sin(np.pi * u) ** .6)
def roar(d=.8): t = T(d); ph = 2 * np.pi * np.cumsum(95 + 60 * np.sin(np.pi * t / d)) / SR; return norm(lp((((ph / (2 * np.pi)) % 1) * 2 - 1).astype(np.float32), 900) * (.7 + .3 * np.sin(2 * np.pi * 31 * t)) * np.sin(np.pi * t / d) ** .7)
def run(d, st=.13): x = np.zeros(int(d * SR), np.float32); [put(x, step(), k * st, .4 + .4 * rng.random()) for k in range(max(1, int(d / st) - 1))]; return norm(x)
def amb_(a, b, f, v): d = b - a; G(fade(f(d), min(.4, d / 4), min(.5, d / 4)), a, v)
def salvo(t, v, cr=.4, big=1): G(boom(2.0 if big else 1.2), t, v); G(crack(), t, v * .45); G(fizz(1.7 if big else 1.0, 50 if big else 26), t + .22, v * cr)
bah = W("f02", "взрывал") + .02; mon = W("f03", "злых") + .12; imm = W("f04", "бессмертным"); got = W("f05", "^а$"); por = W("f05", "порох"); pet = W("f06", "первые") - .1
bor = W("f07", "скука"); sol = W("f08", "соли"); sta = W("f10", "зв[её]здочки"); lay = W("f11", "сложат"); hrt = W("f11", "^сердце") - .1; l0 = W("f12", "вверх") - .55; opn = W("f12", "раскрывает") + .1; wis = W("f13", "загадывайте")
b14, b15, b16, b17, b18 = S("f14") - .43, S("f15") - .25, S("f16") - .25, W("f17", "сердце") - .15, S("f18") - .15
R0 = S("f01") - .35  # до R0 — вступление с вопросом
m = bed([(0, S("f04") - .2, "maple", 0), (S("f04") - .2, got, "mountain_king", 0), (por - .2, S("f07") - .2, "maple", 34), (S("f07") - .2, S("f08") - .2, "gymnopedie", 14), (S("f08") - .2, S("f12") - .2, "entertainer", 0), (S("f12") - .2, S("f13") - .1, "mountain_king", 60), (S("f13") - .1, b14 - .3, "gymnopedie", 40), (b14, b16 - .1, "washington_post", 0), (b16 - .1, b17 - .1, "morning", 0), (b17 - .1, S("f19") - .2, "washington_post", 30), (S("f19") - .2, DUR, "maple", 0)], open_=[(0, .3), (Ee("f00") + .05, S("f01") - .05), (Ee("f14"), S("f15") - .2), (Ee("f15"), S("f16") - .2), (Ee("f16"), S("f17") - .2), (Ee("f17"), S("f18") - .2), (Ee("f19") + .05, DUR)], under=-11, gap=-4.5)
# вступление: залпы и вопрос
for d, v in ((-.0, .34), (.25, .16), (.75, .16), (1.45, .2), (1.95, .16), (2.3, .16)): salvo(d, v, .35, 0)
G(ding(1318, .8), W("f00", "фейерверк"), .10); G(whoosh(.4, 300, 2200), W("f00", "сейчас") - .12, .12); G(whoosh(.45, 500, 3200), R0 - .32, .16); amb_(0, R0, lambda d: AMB("crowd", d), .05)
# бег по фитилю
amb_(R0, S("f02") - .2, lambda d: hiss(d) if d < 1.3 else np.concatenate([hiss(d)]), .10); G(fizz(S("f02") - R0 - .3, 60), R0 + .05, .16); G(run(S("f02") - R0 - .3), R0 + .05, .16); G(ding(1046, .8), W("f01", "меньше"), .10); G(whoosh(.5, 300, 2400), W("f01", "побежали") - .1, .16)
# костёр и бамбук
amb_(S("f02") - .1, S("f03"), lambda d: lp(noise(d), 500) * (.7 + .3 * np.sin(2 * np.pi * 7 * T(d)[:len(noise(d))])), .06); G(fizz(max(1, bah - S("f02")), 40), S("f02"), .14); [G(whoosh(.3, 400, 1800), W("f02", "бамбук") - .45 + i * .16, .10) for i in range(3)]; [G(knock(420 + 60 * i), W("f02", "бамбук") + .05 + i * .16, .12) for i in range(3)]; salvo(bah, .42, .3); [G(crack(), bah + .12 + i * .11, .16) for i in range(4)]
# чудище
[G(boom(.5), S("f03") - .05 + i * .33, .16) for i in range(max(1, int((mon - S("f03")) / .33)))]; G(roar(.7), S("f03") + .15, .07); salvo(mon, .28, .3, 0); G(crack(), mon + .16, .2); G(slide_whistle(.4, 500, 1500), mon + .3, .08); G(run(.9, .08), mon + .85, .2); G(whoosh(.6, 300, 1800), mon + .8, .14)
# алхимик
amb_(S("f04") - .1, got, lambda d: AMB("bubbles", d), .14); G(shimmer(.8), W("f04", "щепотка"), .10); G(shimmer(1.4), imm, .16); G(ding(1318, 1.1), imm + .05, .12)
amb_(S("f05") - .05, got, lambda d: lp(noise(d), 300) * np.linspace(.1, 1, len(noise(d))) ** 2, .16); G(boom(2.0), got, .46); G(crack(), got, .22); G(splash(.6), got + .05, .10); G(whoosh(.35, 400, 2400), por - .28, .16); G(pop(), por, .26); G(ding(1568, .9), por + .05, .14)
# хлопушки
[G(pop(), W("f06", "трубочки") - .45 + i * .17, .10) for i in range(5)]; G(run(1.0), pet - .3, .10); [G(crack(), pet + i * .17 + j * .29 + .04 * rng.random(), .24 - .04 * j) for i in range(5) for j in range(3)]; G(fizz(1.4, 50), pet + .1, .16); G(ding(1174, .8), pet + .15, .08)
# скучный жёлтый салют
[salvo(S("f07") - .15 + d, .16, .5, 0) for d in (-.5, .55, 1.7, 2.7, 3.8) if S("f07") - .15 + d < S("f08") - .4]; G(boo(1.0), bor + .1, .05); G(slide_whistle(.6, 700, 320), bor + .1, .07)
# Италия, цвета
[G(whoosh(.22, 500, 2200), S("f08") + .1 + i * .39, .08) for i in range(3)]; G(coins(8, .5), W("f08", "добавим"), .07); G(shimmer(1.3), sol, .22); G(pop(), sol, .24); G(boom(1.0), sol, .14)
for rx, f in (("красным", 880), ("зелёным|зеленым", 1046), ("синим", 1318)): k = W("f09", rx); G(whoosh(.45, 300, 2600), k - .15, .16); G(ding(f, .9), k, .14)
G(whoosh(.4, 300, 1600), W("f09", "барий") - .3, .06); G(whoosh(.4, 300, 1600), W("f09", "медь") - .3, .06); G(slide_whistle(.3, 900, 500), W("f09", "капризный"), .07)
# шар
G(creak(.45), W("f10", "внутри") - .2, .12); G(whoosh(.5, 300, 1800), W("f10", "внутри") - .1, .14); [G(pop(), sta + i * .07, .11) for i in range(8)]; G(shimmer(1.2), sta, .16)
[G(click(), S("f11") - .05 + i * .025, .05) for i in range(22)]; [G(pop(), lay + i * .05, .07) for i in range(8)]; G(whoosh(.5, 400, 2000), lay, .10); G(whistle(.45), hrt - .5, .05); salvo(hrt, .3, .4)
# два заряда
G(boom(1.2), l0, .36); G(whistle(max(.5, opn - l0 - .15), 700, 2100), l0 + .1, .09); salvo(opn, .34, .3)
# фитиль кончился
G(run(.7), S("f13") - .3, .12); G(hiss(1.0), W("f13", "кончился"), .12); G(slide_whistle(.5, 900, 300), S("f13") + .05, .07); G(shimmer(1.6), wis, .16); G(whistle(1.0), b14 - 1.05, .10)
# финальные залпы
salvo(b14, .60, .5); salvo(b14 + 1.2, .22, .4, 0); salvo(b14 + 1.6, .22, .4, 0); G(whistle(.5), b15 - .52, .06); salvo(b15, .52, .7); salvo(b15 + 1.5, .2, .4, 0); salvo(b15 + 2.1, .2, .4, 0)
G(whistle(.6), b16 - .62, .06); salvo(b16, .38, .3); amb_(b16 + .3, S("f17") - .2, lambda d: fizz(d, int(d * 60)), .16); G(shimmer(2.0), b16 + .4, .12)
G(whistle(.5), b17 - .52, .06); salvo(b17, .38, .35); [salvo(b17 + d, .15, .3, 0) for d in (.7, 1.0, 1.35, 1.7, 1.95)]; G(shimmer(1.5), b17 + .2, .14)
[salvo(b18 + d, .2, .4, 0) for d in (-.2, .9, 2.0, 3.0, 4.0) if b18 + d < S("f19") - .3]; kt = W("f18", "кота"); G(meow(.5, 640), kt - .3, .13); G(meow(.75, 560), Ee("f18") + .08, .28)
amb_(b14, S("f19") - .1, lambda d: AMB("crowd", d), .05)
# новый фитиль
G(ding(1318, .8), S("f19"), .10); G(fizz(max(.8, DUR - W("f19", "новый") - .3), 40), W("f19", "новый"), .16); G(run(max(.6, DUR - W("f19", "новый") - .2)), W("f19", "новый"), .16); G(whoosh(.5, 300, 2400), W("f19", "побежали") - .1, .16)
finish(m)
