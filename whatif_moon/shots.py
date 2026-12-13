"""Сценарий и раскадровка «Что если исчезнет Луна?» — единый источник.

python shots.py  →  build/shots.json, script_voiceover.txt, storyboard.md
Визуал: "img:<ключ>" — реальное фото (PD12M: Public Domain / CC0), "card" — заставка раздела,
или словарь инфографики {"kind": ...}. Каждый ключ фото используется один раз — фото не повторяются.
Здесь же поиск фото для шортса «Что если все люди одновременно прыгнут?» (ключи sh_*).
"""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TITLE = "Что если исчезнет Луна?"

MOON = r"\bmoon\b|lunar"
NOPPL = r"people|\bman\b|woman|person|crowd"
PD_QUERIES = {
    # --- длинный ролик
    "apollo_moon": {"all": [r"apollo|astronaut", r"moon|lunar surface|lunar module|lunar rover|flag"], "not": r"painting|drawing|toy|statue|museum|model|replica|mural|costume"},
    "laser_observatory": {"all": [r"laser", r"observatory|telescope|night sky|beam|moon|stars"], "not": r"painting|drawing|show|concert|party|disco|club|toy"},
    "full_moon": {"all": [r"full moon"], "not": r"painting|drawing|cake|lamp|logo|honeymoon|black and white"},
    "moonlit_landscape": {"all": [r"moonlight|moonlit|moon rising|moonrise|under the moon|light of the moon"], "not": NOPPL + r"|painting|drawing|lamp|logo"},
    "moon_surface": {"all": [MOON, r"surface|craters?|close-up|close up|terminator|highlands|maria"], "not": r"painting|drawing|map|model|toy|cake|lamp|honeymoon|astronaut"},
    "milky_way": {"all": [r"milky way|night sky filled with stars|starry sky|stars in the night sky"], "not": NOPPL + r"|painting|drawing|vest|fan|flag|telescope|tent|car"},
    "low_tide": {"all": [r"low tide|tidal flats?|mudflats?|ebb tide|boats? (on|in) the mud|stranded boats?"], "not": NOPPL + r"|painting|drawing|map"},
    "high_tide": {"all": [r"bay of fundy|hopewell rocks|flowerpot rocks|tidal bore|high tide"], "not": NOPPL + r"|painting|drawing|map"},
    "tide_pool": {"all": [r"tide ?pools?|rock ?pools?|starfish|sea stars?|sea anemones?|barnacles", r"rocks?|water|shore|beach|pool"], "not": NOPPL + r"|painting|drawing|aquarium|museum|specimen"},
    "coral": {"all": [r"coral reef|corals?|great barrier reef", r"underwater|reef|fish|colorful|sea|ocean"], "not": NOPPL + r"|painting|drawing|aquarium|jewelry|necklace|museum|specimen"},
    "dung_beetle": {"all": [r"dung beetle|scarab beetle|scarabaeus|beetle rolling"], "not": r"painting|drawing|jewelry|amulet|museum|specimen|pinned|egyptian|statue|sculpture"},
    "turtle_hatchling": {"all": [r"(baby|hatchling|young) (sea )?turtles?|turtle hatchlings?|hatchlings"], "not": r"painting|drawing|toy|statue|aquarium|tank|tortoise"},
    "owl": {"all": [r"\bowls?\b"], "not": r"painting|drawing|toy|statue|figurine|carving|sculpture|cage|zoo|stuffed|taxidermy|museum"},
    "earth_globe": {"all": [r"\bearth\b", r"from space|blue marble|globe|planet earth|from the moon|earthrise|full disk"], "not": r"map|model|painting|drawing|toy|earthquake|ball|plastic"},
    "moonrise_big": {"all": [r"(large|huge|big|giant|super) ?moon|supermoon|moon ?rise|rising moon"], "not": r"painting|drawing|lamp|cake|logo|honeymoon"},
    "moon_craters": {"all": [MOON, r"craters?|crater|impact|tycho|copernicus|far side"], "not": r"painting|drawing|map|model|toy|cake|lamp|astronaut"},
    "solar_eclipse": {"all": [r"solar eclipse|total eclipse|eclipse of the sun|corona|diamond ring|annular"], "not": r"painting|drawing|glasses|logo|people|crowd"},
    "ambulance_night": {"all": [r"ambulance|emergency room|hospital", r"night|lights|entrance|emergency|siren"], "not": r"painting|drawing|toy|model|museum|black and white"},
    "moon_half": {"all": [r"half moon|crescent moon|waxing|waning|quarter moon|gibbous|phases of the moon|moon phases"], "not": r"painting|drawing|lamp|logo|cake|jewelry|pendant|flag"},
    "far_side": {"all": [MOON, r"far side|from orbit|lunar orbiter|seen from|apollo|spacecraft"], "not": r"painting|drawing|map|model|toy|cake|lamp|astronaut on"},
    "apollo_flag": {"all": [r"apollo|astronaut", r"flag|footprint|boot|lunar module|lunar rover|lunar surface"], "not": r"painting|drawing|toy|statue|museum|model|replica|mural|costume|pin|patch|stamp"},
    "moon_over_sea": {"all": [MOON, r"over the (sea|ocean|water|lake)|reflection|reflected|above the (sea|ocean|water)|seascape"], "not": NOPPL + r"|painting|drawing|lamp|logo"},
    # --- шортс «Что если все люди одновременно прыгнут?»
    "sh_crowd": {"all": [r"crowd|large group of people|thousands of people|crowded", r"street|square|festival|stadium|concert|city"], "not": r"protest|banner|flag|black and white|old photo|sepia|painting|drawing|police|riot"},
    "sh_jump": {"all": [r"jumping|jump|leaping|mid-air|in the air", r"people|friends|group|man|woman|girl|boy|kids|children"], "not": r"painting|drawing|horse|dog|animal|parachute|ski|bike|skateboard|trampoline|pool|diving|water"},
    "sh_crowd_aerial": {"all": [r"aerial|from above|top view|bird's eye", r"crowd|people|square|beach|festival|street"], "not": r"painting|drawing|map|black and white|protest"},
    "sh_earth": {"all": [r"\bearth\b", r"from space|in space|from orbit|international space station|planet"], "not": r"map|globe|model|painting|drawing|earthquake|moon"},
    "sh_stadium": {"all": [r"stadium|arena", r"fans|crowd|spectators|supporters|full|packed|cheering"], "not": r"painting|drawing|empty|black and white|construction|aerial"},
    "sh_seismograph": {"all": [r"seismograph|seismometer|seismogram|seismic"], "not": r"painting|drawing|map|chart of the united states"},
    "sh_jump_sunset": {"all": [r"jump|jumping|leaping|silhouette", r"sunset|sunrise|sky|beach|silhouettes?"], "not": r"painting|drawing|horse|dog|ski|bike|parachute|plane"},
    "sh_kids_jump": {"all": [r"(children|kids|boys|girls)", r"jumping|jump|playing|running|leaping"], "not": r"painting|drawing|black and white|old photo|pool|water|trampoline"},
    "sh_moscow": {"all": [r"moscow|kremlin|red square", r"aerial|panorama|skyline|view|city"], "not": r"painting|drawing|map|black and white|old photo|postcard|people"},
}
PD_BAD = (r"painting|drawing|illustration|engraving|lithograph|sketch|diagram|poster|postcard|stamp|cartoon|"
          r"watercolor|etching|woodcut|print of|map of|logo|coin|toy|miniature|lego|figurine|artist's|rendering|concept art")
