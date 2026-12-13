"""Сценарий и раскадровка «Что если отказаться от сахара?» — единый источник.

python shots.py  →  build/shots.json, script_voiceover.txt, storyboard.md
Визуал: "img:<ключ>" — реальное фото (PD12M: Public Domain / CC0), "card" — заставка раздела,
или словарь инфографики {"kind": ...}. Каждый ключ фото используется один раз — фото не повторяются.
Здесь же поиск фото для шортса «Сок или газировка» (ключи sh_*).
"""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TITLE = "Что если отказаться от сахара?"

NOPPL = r"people|\bman\b|woman|person|crowd|child|boy|girl"
PD_QUERIES = {
    # --- длинный ролик
    "sugar_cubes": {"all": [r"sugar cubes?|cubes of sugar|lumps of sugar"], "not": r"painting|drawing|text"},
    "library_journals": {"all": [r"(old|antique|vintage) (books|journals|magazines)|bookshelves|library shelves|stacks of books"], "not": NOPPL + r"|painting|drawing"},
    "old_letters": {"all": [r"(old|vintage|antique) (letters?|documents?|papers|typewritten)|typewriter|archive|folders? (of|with) papers"], "not": NOPPL + r"|map|painting|drawing|stamp"},
    "candy_shelf": {"all": [r"candy|candies|sweets|chocolate bars|confectionery|lollipops", r"shelves|shelf|store|shop|display|rows"], "not": NOPPL},
    "donuts": {"all": [r"donuts?|doughnuts?|cupcakes?|pastries|eclairs|macarons"], "not": NOPPL + r"|toy|painting|drawing|sign|logo"},
    "tea_cookies": {"all": [r"cup of tea|tea cup|teacup|mug of tea", r"cookies?|biscuits?|cake|sugar|sweets"], "not": NOPPL + r"|painting|drawing"},
    "chocolate": {"all": [r"chocolate", r"pieces|bar|chunks|broken|squares|close-up|close up"], "not": NOPPL + r"|cake|ice cream|drink|shop|sign|painting"},
    "teeth": {"all": [r"toothbrush|toothbrushes|toothpaste|dentist|dental|teeth"], "not": r"painting|drawing|skull|fossil|animal|horse|shark|comb|saw|gear"},
    "supermarket_aisle": {"all": [r"supermarket|grocery store|grocery aisle", r"aisle|shelves|products|packaged"], "not": NOPPL + r"|parking|exterior|sign|building|logo"},
    "ketchup": {"all": [r"ketchup|tomato sauce bottle|sauce bottles"], "not": NOPPL + r"|painting|drawing|logo"},
    "kids_lunch": {"all": [r"(children|kids|students|boys|girls)", r"lunch|eating|meal|school cafeteria|food tray"], "not": r"painting|drawing|black and white|old photo"},
    "pudding": {"all": [r"dessert|pudding|mousse|custard|parfait|tiramisu|panna cotta", r"glass|cups?|jar|bowl|spoon|cream|plate"], "not": NOPPL + r"|tree|plant|leaves|ice cream cone|shop|sign"},
    "tea_cup": {"all": [r"cup of tea|teacup|tea cup|tea pot|teapot", r"saucer|table|steam|spoon|wooden"], "not": NOPPL + r"|painting|drawing|cookies|biscuits|museum|porcelain collection"},
    "cola_can": {"all": [r"(soda|soft drink|cola|coca-cola|pepsi) (can|cans|bottle|bottles)|cans of (soda|cola)|aluminum cans?"], "not": NOPPL + r"|painting|recycling|crushed|trash|garbage|sign|logo|vending"},
    "glucose_meter": {"all": [r"glucose meter|glucometer|blood sugar|blood glucose|glucose (test|monitor)"], "not": r"painting|drawing|chart"},
    "water_glass": {"all": [r"glass of water|glass filled with water|glass of clear water|water glass|glasses of water"], "not": NOPPL + r"|painting|window|building|lake|sea"},
    "brown_sugar": {"all": [r"brown sugar|cane sugar|raw sugar|demerara|muscovado"], "not": NOPPL + r"|field|plantation|plants|harvest|painting"},
    "honey": {"all": [r"jar of honey|honey jars?|honey dipper|honey dripping|honey pouring|spoon of honey|pot of honey|honeycomb with honey"], "not": NOPPL + r"|bees? on|beekeeper|hive frame|painting"},
    "fruits": {"all": [r"fruits?|apples|oranges|bananas|berries|grapes", r"bowl|basket|market|stall|table|assortment|colorful"], "not": NOPPL + r"|painting|drawing|still life|juice"},
    "juice_glass": {"all": [r"orange juice|glass of juice|fruit juice|juice glass|apple juice"], "not": NOPPL + r"|painting|drawing|bottle factory"},
    "water_bottle": {"all": [r"bottle of water|water bottles?|bottled water|carafe of water|jug of water|pitcher of water"], "not": NOPPL + r"|trash|waste|beach|meeting|conference|table with men|podium|microphone|soldiers"},
    "food_label": {"all": [r"nutrition facts|nutrition label|nutritional information|ingredients (list|label)|list of ingredients|food packaging"], "not": r"painting|drawing"},
    "tea_spoon": {"all": [r"spoon|teaspoon|spoonful", r"sugar|tea|coffee"], "not": NOPPL + r"|painting|drawing|silver collection|museum"},
    "fruit_bowl": {"all": [r"walnuts|almonds|hazelnuts|cashews|pistachios|mixed nuts|bowl of nuts"], "not": NOPPL + r"|tree|squirrel|painting|blossom|flowers"},
    "washington": {"all": [r"washington|capitol|government building|federal building"], "not": NOPPL + r"|painting|drawing|map|statue|monument|black and white|state|university|street sign"},
    "soda_bottle": {"all": [r"(soda|cola|soft drink|coca-cola|pepsi|lemonade) bottles?|plastic bottles? of (soda|cola)"], "not": NOPPL + r"|painting|drawing|recycling|trash|garbage|vending|museum|factory|logo"},
    "cereal": {"all": [r"cereal|cornflakes|corn flakes|breakfast cereal|granola|muesli"], "not": NOPPL + r"|painting|drawing|field|crop|grain field|harvest|wheat field"},
    "snacks": {"all": [r"snacks?|chips|crisps|crackers|pretzels|popcorn"], "not": NOPPL + r"|painting|drawing|shop sign|logo"},
    "kids_party": {"all": [r"(children|kids)", r"party|birthday|celebration|balloons|cake"], "not": r"painting|drawing|black and white|old photo"},
    "smile": {"all": [r"smil(e|ing)|white teeth|healthy teeth", r"teeth|dental|dentist|toothbrush"], "not": r"painting|drawing|skull|animal|horse|dog|cat|monkey|black and white"},
    "cake": {"all": [r"(piece|slice) of cake|cake slice|birthday cake|chocolate cake|cheesecake"], "not": NOPPL + r"|painting|drawing|shop|sign"},
    # --- шортс «Сок или газировка»
    "sh_orange_juice": {"all": [r"glass of orange juice|orange juice in a glass|freshly squeezed orange juice|glasses of orange juice|orange juice and oranges"], "not": NOPPL + r"|painting|plate of|meal|pancakes|breakfast table"},
    "sh_grape_juice": {"all": [r"grape juice|glass of (red )?grape|purple juice", r""], "not": NOPPL + r"|painting|drawing|wine bottle|winery|logo"},
    "sh_grapes": {"all": [r"grapes|bunch of grapes|grape cluster|vineyard"], "not": NOPPL + r"|painting|drawing|wine bottle|logo|statue"},
    "sh_apple_juice": {"all": [r"apple juice|cider|glass of apple"], "not": NOPPL + r"|painting|drawing|logo|bottle factory|vinegar"},
    "sh_apples": {"all": [r"apples?", r"red|green|tree|basket|fresh|harvest|orchard"], "not": NOPPL + r"|painting|drawing|logo|iphone|computer|pie"},
    "sh_cola_glass": {"all": [r"cola|soda|soft drink|coca-cola|fizzy", r"glass|ice|bubbles|straw|poured|pouring"], "not": NOPPL + r"|painting|drawing|logo|sign|vending|bottling plant"},
    "sh_soda_cans": {"all": [r"(soda|soft drink|cola|coca-cola|pepsi|sprite|fanta) (cans?|bottles?)"], "not": NOPPL + r"|painting|drawing|recycling|crushed|trash|garbage|sign|vending|museum"},
    "sh_sugar_spoon": {"all": [r"sugar cubes?|cube sugar|sugar lumps?|spoonful of sugar|spoon of sugar|sugar bowl|granulated sugar|white sugar"], "not": NOPPL + r"|plantation|cane field|beet|factory|painting"},
    "sh_oranges": {"all": [r"oranges|orange fruit|citrus|tangerines", r"tree|basket|crate|sliced|cut|halves|fresh"], "not": NOPPL + r"|painting|drawing|juice|logo"},
    "sh_oranges2": {"all": [r"oranges|orange fruit|tangerines|mandarins|citrus fruits?", r"sliced|halves|cut|bowl|basket|crate|pile|market|fresh"],
                    "not": NOPPL + r"|fly|flies|insect|bee|wasp|ant|painting|drawing|juice|logo|tree"},
}
PD_BAD = (r"painting|drawing|illustration|engraving|lithograph|sketch|diagram|poster|postcard|stamp|cartoon|"
          r"watercolor|etching|woodcut|print of|map of|logo|coin|toy|miniature|lego|figurine")
