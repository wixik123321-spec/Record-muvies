"""Сценарий и раскадровка «Что если люди полетят на Марс?» — единый источник.

python shots.py  →  build/shots.json, script_voiceover.txt, storyboard.md
Визуал: "img:<ключ>" — реальное фото (PD12M: Public Domain / CC0, в основном снимки NASA), "card" — заставка раздела,
или словарь инфографики {"kind": ...}. Каждый ключ фото используется один раз — фото не повторяются.
Здесь же поиск фото для шортса «Что если бы ты жил на Марсе?» (ключи sh_*).
"""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TITLE = "Что если люди полетят на Марс?"

MARS = r"\bmars\b|martian|red planet"
NOPPL = r"people|\bman\b|woman|person|crowd"
PD_QUERIES = {
    # --- длинный ролик
    "rover_mars": {"all": [r"rover|opportunity|spirit rover|curiosity|perseverance", MARS], "not": r"model|toy|museum|replica|lego|drawing"},
    "mars_dust": {"all": [MARS, r"dust|dusty|haze|storm|sand|dunes?"], "not": r"model|toy|museum|map|drawing|globe"},
    "mars_landscape": {"all": [MARS, r"surface|landscape|terrain|rocks|panorama|crater|plain|hills"], "not": r"model|toy|museum|map|drawing|globe|rover selfie"},
    "rocket_launch": {"all": [r"rocket|launch|lift ?off|falcon|atlas v|delta iv|saturn v|sls", r"launch|lift|smoke|flame|pad|night|sky"], "not": r"model|toy|museum|firework|drawing|painting"},
    "earth_space": {"all": [r"\bearth\b", r"from space|in space|from orbit|international space station|blue marble|planet earth"], "not": r"map|globe|model|painting|drawing|earthquake|moon"},
    "astronaut_iss": {"all": [r"astronauts?|cosmonauts?", r"space station|\biss\b|inside|module|floating|weightless|zero gravity"], "not": r"painting|drawing|toy|costume|museum"},
    "radio_dish": {"all": [r"radio telescope|deep space network|goldstone|parabolic antenna|large dish antenna|radio observatory|satellite dish antenna"], "not": NOPPL + r"|roof|house|map|tv antenna|bird"},
    "parachute": {"all": [r"parachute", r"test|nasa|capsule|orion|mars|supersonic|wind tunnel|landing|spacecraft|recovery"], "not": r"skydiver|paratroopers?|military|soldier|people|\bman\b|woman|toy|drawing|painting|paraglider"},
    "mars_sky": {"all": [MARS, r"sky|horizon|sunset|sunrise|sun|clouds"], "not": r"model|toy|museum|map|drawing|painting"},
    "spacesuit": {"all": [r"spacesuit|space suit|extravehicular|spacewalk|eva suit|astronaut suit"], "not": r"costume|toy|halloween|painting|drawing|child"},
    "mars_globe": {"all": [MARS, r"planet|globe|full disk|hemisphere|from orbit|view of mars"], "not": r"model|toy|museum|drawing|painting|candy|chocolate|bar"},
    "mars_polar": {"all": [MARS, r"ice|polar|frost|cap|frozen|water"], "not": r"model|toy|museum|map|drawing|painting"},
    "greenhouse": {"all": [r"greenhouse|hydroponic|grow lights|vertical farm|plants growing|potato plants?|seedlings"], "not": NOPPL + r"|painting|drawing|map"},
    "dust_storm2": {"all": [r"dust storm|sandstorm|haboob|dust devil"], "not": NOPPL + r"|painting|drawing|map|military"},
    "mars_rocks_day": {"all": [MARS, r"rocks?|boulders?|outcrop|bedrock|pebbles"], "not": r"model|toy|museum|map|drawing|meteorite|painting"},
    "mars_tracks": {"all": [MARS, r"tracks|wheel tracks|sand|dunes?|ripples"], "not": r"model|toy|museum|map|drawing|painting"},
    "module_interior": {"all": [r"space station|spacecraft|module|capsule|habitat", r"interior|inside|cabin|cockpit|crew quarters"], "not": r"painting|drawing|toy|museum gift|people|\bman\b|woman"},
    "curiosity": {"all": [r"curiosity|mars science laboratory|msl rover|sky crane"], "not": r"model|toy|drawing|painting|cat"},
    "phobos": {"all": [r"phobos|deimos|moons? of mars|martian moons?"], "not": r"model|toy|drawing|painting"},
    "china_rocket": {"all": [r"long march|chang.?e|tianwen|zhurong|shenzhou|tiangong|jiuquan|wenchang|china national space|cnsa"], "not": r"painting|drawing|toy|model|firework|car|suv|vehicle"},
    "olympus_mons": {"all": [r"olympus mons|volcano on mars|martian volcano|tharsis"], "not": r"model|toy|drawing|painting"},
    "ingenuity": {"all": [r"ingenuity|helicopter on mars|mars helicopter"], "not": r"model|toy|drawing|painting"},
    "perseverance": {"all": [r"perseverance|curiosity rover|mars 2020|mars rover", r"rover|selfie|arm|wheels|instrument"], "not": r"model|toy|museum|lego|drawing|painting"},
    "night_sky_people": {"all": [r"people|crowd|audience|spectators|visitors", r"stars|night sky|rocket|launch|space|planetarium"], "not": r"painting|drawing|concert|protest"},
    "starship": {"all": [r"starship|spacex|super heavy|stainless steel rocket|falcon heavy"], "not": r"model|toy|drawing|logo"},
    "moon": {"all": [r"\bmoon\b|lunar", r"surface|craters?|full moon|close-up|apollo|astronaut"], "not": r"painting|drawing|map|model|toy|cake|lamp|honeymoon"},
    "mars_globe2": {"all": [MARS, r"hubble|telescope|seen from|image of mars|photo of mars|planet mars"], "not": r"model|toy|museum|drawing|painting|candy"},
    # --- шортс «Что если бы ты жил на Марсе?»
    "sh_mars_planet": {"all": [r"planet mars|mars planet|red planet|mars globe|view of mars|mars from orbit"], "not": r"model|toy|drawing|candy|chocolate|bar"},
    "sh_astronaut": {"all": [r"astronauts?", r"spacesuit|space suit|helmet|visor|spacewalk|moon"], "not": r"costume|toy|halloween|painting|drawing|child|statue"},
    "sh_moon_jump": {"all": [r"apollo|astronaut", r"moon|lunar surface|lunar module|lunar rover"], "not": r"painting|drawing|toy|statue|museum|model|replica|mural"},
    "sh_scale": {"all": [r"bathroom scale|weighing scale|scales?", r"weight|kilograms|feet|weighing|digital"], "not": r"fish|reptile|snake|map|music|painting|drawing|kitchen scale with food"},
    "sh_clock": {"all": [r"clock|alarm clock|wall clock|clock face"], "not": NOPPL + r"|tower|painting|drawing|museum"},
    "sh_birthday": {"all": [r"birthday cake|birthday candles|candles on (a )?cake|cake with candles"], "not": NOPPL + r"|painting|drawing"},
    "sh_blue_sunset": {"all": [MARS, r"sunset|sunrise|blue|dusk|twilight"], "not": r"model|toy|drawing|painting"},
    "sh_helmet": {"all": [r"astronaut|space", r"helmet|visor|glove|spacesuit|space suit"], "not": r"costume|toy|painting|drawing|child|motorcycle|bike"},
    "sh_mars_rocks": {"all": [MARS, r"rocks?|boulders?|soil|outcrop|sand|ground"], "not": r"model|toy|museum|map|drawing|meteorite"},
}
PD_BAD = (r"painting|drawing|illustration|engraving|lithograph|sketch|diagram|poster|postcard|stamp|cartoon|"
          r"watercolor|etching|woodcut|print of|map of|logo|coin|toy|miniature|lego|figurine|artist's|rendering|concept art")