ASSETS = {k: k for k in PD_QUERIES}

KEYWORDS = ["луна", "лун", "прилив", "отлив", "аполлон", "лазер", "зеркал", "звёзд", "звезд", "корал", "черепах",
            "жук", "ось", "наклон", "затмен", "сутки", "полнолун", "солнц", "мор"]

SECTIONS = [
    ("hook", "", "mystery"),
    ("night", "ПЕРВАЯ НОЧЬ", "mystery"),
    ("tides", "ПРИЛИВЫ", "tense"),
    ("animals", "ЖИВОТНЫЕ", "mystery"),
    ("ages", "МИЛЛИОНЫ ЛЕТ", "epic"),
    ("leaving", "ЛУНА УХОДИТ", "epic"),
    ("myths", "МИФЫ О ЛУНЕ", "upbeat"),
]
S = {k: [] for k, _, _ in SECTIONS}


def add(sec, text, visual, onscreen="", **kw):
    S[sec].append({"text": text, "visual": visual, "onscreen": onscreen, **kw})


# ---------------------------------------------------------------- ХУК: зеркала «Аполлонов»
add("hook", "Июль тысяча девятьсот шестьдесят девятого года. Астронавты «Аполлона одиннадцать» оставляют на Луне не только флаг и следы, но и странную панель — сотню маленьких зеркальных призм.",
    "img:apollo_moon", "1969: ЗЕРКАЛА НА ЛУНЕ")
