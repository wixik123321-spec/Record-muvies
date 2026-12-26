"""Звук лонга «Вся история Земли за один год»: голоса + PD-записи + синтезированные эффекты.  python3 mix.py [VIDEO.mp4 OUT.mp4] → build/mix.wav"""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "engine"))
from mixkit import *  # noqa: F401,F403
c = {k: q["s"] for k, q in CARD.items()}; mk = 151.5 - (Ee("N10") - c["12"])
m = bed([(0, c["title"], "morning", 0), (c["title"], c["1"], "entertainer", 0), (c["1"], S("C07"), "mountain_king", 0), (S("C07"), c["2"], "gymnopedie", 6), (c["2"], c["3"], "morning", 46), (c["3"], c["4"], "maple", 0), (c["4"], c["5"], "gymnopedie", 60),
         (c["5"], S("G07"), "toys", 0), (S("G07"), c["6"], "entertainer", 44), (c["6"], c["7"], "maple", 40), (c["7"], S("I05"), "washington_post", 30), (S("I05"), S("I09"), "gymnopedie", 118), (S("I09"), c["8"], "mountain_king", 40), (c["8"], c["9"], "washington_post", 0),
         (c["9"], S("K05"), "mountain_king", 100), (S("K05"), S("K07"), "gymnopedie", 14), (S("K07"), c["10"], "entertainer", 84), (c["10"], c["11"], "toys", 52), (c["11"], S("M05"), "morning", 96), (S("M05"), c["12"], "maple", 80), (c["12"], S("N10"), "mountain_king", max(0, mk)),
         (S("N10"), c["13"], "washington_post", 60), (c["13"], S("O05"), "toys", 110), (S("O05"), S("O08"), "gymnopedie", 30), (S("O08"), c["end"], "entertainer", 20), (c["end"], DUR, "washington_post", 0)],
        open_=[(q["s"], q["e"] - .3) for q in CARD.values()])
ambience({"lava": [("hum", .03)], "moon": [("hum", .012)], "rain": [("river", .035)], "sea": [("sea", .03)], "soup": [("bubbles", .03)], "slime": [("wind", .014)], "rust": [("sea", .022)], "dull": [("wind", .018)], "cell": [("bubbles", .03)], "snow": [("wind", .035)], "camb": [("bubbles", .03)],
          "green": [("wind", .014)], "shore": [("sea", .028), ("birds", .003)], "swamp": [("birds", .012)], "ash": [("hum", .03), ("wind", .02)], "wet": [("river", .04)], "dino": [("birds", .012)], "dusk": [("wind", .014)], "dark": [("wind", .03)], "night": [("birds", .004)], "coast": [("sea", .03)],
          "steppe": [("wind", .014), ("birds", .004)], "cave": [("hum", .014)], "field": [("birds", .012)], "pyr": [("wind", .016)], "rome": [("crowd", .02)], "ocean": [("sea", .04)], "street": [("crowd", .016)]})
# ---- свои звуки ----
def rip(d=.45): t = T(d); return norm(bp(noise(d), 1300, 9000) * (.45 + .55 * (rng.random(len(t)) > .55)) * np.sin(np.pi * t / d) ** .6)
def bong(f=523, d=1.5): t = T(d); return norm(sum(a * np.sin(2 * np.pi * f * k * t) * np.exp(-t * r) for k, a, r in ((1, 1, 2.6), (2.0, .35, 4), (3.01, .14, 7))) * np.minimum(1, t / .004))
def crackle(d):
    q = lp(noise(d), 420) * .35; k = 0
    while k < d - .1: put(q, bp(noise(.03), 900, 6000) * np.exp(-T(.03) * 120), k, .5 * rng.random()); k += .03 + .16 * rng.random()
    return norm(q)
