"""Сценарий и раскадровка «Что если не есть?» — единый источник.

python shots.py  →  build/shots.json, script_voiceover.txt, storyboard.md
Ведущий — кот-учёный Шрёди (живёт в коробке): весь ролик в левом нижнем углу, рот двигается под голос.
"emo"/"pose" — эмоция и поза в кадре (тема еды: "fish" — рыбка в лапе, "bowl" — пустая миска, "sleepy" — слабость).
Визуал: "img:<ключ>" — реальное фото (PD12M: Public Domain / CC0), "card" — заставка раздела,
или словарь инфографики {"kind": ...}. Каждый ключ фото используется один раз.
"""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TITLE = "Что если не есть?"
MASCOT = {"key": "shredi", "scale": 0.58, "x": 20, "sink": 16, "ss": 2}

NOART = r"painting|drawing|toy|logo|billboard|advertisement|poster|museum|statue|sculpture|figurine|netsuke|carved"
NOBW = r"|black and white|old photo|vintage"
PEOPLE = r"|\bman\b|\bwoman\b|person|people|girl|boy|child"
PD_QUERIES = {
    "dundee": {"all": [r"hospital room|hospital ward", r"black and white|old photo"], "not": NOART + r"|abandoned|war|soldier|ruin|bandage"},
    "empty_plate": {"all": [r"napkins and silverware|napkin and silverware|silverware neatly|table setting|place setting|set table"], "not": NOART + PEOPLE + r"|food|cake|pie|meat|pizza|salad|pasta|rice|soup|bread|sandwich|wedding"},
    "tea_cup": {"all": [r"cup of tea|teacup|tea cup|cup of coffee|coffee cup|mug of"], "not": NOART + NOBW + PEOPLE + r"|cake|cookie|biscuit|set of|collection|shop"},
    "vitamins": {"all": [r"vitamins?|pills|capsules|tablets|medication|medicine"], "not": NOART + NOBW + PEOPLE + r"|stone tablet|clay tablet|cuneiform|ipad|tablet computer|bottle label|pharmacy sign|museum"},
    "scale": {"all": [r"bathroom scales?|weighing scales?|body weight|weight scale|scales? for weighing|kitchen scales?"], "not": NOART + NOBW + PEOPLE + r"|fish scale|map|justice"},
    "cat_eating": {"all": [r"\bcats?\b|kitten", r"eating|food|bowl|feeding|fish"], "not": NOART + NOBW + r"|dog|lion|tiger|leopard|cheetah|catfish|caterpillar|catkin|cattle"},
    "clock": {"all": [r"\bclocks?\b", r"wall|alarm|face|hands|time|kitchen|old"], "not": NOART + NOBW + PEOPLE + r"|tower|church|cathedral|station|town hall|sundial|street"},
    "bread": {"all": [r"\bbread\b|loaf|loaves|baguette", r"fresh|loaf|sliced|bakery|wheat|rye|crust|board"], "not": NOART + NOBW + PEOPLE + r"|sandwich|burger|tree|fruit|map"},
    "fridge": {"all": [r"refrigerator|fridge"], "not": NOART + NOBW + PEOPLE + r"|magnet|truck|car|factory|abandoned|dump|street"},
    "butter": {"all": [r"\bbutter\b|lard|olive oil|cooking oil", r"block|stick|knife|dish|bottle|glass|pat|fresh"], "not": NOART + NOBW + PEOPLE + r"|butterfly|buttercup|peanut|cake|cookie|tree|grove"},
    "brain": {"all": [r"\bbrains?\b", r"mri|scan|model|anatom|human|ct\b|x-ray|specimen"], "not": NOART + r"|coral|cauliflower|cartoon|logo"},
    "microscope": {"all": [r"\bmicroscopes?\b", r"lab|laborator|scientist|slide|research|lens"], "not": NOART + NOBW + r"|museum|antique|toy"},
    "yeast": {"all": [r"\byeast\b|sourdough|bread dough|\bdough\b"], "not": NOART + NOBW + PEOPLE + r"|pizza|cookie|cake|beer label"},
    "potatoes": {"all": [r"potato", r"pile|bag|raw|fresh|basket|sack|harvest|boiled"], "not": NOART + NOBW + PEOPLE + r"|chips|fries|beetle|field|flower|plant|salad"},
    "soup_bowl": {"all": [r"\bsoup\b|broth", r"bowl|plate|spoon|pot"], "not": NOART + NOBW + PEOPLE + r"|tureen|kitchen|restaurant|menu|can|label"},
    "glass_water": {"all": [r"faucet with water (coming out|dripping)|water dripping from|pouring water from a bottle into a glass"], "not": NOART + r"|car|horse|wallaby|cemetery|hard hats|pipe"},
    "hospital_drip": {"all": [r"hospital room with|hospital bed", r"beds?|curtains|chair"], "not": NOART + NOBW + PEOPLE + r"|abandoned|war|soldier|bandage"},
    "penguin": {"all": [r"emperor penguins?|aptenodytes forsteri"], "not": NOART + r"|king penguin|zoo|aquarium|chick only"},
    "bear": {"all": [r"\bbears?\b", r"brown|grizzly|black bear|sleeping|den|resting|lying"], "not": NOART + NOBW + r"|teddy|polar|koala|gummy|sun bear|bearded|bear market|beard|zoo|cage"},
    "cat_sleepy": {"all": [r"\bcats?\b|kitten", r"sleeping|asleep|napping|lying|resting|curled"], "not": NOART + NOBW + r"|dog|lion|tiger|leopard|cheetah|catfish|caterpillar|catkin|cattle"},
    "salad": {"all": [r"leafy vegetables|green vegetables|lettuce|salad greens|fresh salad|bowl of salad|green salad"], "not": NOART + NOBW + PEOPLE + r"|fries|meat|sausage|fish|market|stall|garden|field|shop|store|farm|pizza|burger|noodles|cat|dog"},
    "eggs": {"all": [r"\beggs?\b", r"boiled|fried|chicken eggs|carton|basket|bowl|breakfast|white|brown"], "not": NOART + NOBW + PEOPLE + r"|bird|nest|turtle|insect|easter|painted|fish|frog|snail|ostrich"},
    "doctor": {"all": [r"stethoscope"], "not": NOART + NOBW + r"|cartoon|military|soldier|sign|dog|cat|oxygen mask|blanket|suits"},
    "breakfast": {"all": [r"breakfast|oatmeal|porridge|meal on a table|dinner table"], "not": NOART + NOBW + PEOPLE + r"|restaurant sign|menu|hotel lobby"},
    "fish_plate": {"all": [r"\bfish\b", r"plate|grilled|fried|dish|cooked|baked|salmon|meal"], "not": NOART + NOBW + PEOPLE + r"|market|aquarium|underwater|reef|swimming|catch|boat|river|lake|sea|ocean|net|fishing"},
}
PD_BAD = (r"painting|drawing|illustration|engraving|lithograph|sketch|diagram|poster|postcard|stamp|cartoon|"
          r"watercolor|etching|woodcut|print of|map of|logo|coin|toy|miniature|lego|figurine|artist's|rendering|concept art|"
          r"specimen|herbarium")