add("hook", "Всего на Луне побывали двенадцать человек, все — с шестьдесят девятого по семьдесят второй год. Они привезли на Землю триста восемьдесят два килограмма лунного грунта.",
    {"kind": "counter", "label": "ЛУННОГО ГРУНТА ПРИВЕЗЛИ «АПОЛЛОНЫ»", "from": 0, "to": 382, "suffix": " КГ", "note": "12 человек на Луне · 1969–1972"})
add("hook", "С тех пор учёные посылают к отражателям «Аполлонов» лазерные лучи и ловят отражённый свет. Дорога туда и обратно занимает около двух с половиной секунд.",
    "img:laser_observatory", "ЛАЗЕР К ЛУНЕ")
add("hook", "Так выяснили удивительную вещь: Луна каждый год уходит от Земли почти на четыре сантиметра — примерно с той же скоростью, с какой растут ногти.",
    {"kind": "counter", "label": "ЛУНА УХОДИТ ЗА ГОД", "from": 0, "to": 38, "prefix": "≈", "suffix": " ММ",
     "note": "лазерная локация · NASA / JPL"})
add("hook", "Медленно, но верно наш спутник удаляется. А что, если бы Луна исчезла сразу — прямо сегодня ночью?",
    "img:full_moon", "А ЕСЛИ СЕГОДНЯ?")
add("hook", "Разберём, что случится в первую ночь, с приливами, с животными и с самой Землёй через миллионы лет. А в конце проверим популярные мифы о Луне.",
    {"kind": "timeline", "title": "БЕЗ ЛУНЫ", "items": ["НОЧЬ", "ПРИЛИВЫ", "ЖИВОТНЫЕ", "МИЛЛИОНЫ ЛЕТ"]})
add("hook", "Сразу оговоримся: Луна не может просто взять и исчезнуть, это мысленный эксперимент. Но он отлично показывает, как много она для нас делает.",
    {"kind": "bigtext", "text": "МЫСЛЕННЫЙ ЭКСПЕРИМЕНТ", "sub": "Луна никуда не денется"})

# ---------------------------------------------------------------- ПЕРВАЯ НОЧЬ
add("night", "Первая ночь.", "card")
add("night", "Первое, что заметят люди, — темнота. Полная Луна освещает землю примерно в сто раз ярче, чем одни только звёзды.",
    "img:moonlit_landscape", "НОЧИ СТАНУТ ТЕМНЕЕ")
add("night", "Луна — второе по яркости светило на нашем небе после Солнца. Хотя сама она совсем не белая: её поверхность отражает всего около двенадцати процентов света — примерно как старый асфальт.",
    "img:moon_surface", "ОТРАЖАЕТ ≈ 12% СВЕТА")
add("night", "А лунный свет — это отражённый свет Солнца. От Луны до нас он летит чуть больше секунды.",
    {"kind": "bigtext", "text": "≈ 1,3 СЕКУНДЫ", "sub": "летит лунный свет до Земли"})
add("night", "Зато астрономы обрадуются: в полнолуние небо больше не будет засвечено, и звёзд станет видно больше.",
    "img:milky_way", "БОЛЬШЕ ЗВЁЗД")
add("night", "А ещё мы потеряли бы древний календарь. Слово «месяц» по-русски означает и Луну, и время от новолуния до новолуния — около двадцати девяти с половиной дней.",
    {"kind": "bigtext", "text": "МЕСЯЦ = ЛУНА", "sub": "от новолуния до новолуния ≈ 29,5 дня"})