def quake(d): t = T(d); return norm(lp(noise(d), 130) * (.7 + .3 * np.sin(2 * np.pi * 7 * t)) * np.sin(np.pi * t / d) ** .5)
def rumble(d): t = T(d); return norm(lp(noise(d), 200) * np.minimum(1, t / (d * .8)) ** 2)
def buzz(d): t = T(d); return norm(lp(np.sign(np.sin(2 * np.pi * 38 * t)) * (1 + .4 * np.sin(2 * np.pi * 7 * t)), 900) * np.sin(np.pi * t / d) ** .6)
def drum(): t = T(.4); return norm(np.sin(2 * np.pi * (70 + 60 * np.exp(-t * 30)) * t) * np.exp(-t * 11) + bp(noise(.4), 200, 1500) * np.exp(-t * 40) * .3)
def fwork(): return norm(np.concatenate([bp(noise(.4), 1200, 5000) * np.linspace(.05, .25, int(.4 * SR)), boom(.7) + np.pad(crackle(.6) * .5, (0, int(.7 * SR) - int(.6 * SR)))]))
def tick(): return norm(click() + 0)
def trump(d=1.1): t = T(d); f = 300 + 260 * np.sin(np.pi * np.minimum(1, t / d * 1.2)); ph = 2 * np.pi * np.cumsum(f) / SR; return norm(bp(sum(np.sin(n * ph) / n for n in range(1, 9)), 300, 3000) * np.sin(np.pi * t / d) ** .6)
def steamS(d=1.2): return hiss(d)
last = -9
for e in X["events"]:
    t, ty, k = e["t"], e["type"], str(e["key"])
    if ty == "stamp": G(thud(.5), t + .1, .40)
    elif ty == "door": G(rip(), t, .13)
    elif ty in ("board", "tag"):
        if t - last > .3: G(pop(), t + .04, .15); G(whoosh(.25, 500, 2500), t - .05, .04)
        elif t - last > .12: G(click(), t, .03)
        else: continue
        last = t
# перелистывание между главами
for k, q in CARD.items():
    a, b = q["s"], q["e"]; d = b - a
    if k == "end": G(whoosh(.5, 300, 2600), a - .05, .12); [G(fwork(), a + .5 + i * .75, .11) for i in range(4)]; continue
    G(rip(.5), a - .25, .16); G(whoosh(.7, 260, 1800), a - .1, .13); [G(page(), a + .35 + i * .16, .15) for i in range(6)]; G(bong(523, 1.3), a + 1.25, .10)
    if k == "title": [G(drum(), a + .3 + i * .28, .24) for i in range(6)]; G(shimmer(1.4), a + 1, .11); G(bong(784, 1.6), a + 2, .1)
    G(rip(.4), b - .15, .12)