ASSETS = {k: k for k in PD_QUERIES}

KEYWORDS = ["марс", "оппортьюнити", "буря", "пыл", "радиац", "космос", "посадк", "ракет", "кислород", "лёд", "лед",
            "вертолёт", "вертолет", "наса", "олимп", "земл", "луна", "лун", "скафандр"]

SECTIONS = [
    ("hook", "", "mystery"),
    ("trip", "ПОЛЁТ", "tense"),
    ("landing", "ПОСАДКА", "epic"),
    ("day1", "ДЕНЬ 1", "mystery"),
    ("year1", "ГОД НА МАРСЕ", "tense"),
    ("real", "ЭТО УЖЕ ДЕЛАЮТ", "epic"),
    ("when", "КОГДА ПОЛЕТИМ", "upbeat"),
]
S = {k: [] for k, _, _ in SECTIONS}


def add(sec, text, visual, onscreen="", **kw):
    S[sec].append({"text": text, "visual": visual, "onscreen": onscreen, **kw})


# ---------------------------------------------------------------- ХУК: «Оппортьюнити»
add("hook", "Январь две тысячи четвёртого года. На Марс садится шестиколёсный марсоход «Оппортьюнити». Его рассчитывали всего на девяносто дней.",
    "img:rover_mars", "ПЛАН: 90 ДНЕЙ")