add("night", "А вот для ночных путников и моряков прошлого Луна была главным фонарём. Без неё ночи каждый месяц были бы одинаково тёмными.",
    {"kind": "bigtext", "text": "НОЧНОЙ ФОНАРЬ", "sub": "погас бы навсегда"})

# ---------------------------------------------------------------- ПРИЛИВЫ
add("tides", "Приливы.", "card")
add("tides", "Дважды в сутки море наступает и отступает. Это делает в основном Луна: её притяжение слегка вытягивает океан.",
    "img:low_tide", "ПРИЛИВЫ — ОТ ЛУНЫ")
add("tides", "Моряки с древности знали, что приливы следуют за Луной, а объяснил это Исаак Ньютон в тысяча шестьсот восемьдесят седьмом году — законом всемирного тяготения.",
    {"kind": "bigtext", "text": "НЬЮТОН, 1687", "sub": "приливы объяснил закон всемирного тяготения"})
add("tides", "Солнце тоже создаёт приливы, но его приливная сила меньше половины лунной — около сорока шести процентов.",
    {"kind": "bars", "title": "ПРИЛИВНАЯ СИЛА", "unit": "%", "bars": [["Луна", 100], ["Солнце", 46]], "note": "NOAA"})
add("tides", "Без Луны останутся только солнечные приливы, примерно втрое слабее самых сильных приливов сегодня.",
    {"kind": "bigtext", "text": "ПРИЛИВЫ ВТРОЕ СЛАБЕЕ", "sub": "останутся только солнечные"})
add("tides", "В канадском заливе Фанди вода сейчас поднимается до шестнадцати метров — это самые высокие приливы в мире.",
    "img:high_tide", "ЗАЛИВ ФАНДИ: ДО 16 М")
add("tides", "Без Луны таких перепадов не будет, и пострадают жители приливной зоны — крабы, моллюски и морские звёзды, которые живут между отливом и приливом.",
    "img:tide_pool", "ПРИЛИВНАЯ ЗОНА")

# ---------------------------------------------------------------- ЖИВОТНЫЕ
add("tides", "А ещё приливы помогают перемешивать океан: по оценкам океанологов, они дают заметную часть энергии, которая поднимает холодную воду из глубин и разносит тепло.",
    {"kind": "bigtext", "text": "ОКЕАН ПЕРЕМЕШИВАЕТСЯ", "sub": "приливы помогают разносить тепло"})
add("animals", "Животные.", "card")
add("animals", "Многие животные сверяют жизнь с Луной. На Большом Барьерном рифе кораллы раз в год, через несколько ночей после полнолуния, почти одновременно выпускают миллиарды икринок.",
    "img:coral", "НЕРЕСТ ПО ЛУНЕ")
add("animals", "Без лунного календаря им было бы куда сложнее попасть в один и тот же момент.",
    {"kind": "bigtext", "text": "ЛУННЫЙ КАЛЕНДАРЬ", "sub": "по нему живут кораллы, рыбы и черви"})
add("animals", "Навозные жуки ночью держат курс по лунному свету и даже по Млечному Пути.", "img:dung_beetle",
    "НАВИГАЦИЯ ПО НЕБУ")
add("animals", "А крошечные морские черепашки, вылупившись из яиц, ползут к самому светлому горизонту. Обычно это море, на котором блестит Луна.",
    "img:turtle_hatchling", "ПУТЬ К МОРЮ")
add("animals", "Даже мелкие рачки в океане живут по Луне: в лунные ночи они опускаются глубже, чтобы рыбы их не заметили.",
    {"kind": "bigtext", "text": "ПРЯТКИ ПО ЛУНЕ", "sub": "планктон уходит глубже в лунные ночи"})
add("animals", "Одним ночным охотникам в темноте станет труднее, другим — проще, а их добыче придётся заново учиться прятаться.",
    "img:owl", "НОЧНЫЕ ОХОТНИКИ")

# ---------------------------------------------------------------- МИЛЛИОНЫ ЛЕТ
add("animals", "Учёные даже заметили, что в Танзании львы чаще нападают на людей в тёмные ночи сразу после полнолуния: в темноте им легче подкрасться.",
    {"kind": "bigtext", "text": "ЛЬВЫ И ЛУНА", "sub": "больше нападений в тёмные ночи после полнолуния"})
