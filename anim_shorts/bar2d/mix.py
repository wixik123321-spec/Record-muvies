"""Звук лонга «Как придумали штрихкод»: голоса + PD-записи + синтезированные эффекты.  python3 mix.py [VIDEO.mp4 OUT.mp4] → build/mix.wav"""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "engine"))
from mixkit import *  # noqa: F401,F403
c = {k: q["s"] for k, q in CARD.items()}; PIK = Ee("I06") + 1.0
m = bed([(0, c["title"], "gymnopedie", 118), (c["title"], S("B01"), "entertainer", 0), (S("B01"), S("B09"), "toys", 0), (S("B09"), c["1"], "mountain_king", 60),
         (c["1"], S("C04"), "maple", 0), (S("C04"), S("C09"), "entertainer", 60), (S("C09"), c["2"], "toys", 40),
         (c["2"], S("D03"), "morning", 0), (S("D03"), S("D07"), "gymnopedie", 6), (S("D07"), S("D13"), "maple", 60), (S("D13"), c["3"], "gymnopedie", 60),
         (c["3"], S("E05"), "washington_post", 0), (S("E05"), S("E09"), "mountain_king", 84), (S("E09"), S("E12"), "gymnopedie", 14), (S("E12"), c["4"], "toys", 84),
         (c["4"], S("F06"), "washington_post", 40), (S("F06"), S("F10"), "entertainer", 20), (S("F10"), c["5"], "gymnopedie", 40),
         (c["5"], S("G04"), "toys", 120), (S("G04"), S("G07"), "mountain_king", 0), (S("G07"), S("G10"), "maple", 90), (S("G10"), c["6"], "entertainer", 100),
         (c["6"], S("H04"), "toys", 0), (S("H04"), S("H08"), "maple", 30), (S("H08"), S("H12"), "mountain_king", 6), (S("H12"), c["7"], "washington_post", 60),
         (c["7"], S("I04"), "morning", 46), (S("I04"), S("I06") - .2, "mountain_king", 30), (PIK + 1.5, S("I10"), "washington_post", 0), (S("I10"), c["8"], "gymnopedie", 118),
         (c["8"], S("J04"), "mountain_king", 110), (S("J04"), S("J07"), "entertainer", 0), (S("J07"), c["9"], "toys", 40),
         (c["9"], S("K03"), "morning", 0), (S("K03"), S("K06"), "gymnopedie", 6), (S("K06"), c["10"], "maple", 0),
         (c["10"], S("L02"), "gymnopedie", 130), (S("L02"), S("L07"), "toys", 84), (S("L07"), S("L08"), "gymnopedie", 14), (S("L08"), c["end"], "washington_post", 0), (c["end"], DUR, "entertainer", 0)],
        open_=[(q["s"], q["e"] - .3) for q in CARD.values()] + [(Ee("D13") + .3, Ee("D13") + 1.6), (Ee("G05"), Ee("G05") + .7), (Ee("I08"), Ee("I08") + .5)])