ASSETS = {k: k for k in PD_QUERIES}

KEYWORDS = ["сахар", "сладк", "гарвард", "жир", "кариес", "зуб", "кетчуп", "печен", "пудинг", "кол", "диабет",
            "вода", "мёд", "фрукт", "сок", "заменител", "этикетк", "воз", "калори"]

SECTIONS = [
    ("hook", "", "mystery"),
    ("day1", "ДЕНЬ 1", "mystery"),
    ("week1", "НЕДЕЛЯ 1", "tense"),
    ("month3", "3 МЕСЯЦА", "upbeat"),
    ("year1", "ГОД 1", "epic"),
    ("myths", "МИФЫ", "tense"),
    ("how", "КАК СОКРАТИТЬ", "upbeat"),
]
S = {k: [] for k, _, _ in SECTIONS}


def add(sec, text, visual, onscreen="", **kw):
    S[sec].append({"text": text, "visual": visual, "onscreen": onscreen, **kw})


# ---------------------------------------------------------------- ХУК: 1965
add("hook", "В тысяча девятьсот шестьдесят пятом году американские сахарные промышленники тайно заплатили трём учёным из Гарварда.",
    "img:sugar_cubes", "1965: ТАЙНАЯ СДЕЛКА")
add("hook", "Шесть с половиной тысяч долларов — по нынешним деньгам почти пятьдесят тысяч.",
    {"kind": "counter", "label": "ЗАПЛАТИЛИ УЧЁНЫМ", "from": 0, "to": 6500, "prefix": "$", "note": "≈ $50 000 в ценах 2016 года"})
