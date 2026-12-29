"""Звук лонга «Музей самых дорогих ошибок»: голоса + PD-записи + синтезированные эффекты.  python3 mix.py [VIDEO.mp4 OUT.mp4] → build/mix.wav"""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "engine"))
from mixkit import *  # noqa: F401,F403
c = {k: q["s"] for k, q in CARD.items()}; ce = {k: q["e"] for k, q in CARD.items()}
m = bed([(0, c["title"], "mountain_king", 0), (c["title"], c["1"], "entertainer", 0), (c["1"], c["2"], "maple", 0), (c["2"], c["3"], "washington_post", 0), (c["3"], S("c36"), "morning", 0), (S("c36"), c["4"], "gymnopedie", 6),
         (c["4"], c["5"], "washington_post", 40), (c["5"], S("c57"), "mountain_king", 4), (S("c57"), c["6"], "maple", 30), (c["6"], c["7"], "entertainer", 40), (c["7"], c["8"], "morning", 60), (c["8"], c["9"], "mountain_king", 0),
         (c["9"], c["end"], "gymnopedie", 30), (c["end"], S("d06"), "morning", 0), (S("d06"), S("d09"), "mountain_king", 60), (S("d09"), DUR, "entertainer", 0)],
        open_=[(q["s"], q["e"] - .3) for q in CARD.values()] + [(Ee("d12") + .1, DUR)])
ambience({"mus": [("hum", .03)], "city": [("crowd", .025)], "rhine": [("river", .06), ("birds", .012)], "harbor": [("sea", .09)], "deep": [("bubbles", .05)], "padL": [("wind", .04)], "sky": [("wind", .05)], "lakeX": [("river", .04), ("birds", .01)], "gare": [("crowd", .035)],
          "space": [("hum", .05)], "control": [("comp", .03)], "dump": [("wind", .06)], "room": [("hum", .03)], "garage": [("comp", .012)], "lab": [("bubbles", .03)], "pool": [("birds", .02), ("river", .03)], "palace": [("crowd", .012)]})
last = -9
for e in X["events"]:
    t, ty, k = e["t"], e["type"], str(e["key"])
    if ty == "price": G(ding(2093, .8), t, .22); G(clang(.35), t + .02, .1); G(coins(9, .7), t + .08, .16); [G(click(), t + .1 + i * .05, .14) for i in range(14)]  # касса: счётчик ущерба
    elif ty == "stamp": G(thud(.5), t + .1, .45)
    elif ty == "board":
        if t - last > .15: G(pop(), t + .04, .2); G(whoosh(.25, 500, 2500), t - .05, .07); last = t
    elif ty == "speech": G(pop(), t + .03, .18)
    elif ty == "comic":
        if k.startswith("БА-БАХ"): G(boom(1.8), t, .5)
        elif k.startswith("БУМ"): G(boom(1.1), t, .4)
        elif k.startswith("ПШШШ"): G(hiss(1.6), t, .12)
        elif k.startswith("ХЛЮП"): G(gulp(), t, .3)
        elif k.startswith("КХРРР"): G(saw(.5), t, .22); G(clang(.5), t + .1, .12)
        elif k.startswith("ДЗЫНЬ"): G(ding(1760, .9), t, .25)
        elif k.startswith("ГАВ"): G(beep(420, .12), t, .1); G(beep(980, .14), t + .3, .08); G(beep(1300, .1), t + .48, .07)
        elif k.startswith("КЛИК"): G(relay(), t, .5)
        elif k.startswith("НАОБОРОТ"): G(slide_whistle(.7, 700, 250), t, .1)
        else: G(pop(), t, .15)
    elif ty == "cross": G(buzzer(.25), t, .1)
    elif ty == "check": G(ding(1568, .6), t, .15)
# карточки залов
for k, q in CARD.items():
    a = q["s"]
    if k in "123456789": G(whoosh(.5, 200, 1400), a - .15, .16); G(relay(), a + .15, .4); G(thud(.5), a + .35, .3); G(ding(1046, 1.1), a + .7, .16); G(ding(1568, 1.1), a + .86, .12)
    elif k == "title": [G(pop(), a + .2 + i * .09, .14) for i in range(9)]; G(thud(.6), a + .4, .35); G(shimmer(1.4), a + .8, .15)
    else: G(shimmer(1.6), a + .2, .18); G(ding(1318, 1.2), a + .5, .14); G(ding(1760, 1.2), a + .7, .12)
