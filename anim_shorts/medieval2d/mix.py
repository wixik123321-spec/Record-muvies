"""Звук лонга «24 часа в Средневековье»: голоса + PD-записи + синтезированные эффекты.  python3 mix.py [VIDEO.mp4 OUT.mp4] → build/mix.wav"""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "engine"))
from mixkit import *  # noqa: F401,F403
c = {k: q["s"] for k, q in CARD.items()}
m = bed([(0, c["title"], "mountain_king", 0), (c["title"], c["1"], "washington_post", 0), (c["1"], c["2"], "morning", 0), (c["2"], c["3"], "maple", 0), (c["3"], c["4"], "entertainer", 0), (c["4"], c["5"], "toys", 52), (c["5"], c["6"], "maple", 40), (c["6"], c["7"], "gymnopedie", 6),
         (c["7"], c["8"], "morning", 50), (c["8"], c["9"], "washington_post", 30), (c["9"], c["10"], "mountain_king", 4), (c["10"], c["11"], "entertainer", 44), (c["11"], S("d28"), "mountain_king", 30), (S("d28"), c["12"], "morning", 0), (c["12"], c["end"], "gymnopedie", 40),
         (c["end"], S("e06"), "morning", 20), (S("e06"), S("e09"), "gymnopedie", 6), (S("e09"), DUR, "washington_post", 0)],
        open_=[(q["s"], q["e"] - .3) for q in CARD.values()] + [(Ee("e12") + .1, DUR)])
ambience({"street_": [("crowd", .022), ("birds", .008)], "dawn": [("birds", .022)], "hill": [("birds", .02), ("wind", .02)], "hillD": [("birds", .022)], "night": [("wind", .045)], "dusk": [("wind", .03)], "court": [("crowd", .03)], "bath": [("river", .035)], "harbor": [("sea", .08)], "lab": [("hum", .04)], "innN": [("wind", .02)]})
# ---- свои звуки ----
def bigbell(f=196, d=3.6):
    t = T(d); return norm(sum(a * np.sin(2 * np.pi * f * k * t) * np.exp(-t * r) for k, a, r in [(.5, .7, .7), (1, 1, 1.0), (1.19, .7, 1.3), (1.5, .45, 1.7), (2, .8, 1.9), (2.52, .35, 2.8), (3.01, .3, 3.6), (4.1, .2, 6)]) + bp(noise(d), 800, 5000) * np.exp(-t * 60) * .3)
def crow(p=1.0):
    seg_, sr = [], SR
    for d, f0, f1, f2 in [(.13, 480, 640, 560), (.13, 560, 720, 600), (.15, 620, 820, 700), (.62, 720, 980, 520)]:
        t = T(d); f = np.interp(t / d, [0, .35, 1], [f0, f1, f2]) * p * (1 + .012 * np.sin(2 * np.pi * 27 * t)); ph = 2 * np.pi * np.cumsum(f) / sr
        seg_ += [(sum(np.sin(ph * k) / k ** .8 for k in range(1, 7)) * np.minimum(1, t / .02) * np.clip((d - t) / .05, 0, 1)).astype(np.float32), np.zeros(int(.045 * sr), np.float32)]
    return norm(bp(np.concatenate(seg_), 500, 5200))