add("hook", "В тысяча девятьсот шестьдесят седьмом году их обзор в престижном медицинском журнале назвал главным виновником болезней сердца жир, а роль сахара преуменьшил.",
    "img:library_journals", "ВИНОВАТ ЖИР?")
add("hook", "О деньгах сахарной индустрии в статье не было ни слова. Правда всплыла только в две тысячи шестнадцатом году, когда исследователи нашли старые письма.",
    "img:old_letters", "ПРАВДА — В 2016 ГОДУ")
add("hook", "А один из авторов того обзора позже возглавил отдел питания в Министерстве сельского хозяйства США и помогал готовить первые государственные советы по питанию.",
    "img:washington", "ВЛИЯНИЕ НА ДЕСЯТИЛЕТИЯ")
add("hook", "Десятилетиями мир боролся с жирной едой, а сладкое оставалось в тени.", "img:candy_shelf", "САХАР В ТЕНИ")
add("hook", "Так что будет, если отказаться от сахара? Проживём это шаг за шагом: первый день, неделю, три месяца и год.",
    {"kind": "timeline", "title": "БЕЗ САХАРА", "items": ["ДЕНЬ 1", "НЕДЕЛЯ", "3 МЕСЯЦА", "ГОД"]})
add("hook", "А ещё разберём мифы про мёд, фрукты и сахарозаменители и узнаем, как сократить сахар без мучений.",
    "img:donuts", "МИФЫ И СОВЕТЫ")