add("ages", "Миллионы лет.", "card")
add("ages", "Луна понемногу тормозит вращение Земли. Шестьсот двадцать миллионов лет назад сутки длились всего около двадцати двух часов.",
    {"kind": "bigtext", "text": "≈ 22 ЧАСА", "sub": "длились сутки 620 млн лет назад"})
add("ages", "Сутки удлиняются и сейчас, хоть и совсем чуть-чуть: примерно на пару тысячных долей секунды за сто лет.",
    {"kind": "bigtext", "text": "+ ≈ 2 МС ЗА 100 ЛЕТ", "sub": "так медленно удлиняются сутки"})
add("ages", "Без Луны Земля тормозила бы гораздо медленнее, и сутки остались бы короче.",
    {"kind": "bigtext", "text": "СУТКИ КОРОЧЕ", "sub": "Землю почти никто не тормозил бы"})
add("ages", "А ещё Луна стабилизирует наклон земной оси. Сейчас он меняется совсем немного: примерно от двадцати двух до двадцати четырёх с половиной градусов.",
    "img:earth_globe", "НАКЛОН ОСИ: 22–24,5°")
add("ages", "Именно наклон оси дарит нам времена года: летом наше полушарие повёрнуто к Солнцу, а зимой — от него.",
    {"kind": "bigtext", "text": "НАКЛОН = ВРЕМЕНА ГОДА", "sub": "летом полушарие повёрнуто к Солнцу"})
add("ages", "Без Луны ось могла бы раскачиваться сильнее, а вместе с ней менялись бы времена года и климат.",
    {"kind": "list", "title": "ЕСЛИ ОСЬ РАСКАЧАЕТСЯ", "color": "red",
     "items": ["Другие времена года", "Сдвиг климатических поясов", "Ледниковые периоды чаще?"]})
add("ages", "Насколько сильнее — учёные спорят. Одни расчёты давали почти хаос, другие — колебания всего на десяток градусов за миллиарды лет.",
    {"kind": "bigtext", "text": "УЧЁНЫЕ СПОРЯТ", "sub": "от ±10° до хаоса — расчёты расходятся"})

# ---------------------------------------------------------------- ЛУНА УХОДИТ
add("leaving", "Луна уходит.", "card")
add("leaving", "Впрочем, Луна и так медленно уходит. Когда-то она была гораздо ближе и казалась на небе огромной.",
    "img:moonrise_big", "КОГДА-ТО БЛИЖЕ")
add("leaving", "Уходит она из-за тех же приливов: Земля вращается быстрее, чем Луна обходит её, и приливный «горб» океана понемногу тянет Луну вперёд, на более высокую орбиту.",
    {"kind": "bigtext", "text": "ПРИЛИВЫ ОТТАЛКИВАЮТ ЛУНУ", "sub": "≈ 3,8 см в год"})
add("leaving", "Скорее всего, её создало столкновение молодой Земли с телом размером с Марс около четырёх с половиной миллиардов лет назад.",
    "img:moon_craters", "ГИПОТЕЗА ГИГАНТСКОГО УДАРА")
add("leaving", "А примерно через шестьсот миллионов лет Луна отойдёт так далеко, что перестанет полностью закрывать Солнце. Полных солнечных затмений больше не будет.",
    "img:solar_eclipse", "ЗАТМЕНИЯ ЗАКОНЧАТСЯ")
add("leaving", "Почему затмения вообще возможны? Солнце примерно в четыреста раз больше Луны, но и примерно в четыреста раз дальше. Поэтому на небе они кажутся почти одинаковыми.",
    {"kind": "bars", "title": "СОЛНЦЕ ПРОТИВ ЛУНЫ", "unit": "×", "bars": [["Больше по размеру", 400], ["Дальше от Земли", 390]], "note": "приблизительно"})
add("leaving", "Так что нам повезло жить именно сейчас, когда Луна и Солнце на небе почти одного размера.",
    {"kind": "bigtext", "text": "НАМ ПОВЕЗЛО", "sub": "Луна и Солнце на небе почти одного размера"})

# ---------------------------------------------------------------- МИФЫ
add("myths", "Мифы о Луне.", "card")
add("myths", "Миф первый: в полнолуние больше происшествий и вызовов скорой. Большие исследования такой связи не нашли.",
    "img:ambulance_night", "МИФ: ПОЛНОЛУНИЕ")
