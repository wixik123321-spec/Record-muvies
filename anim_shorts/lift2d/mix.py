"""Звук лонга «Лифт к центру Земли»: голоса + PD-записи + синтезированные эффекты.  python3 mix.py [VIDEO.mp4 OUT.mp4] → build/mix.wav"""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "engine"))
from mixkit import *  # noqa: F401,F403
c = {k: q["s"] for k, q in CARD.items()}
m = bed([(0, c["title"], "mountain_king", 0), (c["title"], c["1"], "washington_post", 0), (c["1"], c["2"], "maple", 0), (c["2"], c["3"], "morning", 50), (c["3"], S("E10"), "gymnopedie", 6), (S("E10"), c["5"], "entertainer", 0), (c["5"], c["6"], "mountain_king", 4),
         (c["6"], c["7"], "washington_post", 30), (c["7"], c["8"], "maple", 40), (c["8"], c["9"], "toys", 52), (c["9"], c["10"], "entertainer", 44), (c["10"], c["11"], "mountain_king", 30), (c["11"], S("M05"), "washington_post", 70), (S("M05"), c["12"], "morning", 0), (c["12"], c["13"], "gymnopedie", 40),
         (c["13"], S("O06"), "morning", 20), (S("O06"), S("O07"), "mountain_king", 100), (S("O07"), S("O11"), "maple", 60), (S("O11"), S("O14"), "gymnopedie", 14), (S("O14"), DUR, "washington_post", 0)],
        open_=[(q["s"], q["e"] - .3) for q in CARD.values()] + [(Ee("O16") + .1, DUR)])
ambience({"top": [("birds", .014), ("hum", .01)], "city": [("wind", .014)], "metro": [("hum", .03)], "cryst": [("hum", .02), ("bubbles", .01)], "dark": [("wind", .028)], "crack": [("bubbles", .03)], "cave": [("wind", .04)], "mine": [("hum", .035)], "deep": [("hum", .03)], "wind": [("wind", .05)], "spook": [("wind", .055)], "diam": [("hum", .02)], "mantle": [("sea", .05), ("hum", .02)], "sea": [("sea", .07), ("bubbles", .04)], "ball": [("sea", .035), ("hum", .025)], "centre": [("hum", .018)], "home": [("crowd", .012)], "bus": [("crowd", .05)], "ocean": [("sea", .075), ("birds", .012)], "night": [("sea", .045)], "ride": [("hum", .05)]})
# ---- свои звуки ----
def bong(f=523, d=1.5): t = T(d); return norm(sum(a * np.sin(2 * np.pi * f * k * t) * np.exp(-t * r) for k, a, r in ((1, 1, 2.6), (2.0, .35, 4), (3.01, .14, 7))) * np.minimum(1, t / .004))
def arrive(t, v=.2): G(bong(659, 1.0), t, v); G(bong(523, 1.5), t + .22, v)  # лифтовое «динь-дон»
def liftm(d, up=False): t = T(d); f = (62 + 34 * np.minimum(1, t / 1.2)) * (1.25 if up else 1); ph = 2 * np.pi * np.cumsum(f) / SR; return norm(lp(np.sin(ph) + .5 * np.sin(2 * ph) + .3 * np.sin(5.03 * ph), 900) + lp(noise(d), 380) * .35)
def drip(): t = T(.14); return norm(np.sin(2 * np.pi * np.cumsum(700 + 1500 * np.minimum(1, t / .05)) / SR) * np.exp(-t * 30))
def heart(): return norm(np.concatenate([lp(thud(.22), 180), np.zeros(int(.12 * SR), np.float32), lp(thud(.22), 160) * .7]))
def drill(d): t = T(d); return norm(bp(noise(d), 300, 2600) * (.6 + .4 * np.sin(2 * np.pi * 27 * t)) + lp(motor(d, 66), 600) * .7)
def drum(): t = T(.4); return norm(np.sin(2 * np.pi * (70 + 60 * np.exp(-t * 30)) * t) * np.exp(-t * 11) + bp(noise(.4), 200, 1500) * np.exp(-t * 40) * .3)
def quake(d): t = T(d); return norm(lp(noise(d), 130) * (.7 + .3 * np.sin(2 * np.pi * 7 * t)) * np.sin(np.pi * t / d) ** .5)
def muz(t0, v): [G(bong(f, .5), t0 + i * .19, v) for i, f in enumerate((523, 659, 784, 659, 698, 880, 784))]
last = -9
for e in X["events"]:
    t, ty, k = e["t"], e["type"], str(e["key"])
    if ty == "stamp": G(thud(.5), t + .1, .42)
    elif ty == "board":
        if t - last > .3: G(pop(), t + .04, .18); G(whoosh(.25, 500, 2500), t - .05, .05)
        elif t - last > .12: G(click(), t, .035)
        else: continue
        last = t
    elif ty == "comic": G(thud(.4) if "!" in k else pop(), t, .16)
