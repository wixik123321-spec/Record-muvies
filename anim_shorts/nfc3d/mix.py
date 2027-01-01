"""Звук шорта «Как работает NFC-чип»: один голос + PD-записи (Джоплин, Григ) + синтезированные эффекты.  python3 mix.py [VIDEO.mp4 OUT.mp4]"""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "engine"))
from mixkit import *  # noqa: F401,F403
def pik(f=1976, d=.16): t = T(d); return norm((np.sin(2 * np.pi * f * t) + .25 * np.sin(4 * np.pi * f * t)) * np.minimum(1, t / .004) * np.clip((d - t) / .03, 0, 1))
def ok2(): x = np.zeros(int(.42 * SR), np.float32); put(x, pik(1568, .11), 0, 1); put(x, pik(2093, .2), .13, 1); return x
def zap(d=.35): t = T(d); return norm(bp(noise(d + .01)[:len(t)], 1200, 8000) * (np.sin(2 * np.pi * 47 * t) > .1) * np.exp(-t * 7) + np.sin(2 * np.pi * np.cumsum(900 * np.exp(-t * 9) + 120) / SR) * np.exp(-t * 9) * .7)
def hum(d, f=110, am=None): t = T(d); a = 1 if am is None else am(t); return norm((np.sin(2 * np.pi * f * t) + .5 * np.sin(2 * np.pi * 2 * f * t + 1) + .3 * np.sin(2 * np.pi * 3.01 * f * t)) * (.75 + .25 * np.sin(2 * np.pi * 7 * t)) * a)
def charge(d=.6): t = T(d); return norm(np.sin(2 * np.pi * np.cumsum(180 + 1100 * (t / d) ** 2) / SR) * np.minimum(1, t / .05) * np.clip((d - t) / .04, 0, 1) + bp(noise(d + .01)[:len(t)], 2000, 7000) * (t / d) * .25)
def snore(d=.9): t = T(d); return norm(bp(noise(d + .01)[:len(t)], 180, 900) * (.55 + .45 * np.sin(2 * np.pi * 27 * t)) * np.sin(np.pi * t / d) ** 1.5)
def steps(a, b, v, dt=.24):
    k = a
    while k < b: G(step(), k, v); k += dt