add("hook", "Важно: речь о добавленном сахаре, а не о фруктах и молоке. И это не медицинский совет: при диабете и других болезнях сначала поговори с врачом.",
    {"kind": "bigtext", "text": "ДОБАВЛЕННЫЙ САХАР", "sub": "не фрукты и не молоко · не медицинский совет"})

# ---------------------------------------------------------------- ДЕНЬ 1
add("day1", "День первый.", "card")
add("day1", "Утро без сладкого чая, без печенья и газировки. Первое, что замечают многие, — тягу к сладкому.",
    "img:tea_cookies", "ТЯНЕТ НА СЛАДКОЕ")
add("day1", "Сладкое запускает в мозге систему вознаграждения — ту, что отвечает за удовольствие. Поэтому без него поначалу непривычно.",
    "img:chocolate", "СИСТЕМА НАГРАДЫ")
add("day1", "Обычный сахар — это пара молекул: глюкоза и фруктоза. Глюкозу используют почти все клетки тела, а фруктозу перерабатывает в основном печень.",
    {"kind": "bigtext", "text": "ГЛЮКОЗА + ФРУКТОЗА", "sub": "фруктозу перерабатывает в основном печень"})
add("day1", "Но настоящей зависимости, как от наркотиков, у людей учёные не нашли: доказательств этому очень мало.",
    {"kind": "bigtext", "text": "САХАР — НЕ НАРКОТИК", "sub": "доказательств зависимости у людей мало (обзор, 2016)"})
add("day1", "Зато зубы отдыхают уже в первый день. После сладкого бактерии во рту за считанные минуты превращают сахар в кислоту, а она растворяет эмаль.",
    "img:teeth", "КИСЛОТА ПРОТИВ ЭМАЛИ")
add("day1", "По данным ВОЗ, кариес постоянных зубов есть примерно у двух миллиардов человек, и главная причина — сахар.",
    {"kind": "counter", "label": "ЛЮДЕЙ С КАРИЕСОМ", "from": 0, "to": 2, "prefix": "≈", "suffix": " МЛРД",
     "note": "ВОЗ: главная причина — свободный сахар"})

# ---------------------------------------------------------------- НЕДЕЛЯ 1
add("week1", "Неделя первая.", "card")
add("week1", "Первое открытие недели: сахар прячется почти везде.", "img:supermarket_aisle", "САХАР ВЕЗДЕ")
add("week1", "В ста граммах кетчупа — больше двадцати граммов сахара. Это четыре чайные ложки.", "img:ketchup",
    "КЕТЧУП: >20 Г САХАРА")
add("week1", "В пол-литровой бутылке колы — больше пятидесяти граммов сахара. Это весь дневной предел ВОЗ за один раз.",
    "img:soda_bottle", "0,5 Л КОЛЫ: >50 Г")
add("week1", "А в некоторых сухих завтраках сахар составляет четверть веса и больше.", "img:cereal", "ХЛОПЬЯ: ЧЕТВЕРТЬ — САХАР")
add("week1", "Он есть в сладких йогуртах, сухих завтраках, соусах и даже в колбасе. А на этикетке его прячут за словами «сироп», «декстроза», «мальтоза» и «патока».",
    {"kind": "list", "title": "ДРУГИЕ ИМЕНА САХАРА", "color": "red",
     "items": ["Сироп", "Декстроза", "Мальтоза", "Патока", "Фруктоза"]})
add("week1", "А в одном эксперименте в Калифорнии детям с ожирением на девять дней заменили сахар крахмалом, не меняя калорийность еды.",
    "img:kids_lunch", "ЭКСПЕРИМЕНТ: 9 ДНЕЙ")
add("week1", "Жира в печени у них стало почти вдвое меньше: в среднем было семь и две десятых процента, стало три и восемь десятых.",
    {"kind": "bigtext", "text": "7,2% → 3,8%", "sub": "жир в печени за 9 дней (Gastroenterology, 2017)"})