ASSETS = {k: k for k in PD_QUERIES}

KEYWORDS = ["ед", "еда", "голод", "жир", "мозг", "кетон", "глюкоз", "гликоген", "грелин", "вес", "килограмм", "калори",
            "ангус", "барбьери", "пингвин", "медвед", "кот", "шрёди", "миск", "рыб", "дней", "дня", "месяц", "лет",
            "процент", "вод", "витамин", "врач", "аутофаги", "осуми", "миннесот", "16"]

SECTIONS = [
    ("hook", "", "mystery"),
    ("day1", "1 ДЕНЬ", "calm"),
    ("day3", "3 ДНЯ", "tense"),
    ("month", "1 МЕСЯЦ", "mystery"),
    ("limit", "ПРЕДЕЛ", "tense"),
    ("animals", "ЧЕМПИОНЫ ГОЛОДА", "epic"),
    ("if168", "16:8", "mystery"),
    ("how", "КАК НЕ НАВРЕДИТЬ", "upbeat"),
]
S = {k: [] for k, _, _ in SECTIONS}


def add(sec, text, visual, onscreen="", **kw):
    S[sec].append({"text": text, "visual": visual, "onscreen": onscreen, **kw})


# ---------------------------------------------------------------- ХУК: Ангус Барбьери
add("hook", "Шотландия, город Данди, тысяча девятьсот шестьдесят пятый год. В больницу приходит двадцатисемилетний Ангус Барбьери. Он весит двести семь килограммов и просит врачей помочь ему похудеть.",
    "img:dundee", "ШОТЛАНДИЯ · 1965", emo="surprised")