R = lambda i, a, b, st, f, v: every(a, b, st, f, v)
# вступление
G(rocketS(1.2), W("a01", "чёрточки"), .16); G(gulp(), W("a01", "исчезло"), .15); G(page(), W("a01", "продал"), .15); G(coins(20, 1.6), W("a02", "стоить"), .14); G(shimmer(1.2), W("a03", "настоящие"), .1); G(creak(1.0), W("a03", "собрали"), .12)
every(S("b01") + .4, W("b01", "охранник") - .2, .42, step, .11); G(clang(.3), W("b01", "первая"), .05); G(thud(.3), W("b04", "красную"), .15); G(squish(.4), W("b05", "мытому"), .18); [G(relay(), W("b06", "девять") + i * .12, .16) for i in range(9)]
# 1. небоскрёб
every(W("c11", "строят"), Ee("c11"), .3, lambda: knock(1200), .1); G(shimmer(1.0), W("c12", "собирает"), .1); G(hiss(1.4), W("c12", "огромная"), .06); G(shutter(), S("c13") + .3, .2); G(fade(hiss(1.8), .3, .8), W("c13", "зеркало"), .07); G(squish(.6), W("c13", "расплавились"), .2)
[G(shutter(), W("c15", "журналисты") + i * .33, .22) for i in range(3)]; G(crack(), W("c15", "яичницу") - .1, .16); G(coins(8, .7), W("c17", "фунтов"), .12); every(W("c17", "закрыли"), W("c17", "козырьками") + .3, .24, lambda: knock(700), .12); G(splash(.7), W("c18", "бассейна"), .15)
# 2. мост
every(S("c21") + .5, Ee("c21"), .36, lambda: knock(620), .1); G(splash(.6), W("c22", "северное"), .08); G(splash(.6), W("c22", "средиземное"), .08); G(click(), W("c23", "двадцать"), .3); G(page(), W("c23", "внесли"), .15); G(slide_whistle(.6, 700, 300), W("c24", "перепутали"), .08)
G(creak(.9), W("c26", "вдвое"), .14); G(clang(.7), W("c26", "сошлись"), .14); G(fade(motor(2.0, 60), .3, .4), W("c28", "опускать") - .5, .07); G(slide_whistle(.7, 900, 200), W("c29", "ой"), .12); G(splash(1.0), Ee("c29") + .1, .3)
# 3. корабль
G(fade(AMB("crowd", 1.6), .3, .6), W("c31", "король"), .04); [G(thud(.35), W("c31", "пушек") + i * .16, .2) for i in range(4)]; every(W("c32", "бегали"), Ee("c32") + .2, .17, step, .13); [G(creak(.8), S("c33") + .2 + i * 1.1, .12) for i in range(3)]
G(whoosh(1.4, 200, 900), W("c36", "ветер"), .16); G(creak(1.0), W("c36", "накренился"), .16); G(splash(1.4), W("c36", "хлынула"), .24); G(gulp(), W("c36", "дну"), .22); G(page(), S("c37") + .3, .14); G(whoosh(1.2, 150, 700), W("c38", "подняли"), .12); G(splash(.9), W("c38", "подняли") + .5, .14)
every(W("c3a", "миллиона") - .4, Ee("c3a"), .16, step, .08)
# 4. чёрточка
G(fade(rocketS(3.2), .5, 1), W("c41", "запускает"), .14); every(W("c42", "формулу"), W("c42", "вручную"), .19, lambda: bp(noise(.09), 2500, 7000) * np.sin(np.pi * T(.09) / .09), .08); G(slide_whistle(.5, 900, 500), W("c42", "потеряли"), .07); G(squish(.35), W("c4a", "протирала"), .16)
G(beep(500, .2), W("c43", "неправильно"), .1); G(beep(420, .2), W("c43", "неправильно") + .3, .1); G(fade(rocketS(3.4), .4, .4), W("c44", "ракета"), .12); G(noise(.5) * .5, W("c44", "антенна"), .03); G(ding(1760, 1), W("c47", "получилось"), .12); G(fade(rocketS(2.2), .4, .9), W("c47", "полетел"), .1)
# 5. озеро
G(fade(motor(Ee("c52") - S("c51"), 55), .6, .5), S("c51"), .035); G(crack(), W("c52", "дырку"), .22); G(splash(.6), W("c52", "тарелку"), .1); G(fade(AMB("river", 5.5), .8, 1), S("c54"), .1); G(gulp(), W("c54", "ванны"), .28); G(tone(1.6, 90, 45, 1.2), W("c55", "глотает"), .2)
[G(gulp(), W("c55", "одиннадцать") + i * .17, .14) for i in range(8)]; G(crack(), W("c55", "деревья"), .18); G(boom(1.2), W("c55", "берега"), .26); G(fade(AMB("river", 4.5), .5, 1.2), W("c56", "водопад") - .6, .12); G(shimmer(1.2), W("c57", "спаслись"), .12); [G(pop(), W("c59", "девять") + i * .13, .16) for i in range(9)]
# 6. поезда
G(fade(train_(3.6), .4, .8), W("c61", "заказывает"), .12); G(page(), S("c62") + .3, .14); [G(click(), W("c62", "узнали") + i * .22, .25) for i in range(4)]; G(creak(.8), W("c63", "пролезал") - .3, .16); G(whoosh(.8, 900, 300), W("c64", "выдохнуть"), .1); G(gulp(), W("c65", "есть"), .18)
every(W("c66", "подпиливать"), Ee("c66") + .2, .36, lambda: saw(.34), .085); G(coins(12, .8), W("c67", "пятьдесят"), .13)
# 7. Марс
G(fade(rocketS(3.4), .6, 1.2), S("c71") + .2, .07); [G(beep(880, .1), S("c72") + .4 + i * 1.1, .05) for i in range(4)]; G(ding(1318, .5), W("c73", "почти"), .1); [G(beep(620, .16), W("c75", "странно") + i * .24, .07) for i in range(3)]; G(tone(2.4, 700, 90, 1.6), W("c76", "ниже"), .08); G(noise(.9), W("c76", "навсегда"), .035)
# 8. диск
G(fade(AMB("comp", 3.2), .3, .5), S("c81") + .4, .05); G(coins(14, 1.1), W("c81", "биткоинов"), .12); G(thud(.4), W("c82", "диск"), .22); G(fade(motor(2.2, 62), .4, .8), W("c82", "уехал") - .2, .08); [G(coin(), W("c84", "подорожал") + i * .1, .16) for i in range(10)]; G(whoosh(.4, 400, 1800), W("c85", "лопата"), .16); G(clang(.6), W("c85", "лопата") + .3, .14)
every(W("c8a", "искусственный"), W("c8a", "охранять") - .2, .12, lambda: beep(700 + 900 * rng.random(), .05), .03); [G(knock(900), W("c86", "отказал") - .1 + i * .28, .24) for i in range(2)]; G(whoosh(1.6, 200, 800), W("c87", "лежит"), .1)
# 9. доля
every(W("c91", "открывают"), W("c91", "фирму") + .2, .14, click, .16); G(page(), W("c92", "третьего"), .12); G(page(), W("c93", "отдал"), .18); [G(page(), W("c93", "восемьсот") + i * .1, .12) for i in range(8)]; G(slide_whistle(1.3, 300, 1500), W("c95", "четырёхсот") - .3, .06); G(coins(24, 1.8), W("c95", "четырёхсот"), .15); G(boo(), W("c96", "сколько") + .4, .06)
G(AMB("birds", 2.6), W("c97", "жалеет"), .03); G(page(), W("c9a", "договора"), .16); [G(knock(700), W("c9a", "перепродали") + .1 + i * .3, .24) for i in range(2)]; G(coins(12, .9), W("c9a", "миллиона"), .13)
# финал
G(creak(.9), W("d01", "есть"), .12); G(shimmer(1.5), W("d01", "полезные"), .13); G(pop(), W("d02", "плесень"), .2); G(shimmer(1.2), W("d02", "пенициллин"), .12); G(squish(.5), W("d03", "слабый"), .2); [G(page(), W("d03", "липкие") + i * .13, .14) for i in range(5)]
G(fade(AMB("hum", 3), .5, .5), S("d04") + .3, .1); G(squish(.6), W("d04", "растаял"), .2); G(gasp(), S("d07") - .1, .1); a = Ee("d07"); G(whoosh(1.2, 200, 2500), a - .1, .14); G(boom(1.6), a + .5, .5); [G(thud(.35), a + .7 + i * .13, .22) for i in range(6)]; G(coins(18, 1.2), a + .8, .16); G(clang(.9), a + 1.3, .14)
G(shutter(), S("d10") + .2, .3); G(shutter(), S("d10") + .65, .25); G(boo(1.8), W("d10", "знаменитость"), .05); G(shimmer(1.4), W("d11", "музее"), .12); G(ding(1046, 1), Ee("d12") + .1, .16); G(ding(1568, 1.1), Ee("d12") + .28, .14)
finish(m)