# вступление и кухня
G(shimmer(1.6), S("A01") + .3, .10); G(whoosh(1.2, 200, 2600), S("A01"), .07); every(S("A02") + .2, Ee("A02"), .5, tick, .07); G(boom(1.0), W("A03", "погибнут", .8), .14); G(slide_whistle(.5, 900, 360), Ee("A03") - .6, .06)
G(ding(1568, .7), S("B01") - .2, .1); G(crackle(1.2), S("B01") + .5, .03); G(page(), W("B02", "листок", 2), .24); G(buzzer(.2), S("B03"), .05); G(sfx.creak(.3), W("B04", "двенадцать", 4), .05); G(gasp(.5), Ee("B05") - .3, .09); G(rip(.6), S("B06") - .15, .34); G(whoosh(1.4, 200, 2800), S("B06") + .3, .22); G(slide_whistle(1.1, 1500, 260), S("B06") + .4, .1); G(rumble(1.2), S("B06") + .2, .16)
# 1. лава, столкновение, дождь
G(quake(3), S("C01") + .3, .22); G(steamS(1.6), S("C01") + 1.4, .06); G(gasp(.4), S("C02") - .1, .08); G(crackle(2.4), S("C03"), .06); G(steamS(.8), S("C04") + .2, .08); G(sfx.squish(), S("C04") + .8, .06); G(whoosh(1.6, 180, 1500), W("C07", "другая", 3.6) - 1.0, .15); G(boom(2.2), W("C07", "планета", 4.2) + .1, .5); G(quake(2), W("C07", "планета", 4.2) + .1, .4); G(shimmer(1.6), W("C08", "луна", 2), .15); G(sfx.creak(.4), S("C09") - .1, .05); G(slide_whistle(.9, 500, 1100), W("C11", "потом", 2), .05)
G(steamS(2.4), W("C12", "дождь", 5) - .6, .08); [G(thud(.3), S("C12") + 1 + i * .6, .06) for i in range(4)]; G(boom(1.4), S("C13") - .2, .12)
# 2. первая жизнь
G(splash(1.0), S("D01") + .1, .09); G(pop(), W("D04", "кто", 3), .24); G(shimmer(1.5), W("D04", "появился", 3.6), .13); G(sfx.squish(), S("D05") - .05, .08); [G(pop(), S("D08") + .9 + i * .3, .15) for i in range(3)]; [G(pop(), S("D10") + .4 + i * .16 / (1 + i * .02), .13) for i in range(16)]; G(ding(1318, .9), W("D10", "миллиарда", 7), .1)
# 3. кислород и ржавчина
G(sfx.squish(), W("E01", "зелёная", 2.4), .1); [G(page(), S("E01") + .1 + i * .55, .16) for i in range(3)]; G(sfx.creak(.5), Ee("E04") - .4, .06); [G(pop(), W("E05", "кислород", 6) - .8 + i * .14, .09) for i in range(9)]; G(buzzer(.4), W("E07", "ядом", 5), .10); G(gasp(.4), S("E08") - .05, .08); every(W("E09", "железо", 3) + .2, Ee("E09"), .2, lambda: sfx.creak(.2), .035); G(motor(.8), W("E10", "машины", 5) - .1, .08); G(clang(.6), W("E10", "сковородки", 6), .17); G(clang(.35), S("E11") + .1, .08)
# 4. скучный миллиард
[G(page(), S("F01") + .15 + i * .75, .16) for i in range(4)]; every(S("F02") + .6, S("F05"), 1.0, tick, .06); G(slide_whistle(.7, 700, 300), Ee("F04") - .1, .05); [G(click(), S("F05") + .4 + i * .24, .09) for i in range(8)]; G(bong(659, .9), W("F06", "восемнадцать", 2), .11); G(bell(.7), S("F07") + .1, .06); [G(ding(f, .7), W("F09", "истории", 1.2) + i * .1, .08) for i, f in enumerate((1046, 1318, 1568))]
G(gulp(), W("F10", "проглотила", 4), .26); G(gulp(), W("F10", "проглотила", 4) + .3, .16); G(sfx.squish(), W("F10", "переварила", 6), .1); G(coins(6, .4), W("F11", "платишь", 2.4), .12); G(shimmer(1.6), W("F12", "энергию", 6) - .1, .14)
# 5. снег и кембрий
[G(crack(), S("G01") + 1.2 + i * .5, .10) for i in range(4)]; G(bell(.5), S("G02") + .3, .06); G(fade(AMB("wind", 3), .5, .8), S("G03"), .06); every(S("G04") + .1, Ee("G04"), .16, click, .035); G(boom(1.3), W("G06", "вулканы", 1.4), .22); G(whoosh(.9, 300, 1300), W("G06", "одеяло", 4) - .5, .1); G(splash(1.2), W("G07", "растаял", .8), .14); [G(pop(), W("G07", "такое", 5) - .3 + i * .13, .2) for i in range(7)]; G(shimmer(1.2), W("G07", "такое", 5), .12)
G(sfx.squish(), S("G09") - .1, .09); [G(pop(), W("G09", "пять", 1.4) - .06 + i * .13, .14) for i in range(5)]; every(S("G10") + .3, Ee("G10"), .22, step, .05); G(page(), S("G11") - .1, .3); G(slide_whistle(.6, 420, 1300), W("G11", "вверх", 4) + .8, .08); G(sfx.creak(.3), S("G12"), .04)
# 6. рыба
G(pop(), W("H01", "первая", 3), .22); G(shimmer(1.4), W("H01", "зелень", 3.6), .11); G(splash(1.1), W("H02", "рыба", 3) - .3, .26); G(sfx.squish(), S("H03") - .1, .1); every(S("H03") + .1, S("H03") + 1.0, .26, sfx.squish, .05); [G(sfx.squish(), W("H04", "отжиматься", 4) + i * .4, .08) for i in range(3)]; [G(sfx.creak(.25), W("H05", w, d), .05) for w, d in (("раз", .1), ("два", .8))]; G(thud(.35), W("H05", "ой", 1.6), .2); G(drum(), S("H07") - .1, .2); G(drum(), S("H07") + .18, .2); G(boom(1.0), W("H07", "акулы", .5), .2); G(gasp(.4), S("H08") - .1, .06)
# 7. стрекоза, вымирание, дождь
z = W("I01", "шум", 4); G(buzz(1.7), z - .4, .12); G(buzz(1.8), S("I02") + .1, .08); G(fade(buzz(max(2, Ee("I03") - S("I03"))), .3, .4), S("I03"), .03); G(slide_whistle(.4, 500, 1200), W("I03", "семьдесят", 4) - .5, .05); G(whoosh(.35, 500, 2200), W("I04", "большой", 1) - .1, .16); G(thud(.4), Ee("I04") + .1, .26); G(buzz(.5), Ee("I04") + .1, .05)
G(rumble(2.6), S("I05") - .1, .24); G(boom(2.2), W("I05", "самое", 2.4), .34); G(quake(3), S("I06"), .22); G(boom(1.8), W("I06", "девяноста", 5), .26); G(fade(AMB("wind", 6), 1, 1), S("I07"), .05); G(shimmer(1.6), W("I08", "уцелел", 5) - .1, .09); G(boom(1.5), S("I09") - .1, .16); G(boom(1.5), W("I09", "перерывами", 3), .10); [G(thud(.6), W("I11", "наступило", 2.4) - .4 + i * .42, .3 + .05 * i) for i in range(4)]
# 8. динозавры
G(boo(.9), S("J01") - .2, .05); G(shimmer(1.2), S("J01") + .1, .11); [G(thud(.45), S("J02") + .3 + i * .8, .12) for i in range(5)]; G(tick(), S("J04") + 1.2, .1); G(bong(659, .9), W("J04", "обеда", 5), .1); G(whoosh(1.0, 300, 1600), S("J05") + .4, .06); G(ding(1318, .8), W("J05", "нас", 6), .1)
[G(thud(.55), S("J06") - .5 + i * .28, .3) for i in range(3)]; G(boo(1.0), S("J06") - .2, .07); every(S("J07"), Ee("J07"), .12, click, .03); G(slide_whistle(.5, 700, 280), W("J08", "достаю", 3.6), .07); [G(bp(noise(.16), 900, 4200) * np.sin(np.pi * T(.16) / .16), S("J10") - .3 + i * .33, .10) for i in range(14)]
# 9. астероид
[G(bong(392, 1.2), W("K01", "половина", 2) + i * .5, .1) for i in range(2)]; G(ding(2349, 1.4), S("K02") + .1, .1); G(shimmer(1.6), W("K02", "звёздочка", 1.4), .13); G(rumble(max(3, Ee("K03") - S("K03") + .5)), S("K03"), .22); G(rumble(max(2.4, Ee("K04") - S("K04"))), S("K04"), .3); G(whoosh(2.0, 2400, 200), S("K04") + .4, .16); G(boom(2.6), S("K04") + 2.35, .6); G(quake(3.2), S("K04") + 2.4, .5); G(rip(.5), S("K04") + 1.0, .1); G(boom(1.2), W("K05", "три", 1), .2)
G(sfx.pop() if False else chirp(), S("K07") - .1, .12); [G(chirp(), W("K07", "они", 1) + i * .3, .07) for i in range(4)]; G(shimmer(1.2), W("K07", "последние", 2.4) - .3, .1); G(gasp(.5), S("K08") - .1, .09); G(bong(330, 1.4), W("K08", "духовке", 2.4), .16); G(boo(.7), W("K08", "динозавр", 3), .06)
# 10. млекопитающие
[G(chirp(), W("L01", w, d), .05) for w, d in (("маленькие", 2.4), ("пушистые", 3.2))]; [G(step(), W("L01", "маленькие", 2.4) + i * .11, .05) for i in range(8)]; every(W("L03", "двенадцать", 3), W("L03", "енота", 5.6), .16, tick, .07); G(sfx.inflate(1.2), W("L03", "енота", 5.6) - 1.1, .06); G(pop(), W("L03", "енота", 5.6) + .1, .2); every(S("L04") + .2, S("L04") + 2.6, .2, step, .08); G(shimmer(1.5), W("L04", "китами", 5) - .4, .12); G(sfx.squish(), W("L06", "рыба", 1.6), .06); G(splash(1.2), W("L06", "вернулся", 5) + .3, .22); G(splash(.8), S("L07") - .1, .09); [G(knock(300), S("L08") + .2 + i * .24, .05) for i in range(8)]
# 11. люди
G(slide_whistle(.7, 700, 320), W("M01", "нет", 2.8), .05); every(W("M02", "попрощались", 2), Ee("M02"), .34, step, .07); d = Ee("M04") - S("M03") + .3; G(fade(crackle(d), .4, .4), S("M03"), .06); G(whoosh(.5, 200, 1500), W("M03", "огня", 3), .10); G(steamS(1.2), W("M04", "согреет", 1.6) - .4, .05)
q = W("M05", "стук", 3.4); [G(knock(240), q + i * .24, .42) for i in range(3)]; [G(thud(.25), q + i * .24, .2) for i in range(3)]; G(sfx.creak(.8), S("M06") - .05, .12); G(shimmer(1.6), W("M06", "мы", 1), .13); G(bong(784, 1.0), W("M07", "тридцать", 3), .09); [G(ding(f, .9), S("M08") + .1 + i * .11, .09) for i, f in enumerate((1046, 1318, 1568))]
# 12. последняя минута
every(c["12"] + 2.4, S("N10") - .2, 1.0, tick, .10); [G(pop(), W("N01", "зерно", 4) - .5 + i * .12, .12) for i in range(8)]; G(thud(.3), S("N02") + .2, .12); [G(thud(.3), W("N03", "пирамиды", 2) - .3 + i * .34, .12) for i in range(3)]; G(trump(), W("N03", "мамонты", 6) + .3, .07); G(trump(.7), S("N04") + .1, .05); every(S("N05") + .1, Ee("N05") + .3, .34, step, .15); G(splash(1.4), W("N06", "колумба", 2), .14); G(sfx.creak(.6), W("N06", "корабли", 1.4), .06)
[G(relay(), W("N07", "загорается", 2.4) - .2 + i * .16, .16) for i in range(5)]; G(hiss(.5), W("N08", "луне", 4) - 1.6, .05); [G(thud(.3), W("N08", "человек", 2) + .3 + i * .7, .10) for i in range(3)]; G(beep(2475, .12), S("N08") + .1, .05); G(ding(1760, .8), W("N09", "гости", .5), .1)
[G(bong(440, .8), S("N10") + .05 + i * .7, .22) for i in range(3)]; g = W("N10", "новым", 2.4) - .2; [G(fwork(), g + i * .5, .3 - .03 * i) for i in range(6)]; [G(bong(f, 2), g + i * .06, .15) for i, f in enumerate((523, 659, 784, 1046))]; G(fade(AMB("crowd", 3), .1, 1.4), g, .10); G(coins(14, 1.2), g + .1, .06)
# 13. финал
G(crackle(1.4), S("O01"), .04); G(ding(1568, .8), W("O01", "сгорел", 2), .1); G(rumble(3), W("O03", "солнце", 2.4), .10); G(steamS(2), W("O03", "высохнут", 5) - .6, .09); [G(clang(.12), S("O04") + .2 + i * .22, .03) for i in range(6)]; every(S("O05") + .2, W("O05", "полсекунды", 3.6), .5, tick, .09); G(ding(2093, 1.6), W("O05", "полсекунды", 3.6), .14); G(shimmer(1.8), W("O05", "полсекунды", 3.6) + .1, .1)
[G(bong(f, 1.6), W("O06", w, d), .07) for f, w, d in ((523, "научиться", 1.6), (659, "найти", 3.4), (784, "влюбиться", 4.6), (1046, "звёзды", 6.6))]; G(shimmer(2.2), W("O06", "звёзды", 6.6), .12); [G(bp(noise(.12), 1800, 6000) * np.sin(np.pi * T(.12) / .12), W("O07", "напишете", 3.6) - .5 + i * .15, .08) for i in range(6)]; [G(chirp(), S("O08") - .5 + i * .22, .10) for i in range(2)]; G(boo(.5) if False else pop(), Ee("O08") + .1, .1)
finish(m)