def cluck(): t = T(.09); return norm(bp(np.sin(2 * np.pi * np.cumsum(620 + 500 * np.exp(-t * 40)) / SR) * np.exp(-t * 34) + noise(.09) * .15 * np.exp(-t * 60), 400, 4000))
def fire(d): n = noise(d) * (rng.random(int(d * SR)) > .9994).astype(np.float32); return norm(np.convolve(n, np.exp(-np.arange(400) / 70), mode="same") + lp(noise(d), 300) * .06)
def drum(): t = T(.4); return norm(np.sin(2 * np.pi * (70 + 60 * np.exp(-t * 30)) * t) * np.exp(-t * 11) + bp(noise(.4), 200, 1500) * np.exp(-t * 40) * .3)
last = -9
for e in X["events"]:
    t, ty, k = e["t"], e["type"], str(e["key"])
    if ty == "stamp": G(thud(.5), t + .1, .42)
    elif ty == "board":
        if t - last > .15: G(pop(), t + .04, .2); G(whoosh(.25, 500, 2500), t - .05, .06); last = t
    elif ty == "speech": G(pop(), t + .03, .18)
    elif ty == "qcard": G(page(), t, .24); G(tone(.16, 440 + 110 * int(k[-1]), 440 + 110 * int(k[-1]), 9), t + .1, .1)
    elif ty == "tick": G(knock(820), t, .3); G(knock(620), t + .5, .16)
    elif ty == "right": G(ding(1318, .8), t + .08, .16); G(ding(1760, .9), t + .2, .16)
    elif ty == "wrong": G(buzzer(.32), t + .08, .12)
    elif ty == "hit": G(thud(.5), t + .05, .4); G(crack(), t + .3, .24); G(slide_whistle(.6, 600, 200), t + .4, .07)
    elif ty == "gain": G(shimmer(1.3), t, .16); [G(ding(f, .7), t + i * .1, .13) for i, f in enumerate([1046, 1318, 1568, 2093])]
    elif ty == "comic":
        if k.startswith("БОМ"): pass
        elif k.startswith("ШЛЁП"): G(squish(.5), t, .3); G(splash(.5), t + .05, .12)
        elif k.startswith("ХРУСТЬ"): [G(crack(), t + i * .16, .15) for i in range(4)]
        elif k.startswith("БУРР"): G(lp(motor(1.0, 44), 260), t, .2)
        elif k.startswith("КУКАРЕКУ"): G(crow(), t, .17)
        elif k.startswith("ТУК"): [G(knock(700), t + i * .18, .3) for i in range(4)]
        elif k.startswith("ОЙ"): G(slide_whistle(.4, 500, 1100), t, .08)
        elif k.startswith("МЯУ"): G(pop(), t, .12)
        else: G(pop(), t, .14)
# страницы глав
for k, q in CARD.items():
    a = q["s"]; G(whoosh(.5, 300, 2600), a - .05, .16); G(page(), a + .02, .5); G(page(), a + .3, .3)
    if k == "title": [G(drum(), a + .3 + i * .28, .3) for i in range(6)]; G(shimmer(1.4), a + 1, .12)
    elif k == "end": G(bigbell(262, 2.6), a + .5, .14); G(shimmer(1.4), a + .6, .1)
    else: G(bigbell(220 if int(k) < 10 else 165, 2.8), a + .5, .17)
    if q["e"] < DUR: G(whoosh(.45, 2400, 300), q["e"] - .15, .1); G(page(), q["e"] - .02, .4)
