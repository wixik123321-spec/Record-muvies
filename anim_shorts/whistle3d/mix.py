"""Звук шорта «Как научиться свистеть?»: голоса + PD-записи (Джоплин, Григ) + синтезированный свист и эффекты.  python3 mix.py [VIDEO.mp4 OUT.mp4]"""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "engine"))
from mixkit import *  # noqa: F401,F403
def lips(f, d, breath=.16, vib=.006, att=.03, rel=.07):
    """Свист губами: f — частота (число или функция от массива секунд): почти чистый тон, дыхание вокруг него, лёгкое дрожание."""
    t = T(d); n = len(t); F = (f(t) if callable(f) else np.full(n, float(f))) * (1 + vib * np.sin(2 * np.pi * 5.6 * t + 1) * np.minimum(1, t / .25)); j = np.interp(t, np.linspace(0, d, max(4, int(d * 30))), rng.normal(0, .0025, max(4, int(d * 30)))); F = F * (1 + j); ph = 2 * np.pi * np.cumsum(F) / SR
    nb = lp(noise(d + .01)[:n], 260); nq = lp(noise(d + .01)[:n], 260); br = (nb * np.cos(ph) + nq * np.sin(ph)); br /= np.max(np.abs(br)) + 1e-6  # шум, сидящий на высоте тона
    am = 1 + .08 * np.interp(t, np.linspace(0, d, max(4, int(d * 18))), rng.normal(0, 1, max(4, int(d * 18))))
    x = (np.sin(ph) + .055 * np.sin(2 * ph) + .018 * np.sin(3 * ph)) * am + br * breath * 2 + bp(noise(d + .01)[:n], 2500, 9000) * breath * .12
    return (x * np.minimum(1, t / att) * np.clip((d - t) / rel, 0, 1)).astype(np.float32)
def room_(x, k=.28, d=.5):  # короткий отзвук комнаты
    y = np.zeros(len(x) + int(d * SR), np.float32); y[:len(x)] += x
    for i in range(14): z = int((.012 + .031 * i + .009 * rng.random()) * SR); m_ = min(len(x), len(y) - z); y[z:z + m_] += x[:m_] * k * np.exp(-i * .33) * (1 if i % 2 else -1)
    return y
def tune(seq, leg=.9, k=.28):  # seq: (частота, длительность)
    x = np.zeros(int((sum(d for _, d in seq) + .1) * SR), np.float32); a = 0
    for f, d in seq:
        if f: y = lips(f, d * leg, att=.018, rel=.045); put(x, y, a, 1)
        a += d
    return norm(room_(x, k))
def pff(d=1.0): t = T(d); x = bp(noise(d + .01)[:len(t)], 700, 7000) * (.6 + .4 * np.abs(np.sin(2 * np.pi * 19 * t))) + lp(noise(d + .01)[:len(t)], 500) * .5; return norm(x * np.minimum(1, t / .05) * np.clip((d - t) / .15, 0, 1))
def blow(d): t = T(d); return norm(bp(noise(d + .01)[:len(t)], 900, 5200) * (.8 + .2 * np.sin(2 * np.pi * 3 * t)) * np.minimum(1, t / .2) * np.clip((d - t) / .25, 0, 1))
def meow(d=.62, f=560): t = T(d); u = t / d; p = f * (1 + .55 * np.sin(np.pi * u ** .8)); ph = 2 * np.pi * np.cumsum(p) / SR; x = sum(np.sin(ph * k) / k ** .8 for k in range(1, 9)); return norm(bp(x.astype(np.float32), 500, 2600) * np.sin(np.pi * u) ** .6)
def flap(d, r=8.3): x = np.zeros(int(d * SR), np.float32); [put(x, whoosh(.09, 300, 1300), k / r, .6 + .4 * rng.random()) for k in range(max(1, int(d * r) - 1))]; return norm(x)
def chirp(f=3400): t = T(.13); return norm(np.sin(2 * np.pi * np.cumsum(f * (1 + .22 * np.sin(np.pi * t / .13))) / SR) * np.sin(np.pi * t / .13))
def fire(d): x = lp(noise(d), 500) * .35; [put(x, crack()[:int(.05 * SR)] * np.linspace(1, 0, int(.05 * SR)), d * rng.random(), .3 + .7 * rng.random()) for _ in range(int(d * 9))]; return norm(x)
def amb_(a, b, f, v): d = b - a; G(fade(f(d), min(.4, d / 4), min(.5, d / 4)), a, v)
# --- время событий: те же формулы, что в shots.js ---
sei, den = W("w01", "сейчас"), W("w02", "денег"); sh1, obl = W("w03", "шаг"), W("w03", "облизать"); tru, kot = W("w04", "трубочкой"), W("w04", "кота"); kon, niz = W("w05", "кончик"), W("w05", "нижним"); duy = W("w06", "дуй")
sde, pom, dvi, vpe, naz = (W("w08", r) for r in ("сделай", "поменьше", "двигай", "вперёд|вперед", "назад")); a8 = Ee("w08") + .05; e9 = Ee("w09") + .08; e10 = Ee("w10") + .12; e12 = Ee("w12") + .08; e13 = Ee("w13") + .05; a15 = Ee("w15") + .32; s16 = S("w16") - .15; raz = W("w12", "свистят")
m = bed([(0, S("w10") - .2, "entertainer", 0), (S("w10") - .2, S("w11") - .2, "mountain_king", 0), (S("w11") - .2, S("w12") - .2, "morning", 2), (S("w12") - .2, S("w14") - .2, "maple", 0), (S("w14") - .2, a15 - .25, "entertainer", 34), (s16, DUR, "maple", 34)], under=-12)
def duck(a, b, k=.18, f=.12):
    n = N; g = np.ones(n, np.float32); i, j, q = int(a * SR), int(b * SR), int(f * SR); g[max(0, i - q):i] = np.linspace(1, k, i - max(0, i - q)); g[i:j] = k; g[j:j + q] = np.linspace(k, 1, len(g[j:j + q])); m[:n] *= g[:len(m)]
