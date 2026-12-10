"""Сценарий и раскадровка «Что если исчезнут все комары?» — единый источник.

python shots.py  →  build/shots.json, script_voiceover.txt, storyboard.md
Визуал: "img:<ключ>" — реальное фото (PD12M: Public Domain / CC0), "card" — заставка раздела,
или словарь инфографики {"kind": ...}. Каждый ключ фото используется один раз — фото не повторяются.
Здесь же поиск фото для двух шортов (ключи cf_* и dl_*).
"""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TITLE = "Что если исчезнут все комары?"

MOSQ = r"mosquito|aedes|anopheles|culex|culiseta"
PD_QUERIES = {
    # --- длинный ролик
    "mosquito_close": {"all": [MOSQ, r"close-up|close up|macro|detail|wings?|legs"], "not": r"fish|mosquitofish|gambusia|net\b|nets\b|coil|bed|label|specimen|holotype"},
    "mosquito_skin": {"all": [MOSQ, r"skin|arm|hand|finger|biting|blood|feeding"], "not": r"fish|mosquitofish|gambusia|net\b|nets\b|coil|bed|label|specimen|holotype"},
    "swamp": [r"swamp|marsh|wetland|\bbog\b"],
    "lab": [r"laboratory|\blab\b", r"scientists?|researchers?|technician|microscope|samples"],
    "person_night": [r"people|man|woman|friends|campers", r"night|evening|dusk|sunset", r"campfire|camping|lake|tent|porch"],
    "bed_net": [r"mosquito net|bed net|bednet|netting over"],
    "africa_village": [r"africa|african|kenya|tanzania|uganda|nigeria|malawi|ghana|zambia", r"village|rural|huts|homes"],
    "clinic": [r"malaria|health workers?|nurses?|community health|clinic", r"africa|african|kenya|uganda|ghana|nigeria|malawi|zambia|tanzania|rwanda"],
    "mother_child": {"all": [r"\b(child|children|kids|boy|girl|toddler|baby)\b", r"africa|african|kenya|uganda|ghana|nigeria|malawi|zambia|tanzania|rwanda|ethiopia|senegal"], "not": r"school|classroom|monkey|elephant|lion|statue|ape|baboon"},
    "hospital_ward": [r"hospital", r"ward|beds|nurse|doctor"],
    "tropical_beach": [r"beach", r"palm trees?|tropical|turquoise"],
    "school_kids": [r"classroom|school", r"children|pupils|students", r"africa|desks|teacher|learning"],
    "tundra": [r"tundra|arctic"],
    "pond": {"all": [r"\bpond\b|marsh|wetland", r"reeds|lily|water plants|surface|duckweed|still"], "not": r"tiger|koi|fish|duck"},
    "dragonfly": [r"dragonfly|dragonflies"],
    "reindeer": {"all": [r"reindeer|caribou", r"herd|tundra|antlers|snow|grazing|walking"], "not": r"lichen|moss|statue|toy|decoration|ornament"},
    "arctic_birds": [r"sandpiper|plover|shorebirds?|wader|phalarope", r"tundra|arctic|nest|breeding|wetland"],
    "frog": [r"\bfrogs?\b|\btoads?\b", r"pond|water|lily|wetland"],
    "bat": [r"\bbats?\b", r"flying|night|flight|cave"],
    "orchid": [r"orchids?", r"wild|forest|meadow|bog|green"],
    "mosquito_aedes": [r"aedes|tiger mosquito|yellow fever mosquito|aedes aegypti|aedes albopictus"],
    "city_asia": {"all": [r"yogyakarta|jogjakarta|indonesia|indonesian|java"], "not": r"protest|banner|rally|march|flag|demonstration|rojava"},
    "iceland": [r"iceland|icelandic|reykjavik"],
    "heat": {"all": [r"lapland|finland|finnish|norway|norwegian|sweden|swedish|scandinavia", r"summer|midnight sun|lake|forest"], "not": r"snow|winter|ice|aurora|frozen|church|building|street"},
    "repellent": [r"insect repellent|bug spray|repellent|spray bottle"],
    "window_net": {"all": [r"window|door|porch|veranda", r"mosquito net|mosquito screen|insect screen|fly screen|screen door|window screen|mosquito netting"], "not": r"fence|soccer|goal|bird|cage"},
    "hikers": [r"hikers?|hiking|trekking", r"forest|trail|jacket|long sleeves"],
    "standing_water": [r"rain barrel|water barrel|bucket of water|old tires?|tyres?|water-filled|containers? filled", r"water|rain|standing"],
    "vaccine": [r"vaccination|vaccine|injection|syringe|immuni[sz]ation"],
    "fish": [r"\bfish\b|fishes", r"pond|underwater|lake|aquarium|swimming"],
    "mosquito_aedes2": [r"aedes|tiger mosquito|yellow fever mosquito|mosquito", r"biting|skin|feeding|blood|striped|white"],
    "amber": [r"amber", r"insect|fossil|inclusion"],
    "puddle": [r"puddle|rain water|rainwater|bottle cap|old tire|tyre", r"water|rain|reflection"],
    "ticks": [r"\bticks?\b|ixodes", r"skin|grass|leaf|close-up|macro"],
    "cocoa_pod": {"all": [r"\bchocolate\b", r"bars?|pieces|dark|squares|block"], "not": r"cake|cookie|ice cream|drink|shop|store|chip|brownie|person|man|woman|girl|boy"},
    "wings_macro": {"all": [MOSQ, r"wings?|flying|flight|in flight|swarm"], "not": r"fish|mosquitofish|gambusia|net\b|nets\b|coil|bed|label|specimen|holotype"},
    "pills": [r"pills|tablets|medicine|capsules", r"hand|bottle|blister|table"],
    "anopheles": {"all": [r"plasmodium|malaria parasite|anopheles|\bmalaria\b"], "not": r"poster|stamp|map|chart|\bnets?\b|sign|book|page"},
    "tiger_mosquito": [r"tiger mosquito|aedes albopictus|aedes aegypti|striped mosquito"],
    "fumigator": [r"mosquito coil|citronella|candle|spray can|insecticide", r"burning|smoke|table|garden|spray"],
    "brazil_city": [r"brazil|rio de janeiro|niter[oó]i|s[aã]o paulo|colombia|medell[ií]n", r"city|street|houses|favela|skyline"],
    "itch": [r"\barm\b|\blegs?\b|skin", r"bite|bites|scratching|itchy|insect bite|red spots"],
    "money_africa": [r"school|road|construction|building", r"africa|african|village|children|workers"],
    "arctic_summer": [r"arctic|lapland|tundra|siberia|alaska", r"summer|lake|river|marsh|flowers"],
    "dusk_lake": [r"lake|river|pond|marsh", r"dusk|sunset|twilight|evening"],
    "mosquito_close2": {"all": [MOSQ, r"leaf|plant|grass|wall|water|resting|sitting"], "not": r"fish|mosquitofish|gambusia|net\b|nets\b|coil|bed|label|specimen|holotype"},
    "lab2_alt": [r"microscope|petri dish|laboratory|\blab\b", r"bacteria|culture|sample|researcher|scientist"],
    "lab2": [r"laboratory|\blab\b", r"pipette|test tubes?|petri|flasks?|vials?"],
    # --- шортс «Комар или долгоножка»
    "cf_cranefly": [r"crane ?fl(y|ies)|tipula|daddy long ?legs|tipulidae"],
    "cf_mosquito": {"all": [MOSQ], "not": r"fish|mosquitofish|gambusia|net\b|nets\b|coil|bed|label|specimen|holotype"},
    "cf_dragonfly": [r"dragonfl(y|ies)|damselfl(y|ies)"],
    # --- шортс «Самое смертоносное животное»
    "dl_shark": {"all": [r"\bsharks?\b", r"underwater|diving|diver|reef|swimming|scuba|snorkel"], "not": r"painting|gulf stream|winslow|homer|model|sculpture|toy|museum|fossil|teeth|tooth|jaw|drawing|illustration|whale shark|aquarium|tank|stream"},
    "dl_snake": [r"\bsnakes?\b|viper|cobra|rattlesnake|mamba|adder"],
    "dl_mosquito": [MOSQ, r"blood|biting|feeding|skin|close-up|macro"],
    "dl_night": [r"bedroom|bed|sleeping|night", r"window|lamp|dark|asleep"],
}
PD_BAD = (r"painting|drawing|illustration|engraving|lithograph|sketch|diagram|poster|postcard|stamp|cartoon|"
          r"watercolor|etching|woodcut|print of|map of|specimen|herbarium|pinned|museum|logo|coin|dead|preserved|"
          r"white background|scale bar")
