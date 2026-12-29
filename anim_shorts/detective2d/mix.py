"""Звук лонга-детектива «Преступник всё время в кадре»: голоса + PD-записи + синтезированные эффекты.  python3 mix.py [VIDEO.mp4 OUT.mp4] → build/mix.wav"""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "engine"))
from mixkit import *  # noqa: F401,F403
c = {k: q["s"] for k, q in CARD.items()}
m = bed([(0, S("A03"), "gymnopedie", 118), (S("A03"), c["title"], "mountain_king", 0), (c["title"], S("B07"), "mountain_king", 6), (S("B07"), S("B12"), "maple", 0), (S("B12"), c["1"], "toys", 0),
         (c["1"], c["2"], "entertainer", 0), (c["2"], S("D07"), "toys", 40), (S("D07"), S("D10"), "gymnopedie", 6), (S("D10"), S("D13"), "mountain_king", 30), (S("D13"), c["3"], "maple", 60),
         (c["3"], S("E06"), "washington_post", 0), (S("E06"), c["4"], "gymnopedie", 60), (c["4"], S("F06"), "morning", 0), (S("F06"), c["5"], "mountain_king", 20), (c["5"], S("G10"), "entertainer", 60),
         (S("G10"), S("G11"), "mountain_king", 70), (S("G11"), c["6"], "maple", 90), (c["6"], c["7"], "toys", 84), (c["7"], c["8"], "washington_post", 40), (c["8"], S("J06"), "gymnopedie", 118), (S("J06"), c["9"], "gymnopedie", 14),
         (c["9"], S("K07"), "morning", 46), (S("K07"), c["10"], "mountain_king", 0), (c["10"], S("L05"), "mountain_king", 60), (S("L05"), S("L08"), "gymnopedie", 40), (S("L08"), c["11"], "entertainer", 20),
         (c["11"], S("M04"), "gymnopedie", 130), (S("M04"), c["12"], "toys", 120), (c["12"], S("N09"), "mountain_king", 84), (S("N09"), c["end"], "washington_post", 60), (c["end"], DUR, "entertainer", 0)],
        open_=[(q["s"], q["e"] - .3) for q in CARD.values()] + [(Ee("D11"), Ee("D11") + 2.0), (Ee("G10"), Ee("G10") + 3.2)])
ambience({"night": [("wind", .022)], "kit": [("birds", .003)], "hq": [("hum", .010)], "lab": [("hum", .016)], "city": [("wind", .022)], "fab": [("hum", .035)], "forest": [("birds", .014)], "dark": [("hum", .016)], "lyon": [("crowd", .008)]})
# ---- свои звуки ----
def rip(d=.45): t = T(d); return norm(bp(noise(d), 1300, 9000) * (.45 + .55 * (rng.random(len(t)) > .55)) * np.sin(np.pi * t / d) ** .6)
def bong(f=523, d=1.5): t = T(d); return norm(sum(a * np.sin(2 * np.pi * f * k * t) * np.exp(-t * r) for k, a, r in ((1, 1, 2.6), (2.0, .35, 4), (3.01, .14, 7))) * np.minimum(1, t / .004))
def sting(d=2.0):  # «та-дам» тревожный: низкие ноты с дрожью
    t = T(d); x = sum(np.sin(2 * np.pi * f * t * (1 + .002 * np.sin(2 * np.pi * 6 * t))) / (i + 1) for i, f in enumerate((110, 130.8, 155.6, 220))); return norm(lp(x, 1500) * np.minimum(1, t / .015) * np.exp(-t * 1.7))
