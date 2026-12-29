"""python3 rybalka3d/loc.py ru|uk — робить копію мультика іншою мовою в ../rybalka_ru або ../rybalka_uk (scene.html, world.js, sea.js, mix.py). Кожна заміна має знайтися, інакше помилка."""
import json, re, sys
from pathlib import Path
P = Path(__file__).resolve().parent; L = sys.argv[1]; O = P.parent / f"rybalka_{L}"; O.mkdir(exist_ok=True)
RU = {"scene": {"ЩЕ ТЕМНО, БЛЯ": "ТЕМНОТИЩА!", "БЛИСЬ!": "ДЗЫНЬ!", "2 СНАРЯДИ": "2 СНАРЯДА", "ДІД ПЕТРОВИЧ": "ДЕД ПЕТРОВИЧ", "ЇДЕМО!": "ЕДЕМ!", "СНАРЯДІВ:": "СНАРЯДЫ:", "ПРИЇХАЛИ!": "ПРИЕХАЛИ!", "ЗАКИНУТО: 0 РАЗІВ": "ЗАБРОШЕНО: 0 РАЗ", "ЇБАНЕМ?": "БАХНЕМ?", "СИНІ!": "СИНИЕ!", "ТВЕРЕЗИЙ: Я ЗА КЕРМОМ": "ТРЕЗВЫЙ: Я ЗА РУЛЁМ",
  "КЛЮЄ!": "КЛЮЁТ!", "КЛЮЄ?": "КЛЮЁТ?", "ДІДУ МАЛО!": "ДЕДУ МАЛО!", "ГУП!": "БУХ!", "БЛЯ-Я-Я!": "МАМА-А!", "ШУБОВСЬ!": "ПЛЮХ!", "ОБТІКАЄ!": "ОБТЕКАЕТ!", "Е-Е-ЕХ!": "Э-Э-ЭХ!", "КУКУРУДЗЯНЕ ПОЛЕ": "КУКУРУЗНОЕ ПОЛЕ", "ПЕРЕКЛАД: НЕ САМ": "ПЕРЕВОД: НЕ САМ", "ДОДОМУ": "ДОМОЙ", "ПЕТРОВИЧУ,": "ПЕТРОВИЧ,", "ЦЕ ТОБІ!": "ЭТО ТЕБЕ!",
  "ВІТАЛІК": "ВИТАЛИК", "ДІД": "ДЕД", "НА РИБАЛЦІ": "НА РЫБАЛКЕ", "РИБИ: 0. ПРИГОД: 100": "РЫБЫ: 0. СМЕХА: 100", "ДІЄЇҐ": "ДЁЫЭЪЩ"}, "world": {"НА РИБУ": "НА РЫБУ", "НЕЦЬ": "ШКА"},
 "words": {"fish": "рыбалку", "dark": "темно", "out": "выходит", "bald": "лысый", "shp": "скворечник", "pz": "глазам", "two": "два", "gas": "заправку", "took": "взял", "more": "ещё", "rods": "удочки", "nez": "закидывал", "say": "говорит", "yb": "бахнем", "one": "раз", "tw": "два", "blue": "синие", "only": "один", "cat": "ловлю", "want": "захотел", "go": "пошли", "ck": "чекушку", "hit": "хлопнул", "hot": "напекло", "kyu": "кювет", "trip": "споткнулся",
  "fell": "упал", "lie": "лежит", "bal": "лысине", "flow": "обтекает", "who": "кто", "pull": "вытаскиваю", "corn": "кукурузное", "sam": "сам", "vyl": "вылез", "f2": "упал", "kk": "кукурузу", "day": "день", "slept": "пролежал", "home": "домой", "kl": "клюёт", "no": "ловил"}}
UK = {"scene": {"ЩЕ ТЕМНО, БЛЯ": "ХОЧ ОКО ВИКОЛИ", "ЇБАНЕМ?": "БАХНЕМО?", "БЛЯ-Я-Я!": "О-О-ОЙ!"}, "world": {}, "words": {"pz": "блищить", "yb": "бахнемо", "only": "один", "hit": "хильнув", "corn": "кукурудза", "slept": "лежав"}}
UK["pre"] = {"r06": 1.35, "r08": .95}
C = {"ru": RU, "uk": UK}[L]; NOTE = "// Згенеровано rybalka3d/loc.py — правити rybalka3d, потім перезапустити.\n"
for f, k in (("scene.html", "scene"), ("world.js", "world")):
    s = (P / f).read_text()
    for a, b in C[k].items():
        assert f"'{a}'" in s, (f, a); s = s.replace(f"'{a}'", f"'{b}'")
    if k == "scene":
        W0 = dict(re.findall(r"(\w+): A\(/([^/]+)/", s)); assert len(W0) > 40
        for n, w in C["words"].items(): assert f"{n}: A(/{W0[n]}/" in s, n; s = s.replace(f"{n}: A(/{W0[n]}/", f"{n}: A(/{w}/")
        if L == "ru": s = re.sub(r"(?m)//.*[іїєґ].*$", "//", s) if False else s; left = [q for q in re.findall(r"'([^'\n]{1,40})'", s) if re.search("[ІЇЄҐіїєґ]", q)]; assert L != "ru" or not left, left
        s = re.sub(r"(comic\('НА РЫБАЛКЕ', 540, \d+, )(\d+)", lambda q: q.group(1) + str(round(int(q.group(2)) * .9)), s)  # довший напис — менший кегль
        for i, d in C.get("pre", {}).items():  # кадр починається за d секунд до першого слова (коли текст коротший за дію)
            q = f"  {i}(t) {{ const q = T(), a = S('{i}')"; assert q in s, i; s = s.replace(q, q + f" - {d}")
        if C.get("pre"): q = "ST = id => id === 'r01' ? 0 : S(id) - .15"; assert q in s; s = s.replace(q, q + f" - ({json.dumps(C['pre'])}[id] || 0)")
        s = re.sub(r"(comic\('БАХНЕМО\?', 540, \d+, )(\d+)", lambda q: q.group(1) + str(round(int(q.group(2)) * .84)), s)
        s = s.replace("<!doctype html>", "<!doctype html><!-- Згенеровано rybalka3d/loc.py -->", 1)
    (O / f).write_text(s if k == "scene" else NOTE + s)
(O / "sea.js").write_text((P / "sea.js").read_text())
m = (P / "mix.py").read_text(); key = {}
for l in (P / "scene.html").read_text().splitlines():
    if l.startswith("let TM"): key = {(i, w): n for n, w, i in re.findall(r"(\w+): A\(/([^/]+)/, '(r\d\d)'", l)}
miss = []
def sub(t):
    i, w = t.group(1), t.group(2); n = key.get((i, w)); new = C["words"].get(n) if n else None
    if new is None and L == "ru" and re.search("[а-яі]", w): miss.append((i, w)); return t.group(0)
    return t.group(0) if new is None else f'W("{i}", "{new}")'
if C.get("pre"): q = "from mixkit import *  # noqa: F401,F403"; assert q in m; m = m.replace(q, q + f"\nPRE = {C['pre']}; S0 = S; S = lambda i: S0(i) - PRE.get(i, 0)  # noqa: E731")
m = re.sub(r'W\("(r\d\d)", "([^"]+)"\)', sub, m); (O / "mix.py").write_text(m); (O / "render_all.sh").write_text((P / "render_all.sh").read_text()); print("готово", O.name, "без пари:", miss)