add("hook", "А он проработал почти пятнадцать лет и проехал по Марсу больше сорока пяти километров — длиннее марафонской дистанции.",
    {"kind": "counter", "label": "ПРОЕХАЛ ПО МАРСУ", "from": 0, "to": 45, "prefix": ">", "suffix": " КМ",
     "note": "больше марафона · NASA"})
add("hook", "Летом две тысячи восемнадцатого года планету накрыла пыльная буря. Солнечные батареи марсохода покрылись пылью, и связь пропала навсегда.",
    "img:mars_dust", "ПЫЛЬНАЯ БУРЯ, 2018")
add("hook", "Его близнец «Спирит» к тому времени уже давно молчал: в две тысячи девятом году он застрял в песке и больше не смог выбраться.",
    "img:mars_tracks", "БЛИЗНЕЦ «СПИРИТ»")
add("hook", "Один журналист пересказал его последние данные так: «Батарея садится, и становится темно». Эти слова облетели весь мир.",
    {"kind": "bigtext", "text": "«БАТАРЕЯ САДИТСЯ…»", "sub": "журналистский пересказ последних данных марсохода"})
add("hook", "Робот продержался на Марсе почти пятнадцать лет. А сколько продержался бы человек?", "img:mars_landscape", "А ЧЕЛОВЕК?")
add("hook", "Давай представим, что завтра к Марсу летят люди, и пройдём весь путь: полёт, посадку, первый день и первый год.",
    {"kind": "timeline", "title": "ПУТЬ НА МАРС", "items": ["ПОЛЁТ", "ПОСАДКА", "ДЕНЬ 1", "ГОД"]})
add("hook", "А в конце узнаем, что для этого делают уже сейчас и когда люди на самом деле могут туда полететь.",
    "img:rocket_launch", "КОГДА ПОЛЕТИМ?")

# ---------------------------------------------------------------- ПОЛЁТ
add("trip", "Полёт.", "card")
add("trip", "Марс то подходит к Земле ближе, то уходит на другую сторону от Солнца: расстояние меняется от пятидесяти пяти до четырёхсот миллионов километров.",
    {"kind": "bars", "title": "ДО МАРСА, МЛН КМ", "unit": "", "bars": [["Ближе всего", 55], ["Дальше всего", 401]], "note": "NASA"})
add("trip", "Поэтому лететь можно не когда угодно, а примерно раз в два года, когда планеты удачно встают. Дорога займёт около семи месяцев.",
    "img:earth_space", "7 МЕСЯЦЕВ В ПУТИ")
add("trip", "Всё это время экипаж живёт в невесомости. На космической станции астронавты каждый месяц теряют около процента костной массы.",
    "img:astronaut_iss", "−1% КОСТЕЙ В МЕСЯЦ")
add("trip", "Воду придётся беречь до капли. На космической станции уже научились очищать и снова пить около девяноста восьми процентов воды — даже из пота и мочи.",
    {"kind": "counter", "label": "ВОДЫ ВОЗВРАЩАЮТ НА МКС", "from": 0, "to": 98, "suffix": "%", "note": "NASA, 2023"})
add("trip", "А ещё — месяцы в тесном корабле с одними и теми же людьми. В эксперименте «Марс пятьсот» шестеро добровольцев пятьсот двадцать дней прожили в закрытом модуле в Москве, будто летели к Марсу и обратно.",
    "img:module_interior", "«МАРС-500»: 520 ДНЕЙ")
add("trip", "Главная опасность — радиация. Прибор марсохода «Кьюриосити» показал: одна только дорога туда и обратно даст дозу около шестисот шестидесяти миллизивертов.",
    {"kind": "counter", "label": "ДОЗА ЗА ДОРОГУ ТУДА И ОБРАТНО", "from": 0, "to": 660, "prefix": "≈", "suffix": " мЗв",
     "note": "прибор RAD, Science, 2013"})
add("trip", "Это две трети того, что Европейское космическое агентство разрешает астронавту за всю карьеру.",
    {"kind": "bigtext", "text": "2/3 ЗА ВСЮ КАРЬЕРУ", "sub": "предел ESA — 1 зиверт"})