def tick(): return norm(click() + 0)
def heart_(): t = T(.42); return norm(np.sin(2 * np.pi * (48 + 34 * np.exp(-t * 30)) * t) * np.exp(-t * 16) + np.roll(np.sin(2 * np.pi * (44 + 28 * np.exp(-t * 30)) * t) * np.exp(-t * 18), int(.19 * SR)) * .7)
def scratch(d): t = T(d); return norm(bp(noise(d), 2200, 7000) * (.35 + .65 * np.abs(np.sin(2 * np.pi * 3.1 * t))) * np.sin(np.pi * t / d) ** .4)
def squawk(d=.32): t = T(d); f = 900 + 700 * np.sin(np.pi * t / d); ph = 2 * np.pi * np.cumsum(f * (1 + .05 * np.sin(2 * np.pi * 42 * t))) / SR; return norm(bp(np.sign(np.sin(ph)), 700, 5000) * np.sin(np.pi * t / d) ** .7)
def crunch(): t = T(.16); return norm(bp(noise(.16), 900, 6500) * (rng.random(len(t)) > .4) * np.exp(-t * 16))
def brush(): t = T(.22); return norm(bp(noise(.22), 2600, 9000) * np.sin(np.pi * t / .22) ** 1.5)
def uvhum(d): t = T(d); return norm(np.sin(2 * np.pi * 100 * t) + .5 * np.sin(2 * np.pi * 200 * t) + .2 * np.sin(2 * np.pi * 1200 * t) * (.6 + .4 * np.sin(2 * np.pi * 3 * t)))
def rew(d): t = T(d); return norm(bp(np.sin(2 * np.pi * np.cumsum(500 + 900 * (t / d) + 200 * np.sin(2 * np.pi * 17 * t)) / SR), 300, 4000) * np.sin(np.pi * t / d) ** .5)
def tap(f=1500): return knock(f)
def blip(f): return sfx.blip(f)
def ratchet(d=.6, r=16):
    x = np.zeros(int((d + .1) * SR), np.float32)
    for i in range(int(d * r)): put(x, knock(1500 + 60 * (i % 5)), i / r, .5 + .5 * rng.random())
    return norm(x)
def crash(): return norm(np.concatenate([thud(.12), clang(.4) * .35 + np.pad(knock(500), (0, int(.4 * SR) - len(knock(500)))) * .8]))
# штампы, таблички, карточки улик — из журнала сцены
last = -9
for e in X["events"]:
    t, ty, k = e["t"], e["type"], str(e["key"])
    if ty == "stamp": G(thud(.5), t + .1, .40)
    elif ty == "circ": G(scratch(.32), t + .02, .07)
    elif ty == "ok": G(ding(1568, .5), t + .02, .05)
    elif ty == "memo": G(page(), t + .02, .22)
    elif ty == "door": G(whoosh(.35, 300, 1700), t - .05, .05)
    elif ty in ("board", "tag"):
        if t - last > .3: G(pop(), t + .04, .14); G(whoosh(.25, 500, 2500), t - .05, .04)
        elif t - last > .12: G(click(), t, .03)
        else: continue
        last = t
# заставки глав: папка с делом
for k, q in CARD.items():
    a, b = q["s"], q["e"]
    G(whoosh(.6, 260, 1800), a - .15, .13)
    if k == "title": G(sting(2.6), a + .1, .26); G(sting(1.6), a + .5, .16); G(whoosh(2.6, 200, 900), a + .6, .06); G(bong(784, 1.6), a + 1.25, .08); continue
    if k == "end": G(page(), a + .1, .2); [G(bong(f, 1.2), a + .4 + i * .13, .08) for i, f in enumerate((523, 659, 784, 1046))]; G(squawk(), a + 1.45, .10); continue
    G(thud(.4), a + .28, .22); G(page(), a + .55, .22); G(shutter(), a + .95, .16); G(bong(392, 1.2), a + 1.0, .08)