ASSETS = {k: k for k in PD_QUERIES}

KEYWORDS = ["комар", "маляри", "денге", "кров", "самк", "личинк", "укус", "вольбахи", "репеллент", "сетк",
            "болезн", "тундр", "птиц", "стрекоз", "исланди", "антарктид", "флорид", "джокьякарт", "зика"]

SECTIONS = [
    ("hook", "", "mystery"),
    ("day1", "ДЕНЬ 1", "mystery"),
    ("summer", "ПЕРВОЕ ЛЕТО", "tense"),
    ("year1", "ГОД 1", "epic"),
    ("nature", "ПРИРОДА", "mystery"),
    ("real", "ЭТО УЖЕ ДЕЛАЮТ", "tense"),
    ("now", "КАК ЗАЩИТИТЬСЯ", "upbeat"),
]
S = {k: [] for k, _, _ in SECTIONS}


def add(sec, text, visual, onscreen="", **kw):
    S[sec].append({"text": text, "visual": visual, "onscreen": onscreen, **kw})


# ---------------------------------------------------------------- ХУК
add("hook", "Представь: летняя ночь, а над ухом тишина. Ни одного писка. Комары исчезли. Все и навсегда.",
    "img:mosquito_close", "НИ ОДНОГО КОМАРА")
add("hook", "Каждое лето мы воюем с ними спреями, фумигаторами и сетками — и всё равно проигрываем.", "img:fumigator",
    "ВОЙНА С КОМАРАМИ")