add("hook", "Врачи соглашаются на короткое лечебное голодание. Но Ангусу так понравился результат, что он решил не останавливаться. И не ел — ничего — триста восемьдесят два дня.",
    {"kind": "bigtext", "text": "382 ДНЯ БЕЗ ЕДЫ", "sub": "Ангус Барбьери, 27 лет, 207 кг · 1965–1966"}, emo="scared")
add("hook", "Всё это время он пил только воду, чай, кофе и минералку, а ещё принимал витамины и дрожжи. Почти весь год он жил дома и регулярно приходил в больницу на анализы.",
    "img:tea_cup", "ТОЛЬКО ВОДА, ЧАЙ, КОФЕ И ВИТАМИНЫ", emo="thinking")
add("hook", "И к концу этого голодания весил восемьдесят два килограмма. Минус сто двадцать пять.",
    {"kind": "counter", "label": "КИЛОГРАММОВ СБРОСИЛ АНГУС", "from": 0, "to": 125, "prefix": "−", "note": "207 → 82 кг · Postgraduate Medical Journal, 1973"},
    emo="surprised", pose="point")
add("hook", "Его голодание попало в Книгу рекордов Гиннесса как самое долгое в истории. Но повторять это нельзя — и скоро станет понятно почему.",
    "img:scale", "РЕКОРД ГИННЕССА — НЕ ПОВТОРЯТЬ", emo="neutral")
add("hook", "Так что будет, если перестать есть? Через день, через три дня, через месяц? Сегодня разберём, как тело переходит на запасной бак, почему пингвины голодают месяцами и работает ли модное интервальное голодание. А в конце — пять правил, как не навредить себе.",
    {"kind": "timeline", "title": "БЕЗ ЕДЫ", "items": ["1 ДЕНЬ", "3 ДНЯ", "1 МЕСЯЦ", "382 ДНЯ"]}, emo="thinking", pose="think")
add("hook", "Привет, я Шрёди, кот-учёный из коробки. Скажу сразу: мне голодать нельзя. Если кошка не ест пару дней, у неё может начаться опасная болезнь печени. Так что этот выпуск я веду с рыбкой в лапах.",
    "img:cat_eating", "КОШКАМ ГОЛОДАТЬ НЕЛЬЗЯ", emo="happy", pose="fish")
add("hook", "А за людьми без еды я понаблюдаю с научным интересом. Поехали!",
    "img:empty_plate", "ЧТО ЕСЛИ НЕ ЕСТЬ?", emo="excited", pose="bowl")

# ---------------------------------------------------------------- 1 ДЕНЬ
add("day1", "Один день.", "card", emo="excited", pose="hands_up")
add("day1", "Первые часы тело живёт на том, что ты съел. Потом оно лезет в кладовку — запасы гликогена в печени и мышцах. Это такой упакованный сахар.",
    "img:bread", "ПЕРВЫЙ ЗАПАС — ГЛИКОГЕН", emo="neutral")