add("trip", "А связь с Землёй идёт с задержкой: сигнал летит от трёх до двадцати двух минут в одну сторону. Позвонить домой и поговорить вживую не выйдет.",
    "img:radio_dish", "ЗАДЕРЖКА ДО 22 МИНУТ")

# ---------------------------------------------------------------- ПОСАДКА
add("landing", "Посадка.", "card")
add("landing", "Инженеры НАСА называют посадку на Марс «семью минутами ужаса».",
    {"kind": "bigtext", "text": "7 МИНУТ УЖАСА", "sub": "так в NASA называют посадку на Марс"})
add("landing", "За это время корабль должен затормозить примерно с двадцати тысяч километров в час почти до нуля. И сам, без помощи с Земли: сигнал идёт дольше, чем длится посадка.",
    "img:parachute", "С 20 000 КМ/Ч ДО НУЛЯ")
add("landing", "Сначала корабль раскаляется о воздух больше чем до тысячи градусов, и спасает его теплозащитный экран. Но воздух на Марсе очень разреженный: давление меньше одного процента от земного. Поэтому одного парашюта мало — нужны ещё и тормозные двигатели.",
    "img:mars_sky", "ПАРАШЮТ + ДВИГАТЕЛИ")
add("landing", "Марсоход «Кьюриосити» в две тысячи двенадцатом году вообще опустили на тросах с летающего крана. Инженеры сами признавали, что это выглядит безумно, но схема сработала.",
    "img:curiosity", "ЛЕТАЮЩИЙ КРАН")
add("landing", "Не зря примерно половина всех миссий к Марсу в истории закончилась неудачей.",
    {"kind": "bigtext", "text": "≈ 50% МИССИЙ — НЕУДАЧА", "sub": "за всю историю полётов к Марсу"})

# ---------------------------------------------------------------- ДЕНЬ 1
add("day1", "День первый.", "card")
add("day1", "Ты выходишь на поверхность и сразу чувствуешь лёгкость: сила тяжести на Марсе — всего тридцать восемь процентов от земной.",
    "img:spacesuit", "38% ЗЕМНОЙ ТЯЖЕСТИ")
add("day1", "Небо днём желтовато-розовое из-за пыли, а закат, наоборот, голубой. И Солнце кажется примерно на треть меньше, чем с Земли.", "img:mars_globe", "ГОЛУБОЙ ЗАКАТ")
add("day1", "Средняя температура — около минус шестидесяти градусов, а у полюсов зимой бывает холоднее минус ста двадцати.",
    {"kind": "counter", "label": "СРЕДНЯЯ ТЕМПЕРАТУРА", "from": 0, "to": 60, "prefix": "−", "suffix": " °C", "note": "NASA"})
add("day1", "Воздух почти целиком из углекислого газа. Без скафандра человек потеряет сознание за считанные секунды.",
    {"kind": "bigtext", "text": "95% — УГЛЕКИСЛЫЙ ГАЗ", "sub": "без скафандра — потеря сознания за секунды"})
add("day1", "А ещё пыль. Марсианская пыль мельче муки и липнет ко всему: к скафандрам, шлемам и солнечным панелям. Её придётся счищать постоянно.",
    {"kind": "bigtext", "text": "ПЫЛЬ ВЕЗДЕ", "sub": "мельче муки и липнет ко всему"})
add("day1", "Зато сутки почти как дома: двадцать четыре часа и почти сорок минут.", "img:mars_rocks_day", "СУТКИ: 24 Ч 40 МИН")

# ---------------------------------------------------------------- ГОД НА МАРСЕ
add("day1", "А звуки здесь тише: воздух слишком разреженный. Микрофоны марсохода «Персеверанс» впервые записали, как звучит марсианский ветер.",
    {"kind": "bigtext", "text": "ЗВУКИ МАРСА", "sub": "впервые записаны в 2021 году"})
add("year1", "Год на Марсе.", "card")
add("year1", "Марсианский год почти вдвое длиннее земного — шестьсот восемьдесят семь дней.", "img:mars_globe2", "ГОД: 687 ДНЕЙ")
add("year1", "Вода есть, но во льду: под поверхностью и в полярных шапках. Ещё в две тысячи восьмом году посадочный модуль «Феникс» буквально раскопал лёд.",
    "img:mars_polar", "ЛЁД ПОД ПОВЕРХНОСТЬЮ")
add("year1", "А вот грунт ядовит: в нём нашли перхлораты — соли, опасные для щитовидной железы. Выращивать картошку, как в фильме «Марсианин», придётся в очищенной почве и теплицах.",
    "img:greenhouse", "ЯДОВИТЫЙ ГРУНТ")