ambience({"shop": [("hum", .008)], "shop48": [("crowd", .007)], "shop72": [("crowd", .006)], "beach": [("sea", .045), ("birds", .003)], "sand": [("sea", .035)], "sea": [("sea", .06)], "living": [("hum", .006)], "rail": [("wind", .014)], "street": [("birds", .005)], "jap": [("hum", .02)], "mead": [("birds", .014)], "hush": [("hum", .03)], "inst": [("hum", .004)]})
A = lambda i, d=0.0: S(i) + d
# ---- свои звуки ----
def pik(f=2050, d=.13): t = T(d); return norm(np.sin(2 * np.pi * f * t) * np.minimum(1, t / .003) * np.clip((d - t) / .02, 0, 1) + .25 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t * 20))  # сам «пик»
def err(): return norm(np.concatenate([beep(330, .14), np.zeros(int(.05 * SR), np.float32), beep(262, .24)]))
def scratch(d): t = T(d); return norm(bp(noise(d), 1800, 6500) * (.5 + .5 * np.abs(np.sin(2 * np.pi * 2.3 * t))) * np.sin(np.pi * t / d) ** .4)
def bong(f=523, d=1.5): t = T(d); return norm(sum(a * np.sin(2 * np.pi * f * k * t) * np.exp(-t * r) for k, a, r in ((1, 1, 2.6), (2.0, .35, 4), (3.01, .14, 7))) * np.minimum(1, t / .004))
def key(): t = T(.11); return norm(bp(noise(.11), 1200, 6000) * np.exp(-t * 60) + np.sin(2 * np.pi * 210 * t) * np.exp(-t * 42) * .8)  # клавиша старой кассы
def zap(d=.6): t = T(d); return norm(bp(np.sign(np.sin(2 * np.pi * np.cumsum(900 - 700 * (t / d)) / SR)), 300, 5000) * np.exp(-t * 4))
def wavesea(d=2.6): t = T(d); return norm(bp(noise(d), 250, 5200) * np.sin(np.pi * t / d) ** 1.6 + lp(noise(d), 300) * .5 * np.sin(np.pi * t / d))
def heart_(): t = T(.42); return norm(np.sin(2 * np.pi * (48 + 34 * np.exp(-t * 30)) * t) * np.exp(-t * 16) + np.roll(np.sin(2 * np.pi * (44 + 28 * np.exp(-t * 30)) * t) * np.exp(-t * 18), int(.19 * SR)) * .7)
def meow(d=.55): t = T(d); f = 520 + 330 * np.sin(np.pi * (t / d) ** .7); ph = 2 * np.pi * np.cumsum(f) / SR; return norm((np.sin(ph) + .5 * np.sin(2 * ph) + .3 * np.sin(3 * ph)) * np.sin(np.pi * t / d) ** .8)
def buzz(d=1.0): t = T(d); return norm(bp(((np.cumsum(190 + 14 * np.sin(2 * np.pi * 3 * t)) / SR % 1) * 2 - 1).astype(np.float32), 150, 2400) * np.sin(np.pi * t / d) ** .5)
def register(): return norm(np.concatenate([key(), bell(.5)]))
# таблички, крестики, галочки, надписи — из журнала сцены
last = -9
for e in X["events"]:
    t, ty = e["t"], e["type"]
    if ty == "stamp": G(thud(.5), t + .08, .36)
    elif ty == "cross": G(buzzer(.22), t + .02, .035) if t - last > .3 else None; last = t
    elif ty == "check": G(ding(1568, .4), t + .02, .035) if t - last > .1 else None; last = t
    elif ty == "memo": G(page(), t + .02, .18)
    elif ty == "door": G(whoosh(.35, 300, 1700), t - .05, .05)
    elif ty in ("tag", "cal"):
        if t - last > .3: G(pop(), t + .04, .13); G(whoosh(.25, 500, 2500), t - .05, .035)
        elif t - last > .12: G(click(), t, .03)
        else: continue
        last = t
# заставки: чек вылезает, луч проходит, «пик»
for k, q in CARD.items():
    a = q["s"]
    if k == "title": G(zap(.5), a + .1, .05); [G(key(), a + .3 + i * .055, .10) for i in range(14)]; G(whoosh(1.0, 300, 3000), a + 1.2, .10); G(pik(), a + 2.35, .30); [G(bong(f, 1.4), a + 2.4 + i * .09, .06) for i, f in enumerate((523, 659, 784))]; continue
    if k == "end": [G(key(), a + .2 + i * .06, .08) for i in range(10)]; G(pik(), a + 1.3, .22); [G(bong(f, 1.2), a + 1.35 + i * .13, .07) for i, f in enumerate((523, 659, 784, 1046))]; continue
    G(whoosh(.5, 260, 1900), a - .15, .11); every(a + .15, a + .95, .07, key, .07); G(zap(.35), a + 1.15, .03); G(pik(), a + 1.55, .22)