add("hook", "Звучит как мечта. Ведь комар — самое смертоносное животное на планете.", "img:mosquito_skin",
    "САМОЕ СМЕРТОНОСНОЕ")
add("hook", "Болезни, которые переносят комары, клещи и другие переносчики, убивают больше семисот тысяч человек в год.",
    {"kind": "counter", "label": "СМЕРТЕЙ В ГОД ОТ БОЛЕЗНЕЙ-ПЕРЕНОСЧИКОВ", "from": 0, "to": 700000, "prefix": ">",
     "note": "ВОЗ, 2024"})
add("hook", "Комары жили ещё рядом с динозаврами: их находят в янтаре возрастом около ста миллионов лет.",
    "img:amber", "100 МЛН ЛЕТ В ЯНТАРЕ")
add("hook", "Но что станет с природой, если комары исчезнут? И правда ли, что без них рухнет вся экосистема?",
    "img:swamp", "А ЧТО С ПРИРОДОЙ?")
add("hook", "Давай проживём этот сценарий шаг за шагом: первый день, первое лето, год — и что будет с природой.",
    {"kind": "timeline", "title": "СЦЕНАРИЙ", "items": ["ДЕНЬ 1", "ЛЕТО", "ГОД 1", "ПРИРОДА"]})
add("hook", "А в конце узнаем, как учёные уже сегодня избавляются от самых опасных комаров.", "img:lab",
    "ЭТО УЖЕ ДЕЛАЮТ")

# ---------------------------------------------------------------- ДЕНЬ 1
add("day1", "День первый.", "card")
add("day1", "В мире больше трёх с половиной тысяч видов комаров. И исчезли все сразу.",
    {"kind": "counter", "label": "ВИДОВ КОМАРОВ В МИРЕ", "from": 0, "to": 3500, "prefix": ">", "note": "Britannica"})
add("day1", "Интересно, что кусают нас только самки: кровь нужна им, чтобы развились яйца. А самцы питаются нектаром.",
    "img:mosquito_aedes", "КУСАЮТ ТОЛЬКО САМКИ")