add("day1", "Только кладовка эта маленькая. По разным оценкам, гликогена у взрослого мужчины всего от двухсот пятидесяти до пятисот граммов. А одному мозгу нужно около ста двадцати граммов глюкозы в сутки.",
    {"kind": "bigtext", "text": "250–500 Г", "sub": "весь запас гликогена · мозгу нужно ≈ 120 г глюкозы в сутки"}, emo="surprised", pose="point")
add("day1", "Зато голод приходит волнами, как по расписанию. Гормон голода грелин перед привычным временем еды подскакивает почти вдвое.",
    "img:clock", "ГРЕЛИН ПЕРЕД ЕДОЙ — ПОЧТИ ×2", emo="surprised")
add("day1", "И вот что интересно: если не поесть, волна всё равно спадает сама. Учёные проверили: даже за сутки без еды грелин скачет по тому же графику, будто ты завтракаешь, обедаешь и ужинаешь.",
    {"kind": "bigtext", "text": "ГОЛОД ПРИХОДИТ ВОЛНАМИ", "sub": "и отступает сам · грелин держит «расписание» даже без еды"}, emo="thinking", pose="think")
add("day1", "Вот почему на диете тяжелее всего в обычное время обеда. Мой желудок, например, точно знает, когда открывается холодильник.",
    "img:fridge", "ТЯЖЕЛЕЕ ВСЕГО — В ПРИВЫЧНОЕ ВРЕМЯ ЕДЫ", emo="happy", pose="bowl")

# ---------------------------------------------------------------- 3 ДНЯ
add("day3", "Три дня.", "card", emo="neutral", pose="hands_up")
add("day3", "Гликоген на исходе, и тело берётся за главный запас — жир. Печень перерабатывает его в кетоновые тела. Это запасное топливо, которое могут сжигать даже клетки мозга.",
    "img:butter", "ЖИР → КЕТОНОВЫЕ ТЕЛА", emo="thinking")
add("day3", "Этот режим называют кетозом. Первые дни перестройки многим даются тяжело: слабость, головная боль, настроение на нуле.",
    {"kind": "bigtext", "text": "КЕТОЗ", "sub": "тело переходит на жир · первые дни — слабость и головная боль"}, emo="sleepy")
add("day3", "В тысяча девятьсот шестьдесят седьмом году американские учёные выяснили: у пациентов, которые голодали пять-шесть недель, главным топливом для мозга становится уже не глюкоза, а кетоны. Мозг буквально переходит на жир.",
    "img:brain", "МОЗГ ПЕРЕХОДИТ НА КЕТОНЫ · 1967", emo="surprised")
add("day3", "Ещё при голодании в клетках усиливается аутофагия — «самопоедание». Клетка разбирает старые и сломанные детали на запчасти и топливо.",
    "img:microscope", "АУТОФАГИЯ — «САМОПОЕДАНИЕ» КЛЕТКИ", emo="surprised", pose="point")
add("day3", "Механизм аутофагии японский биолог Ёсинори Осуми изучал на голодающих дрожжах. В две тысячи шестнадцатом году он получил за это Нобелевскую премию.",
    "img:yeast", "НОБЕЛЕВСКАЯ ПРЕМИЯ 2016 · ЁСИНОРИ ОСУМИ", emo="excited")
add("day3", "Только не верьте роликам, где голодание «омолаживает весь организм». Как аутофагия работает у голодающих людей, изучено пока мало, и чудес наука не обещает.",
    {"kind": "bigtext", "text": "«ОМОЛОЖЕНИЕ»? НЕ ДОКАЗАНО", "sub": "у людей аутофагию при голодании изучено мало"}, emo="thinking", pose="shrug")

# ---------------------------------------------------------------- 1 МЕСЯЦ
add("month", "Один месяц.", "card", emo="surprised", pose="hands_up")
add("month", "Что долгий голод делает с человеком, показал знаменитый эксперимент. Миннесота, тысяча девятьсот сорок четвёртый год. Тридцать шесть молодых мужчин-добровольцев согласились полгода жить впроголодь.",
    {"kind": "counter", "label": "ДОБРОВОЛЬЦЕВ · МИННЕСОТА, 1944", "from": 0, "to": 36, "note": "полгода впроголодь · Keys et al., 1950"}, emo="thinking")