def amb_(a, b, f, v): d = b - a; G(fade(f(d), min(.35, d / 4), min(.4, d / 4)), a, v)
ST = lambda i: S(i) - .08
chip, pri = W("n01", "nfc"), W("n01", "придумал"); opl, bat, net = W("n02", "оплата"), W("n02", "батарейки"), W("n02", "^нет")
chi, kat, mag, tri = W("n03", "чип"), W("n03", "катушка"), W("n04", "магнитное"), W("n04", "тринадцати"); tok, pro = W("n05", "^ток"), W("n05", "просыпается"); net6, men, kod = W("n06", "^нет"), W("n06", "меняет"), W("n06", "^код")
nov, sra = W("n07", "новый"), W("n07", "сработает"); sla, pod, vpl = W("n08", "слабеет"), W("n08", "подносят"), W("n08", "вплотную"); dve = W("n09", "дверей"); god, uol, krt, otk, bez = (W("n09b", r) for r in ("1973", "уолтон", "карту", "открывала", "^без"))
son, fil, obe, nfc = (W("n10", r) for r in ("sony", "philips", "объединились", "nfc")); pos, kar, bil, klu = (W("n11", r) for r in ("поселился", "картой", "билетом", "ключом")); mgi, ktu, mgn, sub = (W("n12", r) for r in ("магии", "катушка", "магнитное", "подпишись"))
m = bed([(0, ST("n04"), "maple", 0), (ST("n04"), ST("n07"), "mountain_king", 20), (ST("n07"), ST("n09"), "maple", 34), (ST("n09"), ST("n10"), "entertainer", 0), (ST("n10"), DUR, "maple", 0)], under=-13)
# 1. карта бежит к терминалу
steps(.12, .95, .16, .15); G(whoosh(.4, 300, 2200), chip - .3, .12); G(ok2(), chip + .1, .2); G(pop(), pri - .08, .12)
# 2. оплата, батарейка
G(whoosh(.35, 300, 1800), ST("n02"), .12); G(ok2(), opl, .2); G(saw(.5), opl + .12, .05); G(slide_whistle(.28, 900, 400), bat - .28, .05); G(thud(), bat + .08, .28); G(buzzer(.3) if buzzer.__code__.co_argcount else buzzer(), net - .03, .09)
# 3. внутри
G(shimmer(1.2), ST("n03"), .14); G(whoosh(.35, 400, 2400), ST("n03"), .12); G(ding(1318, .8), chi - .03, .13); G(pop(), chi - .03, .12); G(ding(1568, .8), kat - .03, .13); G(pop(), kat - .03, .12)
# 4. поле
amb_(mag - .25, ST("n05"), lambda d: hum(d, 98), .11); G(whoosh(.7, 150, 1200), mag - .3, .2); G(boom(1.0), mag - .05, .13); [G(snore(), ST("n04") + .1 + i * 1.5, .05) for i in range(2)]; [G(click(), tri - .1 + i * .05, .10) for i in range(18)]; G(ding(1760, .7), tri + .85, .10)
# 5. ток, чип проснулся
amb_(ST("n05"), ST("n06"), lambda d: hum(d, 110), .09); G(charge(.6), tok - .58, .12); G(zap(), tok, .2); G(ding(1976, 1.0), pro, .15); G(shimmer(1.0), pro, .16); G(pop(), pro + .05, .15)
# 6. нагрузка: тот же ритм битов, что в shots.js
a6 = men - .1; amb_(ST("n06"), a6, lambda d: hum(d, 110), .07); G(pop(), ST("n06") + .1, .12); G(buzzer(.25) if buzzer.__code__.co_argcount else buzzer(), net6 - .05, .07); e6 = Ee("n06"); k = 0
while a6 + k * .33 < e6: b = "101101"[k % 6] == "1"; G(hum(.3, 165 if b else 82), a6 + k * .33, .10 if b else .05); G(pik(1319 if b else 880, .07), a6 + k * .33, .07); k += 1
G(ding(1568, .8), W("n06", "читает"), .10)
# 7. новый код
G(whoosh(.35, 300, 2000), ST("n07") - .05, .12); [G(click(), ST("n07") + i * .083, .09) for i in range(max(1, int((nov - ST("n07")) / .083)))]; G(ok2(), nov, .17); G(buzzer(.35) if buzzer.__code__.co_argcount else buzzer(), sra - .05, .10); G(thud(), sra - .05, .12)
# 8. ближе — дальше
amb_(ST("n08"), ST("n09"), lambda d: hum(d, 104), .06); steps(ST("n08") + .1, sla + .2, .12, .2); G(slide_whistle(.45, 620, 260), sla, .05); G(snore(.7), sla + .3, .07); steps(pod - .2, vpl, .12, .16); G(zap(.3), vpl, .13); G(ding(1976, .9), vpl, .14); G(ok2(), vpl + .12, .12)
# 9. замок и мастерская
G(whoosh(.5, 200, 1600), ST("n09") - .1, .16); [G(clang(), ST("n09") + .15 + i * .26, .05) for i in range(4)]; [G(click(), ST("n09") + .2 + i * .26, .13) for i in range(5)]; G(pop(), W("n09", "^вс") - .05, .11); G(whoosh(.4, 300, 2000), god - .3, .14); G(ding(784, .9), god, .13); G(pop(), uol - .05, .08); steps(ST("n09b"), ST("n09b") + .5, .13, .17); G(thud(), W("n09b", "патент"), .2); G(whoosh(.35, 400, 1500), krt - .2, .09); G(relay(), otk - .12, .2); G(pik(1319, .16), otk - .12, .11); G(creak(.55) if creak.__code__.co_argcount else creak(), otk, .12); amb_(otk + .2, ST("n10"), lambda d: AMB("birds", d), .05); G(ding(1568, .9), bez, .12)
# 10. 2002
G(whoosh(.4, 300, 2200), ST("n10") - .1, .14); G(ding(988, .8), ST("n10") + .1, .1); G(whoosh(.3, 300, 1500), son - .25, .14); G(pop(), son + .05, .12); G(whoosh(.3, 300, 1500), fil - .25, .14); G(pop(), fil + .05, .12); G(thud(), obe + .2, .28); G(click(), obe + .2, .22); G(shimmer(1.2), nfc - .03, .17); G(boom(.9), nfc, .13); G(ding(1568, 1.0), nfc, .12)
# 11. телефон
G(slide_whistle(.45, 420, 1100), pos - .12, .07); G(pop(), pos + .3, .18); [(G(pop(), q - .03, .17), G(ding(f, .7), q, .12)) for q, f in ((kar, 1047), (bil, 1319), (klu, 1568))]
# 12. никакой магии
G(whoosh(.35, 300, 2000), ST("n12"), .12); G(shimmer(.8), ST("n12") + .1, .13); G(buzzer(.25) if buzzer.__code__.co_argcount else buzzer(), mgi, .08); G(ding(1318, .8), ktu, .12); amb_(mgn - .2, sub - .1, lambda d: hum(d, 110), .09); G(zap(.3), mgn, .1); G(whoosh(.4, 300, 2400), sub - .3, .15); G(ding(1568, 1.0), sub, .15); G(ding(2093, 1.0), sub + .12, .12); G(shimmer(1.4), sub, .17); [G(pop(), sub + .15 + i * .12, .10) for i in range(4)]
finish(m)