add("myths", "Миф второй: Луна всегда повёрнута к нам одной стороной, потому что не вращается. На самом деле вращается — ровно один раз за оборот вокруг Земли.",
    "img:moon_half", "ОНА ВРАЩАЕТСЯ")
add("myths", "Миф третий: обратная сторона Луны — тёмная. Нет, Солнце освещает её так же часто, просто с Земли её не видно.",
    "img:far_side", "ОБРАТНАЯ ≠ ТЁМНАЯ")
add("myths", "Миф пятый: на фотографиях астронавтов нет звёзд, значит, всё снято на Земле. На самом деле камеры настраивали на ярко освещённую поверхность, и слабые звёзды просто не успевали проявиться на снимке.",
    "img:apollo_flag", "ПОЧЕМУ НЕТ ЗВЁЗД")
add("myths", "И последний миф: Луна влияет на сон. Тут честно: одни исследования нашли небольшой эффект, другие — нет. Учёные спорят.",
    {"kind": "bigtext", "text": "ЛУНА И СОН?", "sub": "данные противоречат друг другу"})
add("myths", "Луна никуда не денется. Но без неё наш мир был бы темнее, тише у берегов и, возможно, капризнее по климату.",
    "img:moon_over_sea", "БЕЗ ЛУНЫ — ДРУГОЙ МИР")
add("myths", "Если было интересно, подпишись на канал и напиши в комментариях: что бы ты почувствовал первой ночью без Луны?",
    {"kind": "endcard"}, "ПОДПИШИСЬ")


def build():
    shots, n = [], 0
    for sec, card, mood in SECTIONS:
        for line in S[sec]:
            n += 1
            shots.append({"id": n, "section": sec, "section_title": card, "mood": mood, **line})
    out = ROOT / "build"
    out.mkdir(exist_ok=True)
    (out / "shots.json").write_text(json.dumps({"title": TITLE, "assets": ASSETS, "sections": SECTIONS,
                                                "keywords": KEYWORDS, "shots": shots},
                                               ensure_ascii=False, indent=1), encoding="utf-8")
    paras = [" ".join(l["text"] for l in S[sec]) for sec, _, _ in SECTIONS]
    (ROOT / "script_voiceover.txt").write_text("\n\n".join(paras) + "\n", encoding="utf-8")
    kinds = {"list": "Инфографика-список", "counter": "Анимированный счётчик", "bars": "Анимированная диаграмма",
             "timeline": "Таймлайн", "bigtext": "Крупный текст", "factcard": "Карточка фактов с фото",
             "split": "Экран делится на две половины", "endcard": "Конечная заставка с кнопкой подписки"}
    rows = [f"# Раскадровка: «{TITLE}»", "", "| № | Строка озвучки | Что на экране | Надпись на экране |", "|---|---|---|---|"]
    for s in shots:
        v = s["visual"]
        if v == "card":
            what, label = f"Заставка раздела «{s['section_title']}» (неон, глитч)", s["section_title"]
        elif isinstance(v, str):
            what, label = f"Фото: {v[4:]} (Ken Burns)", s["onscreen"]
        else:
            what = kinds.get(v["kind"], v["kind"])
            label = v.get("title") or v.get("text") or v.get("label") or s["onscreen"]
        rows.append(f"| {s['id']} | {s['text']} | {what} | {label} |")
    (ROOT / "storyboard.md").write_text("\n".join(rows) + "\n", encoding="utf-8")
    words = sum(len(s["text"].split()) for s in shots)
    print(f"{len(shots)} кадров, {words} слов, {sum(len(s['text']) for s in shots)} символов")
    used = [s["visual"][4:] for s in shots if isinstance(s["visual"], str) and s["visual"].startswith("img:")]
    for s in shots:
        v = s["visual"]
        if isinstance(v, dict):
            used += [v[k] for k in ("photo", "left_photo", "right_photo") if v.get(k)]
    dup = {k for k in used if used.count(k) > 1}
    print("фото-кадров:", len(used), "| повторы ключей:", dup or "нет", "| без запроса:", set(used) - set(PD_QUERIES))


if __name__ == "__main__":
    build()