add("month", "Им урезали питание примерно до полутора тысяч калорий в день. Учёные хотели понять, как лучше выхаживать людей, переживших голод Второй мировой войны.",
    "img:potatoes", "≈ 1570 ККАЛ В ДЕНЬ · 24 НЕДЕЛИ", emo="neutral")
add("month", "За двадцать четыре недели добровольцы потеряли в среднем четверть своего веса.",
    {"kind": "bars", "title": "ВЕС ДОБРОВОЛЬЦЕВ", "unit": "%", "bars": [["До эксперимента", 100], ["Через 24 недели", 75]],
     "note": "Миннесотский эксперимент, 1944–1945"}, emo="surprised", pose="point")
add("month", "Но сильнее всего изменилась психика. Мужчины постоянно думали и говорили о еде, у многих появились тревога и депрессия, они замыкались в себе и сторонились людей.",
    "img:soup_bowl", "ВСЕ МЫСЛИ — О ЕДЕ", emo="scared")
add("month", "И даже когда их снова начали нормально кормить, первые недели многим становилось только хуже. Привычное отношение к еде возвращалось месяцами.",
    {"kind": "bigtext", "text": "ВОССТАНОВЛЕНИЕ — МЕСЯЦАМИ", "sub": "после голода психике нужно время"}, emo="sleepy")

# ---------------------------------------------------------------- ПРЕДЕЛ
add("limit", "Сколько можно без еды?", "card", emo="scared", pose="hands_up")
add("limit", "Без воды человек обычно не проживёт и недели. Без еды, если пить воду, — от месяца до двух, смотря какие у тела запасы.",
    "img:glass_water", "БЕЗ ВОДЫ — ДНИ, БЕЗ ЕДЫ — НЕДЕЛИ", emo="neutral")
add("limit", "Печальный пример — голодовки. В тысяча девятьсот восемьдесят первом году десять человек, объявивших голодовку, умерли через сорок шесть — семьдесят три дня без еды.",
    {"kind": "bigtext", "text": "46–73 ДНЯ", "sub": "через столько умерли участники голодовки 1981 года"}, emo="scared")
add("limit", "Как же Ангус продержался больше года? У него был огромный запас жира — он сбросил сто двадцать пять килограммов. А ещё витамины, соли и постоянные анализы под присмотром врачей.",
    "img:vitamins", "ЗАПАС ЖИРА + ВИТАМИНЫ + ВРАЧИ", emo="thinking", pose="think")
add("limit", "У человека с обычным весом таких запасов просто нет. Поэтому повторять подобное смертельно опасно.",
    {"kind": "bigtext", "text": "НЕ ПОВТОРЯТЬ", "sub": "у человека с обычным весом таких запасов нет"}, emo="scared")
add("limit", "Опасен даже выход из голода. Если после долгого голодания сразу наесться, может начаться синдром возобновлённого питания: соли в крови резко скачут, и может отказать сердце. Поэтому таких людей кормят в больнице — понемногу и под контролем.",
    "img:hospital_drip", "СИНДРОМ ВОЗОБНОВЛЁННОГО ПИТАНИЯ", emo="scared")

# ---------------------------------------------------------------- ЧЕМПИОНЫ ГОЛОДА
add("animals", "Чемпионы голода.", "card", emo="excited", pose="hands_up")
add("animals", "А вот кто голодает профессионально — императорские пингвины. Самец всю антарктическую зиму держит яйцо на лапах и ничего не ест.",
    "img:penguin", "ИМПЕРАТОРСКИЙ ПИНГВИН", emo="surprised")
add("animals", "Вместе с брачным сезоном его пост может длиться три-четыре месяца. За это время пингвин теряет почти половину веса.",
    {"kind": "counter", "label": "ДНЕЙ БЕЗ ЕДЫ У САМЦА ПИНГВИНА", "from": 0, "to": 115, "prefix": "до ", "note": "и минус до 45–50% веса"},
    emo="surprised", pose="point")