# вступление
G(fade(rocketS(2.2), .3, 1), S("a01"), .1); G(whoosh(.9, 200, 2200), W("a01", "город") - .4, .12); [G(ding(1046 + 260 * i, .6), W("a01", "^три$") + i * .16, .13) for i in range(3)]
G(squish(.4), W("a02", "мусор"), .16); [G(drum(), W("a02", "футбол") + .2 + i * .28, .16) for i in range(2)]; G(clang(.6), W("a02", "футбол") + .3, .16); G(crow(), W("a02", "петуха") + .1, .14); G(AMB("wind", 3), S("a03"), .05)
G(buzzer(.3), W("b02", "будильника") + .2, .1); [G(bell(.35), W("b02", "будильника") - .3 + i * .4, .05) for i in range(1)]; [G(ding(1046 + 260 * i, .6), W("b04", "^три$") + i * .14, .12) for i in range(3)]
G(fade(motor(2.2, 80), .5, .5), S("b05") + .6, .05); G(whoosh(1.0, 200, 3000), Ee("b05") - .8, .16); G(shimmer(1.2), Ee("b05") - .1, .16); G(slide_whistle(.45, 1200, 300), S("b06") - .1, .08); G(thud(.6), S("b06") + .35, .4)
# 1. подъём
G(fade(saw(.8), .1, .2), S("c11") + .1, .03); wk = W("c11", "колокол"); [G(bigbell(196), wk - .05 + i * 1.5, .3) for i in range(4)]; G(creak(.5), S("c12") + .1, .1); every(W("c15", "восхода"), W("c15", "летом") - .3, .3, lambda: tone(.09, 900, 900, 30), .05)
G(pop(), W("c15", "летом"), .18); G(pop(), W("c15", "зимой"), .18); G(shimmer(.8), Ee("c17") + .1, .16); G(pop(), Ee("c17") + .12, .25)
# 2. вода
G(AMB("river", max(1, c["3"] - S("c21"))), S("c21"), .045); G(gulp(), S("c23") + .6, .26); G(gulp(), S("c23") + 1.0, .22); G(coin(), W("c23", "бесплатной"), .15); G(fade(AMB("river", 3.4), .4, .8), W("c24", "вода") - .3, .09); G(clang(.5), W("c25", "свинца"), .14)
# 3. мусор
every(S("c31") + .3, Ee("c31"), .5, step, .1); G(whoosh(.6, 900, 300), W("c34", "выбросил"), .14); G(clang(.35), S("c35") + .3, .1); G(page(), W("c36", "тысяча") - .1, .3); G(coins(26, 1.4), W("c36", "сорок"), .17)
every(W("c37", "ямы") if any(re.search("ямы", w["w"].lower()) for w in D["cap"] if w["line"] == "c37") else S("c37") + 1, Ee("c37") - 2, .9, lambda: squish(.35), .1); G(coins(12, .8), W("c37", "платили"), .14); G(ding(1568, .8), W("c38", "миллион"), .1); G(shimmer(.9), S("c39") + .4, .1)
# 4. хлеб
G(fade(fire(max(1, W("c45", "тысяча|лондоне|^в$") - S("c41"))), .4, .8), S("c41"), .16); every(S("c41"), S("c41") + 2, .34, step, .09); G(squish(.4), W("c42", "кладите") + .3, .2); every(S("c43") + 3, W("c43", "смотрите") - .3, 1.3, lambda: squish(.22), .09)
G(relay(), W("c44", "дырка"), .25); G(creak(.5), W("c44", "дырка") + .1, .12); [G(squish(.25), W("c44", "помощник") + .5 + i * .55, .15) for i in range(4)]; [G(pop(), W("c45", "десять") + i * .07, .14) for i in range(10)]; G(fade(AMB("crowd", 3.5), .3, .8), W("c46", "тестом") - .8, .07); G(squish(.5), W("c46", "тестом"), .2)
# 5. обед
G(fade(fire(max(1, c["6"] - S("c51"))), .5, 1), S("c51"), .1); [G(clang(.25), W("c51", rx), .1) for rx in ("вилки", "тарелки")]; G(thud(.3), W("c51", "хлеба") - .2, .2); G(whoosh(.35, 400, 1600), S("c54"), .1); G(fade(AMB("river", 4.2), .3, .8), S("c55") - .1, .09); [G(splash(.4), S("c55") + .4 + i * .7, .08) for i in range(4)]; G(page(), S("c56") + .2, .3); G(shimmer(.9), W("c58", "гениально"), .12)
# 6. врач
G(gulp(), W("c63", "баночка"), .15); G(ding(2093, .5), W("c63", "баночка") + .1, .08); every(W("c64", "цвету"), W("c64", "колесо") - .4, .45, lambda: tone(.12, 700 + 500 * rng.random(), 900, 12), .05); G(creak(1.2), W("c64", "колесо") - .5, .1); [G(pop(), W("c64", "двадцать") + i * .04, .07) for i in range(20)]
G(shimmer(1.2), W("c65", "луна|звёзды|рыбах|стоит"), .1); G(gasp(), W("c65", "кровопускание") + .15, .16); G(shimmer(1.4), S("c66") + .2, .08); G(page(), W("c66", "расписанию"), .25); G(creak(.6), S("c68") + .1, .1)
# 7. баня
[G(tone(.12, 500 + i * 120, 600 + i * 120, 14), W("c72", "думаю|думал|тогда") + i * .2, .06) for i in range(3)]; G(splash(.8), S("c73") + .1, .18); [G(pop(), W("c73", "двадцать") + i * .03, .07) for i in range(26)]; every(S("c74") + .2, Ee("c75"), .62, lambda: bell(.45), .055); [G(pop(), W("c76", "болезни") - .2 + i * .08, .12) for i in range(7)]; G(splash(.5), S("c77") + .2, .14); G(slide_whistle(.5, 500, 1100), S("c78") + .1, .06)
# 8. футбол
[G(drum(), S("c81") + 1.2 + i * .33, .2 - .05 * i) for i in range(3)]; every(S("c82") + .1, Ee("c82") + .2, .45, drum, .16); G(thud(.4), W("c83", "стоять"), .25); every(S("c83"), S("c83") + .4, .12, step, .12); G(buzzer(.3), W("c84", "запретили"), .08); G(clang(1.0), W("c84", "тюрьма") - .2, .26)
G(fade(AMB("crowd", max(1, Ee("c86") - S("c85"))), .4, .8), S("c85"), .1); every(S("c85") + .2, Ee("c85"), .75, drum, .12); [G(thud(.25), S("c86") + .4 + i * .42, .2) for i in range(4)]; every(S("c87"), Ee("c87") + .1, .16, step, .12)
# 9. суд
G(fade(AMB("crowd", 5), .4, 1), S("c91"), .05); every(S("c91"), S("c91") + 2.1, .34, step, .09); G(cluck(), S("c92") + .5, .2); G(crow(1.05), Ee("c92") + .02, .1); G(pop(), W("c93", "яйцо"), .25); G(ding(1568, .8), W("c93", "яйцо") + .06, .1); [G(knock(420), W("c94", "не") + i * .22, .3) for i in range(2)]; G(page(), W("c94", "тысяча") - .1, .3)
G(crack(), W("c95", "вылупится"), .25); G(boom(1.0), W("c95", "чудовище"), .25); G(hiss(.9), W("c95", "чудовище") + .2, .06); [G(knock(380), W("c95", "проиграл") - .5 + i * .24, .34) for i in range(3)]; every(S("c96") + .5, W("c96", "гребень") - .3, .55, cluck, .11); G(gasp(), S("c97") - .05, .1); every(S("c99") + .6, Ee("c99") + .3, .42, step, .05)
# 10. улитка
every(S("d11") + .6, Ee("d11"), .22, lambda: bp(noise(.13), 2600, 7500) * np.sin(np.pi * T(.13) / .13), .045); [G(clang(.3), W("d12", "улитками") - .4 + i * .32, .12) for i in range(4)]; G(boo(1.0), S("d13") + .05, .04); [G(page(), S("d14") + .2 + i * .5, .28) for i in range(4)]; [G(pop(), W("d15", "двадцать") + i * .035, .07) for i in range(26)]; [G(ding(1318 + 220 * i, .6), W("d16", "внизу") + i * .14, .12) for i in range(3)]
G(whoosh(1.4, 200, 1400), S("d19") + .2, .08); G(page(), W("d19", "учебнике") - .2, .3)
# 11. ночь
[G(bigbell(165, 4), S("d21") + .3 + i * 1.5, .22) for i in range(2)]; G(creak(1.1), W("d21", "ворота"), .16); G(thud(.7), W("d21", "ворота") + 1.1, .36); G(hiss(1.2), W("d21", "золой") - .4, .07); every(S("d23") + .4, Ee("d23"), .3, step, .1); every(S("d24") + .2, W("d24", "тюрьму") - .6, .38, step, .13); G(clang(1.0), W("d24", "тюрьму") - .3, .26)
G(thud(.5), S("d25"), .3); G(gasp(), S("d25") + .1, .16); G(knock(300), S("d26") + .1, .2); every(S("d27"), S("d27") + 1.5, .16, step, .12); G(creak(.5), S("d27") - .1, .12); G(thud(.5), Ee("d27") + .1, .3); every(S("d28"), Ee("d28"), .75, lambda: lp(thud(.3), 160), .22)
# 12. сон
[G(bigbell(147, 3.2), c["12"] + 1.0 + i * .9, .12) for i in range(2)]; G(fade(fire(max(1, c["end"] - S("d31"))), .5, 1), S("d31"), .08); [G(page(), W("d34", "сотни") - .4 + i * .07, .18) for i in range(14)]; G(shimmer(1.0), W("d34", "ложились"), .08); G(fade(saw(.8), .1, .2), Ee("d36") - .1, .035)
# финал
G(fade(motor(max(1, Ee("e05") - S("e01")), 80), 1, 1), S("e01"), .03); G(crow(), S("e01") + .2, .09); G(boom(1.4), W("e04", "тысяча"), .2); every(S("e05") + .3, Ee("e05") + .1, .15, step, .12); G(whoosh(.8, 200, 3000), Ee("e05") - .3, .16); [G(bigbell(131, 4.5), S("e06") + .4 + i * 2.6, .15) for i in range(2)]
[G(bp(noise(.5), 1500, 6000) * np.exp(-T(.5) * 7), W("e06", "больше") + i * .22, .05) for i in range(6)]; G(AMB("river", 2.0), S("e09"), .07); G(pop(), W("e09", "подушка"), .16); G(ding(2093, .9), W("e09", "вилка"), .16); G(shimmer(1.2), W("e09", "вилка") + .1, .12); [G(pop(), W("e11", "время") + i * .4, .13) for i in range(4)]; G(splash(.4), W("e12", "мойте"), .12); [G(drum(), Ee("e12") + .3 + i * .28, .22) for i in range(3)]
finish(m)