add("year1", "Раз в несколько лет случаются пыльные бури, которые на недели закрывают почти всю планету.", "img:dust_storm2",
    "БУРИ НА ВСЮ ПЛАНЕТУ")
add("year1", "Именно такая буря погубила «Оппортьюнити». Для базы людей она означает недели почти без солнечной энергии.",
    {"kind": "bigtext", "text": "НЕДЕЛИ БЕЗ СОЛНЦА", "sub": "такая буря погубила «Оппортьюнити»"})
add("year1", "Зато вид будет потрясающий: вулкан Олимп на Марсе — самая высокая гора Солнечной системы, почти в два с половиной раза выше Эвереста.",
    "img:olympus_mons", "ОЛИМП: ≈ 22 КМ")

# ---------------------------------------------------------------- ЭТО УЖЕ ДЕЛАЮТ
add("year1", "А по ночам по небу бегут две маленькие луны, Фобос и Деймос, похожие на картофелины.", "img:phobos", "ФОБОС И ДЕЙМОС")
add("year1", "Но главное неизвестно до сих пор: что будет с костями и мышцами за годы при тридцати восьми процентах земной тяжести. Так долго в такой гравитации ещё никто не жил.",
    {"kind": "bigtext", "text": "НИКТО НЕ ЗНАЕТ", "sub": "как тело переживёт годы при 38% земной тяжести"})
add("real", "Это уже делают.", "card")
add("real", "В две тысячи двадцать первом году маленький вертолёт «Индженьюити» совершил первый в истории управляемый полёт на другой планете.",
    "img:ingenuity", "ПЕРВЫЙ ПОЛЁТ НА МАРСЕ")
add("real", "В том же году свой марсоход «Чжужун» посадил на Марс Китай. Теперь это умеют уже две страны.",
    "img:china_rocket", "КИТАЙ НА МАРСЕ")
add("real", "Его рассчитывали всего на пять полётов, а он слетал семьдесят два раза.",
    {"kind": "counter", "label": "ПОЛЁТОВ НА МАРСЕ", "from": 0, "to": 72, "note": "по плану было 5 · NASA"})
add("real", "А прибор «Мокси» на марсоходе «Персеверанс» превращал марсианский углекислый газ в кислород. Всего он получил сто двадцать два грамма.",
    "img:perseverance", "КИСЛОРОД ИЗ ВОЗДУХА")
add("real", "Это немного, но это первый кислород, добытый на другой планете. А ещё «Персеверанс» собирает образцы марсианского грунта в герметичные трубки, чтобы однажды их привезли на Землю.",
    {"kind": "bigtext", "text": "122 Г КИСЛОРОДА", "sub": "первый кислород, добытый на другой планете"})
add("real", "А в две тысячи тринадцатом году проект «Марс Уан» обещал отправить людей на Марс в один конец. Заявки, по словам организаторов, подали больше двухсот тысяч человек.",
    "img:night_sky_people", "200 000 ЗАЯВОК")
add("real", "Но до полёта дело не дошло: в две тысячи девятнадцатом году компания обанкротилась.",
    {"kind": "bigtext", "text": "БАНКРОТСТВО, 2019", "sub": "«Марс Уан» так и не полетел"})

# ---------------------------------------------------------------- КОГДА ПОЛЕТИМ
add("when", "Когда полетим.", "card")
add("when", "НАСА планирует первую экспедицию людей к Марсу в тридцатых годах, а компания Илона Маска строит огромный корабль «Старшип».",
    "img:starship", "2030-Е?")
add("when", "По одному из планов НАСА, экипаж летит туда полгода, живёт на Марсе около пятисот дней, ждёт удачного расположения планет и ещё полгода возвращается.",
    {"kind": "timeline", "title": "ПЛАН ЭКСПЕДИЦИИ", "items": ["180 ДНЕЙ ПОЛЁТ", "500 ДНЕЙ НА МАРСЕ", "180 ДНЕЙ ДОМОЙ"]})
add("when", "Но сначала люди вернутся на Луну и научатся там жить вдали от Земли.", "img:moon", "СНАЧАЛА — ЛУНА")
add("when", "Так что полёт на Марс — уже не фантастика, а инженерная задача. Сложная, опасная, но решаемая.",
    {"kind": "bigtext", "text": "НЕ ФАНТАСТИКА", "sub": "сложная, опасная, но решаемая задача"})
add("when", "Если было интересно, подпишись на канал и напиши в комментариях: ты бы полетел на Марс, даже в один конец?",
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