add("animals", "Медведи в спячке по пять месяцев и дольше не едят и не пьют. Они худеют за счёт жира, а мышцы почти не теряют: организм перерабатывает отходы обратно в белок.",
    "img:bear", "МЕДВЕДЬ: 5+ МЕСЯЦЕВ БЕЗ ЕДЫ И ВОДЫ", emo="thinking")
add("animals", "А кошкам голодать нельзя. Если кошка не ест два-три дня, жир хлынет в печень, и может начаться липидоз — смертельно опасная болезнь.",
    "img:cat_sleepy", "КОШКА НЕ ЕСТ 2 ДНЯ → К ВЕТЕРИНАРУ", emo="scared", pose="bowl")
add("animals", "Так что если ваш кот перестал есть — не ждите, сразу к ветеринару. Это я вам как кот говорю.",
    "img:fish_plate", "ЭТО Я ВАМ КАК КОТ ГОВОРЮ", emo="happy", pose="fish")

# ---------------------------------------------------------------- 16:8
add("if168", "А как же интервальное голодание?", "card", emo="thinking", pose="hands_up")
add("if168", "Сегодня модно не голодать днями, а просто есть в «окне». Например, восемь часов в день ешь, а шестнадцать — нет. Это схема шестнадцать на восемь.",
    {"kind": "bigtext", "text": "16:8", "sub": "16 часов без еды · 8 часов — окно для еды"}, emo="neutral")
add("if168", "Работает ли она? В две тысячи двадцатом году американские учёные проверили схему на ста шестнадцати взрослых. За двенадцать недель разница с теми, кто ел как обычно, оказалась статистически незначимой.",
    {"kind": "bars", "title": "ПОХУДЕНИЕ ЗА 12 НЕДЕЛЬ", "unit": "%", "bars": [["Обычный режим", 0.75], ["Схема 16:8", 1.17]],
     "note": "JAMA Internal Medicine, 2020 · разница незначима"}, emo="surprised", pose="point")
add("if168", "А в две тысячи двадцать втором году в Китае сравнили две группы. Обе ели меньше калорий, но одна — только в восьмичасовом окне. Через год похудели почти одинаково.",
    "img:breakfast", "ГЛАВНОЕ — СКОЛЬКО, А НЕ КОГДА · NEJM, 2022", emo="thinking", pose="think")
add("if168", "Вывод простой: интервальное голодание помогает, если из-за него ты в итоге ешь меньше. Кому-то так удобнее, и это нормально. Но волшебства тут нет.",
    {"kind": "bigtext", "text": "РАБОТАЕТ, ЕСЛИ ЕШЬ МЕНЬШЕ", "sub": "волшебства в «окне» нет"}, emo="happy", pose="shrug")

# ---------------------------------------------------------------- КАК НЕ НАВРЕДИТЬ
add("how", "Как не навредить себе.", "card", emo="happy", pose="hands_up")
add("how", "Голод — мощная штука, и шутить с ним не стоит. Вот пять простых правил.",
    {"kind": "list", "title": "5 ПРАВИЛ", "color": "blue",
     "items": ["Долгое голодание — только с врачом", "Подросткам — не голодать", "Пить воду", "Белок и овощи", "После голода — понемногу"]},
    emo="happy", pose="point")
add("how", "Первое: голодать дольше суток — только под присмотром врача. Второе: подросткам, беременным и людям с диабетом голодать нельзя совсем.",
    "img:doctor", "1–2 · ТОЛЬКО С ВРАЧОМ · ПОДРОСТКАМ НЕЛЬЗЯ", emo="neutral")
add("how", "Третье: пей воду — без воды тело сдаётся намного быстрее, чем без еды. Четвёртое: делай упор на белок, овощи и простую цельную еду — с ней сытость держится дольше.",
    "img:salad", "3–4 · ВОДА · БЕЛОК И ОВОЩИ", emo="happy")