A = lambda i, d=0.0: S(i) + d
# пролог
every(A("A01"), Ee("A03"), 1.0, tick, .08); G(sting(2.2), W("A01", "пропал", 1.6) - .05, .18); G(crunch(), W("A01", "пирог", 3) - .35, .08); G(relay(), W("A02", "закрыта", .5), .22); G(sting(1.8), W("A02", "здесь", 3) - .1, .15); G(relay(), A("A03") + .1, .20); [G(step(), A("A03") + .5 + i * .42, .09) for i in range(8)]
# 0. пропажа
G(boom(.9), A("B01") - .05, .12); G(gasp(.5), Ee("B02") - .1, .06); [G(crunch(), W("B03", "крошки", 1.6) + i * .12, .05) for i in range(3)]; G(step(), A("B04") + .2, .1); G(shimmer(1.0), W("B04", "расследование", 2.6), .05); G(beep(1320, .1), A("B05") + .1, .06); G(beep(1760, .1), A("B05") + .22, .06); G(ding(2093, .8), W("B05", "просмотров", 2.4), .06); G(shutter(), Ee("B05") + .1, .14)
every(A("B07") + .3, Ee("B07"), .26, tick, .035); G(page(), W("B07", "локар", 3), .2); G(bell(.4), A("B07") + .1, .02); [G(step(), A("B08") + .2 + i * .36, .10) for i in range(9)]; [G(pop(), W("B10", w, d) - .04, .12) for w, d in (("нитка", .8), ("волос", 1.4), ("отпечаток", 2.0))]
[G(shutter(), W("B11", w, d) - .06, .16) for w, d in (("отпечаток", 1.8), ("красное", 3.0), ("дорожку", 5.0))]; G(hiss(.8), A("B12") + .2, .025); G(slide_whistle(.5, 700, 320), Ee("B13") - .1, .05)
# 1. подозреваемые
for w in ("C02", "C04", "C06", "C08"): G(relay(), A(w) - .05, .20); G(page(), A(w) + .3, .16)
G(squish(), W("C03", "кетчуп", .5), .05); G(page(), W("C05", "рисовала", 1.2) - .1, .14); G(beep(1568, .08), A("C07") + .15, .04); G(squawk(), A("C11") - .15, .08); [G(sfx.beep(2300 + 200 * i, .05), A("C11") - .1 + i * .07, .02) for i in range(3)]; every(W("C12", "напишите", 1.6), Ee("C12") + 1.2, .5, tick, .09)
# 2. внимание
[G(pop(), W(i, "кружка", d), .10) for i, d in (("D02", 2.6), ("D03", 1.0))]; [G(tone(.1, 500 + 90 * i, 600 + 90 * i, .08), A("D04") + 3.2 + i * .14, .06) for i in range(4)]; every(Ee("D04") + .1, A("D05"), .4, tick, .12); G(slide_whistle(.45, 800, 300), W("D05", "никакой", 1.4), .07)
[G(brush(), W("D06", "рисует", 3) + i * .26, .06) for i in range(4)]; G(motor(1.2, 80), W("D07", "аварию", 3) - 1.2, .05); G(crash(), W("D07", "аварию", 3), .26); G(tap(900), W("D07", "ударились", 5) - .05, .14); G(crash(), W("D07", "разбились", 7) - .02, .22); [G(coin(4200 + 300 * i), W("D07", "разбились", 7) + .1 + i * .06, .05) for i in range(6)]; [G(coin(4000 + 250 * i), W("D08", "осколки", 3) + i * .07, .05) for i in range(6)]; G(ding(1046, .8), W("D08", "целым", 6), .08)
G(whoosh(.4, 300, 2600), A("D10") - .05, .07); every(A("D11"), Ee("D11") + 2.0, .5, tick, .16); G(bong(660, .8), Ee("D11") + 2.0, .1); [G(shutter(), W("D12", w, d) - .06, .14) for w, d in (("часы", 1), ("шторы", 1.8), ("картина", 2.4), ("цветок", 3.0), ("бабочка", 4))]
[G(step(), A("D13") + .3 + i * .3, .06) for i in range(12)]; G(whoosh(.4, 300, 3000), W("D13", "подменили", 7) - .1, .14); G(slide_whistle(.4, 400, 900), W("D13", "подменили", 7) + .1, .05); [G(blip(500 + 60 * i), A("D14") + .2 + i * .12, .05) for i in range(10)]; G(shimmer(.9), W("D15", "фокус", 1.4), .06)
# 3. детектор лжи
every(A("E01") + .4, Ee("E02"), .9, heart_, .13); G(scratch(3), A("E02"), .025); every(A("E03"), Ee("E03"), .8, heart_, .16); every(A("E04") + .8, Ee("E05"), .40, heart_, .22); G(scratch(3.4), A("E04") + .8, .06); G(buzzer(.4), W("E05", "врёт", 2), .08); every(A("E06") + .2, Ee("E06"), .5, heart_, .10); G(slide_whistle(.4, 600, 300), W("E07", "доверяют", 2.4), .04); every(A("E07") + .2, Ee("E07") - 2.2, .45, heart_, .08)
G(relay(), A("E09") - .1, .18); G(beep(440, .5), Ee("E09") + .1, .035); G(tone(2.4, 440, 440, 9), A("E10") + .1, .018); G(sting(1.8), W("E10", "запомните", 2.4), .12)
# 4. отпечаток
[G(brush(), W("F01", "он", 3) + i * .34, .09) for i in range(8)]; G(shimmer(1.2), W("F01", "эврика", 6), .10); G(ding(1568, .9), W("F01", "эврика", 6), .10); [G(pop(), A("F02") + .1 + i * .06, .05) for i in range(12)]; G(sfx.creak(.4), W("F03", "коалы", 3) - .1, .03); G(pop(), W("F03", "коалы", 3) - .15, .16); [G(crunch(), W("F04", "пирог", 1) + i * .22, .05) for i in range(4)]; [G(crunch(), W("F05", "эвкалипт", 2.2) + i * .2, .05) for i in range(4)]
G(whoosh(.4, 400, 1600), A("F07") - .1, .05); [G(tap(900), W("F06", w, d) + .5, .16) for w, d in (("тёма", 1), ("аня", 2), ("макс", 3), ("зина", 4))]; G(sting(1.8), W("F08", "ещё", 2) - .2, .14); G(ding(880, .6), W("F09", "всех", 2), .04); G(pop(), W("F10", "четверых", 1.4) - .1, .15)
# 5. шаги
[G(step(), A("G01") + .95 + i * .28, .16) for i in range(6)]; G(ratchet(1.3, 16), A("G02") + .3, .07); G(ding(1318, .7), W("G02", "сантиметров", 2) - .3, .10); G(slide_whistle(1.4, 260, 760), W("G03", "восемьдесят", 6) - 1.4, .04); [G(tap(1200), W("G03", "считаем", 3) + i * .1, .05) for i in range(6)]; [G(step(), A("G04") + .1 + i * .35, .10) for i in range(6)]
G(whoosh(.4, 300, 2200), W("G07", "тридцать", 1.6) - .25, .10); G(crash(), W("G08", "врезался", 2.6) - .05, .26); G(step(), A("G09") + .4, .08); G(sting(1.6), Ee("G09") - .1, .08); G(page(), W("G10", "вот", 2) - .1, .25); [G(bong(880, .35), Ee("G10") + .05 + i * 1.0, .15) for i in range(3)]; G(bong(440, .8), Ee("G10") + 3.05, .16)
G(shimmer(.8), A("G11") + .1, .05); G(crunch(), W("G11", "зубов", 3) - .2, .10); G(scratch(1.4), A("G13") + .4, .03)
# 6. красное пятно
[G(tap(1000 + 100 * i), W("H01", "каждом", 3) - .5 + i * .14, .06) for i in range(5)]; G(pop(), W("H02", "сода", 3) - .1, .15); every(W("H03", "соды", 5) - .2, W("H03", "соды", 5) + 1.2, .06, lambda: bp(noise(.05), 3000, 9000), .02); G(hiss(1.6), W("H03", "соды", 5), .06); G(shimmer(1.3), W("H03", "синеет", 6) - .1, .11)
for i, d in (("H04", .5), ("H06", .5)): G(squish(), A(i) + d, .06)
G(buzzer(.25), W("H04", "меняется", 1.4) + .3, .035); G(tap(900), W("H07", "новая", .6), .05); G(shimmer(1.3), W("H08", "синеет", 1.8) - .4, .12); G(whoosh(.5, 300, 2600), W("H10", "на", 1.6) - .1, .07); G(sting(1.8), W("H10", "рукаве", 1.8), .13); G(whoosh(.3, 400, 1800), A("H11") + 1.45, .06); [G(blip(500 + 90 * i), W("H12", "немного", 3) + i * .12, .06) for i in range(6)]; G(shimmer(1.2), W("H12", "немного", 3) + .4, .06)
# 7. попугай
G(squawk(), A("I01") + .7, .08); [G(step(), W("I01", "если", 2.4) + .2 + i * .42, .10) for i in range(6)]; G(squawk(.25), A("I03") - .2, .10); G(squawk(.4), Ee("I03") + .1, .12); [G(whoosh(.12, 500, 2000), W("I03", "эврика", 1.6) + i * .11, .04) for i in range(6)]; G(tap(600), A("I06") + .35, .09)
# 8. призрак
G(police(.9), A("J01") + .7, .02); every(W("J01", "полиция", 4) + .1, Ee("J01"), .5, step, .12); G(sting(2.2), W("J01", "женщину", 6), .12); [G(tap(1500), A("J02") + .3 + i * .075, .05) for i in range(30)]; G(whoosh(.5, 300, 2200), A("J04") - .1, .10); every(W("J04", "триста", 2.6) - .1, W("J04", "триста", 2.6) + .6, .05, tick, .08); G(coins(14, 1.0), W("J04", "евро", 3.6) - .3, .06)
every(A("J05") + .4, W("J05", "те", 4), .32, tap, .03); G(ding(1318, .9), W("J05", "палочки", 3.4), .09); G(sting(1.6), W("J05", "улики", 6.4), .10); G(gasp(.4), A("J06") - .15, .05); G(sting(1.8), Ee("J08") + .15, .09); G(shimmer(1.4), W("J09", "самого", 3.4), .09)
# 9. ловушка
G(relay(), W("K01", "ловушку", 1.6), .20); G(hiss(.7), W("K02", "второй", 1.6) - .1, .04); G(ding(1760, .7), W("K02", "второй", 1.6), .10); [G(brush(), A("K03") + .2 + i * .24, .08) for i in range(7)]; G(AMB("bubbles", 3.2), W("K03", "газировка", 2.6), .04); G(relay(), W("K04", "ультрафиолетом", 2) - .15, .25); G(fade(uvhum(2.8), .1, .5), W("K04", "ультрафиолетом", 2), .035); G(shimmer(1.7), W("K04", "светится", 3), .12); G(shimmer(1.2), W("K05", "засветятся", 2), .08)
[G(bong(392, 1.6), W("K07", w, d) - .05, .16) for w, d in (("полночь", .2), ("час", .9), ("два", 1.8))]; every(A("K07"), Ee("K07") + 1.3, .5, tick, .12); [G(step(), W("K07", "шаги", 3) + i * .44, .28) for i in range(6)]; G(sfx.creak(.9), Ee("K07") + .4, .11)
# 10. свет выключен
G(boom(.9), A("L01") - .05, .12); q = W("L02", "выключаем", .9) + .33; G(relay(), q, .3); G(fade(uvhum(Ee("L04") - q), .2, .6), q, .018); [G(relay(), W("L03", w, d) - .16, .18) for w, d in (("тёма", .2), ("аня", 1.4), ("макс", 2.6), ("зина", 4))]; G(shimmer(2.0), A("L04") + .5, .14); G(bong(1046, 1.6), A("L04") + .7, .07)
G(shimmer(1.0), W("L06", "зеркало", 1.4), .07); G(sting(2.4), W("L07", "я", 1.4) - .05, .26); G(gasp(.5), A("L07") - .1, .05); [G(beep(1318 + 200 * (i % 3), .05), A("L08") + .5 + i * .09, .03) for i in range(14)]; G(ding(2093, 1.0), Ee("L08") + .05, .09)
# 11. разгадка
[G(bong(f, 1.4), A("M02") + 1.3 + i * .5, .035) for i, f in enumerate((784, 659, 523, 659, 784, 1046))]; every(A("M03") + .3, Ee("M03"), 1.1, lambda: beep(880, .07), .03); G(ding(1318, 1.0), W("M03", "помогать", 5), .07); [G(bong(330, 1.8), A("M04") + .2 + i * .8, .16) for i in range(2)]; [G(step(), W("M04", "профессор", 4) + .4 + i * .44, .11) for i in range(6)]
[G(step(), A("M05") + i * .4, .13) for i in range(4)]; G(crash(), W("M05", "врезается", 1.4) + .42, .28); G(squawk(.3), W("M05", "врезается", 1.4) + .75, .07); [G(crunch(), W("M05", "съедает", 2.8) + i * .17, .14) for i in range(9)]; G(shimmer(1.2), W("M06", "эврика", 1), .08); G(squawk(.3), Ee("M06") + .3, .07)
# 12. семь подсказок
[G(pop(), W("N01", "семь", 1.4) - .12 + i * .09, .12) for i in range(7)]
for i, L in enumerate(("N02", "N03", "N04", "N05", "N06", "N07")): G(whoosh(.4, 300, 2200), A(L) - .1, .09); G(shutter(), A(L) + .2, .16); G(bong(523 * 2 ** (i / 12 * 2), .8), A(L) + .3, .09)
G(squawk(.3), A("N07") + 1.95, .09); [G(page(), A("N08") + .3 + i * .22, .12) for i in range(4)]; G(sting(1.8), W("N08", "кроме", 3), .16); G(ding(1318, .9), A("N09") + .15, .09); [G(bong(f, 1.6), W("N09", "семь", 3) - .1 + i * .07, .09) for i, f in enumerate((523, 659, 784, 1046))]; G(AMB("crowd", 2), W("N09", "гений", 4), .05)
G(pop(), W("N10", "я", 1.2), .06); G(slide_whistle(.5, 420, 900), Ee("N11") - .05, .05); G(rew(2.4), W("N12", "и", 3.4), .05); G(relay(), W("N12", "другой", 6), .10); G(squawk(.3), A("N13") - .2, .09); G(ding(2093, .6), W("N13", "видел", 1.6) + .15, .10)
finish(m)