add("day1", "Самцы безобидны, а писк, который мы слышим, — это звук крыльев: они делают сотни взмахов в секунду.",
    "img:wings_macro", "СОТНИ ВЗМАХОВ В СЕКУНДУ")
add("day1", "Самке хватает крошечной лужи или старой покрышки с дождевой водой, чтобы отложить сотни яиц.",
    "img:puddle", "СОТНИ ЯИЦ")
add("day1", "Комары находят нас по углекислому газу, который мы выдыхаем, а вблизи — по теплу и запаху кожи.",
    "img:person_night", "ОНИ ЧУЮТ НАС")
add("day1", "В первую ночь без комаров миллионы людей впервые спят с открытыми окнами, без сетки, фумигатора и репеллента.", "img:bed_net",
    "СОН БЕЗ СЕТКИ")
add("day1", "А в Африке это не про комфорт. Это про жизнь.", "img:africa_village", "ЭТО ПРО ЖИЗНЬ")

# ---------------------------------------------------------------- ПЕРВОЕ ЛЕТО
add("summer", "Первое лето.", "card")
add("summer", "Главная новость лета: малярия перестаёт передаваться от человека к человеку.", "img:clinic",
    "МАЛЯРИЯ ОСТАНОВЛЕНА")
add("summer", "Малярию вызывает паразит, которого комар рода анофелес передаёт со слюной, когда пьёт кровь.",
    "img:anopheles", "КОМАР АНОФЕЛЕС")
add("summer", "Только за две тысячи двадцать четвёртый год малярией заболели двести восемьдесят два миллиона человек, а погибли шестьсот десять тысяч.",
    {"kind": "counter", "label": "СМЕРТЕЙ ОТ МАЛЯРИИ ЗА 2024 ГОД", "from": 0, "to": 610000,
     "note": "ВОЗ, World Malaria Report 2025 · 282 млн случаев"})
add("summer", "Большинство погибших — дети до пяти лет в Африке.", "img:mother_child", "ДЕТИ ДО 5 ЛЕТ")
add("summer", "Исчезает и лихорадка денге. В две тысячи двадцать четвёртом году она поставила мировой рекорд — больше четырнадцати миллионов заболевших.",
    {"kind": "counter", "label": "СЛУЧАЕВ ДЕНГЕ ЗА 2024 ГОД", "from": 0, "to": 14, "prefix": ">", "suffix": " МЛН",
     "note": "ВОЗ: рекорд за всю историю наблюдений"})
add("summer", "Денге переносят полосатые комары рода аэдес, которые кусают даже днём. Её недаром называют костоломной лихорадкой: болят мышцы и суставы.",
    "img:tiger_mosquito", "КОСТОЛОМНАЯ ЛИХОРАДКА")
add("summer", "А вместе с ними уходят жёлтая лихорадка, вирус Зика, чикунгунья и лихорадка Западного Нила.",
    {"kind": "list", "title": "ЧТО ПЕРЕНОСЯТ КОМАРЫ", "color": "red",
     "items": ["Малярия", "Денге", "Жёлтая лихорадка", "Вирус Зика", "Лихорадка Западного Нила"]})
add("summer", "Учёные десятилетиями искали защиту от малярии. Первую вакцину Всемирная организация здравоохранения рекомендовала только в две тысячи двадцать первом году, вторую — в двадцать третьем.",
    {"kind": "timeline", "title": "ВАКЦИНЫ ОТ МАЛЯРИИ", "items": ["2021 RTS,S", "2023 R21"]})
add("summer", "А ведь борьба с малярией и так давала плоды: с двух тысячного года сетки, лекарства и инсектициды, по оценке ВОЗ, спасли около двенадцати и семи десятых миллиона жизней.",
    {"kind": "counter", "label": "ЖИЗНЕЙ СПАСЕНО С 2000 ГОДА", "from": 0, "to": 12700000,
     "note": "ВОЗ, World Malaria Report 2024 · оценка"})
add("summer", "В мире без комаров таблетки, сетки и прививки от малярии становятся просто не нужны.", "img:pills",
    "ТАБЛЕТКИ НЕ НУЖНЫ")