# двери лифта и дорога между главами
for k, q in CARD.items():
    a, b = q["s"], q["e"]; d = b - a
    if k == "end": G(whoosh(.5, 300, 2600), a - .05, .12); arrive(a + .4, .13); continue
    G(whoosh(.55, 260, 1500), a - .12, .14); G(clang(.35), a + .1, .07); G(fade(liftm(max(1.2, d - .2), k == "13"), .4, .6), a + .15, .13); G(slide_whistle(d * .7, 760, 300) if k != "13" else slide_whistle(d * .7, 300, 900), a + .4, .03); G(bong(392, 1.2), a + .35, .12)
    if k == "title": [G(drum(), a + .3 + i * .28, .24) for i in range(6)]; G(shimmer(1.4), a + 1, .11)
    arrive(b - .5, .13); G(whoosh(.45, 1500, 260), b - .1, .1); G(clang(.25), b + .18, .05)
# вступление
G(fade(liftm(4.2), .5, 1), S("A01") + .6, .07); G(whoosh(1.2, 200, 2600), S("A02"), .1); G(ding(1568, .8), W("A02", "луны"), .12); G(slide_whistle(.7, 900, 260), W("A02", "землю"), .06); G(shimmer(1.3), W("A03", "центра"), .13); G(creak(.7), W("A03", "лифт") - .1, .09); G(thud(.3), S("A04") - .05, .2)
every(S("B01") + .1, S("B01") + 1.8, .42, step, .1); G(pop(), W("B02", "одна"), .18); G(slide_whistle(.3, 700, 300), Ee("B03") - .1, .05); G(clang(.25), W("B04", "каску"), .1); G(gulp(), W("B04", "съел") + .3, .2); arrive(S("B05") - .55, .14); G(gasp(.4), S("B06") - .1, .07); G(creak(.4), Ee("B07") + .05, .07)
# 1. город, метро, корни
G(crack(), W("C02", "сломал") + .25, .3); [G(thud(.3), W("C02", "сломал") + .4 + i * .16, .2) for i in range(4)]; G(shimmer(1.2), W("C02", "целый") - .1, .13); G(crack(), W("C03", "сломал") + .1, .14); G(pop(), W("C03", "сосед"), .16); every(S("C04") + .3, S("C04") + 2.6, .22, step, .05); G(whoosh(.3, 900, 3000), S("C05") + .6, .05); G(whoosh(.3, 900, 3000), S("C05") + 1.2, .05)
G(fade(train_(2.6), .8, .8), S("C06") + .2, .12); G(whoosh(.8, 1800, 260), W("C07", "вниз") - .5, .11); G(buzzer(.25), W("C08", "дома"), .07); [G(squish(.18), S("C10") + .5 + i * .26, .06) for i in range(6)]
# 2. кристаллы
[G(ding(1568 + 260 * i, 1.2), S("D01") + .2 + i * .33, .045) for i in range(5)]; G(gasp(.5), S("D02") - .1, .09); G(shimmer(1.6), S("D02") + .3, .12); G(ding(2349, 1.0), W("D03", "кристаллы"), .12); G(ding(2637, 1.0), W("D03", "кристаллы") + .15, .08)
G(AMB("river", 2.2), S("D04") + 1.6, .06); G(shimmer(1.3), W("D04", "вот"), .15); every(S("D06") + .4, S("D06") + 3, .5, click, .12); [G(drip(), S("D06") + 3 + i * .5, .12) for i in range(5)]; [G(bubble_, S("D07") + .5 + i * .28, .07) for i, bubble_ in enumerate([drip() for _ in range(6)])]; G(hiss(.8), W("D08", "льдом") - .1, .06); every(Ee("D09") - .2, Ee("D09") + .6, .18, step, .1)
# 3. Чили: почти без шуток
G(quake(1.8), W("E03", "обвал") - .1, .4); [G(thud(.4), W("E03", "обвал") + .2 + i * .24, .26 - .03 * i) for i in range(5)]; every(S("E04"), Ee("E04"), 1.05, heart, .16); G(fade(drill(1.7), .3, .4), S("E05"), .06); G(page(), W("E05", "записка"), .4); G(shimmer(1.6), S("E06") + .1, .11); G(fade(drill(1.6), .3, .5), S("E08"), .05); G(creak(.7), W("E08", "капсулу"), .09)
G(fade(AMB("crowd", 3.4), .8, 1.2), S("E09") + 1.0, .09); [G(ding(f, 1), W("E09", "все") + i * .12, .11) for i, f in enumerate((1046, 1318, 1568))]
# 4. Гена
G(sfx.squish(.3), S("F02") + .1, .14); G(gulp(), S("F02") + .5, .08); G(whoosh(.4, 400, 2600), S("F03") - .05, .16); G(slide_whistle(.4, 420, 1200), S("F03"), .08); G(pop(), W("F05", "гена"), .22); G(ding(1318, .7), W("F05", "гена") + .05, .1); G(slide_whistle(.35, 1400, 700), W("F06", "полмиллиметра"), .05); [G(gulp(), W("F06", "бактерии") - .2 + i * .3, .09) for i in range(3)]; G(sfx.squish(.3), Ee("F08"), .08); G(fade(liftm(1.8), .3, .5), S("F09") + .9, .08)
# 5. пещера
[G(drip(), S("G01") + .3 + i * 1.9, .11) for i in range(9)]; every(S("G02") + .3, Ee("G02") - .5, .8, lambda: creak(.3), .035); [G(page(), W("G02", "^четыре$") - 1.2 + i * .3, .3) for i in range(4)]; G(gasp(.4), S("G03") - .05, .08); G(whoosh(.8, 900, 200), W("G04", "полной") - .2, .1); G(click(), W("G05", "две"), .3); G(ding(1760, .7), W("G05", "две") + .1, .1); [G(creak(.6), W("G06", "скрипит") - .1 + i * .7, .16) for i in range(2)]; G(gulp(), Ee("G07") + .2, .16)
# 6. шахта
every(S("H03") + .2, S("H03") + 2.9, .55, lambda: clang(.18), .09); G(fade(train_(1.8), .3, .5), S("H03") + 1.2, .04); every(W("H03", "дорога"), Ee("H03"), .25, click, .09); muz(Ee("H05") - .05, .12); G(hiss(1.2), S("H06") + .2, .05); [G(thud(.18), W("H06", "качают") + i * .13, .13) for i in range(12)]; [G(ding(2400 + 300 * (i % 3), .25), W("H06", "качают") + .05 + i * .16, .03) for i in range(9)]; G(boom(1.6), W("H08", "никогда"), .2)
# 7. скважина
G(buzzer(.3), Ee("I01") - .1, .07); G(fade(drill(3.2), .5, .7), S("I03") + .5, .06); G(slide_whistle(2.6, 700, 180), S("I03") + 1, .025); G(clang(.5), W("I04", "тарелку"), .12); G(ding(1976, .5), W("I05", "тарелка"), .1); G(whoosh(1.2, 1600, 180), W("I05", "глубину") - .9, .1); G(slide_whistle(.8, 400, 1100), W("I07", "сто", 0) + .9, .05); G(squish(.5), W("I07", "пластилин"), .16); G(page(), W("I07", "деньги"), .2); G(slide_whistle(.4, 700, 300), W("I07", "деньги") + .1, .07)
G(boo(1.8), W("I08", "крики") - .15, .13); G(gasp(.6), W("I08", "крики"), .08); [G(bong(f, .3), S("I09") + .3 + i * .22, .05) for i, f in enumerate((440, 392, 466, 370))]; [G(knock(520), W("I11", "двенадцати") + i * .09, .16) for i in range(12)]; G(creak(.8), S("I11") + 1.2, .09); G(clang(.4), W("I13", "дальше") + .35, .2); G(fade(liftm(1.8), .2, .5), W("I13", "дальше") + .5, .14); G(whoosh(1.2, 200, 3000), W("I13", "дальше") + .5, .12)
# 8. алмазы
G(boom(1.2), W("J01", "закончилась"), .18); G(crack(), W("J02", "яблоком") + .1, .2); [G(ding(1760 + 330 * (i % 4), 1.0), S("J05") - .2 + i * .27, .05) for i in range(7)]; G(shimmer(1.8), S("J06") + .3, .16); v = W("J08", "вулкан"); G(quake(1.6), v - .4, .3); G(boom(2.0), v, .42); [G(whoosh(.4, 300, 2600), v + .2 + i * .22, .07) for i in range(5)]; G(buzzer(.2), Ee("J09") - .05, .05); G(ding(2349, .7), W("J10", "один"), .11); [G(buzzer(.3), S("J11") - .35 + i * .42, .11) for i in range(2)]
# 9. мантия
G(boom(1.0), W("K03", "твёрдая"), .2); G(squish(.7), W("K03", "течёт"), .16); G(slide_whistle(.9, 300, 420), W("K05", "ногти"), .04); every(S("K06") + .2, Ee("K06"), .5, click, .14); [G(drip(), W("K07", "вода") + i * .22, .13) for i in range(5)]; G(splash(.7), Ee("K08") - .1, .14); G(clang(.6), W("K09", "заперта"), .16); G(ding(2349, .8), W("K09", "алмазе"), .11); G(fade(liftm(max(1, Ee("K10") - S("K10"))), .4, .5), S("K10"), .09); G(pop(), W("K11", "пирожок"), .16); [G(squish(.14), Ee("K13") + .15 + i * .2, .09) for i in range(4)]
# 10. железное море
G(splash(1.2), c["11"] * 0 + S("L01") - .2, .26); G(splash(.9), S("L02") + .1, .16); G(splash(.6), W("L03", "железа"), .1); G(fade(motor(2.0, 46), .5, .6), S("L05"), .05); g = W("L05", "магнит"); G(tone(1.1, 180, 420, .5), g - .2, .1); G(clang(.6), g, .16); [G(whoosh(.35, 1600, 4200), W("L06", "потока") + i * .26, .05) for i in range(8)]; G(shimmer(1.4), W("L06", "щит"), .14); every(S("L07") + 1.8, Ee("L07"), .4, click, .1); G(clang(.35), W("L08", "ложка") - .05, .2); G(ding(2093, .5), W("L08", "ложка"), .08)
# 11. шар
G(hiss(1.4), S("M01") + .3, .05); G(clang(.5), W("M02", "твёрдый"), .12); G(creak(.8), S("M03") + .1, .12); G(thud(.8), W("M03", "трёх") - .15, .55); G(boom(1.4), W("M03", "трёх") - .15, .32); [G(squish(.12), W("M03", "железу") + i * .2, .08) for i in range(7)]; G(fade(motor(2.0, 60), .3, .5), S("M04"), .07); G(bell(.3), S("M04") - .05, .05); G(page(), S("M05") + .4, .22); [G(click(), S("M05") + 1.6 + i * .17, .08) for i in range(8)]
G(quake(2.0), W("M06", "землетрясения") - .3, .36); [G(tone(.5, 520, 260, 5), W("M06", "отражались") - .4 + i * .3, .08) for i in range(3)]; G(shimmer(1.6), W("M07", "ещё"), .17); G(ding(1568, 1.0), W("M07", "ещё"), .12); G(page(), S("M08") + .2, .26)
# 12. центр
G(liftm(.8), S("N01") + 2, .06); arrive(Ee("N01") + .02, .14); G(slide_whistle(.9, 300, 900), S("N02") - .1, .09); [G(whoosh(.4, 400, 1800), W("N03", "планета") + i * .3, .05) for i in range(6)]; G(bong(523, 1.4), W("N03", "ноль"), .16); [G(pop(), S("N04") + .4 + i * .23, .11) for i in range(7)]; every(S("N05") + .3, Ee("N05"), .52, click, .16); G(ding(1318, .9), W("N06", "половиной"), .12); G(shimmer(1.1), W("N07", "остаюсь"), .1); G(hiss(.7), S("N08") + 1, .05); G(ding(2637, .7), W("N09", "морщин"), .12)
# 13. насквозь
[G(pop(), W("O02", "везде") + i * .1, .11) for i in range(6)]; [G(whoosh(.3, 500, 2600), S("O03") + .1 + i * .07, .05) for i in range(8)]; w0, w1 = W("O04", "упали"), W("O04", "вылетели"); G(whoosh(max(1.0, w1 - w0), 2400, 300), w0 - .1, .13); every(w0, w1, .12, click, .06); G(slide_whistle(.7, 400, 1300), w1, .08); G(whoosh(.9, 200, 3000), S("O06") - .3, .2); G(fade(liftm(max(1, Ee("O06") - S("O06") + .4), True), .2, .4), S("O06") - .1, .13); G(ding(2349, .5), W("O06", "алмазы"), .09); G(thud(.4), W("O06", "камни"), .18); [G(drip(), S("O07") + .3 + i * .5, .08) for i in range(4)]
G(splash(1.8), S("O08") - .25, .5); G(boom(1.0), S("O08") - .2, .25); G(shimmer(1.0), W("O09", "тихий"), .1); G(tone(1.4, 500, 200, 1), S("O11") + .3, .05); G(tone(1.4, 200, 500, 1), W("O11", "столько"), .05); G(boom(1.2), W("O11", "четыре"), .16); G(shimmer(2.0), W("O12", "планета"), .1); [G(bong(523 + 60 * i, .5), S("O13") + .1 + i * .13, .07) for i in range(7)]; arrive(S("O14") - .55, .14); G(ding(1568, 1.0), W("O14", "луна"), .13); G(whoosh(.5, 300, 3000), S("O15") - .1, .13); G(fade(liftm(1.6, True), .3, .5), Ee("O16") + .2, .12); arrive(Ee("O16") + .15, .12)
finish(m)