# пролог
G(pik(), A("A01") + .02, .34); [G(pik(1850 + 60 * (i % 5)), W("A01", "тысячи", 2) + i * .16, .05) for i in range(6)]; [G(pik(1700 + 97 * (i * 7 % 9)), W("A02", "десяти", 3) - .3 + i * .11, .035) for i in range(16)]
G(scratch(.9), W("A03", "линий", 2.0), .06); G(wavesea(1.6), W("A03", "линий", 2.0) - .3, .05); G(crack(), W("A03", "жгла", 3.4), .04); G(hiss(.55), W("A03", "бумагу", 3.8), .026); G(pop(), W("A03", "жвачки", 5.6) - .05, .16)
# магазин
for w, d in (("кефир", .4), ("хлеб", 1), ("жвачка", 1.8)): G(pik(), W("B01", w, d) + .30, .13)
G(beep(660, .1), A("B03") - .18, .05); G(thud(.15), A("B04") + .3, .10); G(thud(.15), W("B04", "положила", 1.2), .10); G(scratch(.8), W("B06", "пляж", 1), .03); G(slide_whistle(.4, 500, 900), Ee("B07") - .1, .04); G(relay(), A("B08") + .1, .1); G(zap(.8), W("B08", "не", .6), .06)
G(err(), A("B09") - .35, .06); G(whoosh(1.4, 200, 2600), W("B09", "прошлое", 4.4) - .4, .14); G(slide_whistle(1.4, 900, 160), W("B09", "прошлое", 4.4), .06); [G(pik(2200 - 130 * i), W("B09", "прошлое", 4.4) + .2 + i * .13, .06) for i in range(9)]
# 1. 1948
every(A("C01") + .3, Ee("C01") - .3, .21, key, .06); G(register(), W("C01", "вручную", 5), .10); every(A("C02") + 1.2, Ee("C02"), .3, lambda: knock(1300), .05); G(slide_whistle(.45, 700, 280), W("C03", "сбилась", 3) + .1, .05); G(sfx.creak(.6), A("C04") + .1, .05); G(knock(500), A("C04") + .35, .12)
G(thud(.4), W("C05", "отказали", .6), .14); G(step(), A("C06") - .1, .1); G(ding(1318, .8), W("C06", "идея", .8), .06); G(shutter(), W("C08", "силвер", .6), .14); G(shutter(), W("C08", "вудленд", 1.6), .14); G(relay(), W("C09", "лампой", 3.4) - .3, .2); G(shimmer(1.4), W("C09", "светились", 2.4), .09); G(shimmer(1.2), A("C10") + .1, .08); G(slide_whistle(.6, 600, 260), Ee("C11") - .1, .04); G(coins(8, .8), W("C12", "дорого", 1.8), .06)
# 2. пляж
[G(step(), A("D01") + .1 + i * .3, .09) for i in range(5)]; G(train_(1.6), W("D01", "уехал", 1.6) - .1, .05); G(wavesea(2.4), W("D01", "дедушке", 3), .06); [G(tone(.09 if s else .27, 720, 720, 9), W("D03", "азбуку", 4.4) + q, .06) for s, q in ((1, 0), (0, .16), (1, .52), (1, .68))]
G(tone(.12, 720, 720, 9), W("D04", "короткий", 1.6), .09); G(tone(.6, 720, 720, 9), W("D04", "длинный", 3) - .02, .09); [G(knock(420), W("D05", "точки", 2.4) - .1 + i * .35, .12) for i in range(2)]; [G(scratch(.3), W("D05", "тире", 3.6) - .1 + i * .35, .07) for i in range(2)]; G(scratch(1.9), W("D05", "потянул", 5), .14)
G(relay(), A("D06"), .12); G(shimmer(1.3), W("D06", "точка", 1.6) - .1, .07); G(ding(1760, .7), W("D06", "толстой", 4.6), .08); [G(relay(), A("D08") + .1 + i * .25, .08) for i in range(5)]; G(page(), W("D09", "кроссворд", 1.4) - .1, .12); G(scratch(2.4), W("D10", "провёл", 1), .12); G(bong(523, 1.2), W("D10", "мишень", 5), .10); [G(sfx.blip(500 + 60 * i), A("D11") + .3 + i * .09, .05) for i in range(8)]; G(pop(), W("D12", "круглым", 1.8) - .1, .14); G(wavesea(3.4), W("D13", "смыла", 4) - .6, .26)
# 3. лампа
every(A("E01") + .25, Ee("E01"), .39, lambda: knock(700), .06); G(relay(), A("E03") - .1, .16); G(whoosh(.5, 300, 1500), W("E03", "письменный", 3) - .5, .05); G(relay(), W("E04", "лампа", .7), .22); [G(pop(), W("E04", "как", 3) + i * .09, .06) for i in range(8)]; G(tone(2.2, 120, 120, 99), A("E04"), .02); G(relay(), W("E05", "свет", .9), .18); [G(beep(700 + 260 * (i % 3), .05), W("E05", "читает", 2) + i * .09, .035) for i in range(18)]; G(shimmer(1.2), W("E05", "читает", 2), .07)
G(hiss(1.4), A("E06") + .2, .05); [G(crack(), A("E07") + .1 + i * .33, .07) for i in range(5)]; G(hiss(1.4), A("E07") + .1, .07); G(gasp(.4), A("E08") - .15, .05); G(ding(1046, .8), W("E09", "работала", 1), .06); G(page(), W("E09", "в", 2) - .05, .2); every(A("E10") + .1, W("E10", "и", 2.6), .16, relay, .05); G(zap(.7), W("E10", "лазеров", 4) - .3, .06); every(W("E10", "двадцать", 7) - .2, W("E10", "двадцать", 7) + .9, .055, click, .07)
G(whoosh(.8, 300, 1700), A("E11") + .4, .09); G(coins(16, 1.0), W("E11", "пятнадцать", 1.8), .12); G(slide_whistle(.7, 520, 220), Ee("E14") - .2, .05)
# 4. вагоны
[G(pop(), A("F01") + .1 + i * .15, .07) for i in range(3)]; G(train_(3.4), W("F01", "вагоны", 2.6) - .5, .16); G(train_(3), A("F02"), .05); [G(sfx.blip(f), W("F02", w, d) - .06, .08) for w, d, f in (("красные", .8, 500), ("белые", 1.4, 600), ("синие", 2, 720))]; G(train_(Ee("F03") - S("F03") + .3), A("F03"), .10); [G(pik(1500 + 200 * i, .08), W("F03", w, d), .08) for i, (w, d) in enumerate((("кто", 3), ("чей", 4)))]
every(W("F04", "девяносто", 1.6) - .1, W("F04", "девяносто", 1.6) + 1.1, .05, click, .06); [G(squish(), W("F06", "грязь", 1.8) + .05 + i * .1, .10) for i in range(6)]; G(train_(2.2), A("F06"), .06); G(err(), W("F07", "грязь", 1), .06); G(err(), W("F07", "тоже", 3), .06); [G(ding(1200 + 90 * i, .3), W("F08", "неправильно", 2.6) - .9 + i * .1, .05) for i in range(4)]; G(buzzer(.35), W("F08", "неправильно", 2.6), .07); [G(scratch(.24), A("F09") + .1 + i * .3, .035) for i in range(6)]
G(sfx.creak(1.0), A("F10") + .5, .06); G(AMB("wind", 2.4), A("F10"), .05); G(whoosh(.9, 300, 2600), W("F10", "а", 2.6), .10); [G(knock(1500), W("F10", "магазин", 4) - .2 + i * .05, .05) for i in range(8)]
# 5. круг против полосок
every(A("G01") + .2, A("G01") + 1.6, .08, click, .07); G(zap(1.1), W("G01", "лазеры", 2.6) - .1, .07); G(slide_whistle(.9, 700, 300), W("G01", "компьютеры", 4) + .4, .04); G(pik(1600), A("G02") + 2.3, .10); G(zap(.8), W("G02", "круглый", 4), .06); G(pop(), A("G03") + .05, .14); every(A("G04") + .1, W("G04", "размазывалась", 2.4) - .2, .49, lambda: thud(.12), .10); G(squish(), W("G04", "размазывалась", 2.4), .2); G(slide_whistle(.6, 380, 180), W("G04", "размазывалась", 2.4) + .1, .05)
G(err(), W("G05", "нет", 1.6) - .05, .05); G(meow(), W("G05", "кот", 3) + .45, .11); G(slide_whistle(.9, 600, 160), W("G06", "машина", 1.6), .05); G(page(), W("G07", "лореру", 1), .12); G(buzzer(.25), W("G08", "годится", .7), .035); G(ding(1318, .7), W("G08", "по", 2.4), .05); G(gasp(.4), A("G09") - .12, .05); G(whoosh(.9, 400, 1500), A("G10") + .1, .05); G(slide_whistle(1.4, 260, 620), W("G10", "поползёт", 2), .05); G(ding(1568, .8), W("G10", "длиннее", 4.4) + .15, .09); G(shimmer(1.0), A("G11") + .05, .06)
[G(step(), W("G12", "джо", 2.4) - .3 + i * .21, .09) for i in range(5)]; [G(bong(f, 1.3), W("G12", "джо", 2.4) + .1 + i * .08, .05) for i, f in enumerate((523, 659, 784))]; G(wavesea(1.6), W("G12", "пляжа", 4.4) - .3, .08); G(bong(392, 1.2), W("G13", "всех", 3) + .1, .08)
# 6. как это работает
G(pop(), W("H01", "любую", .5) - .08, .14); G(zap(1.0), A("H02") + .1, .04); G(tone(.35, 300, 140, 5), W("H02", "чёрное", 1.6), .06); G(tone(.35, 500, 1100, 5), W("H02", "белое", 3), .06); [G(tone(.12, f, f, 9), W("H03", w, d), .06) for w, d, f in (("темно", 1.2, 260), ("светло", 1.8, 900))]; [G(sfx.blip(420 + 45 * i), W("H03", "измеряет", 3) - .1 + i * .1, .05) for i in range(12)]; G(pop(), W("H04", "узор", 2) - .15, .12)
[G(knock(500 + 160 * i), W("H05", "чёрные", .8) - .06 + i * .18, .10) for i in range(2)]; [G(knock(1100 + 160 * i), W("H05", "белые", 1.8) - .06 + i * .18, .10) for i in range(2)]; G(ding(1568, .7), W("H05", "одна", 2.8), .09); G(slide_whistle(.4, 500, 900), Ee("H06") - .1, .04); [G(beep(900 + 200 * (i % 4), .04), W("H07", "сколько", 3) + .2 + i * .1, .03) for i in range(8)]; G(register(), W("H07", "сколько", 3) + 1.0, .09)
G(police(.5), W("H08", "сторож", 1.2) + .1, .025); G(step(), W("H08", "сторож", 1.2) - .05, .16); every(W("H08", "проверяет", 2.4), Ee("H08"), .11, click, .06); G(knock(400), A("H09") + .5, .12)
for i, (w, d) in enumerate((("первую", 4), ("третью", 4.6), ("пятую", 5.2))): G(bong(523 * 2 ** (i / 6), .5), W("H09", w, d) - .05, .08)
[G(bong(523 * 2 ** ((3 + i) / 6), .5), W("H09", "пятую", 5.2) + .35 + i * .22, .06) for i in range(3)]; [G(knock(700 + 90 * i), W("H10", "пропустили", .8) - .1 + i * .1, .08) for i in range(6)]; G(ding(1318, .6), W("H10", "умножьте", 2.6), .07); [G(pop(), A("H11") + .2 + i * .35, .12) for i in range(2)]; G(pop(), W("H11", "прибавьте", 1.4), .14); [G(bong(f, 1.6), W("H11", "ноль", 4) - .05 + i * .07, .08) for i, f in enumerate((523, 659, 784, 1046))]
G(shimmer(1.2), W("H12", "сошлось", .8), .08); G(pik(), W("H12", "гречку", 2.8) + .55, .16); G(err(), W("H13", "касса", 3.6) + 1.0, .09)
# 7. первый пик
G(bong(392, 1.8), W("I01", "восемь", 2), .12); [G(relay(), A("I01") + .3 + i * .5, .05) for i in range(5)]; G(shutter(), W("I02", "шэрон", 1), .12); G(shutter(), W("I02", "клайд", 4), .12); G(sfx.creak(.4), A("I03") + .1, .05); G(page(), W("I03", "из", .8), .10); G(shimmer(1.4), W("I03", "большую", 2), .12); G(gasp(.4), A("I04") - .15, .05)
every(A("I06") + .1, PIK - .5, .72, heart_, .30); G(whoosh(1.2, 160, 900), PIK - 1.2, .06)
G(pik(2050, .26), PIK, .95); G(pik(2050, .2), PIK + .30, .22); G(pik(2050, .2), PIK + .60, .07); G(boom(1.2), PIK, .10); G(shimmer(1.6), PIK + .25, .10)
G(register(), A("I07") + .15, .13); every(A("I07") + .1, A("I07") + .8, .07, key, .05); [G(bong(f, 1.3), A("I08") + .05 + i * .07, .09) for i, f in enumerate((523, 659, 784, 1046))]; G(AMB("crowd", 1.6), A("I08"), .06); G(pik(), W("I09", "пик", 3) - .02, .20)
# 8. «это провал!»
G(slide_whistle(.5, 700, 240), W("J01", "нет", 2.2) - .1, .06); G(thud(.3), W("J01", "нет", 2.2), .16); G(AMB("crowd", Ee("J02") - S("J02")), A("J02"), .07); every(A("J02") + .1, Ee("J02"), .52, step, .10); every(A("J03") + .1, Ee("J03"), .5, step, .08); G(slide_whistle(.7, 300, 900), W("J04", "тысячу", .5), .05); G(slide_whistle(.4, 700, 200), W("J04", "пятьдесят", 3.4) - .1, .05); G(knock(500), W("J04", "пятьдесят", 3.4) + .2, .14); G(page(), A("J05") + .15, .2)
[G(pik(1500 + 90 * i, .07), W("J06", "везде", 2.2) + i * .05, .06) for i in range(15)]; G(pop(), W("J07", "первым", .8), .12); G(buzzer(.3), W("J08", "миф", 1), .05); G(slide_whistle(.9, 460, 200), Ee("J09") - .2, .05)
# 9. квадратный внук
[G(pik(1900, .08), W("K01", "десять", 2) - .2 + i / 5.2, .12) for i in range(10)]; G(pop(), W("K02", "искал", 1.8) - .05, .12); [G(knock(1500), W("K03", "обеденный", 3) + .1 + i * .33, .12) for i in range(3)]; [G(knock(1400 + 130 * i), A("K04") + .2 + i * .28, .10) for i in range(5)]; G(shimmer(1.6), W("K05", "код", 1) - .3, .12); G(ding(1760, .8), W("K05", "код", 1) + .4, .08); every(W("K06", "семь", 3) - .1, W("K06", "семь", 3) + .7, .045, click, .07)
[G(pop(), A("K07") + .3 + i * .22, .07) for i in range(3)]; G(sfx.blip(700), W("K08", "код", 1.8), .08); G(ding(1568, .6), W("K08", "верх", 3) + .35, .08); G(shimmer(1.0), W("K09", "дед", 2), .06); G(buzz(2.2), A("K10") + .1, .035); G(buzz(1.6), W("K10", "далеко", 4), .035)
# 10. финал
[G(pik(1500 + 110 * (i * 5 % 7), .07), W("L01", "видел", 2.6) + i * .09, .05) for i in range(12)]; G(zap(.8), A("L04") + .1, .022); G(beep(660, .1), A("L04") - .15, .05); G(err(), W("L04", "найдена", 3.4), .04); G(shimmer(1.8), W("L06", "бесценно", 1.2), .11); [G(bong(f, 1.8), W("L06", "бесценно", 1.2) + .1 + i * .1, .07) for i, f in enumerate((523, 659, 784, 1046))]
G(pik(), W("L07", "пикнет", 2) - .05, .24); G(wavesea(3.6), W("L07", "смыла", 6) - .5, .24); G(pop(), A("L08") + .1, .10); G(step(), W("L08", "цифру", 3.6), .14); [G(bong(f, 1.4), W("L08", "сошлось", 5) + i * .07, .07) for i, f in enumerate((523, 659, 784, 1046))]
finish(m)