add("week1", "Калорий дети получали столько же, так что дело было именно в сахаре.",
    {"kind": "bigtext", "text": "ДЕЛО В САХАРЕ", "sub": "калорий — столько же, сахар заменили крахмалом"})

# ---------------------------------------------------------------- 3 МЕСЯЦА
add("month3", "Три месяца.", "card")
add("month3", "К этому времени меняется вкус. В эксперименте учёных из Филадельфии люди три месяца ели меньше сахара, а потом пробовали сладкий пудинг.",
    "img:pudding", "ЭКСПЕРИМЕНТ С ПУДИНГОМ")
add("month3", "Им он казался примерно на сорок процентов слаще, чем тем, кто ел как обычно.",
    {"kind": "counter", "label": "СЛАЩЕ НА ВКУС", "from": 0, "to": 40, "suffix": "%", "note": "Monell Center, 2016"})
add("month3", "Вкус подстраивается под меньшее количество сахара, и привычный сладкий чай потом может показаться приторным.",
    "img:tea_cup", "ВКУС ПЕРЕСТРАИВАЕТСЯ")
add("month3", "Многие замечают, что реже хочется перекусывать. Сладкие напитки дают много калорий, но почти не насыщают.",
    "img:snacks", "ЖИДКИЕ КАЛОРИИ НЕ НАСЫЩАЮТ")
add("month3", "Анализ исследований, сделанный по заказу ВОЗ, показал: когда люди едят меньше свободного сахара, их вес в среднем немного снижается, а когда больше — растёт.",
    {"kind": "bigtext", "text": "МЕНЬШЕ САХАРА — МЕНЬШЕ ВЕС", "sub": "в среднем, по анализу исследований для ВОЗ (BMJ, 2013)"})
add("month3", "А ещё — экономия калорий. Одна банка колы в день — это больше пятидесяти тысяч килокалорий за год.",
    {"kind": "counter", "label": "ККАЛ ЗА ГОД ОТ БАНКИ КОЛЫ В ДЕНЬ", "from": 0, "to": 51000, "prefix": ">",
     "note": "35 г сахара ≈ 140 ккал × 365 дней"})
add("month3", "В одной такой банке тридцать пять граммов сахара — семь чайных ложек.", "img:cola_can", "7 ЛОЖЕК В БАНКЕ")

# ---------------------------------------------------------------- ГОД 1
add("year1", "Год первый.", "card")
add("year1", "Через год главные изменения — те, которых не видно.", "img:glucose_meter", "НЕВИДИМЫЕ ПЕРЕМЕНЫ")
add("year1", "Большой анализ в Британском медицинском журнале показал: каждая ежедневная порция сладкого напитка связана с ростом риска диабета второго типа: по разным расчётам, на тринадцать и даже на восемнадцать процентов.",
    {"kind": "bigtext", "text": "+13–18% РИСКА ДИАБЕТА", "sub": "на каждую ежедневную порцию сладкого напитка (BMJ, 2015)"})
add("year1", "Это связь, а не прямое доказательство. Но совет у учёных один: сладких напитков — как можно меньше.",
    "img:water_glass", "МЕНЬШЕ СЛАДКИХ НАПИТКОВ")
add("year1", "Зато зубам точно легче. ВОЗ напоминает: чем больше сахара, тем выше риск кариеса — и так всю жизнь.",
    "img:smile", "МЕНЬШЕ КАРИЕСА")
add("year1", "А вот про кожу и сон честно скажем: доказательства пока слабые, и учёные ещё спорят.",
    {"kind": "bigtext", "text": "КОЖА И СОН?", "sub": "доказательств пока мало — учёные спорят"})
add("year1", "Сколько же можно? Всемирная организация здравоохранения советует, чтобы свободный сахар давал меньше десяти процентов калорий. Это около пятидесяти граммов в день.",
    {"kind": "bars", "title": "САХАР В ДЕНЬ, ГРАММОВ", "unit": " г",
     "bars": [["Предел ВОЗ", 50], ["Лучше — до", 25], ["Одна банка колы", 35]], "note": "для рациона ~2000 ккал"})