add("summer", "А деньги, которые сегодня уходят на борьбу с малярией, можно направить на школы, дороги и больницы.",
    "img:money_africa", "ДЕНЬГИ НА ШКОЛЫ")
add("summer", "Больницы в тропических странах впервые за много лет вздыхают свободно.", "img:hospital_ward",
    "БОЛЬНИЦЫ РАЗГРУЖЕНЫ")

# ---------------------------------------------------------------- ГОД 1
add("year1", "Год первый.", "card")
add("year1", "Через год миллионы детей больше не пропускают школу из-за лихорадки, а их родители — работу.", "img:school_kids",
    "ШКОЛА БЕЗ ПРОПУСКОВ")
add("year1", "Люди меньше болеют и больше работают, а экономика тропических стран получает новый шанс.",
    "img:city_asia", "НОВЫЙ ШАНС")
add("year1", "Туристы спокойно едут туда, куда раньше боялись: в джунгли, на тропические острова и к экватору.", "img:tropical_beach", "ТУРИСТЫ ВОЗВРАЩАЮТСЯ")
add("year1", "Но болезни не исчезнут полностью. Клещи, мухи и другие переносчики никуда не денутся.", "img:ticks",
    "КЛЕЩИ ОСТАЮТСЯ")
add("year1", "Но учёные смотрят не на людей, а на болота, озёра и тундру.", "img:tundra", "А ЧТО С ПРИРОДОЙ?")

# ---------------------------------------------------------------- ПРИРОДА
add("nature", "Природа без комаров.", "card")
add("nature", "Личинки комаров живут в воде и служат кормом для рыб, лягушек и личинок стрекоз.", "img:pond",
    "КОРМ ДЛЯ РЫБ")
add("nature", "Без них этим хищникам придётся искать другую еду.", "img:frog")
add("nature", "Взрослых комаров ловят птицы, летучие мыши и стрекозы.", "img:dragonfly", "КОРМ ДЛЯ ПТИЦ")
add("nature", "В Арктике летом комаров бывает так много, что они тучами облепляют животных и людей.", "img:arctic_summer",
    "ТУЧИ КОМАРОВ")
add("nature", "В тундре тучи комаров заставляют оленей менять маршрут: стада уходят против ветра, спасаясь от укусов.",
    "img:reindeer", "ОЛЕНИ МЕНЯЮТ ПУТЬ")
add("nature", "По одной оценке, без комаров перелётных птиц, гнездящихся в тундре, могло бы стать больше чем вдвое меньше.",
    "img:arctic_birds", "ПТИЦ ВДВОЕ МЕНЬШЕ?")
add("nature", "Но другие биологи спорят: птицы просто переключатся на других насекомых, например на мошек.",
    {"kind": "bigtext", "text": "УЧЁНЫЕ СПОРЯТ", "sub": "птицы найдут другую еду"})
add("nature", "Комары даже опыляют некоторые цветы, например северные орхидеи.", "img:orchid", "ОПЫЛЯЮТ ОРХИДЕИ")
add("nature", "А вот шоколад не пострадает: какао опыляют не комары, а их крошечные родственники — мошки-мокрецы.",
    "img:cocoa_pod", "ШОКОЛАД В БЕЗОПАСНОСТИ")
add("nature", "И всё же вывод многих экологов неожиданный: без большинства видов комаров природа, скорее всего, справится.",
    {"kind": "bigtext", "text": "ПРИРОДА СПРАВИТСЯ?", "sub": "по мнению многих экологов (Nature, 2010)"})

# ---------------------------------------------------------------- ЭТО УЖЕ ДЕЛАЮТ
add("real", "Это уже делают.", "card")
add("real", "Уничтожать всех комаров никто не собирается. Учёные целятся в несколько самых опасных видов.",
    "img:mosquito_close2", "ЦЕЛЬ — ОПАСНЫЕ ВИДЫ")
add("real", "В две тысячи двадцать первом году во Флориде впервые в США выпустили генетически изменённых комаров. Самцы не кусаются, а их дочери погибают, не успев вырасти.",
    {"kind": "factcard", "title": "ФЛОРИДА, 2021", "rows": [["Вид", "Aedes aegypti"], ["Кого выпускают", "самцов — они не кусают"],
                                                           ["Итог", "дочери не доживают до взрослых"]],
     "photo": "mosquito_aedes2"})