add("how", "Пятое: если всё-таки долго не ел — не набрасывайся на еду. Начинай с небольших порций.",
    "img:eggs", "5 · ПОСЛЕ ГОЛОДА — ПОНЕМНОГУ", emo="thinking")
add("how", "И если мысли о еде и весе не отпускают, а голодать хочется, чтобы наказать себя, — обязательно поговори с близкими или с врачом. Это важно.",
    {"kind": "bigtext", "text": "ЭТО ВАЖНО", "sub": "мысли о еде и весе не отпускают — поговори с близкими или врачом"}, emo="neutral")
add("how", "Ангус Барбьери не ел триста восемьдесят два дня. Я не продержусь и двух. Если было интересно, подпишись и напиши в комментариях: ты пробовал интервальное голодание? А я пойду поем.",
    {"kind": "endcard"}, "ПОДПИШИСЬ", emo="happy", pose="fish")


def build():
    shots, n = [], 0
    for sec, card, mood in SECTIONS:
        for line in S[sec]:
            n += 1
            shots.append({"id": n, "section": sec, "section_title": card, "mood": mood, **line})
    out = ROOT / "build"
    out.mkdir(exist_ok=True)
    (out / "shots.json").write_text(json.dumps({"title": TITLE, "assets": ASSETS, "sections": SECTIONS, "mascot": MASCOT,
                                                "keywords": KEYWORDS, "shots": shots},
                                               ensure_ascii=False, indent=1), encoding="utf-8")
    paras = [" ".join(l["text"] for l in S[sec]) for sec, _, _ in SECTIONS]
    (ROOT / "script_voiceover.txt").write_text("\n\n".join(paras) + "\n", encoding="utf-8")
    kinds = {"list": "Инфографика-список", "counter": "Анимированный счётчик", "bars": "Анимированная диаграмма",
             "timeline": "Таймлайн", "bigtext": "Крупный текст", "factcard": "Карточка фактов с фото",
             "split": "Экран делится на две половины", "endcard": "Конечная заставка с кнопкой подписки"}
    rows = [f"# Раскадровка: «{TITLE}»", "", "Ведущий в кадре весь ролик — кот Шрёди (левый нижний угол): рыбка в лапе, пустая миска, слабость от голода.", "",
            "| № | Строка озвучки | Что на экране | Надпись на экране | Шрёди |", "|---|---|---|---|---|"]
    for s in shots:
        v = s["visual"]
        if v == "card":
            what, label = f"Заставка раздела «{s['section_title']}» (неон, глитч)", s["section_title"]
        elif isinstance(v, str):
            what, label = f"Фото: {v[4:]} (Ken Burns)", s["onscreen"]
        else:
            what = kinds.get(v["kind"], v["kind"])
            label = v.get("title") or v.get("text") or v.get("label") or s["onscreen"]
        cat = f"{s.get('emo', 'neutral')} / {s.get('pose', 'idle')}"
        rows.append(f"| {s['id']} | {s['text']} | {what} | {label} | {cat} |")
    (ROOT / "storyboard.md").write_text("\n".join(rows) + "\n", encoding="utf-8")
    words = sum(len(s["text"].split()) for s in shots)
    print(f"{len(shots)} кадров, {words} слов, {sum(len(s['text']) for s in shots)} символов")
    used = [s["visual"][4:] for s in shots if isinstance(s["visual"], str) and s["visual"].startswith("img:")]
    for s in shots:
        v = s["visual"]
        if isinstance(v, dict):
            used += [v[k] for k in ("photo", "left_photo", "right_photo") if v.get(k)]
    dup = {k for k in used if used.count(k) > 1}
    print("фото-кадров:", len(used), "| повторы ключей:", dup or "нет", "| без запроса:", set(used) - set(PD_QUERIES),
          "| запрос без кадра:", set(PD_QUERIES) - set(used))


if __name__ == "__main__":
    build()