add("year1", "А для дополнительной пользы — меньше пяти процентов: примерно двадцать пять граммов, или шесть чайных ложек. Одна банка колы уже больше.",
    {"kind": "bigtext", "text": "6 ЧАЙНЫХ ЛОЖЕК", "sub": "≈ 25 г свободного сахара в день — с пользой (ВОЗ)"})

# ---------------------------------------------------------------- МИФЫ
add("myths", "Мифы.", "card")
add("myths", "Миф первый: коричневый сахар полезнее белого. На деле это тот же сахар с небольшой добавкой патоки.",
    "img:brown_sugar", "КОРИЧНЕВЫЙ = САХАР")
add("myths", "Миф второй: мёд — не сахар. Для ВОЗ мёд — такой же свободный сахар, а в столовой ложке мёда калорий даже больше, чем в ложке сахара.",
    "img:honey", "МЁД — ТОЖЕ САХАР")
add("myths", "Миф третий: фрукты вредны, как конфеты. Сахар в целых фруктах ВОЗ не ограничивает: в них есть клетчатка, и они хорошо насыщают.",
    "img:fruits", "ФРУКТЫ — МОЖНО")
add("myths", "А вот соки — другое дело: сахара в стакане сока почти столько же, сколько в газировке.", "img:juice_glass",
    "СОК ≈ ГАЗИРОВКА")
add("myths", "Миф четвёртый: от сахара дети становятся гиперактивными. Анализ исследований в журнале Американской медицинской ассоциации ещё в тысяча девятьсот девяносто пятом году этого не подтвердил.",
    "img:kids_party", "МИФ О ГИПЕРАКТИВНОСТИ")
add("myths", "Скорее, дело в шумных праздниках, где много сладкого, и в ожиданиях самих родителей.",
    {"kind": "bigtext", "text": "ДЕЛО НЕ В САХАРЕ", "sub": "праздники и ожидания родителей (JAMA, 1995)"})
add("myths", "И ещё один миф: сахарозаменители решают проблему. ВОЗ в две тысячи двадцать третьем году не советует использовать их, чтобы похудеть: надолго снизить вес они не помогают.",
    {"kind": "bigtext", "text": "ЗАМЕНИТЕЛИ — НЕ ВЫХОД", "sub": "ВОЗ, 2023: не помогают надолго снизить вес"})

# ---------------------------------------------------------------- КАК СОКРАТИТЬ
add("how", "Как сократить сахар.", "card")
add("how", "Вот пять простых шагов.",
    {"kind": "list", "title": "КАК СОКРАТИТЬ САХАР", "color": "blue",
     "items": ["Вода вместо сладких напитков", "Читай этикетки", "Сокращай постепенно", "Фрукты и орехи на виду",
               "Без фанатизма"]})
add("how", "Первое: замени сладкие напитки водой. Это самый быстрый способ убрать лишний сахар.", "img:water_bottle",
    "1 · ВОДА")
add("how", "Второе: читай этикетки. Состав пишут по убыванию: чем раньше в списке сахар, тем больше его в продукте.",
    "img:food_label", "2 · ЭТИКЕТКИ")
add("how", "Третье: сокращай постепенно. Сначала две ложки сахара в чай вместо трёх, потом одну.", "img:tea_spoon",
    "3 · ПОСТЕПЕННО")
add("how", "Четвёртое: держи на виду фрукты и орехи, а конфеты убери подальше.", "img:fruit_bowl", "4 · ФРУКТЫ НА ВИДУ")
add("how", "И пятое: не запрещай себе сладкое совсем. Кусочек торта по праздникам — не беда, главное, чтобы это было исключением.",
    "img:cake", "5 · БЕЗ ФАНАТИЗМА")
add("how", "Сахар не яд и не наркотик. Но его в нашей еде стало слишком много, и меньше сахара почти всегда значит больше здоровья.",
    {"kind": "bigtext", "text": "МЕНЬШЕ САХАРА", "sub": "больше здоровья"})
add("how", "Если было интересно, подпишись на канал и напиши в комментариях: смог бы ты прожить месяц без сахара?",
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