duck(a8 - .05, a8 + 2.15); duck(e9 - .03, e9 + 1.25, .22); duck(e10 - .3, e10 + .5, .3); duck(e12 - .05, e12 + 1.6, .25); duck(e13 - .05, e13 + 1.15, .25); duck(a15 - .3, s16, .05)
# вступление
G(pff(.5), .03, .07); G(pff(.35), .75, .05); G(ding(1318, .8), W("w01", "свистеть"), .08); G(whoosh(.4, 300, 2200), sei - .1, .12); G(pop(), sei + .02, .12)
# Баба Зина
G(whoosh(.4, 300, 1800), S("w02") - .25, .2); G(thud(), S("w02") + .02, .26); G(coins(9, .8), den, .13); G(boom(.8), den, .1)
# шаги
for a, f in ((sh1, 784), (S("w04") - .05, 880), (S("w05") - .05, 988), (S("w06") - .08, 1046)): G(ding(f, .9), a, .13); G(pop(), a, .13)
G(squish(), obl + .05, .10); G(squish(), obl + .55, .08); G(pop(), tru + .05, .13); G(whoosh(.35, 400, 1700), kot - .5, .12); G(meow(.4, 700), kot - .12, .07); G(squish(), kot + .3, .12); G(ding(1568, .9), kot + .34, .10)
G(whoosh(.5, 300, 2200), S("w05") - .3, .16); G(slide_whistle(.4, 520, 880), kon + .1, .05); G(ding(1318, .8), niz + .05, .13); G(blow(max(.5, Ee("w06") - duy + .1)), duy, .08)
b0, b1 = Ee("w06") + .2, S("w07") - .15; G(whoosh(.3, 400, 1500), b0 - .15, .10); G(pff(max(.4, b1 - b0)), b0, .30); G(meow(.45, 620), b0 + .35, .10); G(slide_whistle(.5, 700, 330), W("w07", "^не") + .0, .06)
G(pop(), S("w08") - .1, .16); G(whoosh(.45, 300, 2200), sde - .3, .14); G(slide_whistle(.35, 480, 960), pom - .1, .07); G(blow(max(.4, a8 - sde)), sde, .05); [G(pop(), k, .09) for k in (dvi, vpe, naz)]
# показ: высота свиста повторяет язык (tipAt в shots.js)
G(norm(room_(lips(lambda t: 1050 * 2 ** (1.0 * (.5 - .5 * np.cos(2 * np.pi * t / 1.1))), 2.15, vib=.003), .2)), a8, .30)
# получилось: насвистывает «Jingle Bells» (1857, общественное достояние)
G(ding(1568, 1.0), W("w09", "получилось"), .14); G(shimmer(1.3), S("w09") - .1, .18); q = .145; E_, G_, C_, D_ = 1319, 1568, 1047, 1175; G(tune([(E_, q * 1.2), (G_, q * 1.2), (C_, q * 1.75), (D_, q * .65), (E_, q * 3)]), e9, .32); [G(thud(), S("w09") + i * .507, .10) for i in range(3)]
# пещера
G(whoosh(.5, 200, 1400), S("w10") - .35, .16); amb_(S("w10") - .2, S("w11") - .15, fire, .11); [G(pop(), W("w10", "никто") + i * .08 - .08, .12) for i in range(3)]; G(blow(.35), e10 - .33, .12); G(norm(room_(lips(lambda t: 900 + 1500 * (t / .38) ** 1.6, .38), .4, .9)), e10, .30); G(ding(1174, .8), e10 + .36, .12)
# Китай
G(shimmer(1.4), S("w11") - .15, .13); pent = [1175, 1397, 1568, 1397, 1047, 1175, 1568, 1760, 1568, 1397]; dl = (Ee("w11") + .3 - S("w11")) / len(pent); G(tune([(f, dl) for f in pent], .97, .4), S("w11") + .1, .085); [G(chirp(3100 + 500 * rng.random()), S("w11") + k, .035) for k in (.3, .5, 1.9, 2.1, 3.0)]
# Гомера
G(whoosh(.6, 200, 1600), S("w12") - .35, .15); amb_(S("w12") - .2, S("w13") - .15, lambda d: lp(noise(d), 380), .05)
def call(seq): return norm(room_(np.concatenate([lips(lambda t, a=a, b=b, d=d: a + (b - a) * (t / d), d, att=.02, rel=.03) for a, b, d in seq]), .42, .9))
G(call([(1300, 2300, .22), (2300, 1700, .16), (1700, 2500, .24)]), raz, .045); G(call([(1300, 2300, .2), (2300, 1600, .14), (1600, 2500, .28)]), e12, .32); G(lp(call([(2400, 1500, .16), (1500, 2700, .3)]), 4500), e12 + .85, .17); G(pop(), e12 + .05, .1); G(pop(), e12 + .92, .1)
# Бонни
[G(bp(noise(.22), 1500, 6000) * np.sin(np.pi * T(.22) / .22)[:len(noise(.22))], S("w13") + i * .63, .05) for i in range(5)]; G(tune([(1319, .16), (1568, .16), (1319, .22)]), S("w13") + .02, .05); G(ding(880, .8), W("w13", "бонни"), .12); G(ding(1174, .8), W("w13", "сама"), .12); G(tune([(988, .2), (1319, .2), (988, .2), (1480, .42)], .93), e13, .30); G(pop(), e13 + .1, .12)
# вывод
G(whoosh(.4, 300, 2400), W("w14", "^ты") - .2, .16); G(ding(1568, 1.0), W("w14", "^ты"), .14); G(shimmer(1.0), W("w14", "^ты"), .12)
# Баба Зина свистит
G(thud(), S("w15") + .05, .16); G(whoosh(.32, 1800, 500), a15 - .32, .20); dz = s16 - a15 - .05; big = lips(lambda t: np.where(t < .28, 1100 + 1350 * (t / .28) ** .7, 2450 + 95 * np.sin(2 * np.pi * 6.5 * t)), dz, breath=.3, att=.015, rel=.12); G(norm(room_(big, .4, .9)), a15, .36); G(boom(1.0), a15, .3); [G(clang(), a15 + .25 + i * .33, .06) for i in range(4)]; G(meow(.7, 760), a15 + .5, .16); G(coins(26, 1.3), a15 + .5, .17); G(flap(dz - .6), a15 + .6, .15); G(whoosh(1.2, 200, 1500), a15 + .1, .14)
G(coin(), s16 + .12, .22); G(coin(2900), s16 + .3, .12); G(flap(Ee("w16") - s16), s16, .05); G(slide_whistle(.5, 760, 340), W("w16", "деньги"), .06)
G(flap(DUR - S("w17") - .2), S("w17"), .09); G(coins(12, 1.6), S("w17") + .2, .07); G(ding(784, .9), W("w17", "^не"), .12); G(tune([(1319, .16), (1047, .3)]), Ee("w17") + .15, .10)
finish(m)