add("real", "В индонезийской Джокьякарте комаров заражали бактерией вольбахия, которая мешает им переносить вирус денге.",
    "img:lab2", "ВОЛЬБАХИЯ")
add("real", "Вольбахия — обычная бактерия, она и так живёт во многих насекомых. А заражённые ею комары почти перестают передавать вирусы.",
    "img:lab2_alt", "ОБЫЧНАЯ БАКТЕРИЯ")
add("real", "Результат: случаев денге стало меньше на семьдесят семь процентов, а госпитализаций — на восемьдесят шесть.",
    {"kind": "bars", "title": "ДЖОКЬЯКАРТА: БАКТЕРИЯ ПРОТИВ ДЕНГЕ", "unit": "%",
     "bars": [["Меньше случаев денге", 77], ["Меньше госпитализаций", 86]], "note": "NEJM, 2021"})
add("real", "Есть и более смелая идея — генный драйв: изменённый ген передаётся почти всему потомству и за несколько поколений расходится по популяции малярийных комаров. Пока такие комары живут только в лабораториях.",
    {"kind": "bigtext", "text": "ГЕННЫЙ ДРАЙВ", "sub": "пока только в лабораториях"})
add("real", "Похожий метод уже применяют в Бразилии и других странах.", "img:brazil_city", "БРАЗИЛИЯ И ДРУГИЕ СТРАНЫ")
add("real", "А в октябре две тысячи двадцать пятого года комаров впервые нашли даже в Исландии. Теперь единственное место на Земле без комаров — Антарктида.",
    "img:iceland", "ИСЛАНДИЯ, 2025")
add("real", "С потеплением комары расселяются всё дальше на север.", "img:heat", "ВСЁ ДАЛЬШЕ НА СЕВЕР")

# ---------------------------------------------------------------- КАК ЗАЩИТИТЬСЯ
add("now", "Как защититься.", "card")
add("now", "Пока комары с нами, вот пять простых правил.",
    {"kind": "list", "title": "КАК ЗАЩИТИТЬСЯ ОТ КОМАРОВ", "color": "blue",
     "items": ["Репеллент на кожу", "Москитная сетка", "Светлая закрытая одежда", "Без стоячей воды",
               "Врач перед поездкой"]})
add("now", "Многие комары особенно активны в сумерках и ночью, так что вечером защищайся тщательнее.", "img:dusk_lake",
    "ОСТОРОЖНО: СУМЕРКИ")
add("now", "Первое: репеллент на открытую кожу — строго по инструкции.", "img:repellent", "1 · РЕПЕЛЛЕНТ")
add("now", "Второе: москитная сетка на окнах и над кроватью.", "img:window_net", "2 · СЕТКА")
add("now", "Третье: светлая одежда с длинными рукавами.", "img:hikers", "3 · ЗАКРЫТАЯ ОДЕЖДА")
add("now", "Четвёртое: убери стоячую воду возле дома, ведь в ней выводятся личинки.", "img:standing_water",
    "4 · БЕЗ СТОЯЧЕЙ ВОДЫ")
add("now", "И пятое: перед поездкой в тропики спроси врача о прививках и защите от малярии.", "img:vaccine",
    "5 · ВРАЧ ПЕРЕД ПОЕЗДКОЙ")
add("now", "И не расчёсывай укусы: так в ранку легче занести инфекцию.", "img:itch", "НЕ РАСЧЁСЫВАЙ")
add("now", "Комар крошечный, но убивает больше людей, чем акулы, змеи и волки, вместе взятые.",
    {"kind": "bigtext", "text": "КРОШЕЧНЫЙ, НО САМЫЙ ОПАСНЫЙ", "sub": "больше, чем акулы, змеи и волки вместе"})
add("now", "Если было интересно, подпишись на канал и напиши в комментариях: ты бы хотел, чтобы комары исчезли навсегда?",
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
    print("фото-кадров:", len(used), "| повторы ключей:", dup or "нет")


if __name__ == "__main__":
    build()
