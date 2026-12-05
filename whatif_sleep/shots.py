"""Сценарий и раскадровка «Что если не спать 11 дней?» — единый источник.

python shots.py  →  build/shots.json, script_voiceover.txt, storyboard.md
Ведущий — кот-учёный Шрёди (живёт в коробке): весь ролик в левом нижнем углу, рот двигается под голос,
от главы к главе устаёт сильнее (поле "tired"), в конце засыпает. "emo"/"pose" — эмоция и поза в кадре.
Визуал: "img:<ключ>" — реальное фото (PD12M: Public Domain / CC0), "card" — заставка раздела,
или словарь инфографики {"kind": ...}. Каждый ключ фото используется один раз.
"""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TITLE = "Что если не спать 11 дней?"
MASCOT = {"key": "shredi", "scale": 0.52, "x": 22, "sink": 14, "ss": 2}

NOART = r"painting|drawing|toy|logo|billboard|advertisement|poster|museum|statue|sculpture|figurine|netsuke|carved"
NOBW = r"|black and white|old photo|vintage"
PD_QUERIES = {
    "san_diego": {"all": [r"san diego", r"skyline|downtown|city|harbor|bay|beach"], "not": NOART + NOBW + r"|carrier|ship|navy|uss|sailors|military|zoo|map"},
    "exam_old": {"all": [r"doctor|physician", r"examin|checking|check-up|checkup", r"\bman\b|patient|boy|young"], "not": NOART + r"|document|letter|dog|cat|animal|military|soldier"},
    "night_city": {"all": [r"city|skyline|downtown", r"at night|night view|nighttime", r"lights|illuminated"], "not": NOART + NOBW + r"|fireworks|people|crowd|street"},
    "night_laptop": {"all": [r"laptop|computer|desk lamp", r"at night|in the dark|dark room|dimly lit"], "not": NOART + NOBW + r"|stage|concert|police|car"},
    "sleeping_cat": {"all": [r"\bcats?\b|kitten", r"(is |are )?(sleeping|asleep|napping|curled up)"], "not": NOART + NOBW + r"|woman|\bman\b|lion|tiger|leopard|shoe"},
    "coffee_cup": {"all": [r"cup of coffee|coffee cup|mug of coffee|coffee mug", r"table|wooden|saucer|steam"], "not": NOART + NOBW + r"|insect|grasshopper|calamari|plate of|food items|man|woman"},
    "desk_sleep": {"all": [r"(man|woman|person|student|people) (is |are )?(sleeping|asleep|napping|dozing)", r"desk|table|chair|bench|train|bus|subway|metro|office"], "not": NOART + r"|homeless|sidewalk|street|dog|cat|bunk"},
    "highway_night": {"all": [r"highway|motorway|freeway", r"at night|night", r"light trails|headlights|long exposure|traffic"], "not": NOART + NOBW + r"|people walking|motorcycles"},
    "fog_forest": {"all": [r"forest|woods", r"fog|mist|foggy|misty", r"path|trail"], "not": NOART + NOBW + r"|people|person|\bman\b|woman|car"},
    "american_fb": {"all": [r"american football|football player|football players", r"helmet|jersey|uniform|game|field"], "not": NOART + NOBW + r"|army navy|banner|cheerleader|crowd|soccer"},
    "cat_box": {"all": [r"\bcats?\b|kitten", r"cardboard box|in a box|inside a box|out of a box|on top of a (cardboard )?box"], "not": NOART + r"|potato|carrot|terracotta|vegetables"},
    "pinball": {"all": [r"pinball"], "not": NOART + r"|coins|plants"},
    "clock_close": {"all": [r"close up of (a|an) (clock|alarm clock|wall clock|pocket watch)|clock face|face of (a|the) clock"], "not": NOART + r"|tower|church|building|station"},
    "sleeping_person": {"all": [r"(man|woman|person|girl|boy|child|teenager) (is )?(sleeping|asleep|napping)", r"\bbed\b|pillow|blanket|sofa|couch|hammock"], "not": NOART + r"|sidewalk|street|homeless|steps|baby|hospital|train|bunk"},
    "lab_rat": {"all": [r"\brats?\b", r"cage|white rat|laborator|lab\b|glove"], "not": NOART + r"|snake|terrier|dog"},
    "fruit_fly": {"all": [r"fruit fl(y|ies)|drosophila"], "not": NOART + r"|mediterranean|oriental|tephritid|hand"},
    "brain_mri": {"all": [r"mri|magnetic resonance", r"brain"], "not": NOART + r"|pelvis|abdomen|knee|spine"},
    "morning_light": {"all": [r"sunrise|sun rising|first light|early morning"], "all2": [], "not": NOART + NOBW + r"|people|person|\bman\b|woman|city|buildings|boat"},
    "doctor_talk": {"all": [r"doctor|physician", r"talking|consult|patient|explaining"], "not": NOART + NOBW + r"|document|letter|military|syringe|injection|dog|cat"},
    "alarm_clock": {"all": [r"alarm clock"], "not": NOART + r"|television|telephone|hand"},
    "phone_night": {"all": [r"smartphone|mobile phone|cell phone|\bphone\b", r"(holding|using|looking at)", r"night|dark|bed|screen"], "not": NOART + NOBW + r"|stage|microphone|podium|crowd|bicycle"},
    "bedroom": {"all": [r"bedroom", r"\bbed\b", r"lamp|pillows|nightstand|curtain"], "not": NOART + NOBW + r"|woman|\bman\b|person|people|hotel room with two|chandelier"},
}
for _v in PD_QUERIES.values():
    _v.pop("all2", None)
PD_BAD = (r"painting|drawing|illustration|engraving|lithograph|sketch|diagram|poster|postcard|stamp|cartoon|"
          r"watercolor|etching|woodcut|print of|map of|logo|coin|toy|miniature|lego|figurine|artist's|rendering|concept art|"
          r"specimen|herbarium|butterfly|beetle|spider|moth")
ASSETS = {k: k for k in PD_QUERIES}

KEYWORDS = ["сон", "спать", "спал", "бессон", "час", "сутк", "ноч", "рэнди", "гарднер", "демент", "рекорд", "мозг", "память",
            "миндалин", "галлюцинац", "бред", "микросон", "авари", "крыс", "мушк", "кошк", "кот", "шрёди", "коробк",
            "промилле", "процент", "иммунитет", "простуд", "амилоид"]

SECTIONS = [
    ("hook", "", "mystery"),
    ("day1", "24 ЧАСА", "tense"),
    ("day2", "48 ЧАСОВ", "mystery"),
    ("day3", "72 ЧАСА", "tense"),
    ("day11", "11 ДНЕЙ", "epic"),
    ("limit", "ГДЕ ПРЕДЕЛ", "tense"),
    ("why", "ЗАЧЕМ МЫ СПИМ", "calm"),
    ("how", "КАК ВЫСЫПАТЬСЯ", "upbeat"),
]
S = {k: [] for k, _, _ in SECTIONS}


def add(sec, text, visual, onscreen="", **kw):
    S[sec].append({"text": text, "visual": visual, "onscreen": onscreen, **kw})


# ---------------------------------------------------------------- ХУК: Рэнди Гарднер, 1964
add("hook", "Сан-Диего, январь шестьдесят четвёртого года. Семнадцатилетний школьник Рэнди Гарднер не спит уже десятые сутки.",
    "img:san_diego", "САН-ДИЕГО, США", emo="surprised", tired=0.0)
add("hook", "Это не болезнь и не пытка. Это школьный научный проект: Рэнди с двумя друзьями решил побить рекорд Тома Раундса — двести шестьдесят часов без сна.",
    {"kind": "bigtext", "text": "260 ЧАСОВ БЕЗ СНА", "sub": "рекорд, который решил побить Рэнди"}, emo="thinking")
add("hook", "За ним следят врач военно-морского флота и учёный из Стэнфорда Уильям Демент. А к концу Рэнди путает слова, злится по пустякам и видит то, чего нет.",
    "img:exam_old", "ПОД НАБЛЮДЕНИЕМ ВРАЧЕЙ", emo="scared")
add("hook", "Так что происходит с человеком, который не спит одиннадцать дней? И где предел?",
    "img:night_laptop", "ЧТО ЕСЛИ НЕ СПАТЬ 11 ДНЕЙ?", emo="thinking", pose="think")
add("hook", "Сегодня разберём по часам, что происходит с телом и мозгом без сна — от первой ночи до одиннадцатых суток. А в конце — пять правил, как высыпаться.",
    "img:night_city", "ОТ 1-Й НОЧИ ДО 11-Х СУТОК", emo="neutral")
add("hook", "Привет, я Шрёди, кот-учёный из коробки. Коты спят от двенадцати до шестнадцати часов в сутки, так что для меня эта тема — настоящий фильм ужасов.",
    "img:sleeping_cat", "КОТЫ СПЯТ 12–16 ЧАСОВ В СУТКИ", emo="happy", pose="wave")
add("hook", "Но ради науки я не буду спать вместе с Рэнди. Час за часом. Поехали!",
    {"kind": "timeline", "title": "БЕЗ СНА", "items": ["24 ЧАСА", "48 ЧАСОВ", "72 ЧАСА", "11 ДНЕЙ"]}, emo="excited", pose="point")

# ---------------------------------------------------------------- 24 ЧАСА
add("day1", "Двадцать четыре часа.", "card", emo="excited", pose="hands_up", tired=0.1)
add("day1", "Первая ночь без сна кажется ерундой. Глаза слипаются, но к утру неожиданно приходит второе дыхание.",
    "img:coffee_cup", "НОЧЬ 1: «ВТОРОЕ ДЫХАНИЕ»", emo="happy")
add("day1", "Это внутренние часы подбадривают организм. Но давление сна никуда не девается: весь день в мозге копится вещество аденозин. Кофеин, кстати, бодрит как раз потому, что мешает аденозину действовать.",
    {"kind": "bigtext", "text": "АДЕНОЗИН", "sub": "копится, пока мы не спим, — и тянет в сон"}, emo="thinking", pose="think")
add("day1", "Так, мне нужна кружка. Только кофе котам нельзя — кофеин для нас ядовит, так что у меня тут просто тёплая вода. Но выглядит бодро.",
    {"kind": "bigtext", "text": "КОФЕИН ОПАСЕН ДЛЯ КОШЕК", "sub": "у Шрёди в кружке — просто вода"}, emo="happy", pose="mug")
add("day1", "А бодрость эта обманчива. Проведи без сна от семнадцати до девятнадцати часов — и по тестам внимания и реакции ты будешь примерно как человек с половиной промилле алкоголя в крови.",
    {"kind": "counter", "label": "ЧАСОВ БЕЗ СНА", "from": 0, "to": 19, "prefix": "17–", "note": "≈ как 0,5 ‰ алкоголя в крови по тестам реакции · Nature, 1997; 2000"},
    emo="surprised", pose="point")
add("day1", "Память тоже сдаёт. В одном исследовании после бессонной ночи люди запоминали новое на девятнадцать процентов хуже: гиппокамп — «записная книжка» мозга — работал заметно слабее.",
    {"kind": "counter", "label": "ХУЖЕ ЗАПОМИНАЕМ НОВОЕ", "from": 0, "to": 19, "prefix": "−", "suffix": "%", "note": "после ночи без сна · Nature Neuroscience, 2007"},
    emo="thinking", pose="think")
add("day1", "А ещё хочется сладкого. Даже когда люди просто спали по четыре часа две ночи подряд, гормон сытости падал на восемнадцать процентов, а гормон голода рос на двадцать восемь.",
    {"kind": "bars", "title": "ПОСЛЕ ДВУХ НОЧЕЙ ПО 4 ЧАСА", "unit": "%", "bars": [["Сытость (лептин) ↓", 18], ["Голод (грелин) ↑", 28]],
     "note": "Annals of Internal Medicine, 2004"}, emo="surprised", tired=0.3)

# ---------------------------------------------------------------- 48 ЧАСОВ
add("day2", "Сорок восемь часов.", "card", emo="neutral", pose="hands_up", tired=0.38)
add("day2", "Теперь мозг начинает отключаться сам. На несколько секунд человек проваливается в микросон — и часто даже не замечает этого.",
    "img:desk_sleep", "МИКРОСОН: МОЗГ ВЫКЛЮЧАЕТСЯ САМ", emo="sleepy")
add("day2", "Поэтому сонный водитель так опасен. Две секунды микросна на скорости сто километров в час — это больше пятидесяти метров вслепую.",
    "img:highway_night", "2 СЕКУНДЫ НА 100 КМ/Ч ≈ 55 МЕТРОВ ВСЛЕПУЮ", emo="scared")
add("day2", "Только в США за две тысячи семнадцатый год сонливость за рулём привела к девяноста одной тысяче аварий. Почти восемьсот человек погибли.",
    {"kind": "counter", "label": "АВАРИЙ ИЗ-ЗА СОНЛИВОСТИ ЗА РУЛЁМ", "from": 0, "to": 91000, "down": True,
     "note": "США, 2017 · ≈ 50 000 раненых, ≈ 800 погибших · NHTSA"}, emo="scared")
add("day2", "Хорошо, что коты не водят машину.", {"kind": "bigtext", "text": "НЕ САДИСЬ ЗА РУЛЬ СОННЫМ", "sub": "даже на короткую поездку"},
    emo="happy", pose="shrug")
add("day2", "А эмоции идут вразнос. После тридцати пяти часов без сна миндалина — «сигнализация тревоги» в мозге — реагировала на неприятные картинки на шестьдесят процентов сильнее.",
    {"kind": "counter", "label": "СИЛЬНЕЕ РЕАКЦИЯ МИНДАЛИНЫ", "from": 0, "to": 60, "prefix": "+", "suffix": "%", "note": "≈ 35 часов без сна · Current Biology, 2007"},
    emo="surprised", pose="point")
add("day2", "Поэтому невыспавшийся человек вспыхивает из-за мелочей. А обзор двадцати одного исследования показал: уже через сутки или двое без сна искажается восприятие и растёт тревога. Чаще всего страдает зрение.",
    {"kind": "bigtext", "text": "ИСКАЖАЕТСЯ ВОСПРИЯТИЕ", "sub": "уже через 24–48 часов · обзор 21 исследования, 2018"}, emo="thinking")
add("day2", "Мне уже кажется, что коробка шевелится. Ладно. Держусь.",
    "img:clock_close", "ЧАС 40-Й", emo="sleepy", pose="shrug", tired=0.5)

# ---------------------------------------------------------------- 72 ЧАСА
add("day3", "Семьдесят два часа.", "card", emo="surprised", pose="hands_up", tired=0.55)
add("day3", "После двух или трёх суток начинаются настоящие галлюцинации: люди видят предметы и людей, которых нет.",
    "img:fog_forest", "ГАЛЛЮЦИНАЦИИ: 48–90 ЧАСОВ", emo="scared")
add("day3", "А примерно с семидесяти двух часов может появиться бред: человек всерьёз верит в то, чего не было.",
    {"kind": "bigtext", "text": "72 ЧАСА", "sub": "могут появиться бредовые идеи"}, emo="scared")
add("day3", "С Рэнди так и случилось. На четвёртый день он вдруг заявил, что он — Пол Лоу, звезда американского футбола из «Сан-Диего Чарджерс».",
    "img:american_fb", "«Я — ПОЛ ЛОУ»", emo="surprised", pose="point")
add("day3", "Ещё у него начались провалы в памяти, а сосредоточиться стало почти невозможно.",
    {"kind": "list", "title": "РЭНДИ, ДЕНЬ 4", "color": "red", "items": ["Галлюцинации", "Путает себя с футболистом", "Провалы в памяти", "Не может сосредоточиться"]},
    emo="thinking", pose="think")
add("day3", "Я, кажется, тоже путаюсь. Я точно кот? Или очень пушистая коробка?",
    "img:cat_box", "ШРЁДИ, ЧАС 72-Й", emo="sleepy", pose="shrug", tired=0.65)

# ---------------------------------------------------------------- 11 ДНЕЙ
add("day11", "Одиннадцать дней.", "card", emo="excited", pose="hands_up", tired=0.68)
add("day11", "К последним дням Рэнди говорит медленно и невнятно, злится по пустякам, и ему трудно удержать мысль.",
    {"kind": "bigtext", "text": "ДЕНЬ 11", "sub": "невнятная речь · раздражительность · мысли ускользают"}, emo="sleepy")
add("day11", "Но вот странность: в пинбол он раз за разом обыгрывает Уильяма Демента — того самого учёного, который за ним наблюдает.",
    "img:pinball", "ПИНБОЛ: РЭНДИ ОБЫГРЫВАЕТ УЧЁНОГО", emo="happy")
add("day11", "Восьмого января шестьдесят четвёртого года, через двести шестьдесят четыре часа и двадцать четыре минуты, Рэнди наконец ложится спать. Рекорд побит.",
    {"kind": "counter", "label": "ЧАСОВ БЕЗ СНА", "from": 0, "to": 264, "suffix": ",4", "note": "11 дней и 24 минуты · 8 января 1964"},
    emo="excited", pose="hands_up")
add("day11", "Он проспал почти пятнадцать часов. Проснулся вялым, но в целом в норме.",
    "img:sleeping_person", "СОН ПОСЛЕ РЕКОРДА: ≈ 14 Ч 40 МИН", emo="happy")
add("day11", "Правда, спустя годы Рэнди рассказывал, что страдает от бессонницы. Связано ли это с рекордом — неизвестно.",
    {"kind": "bigtext", "text": "ГОДЫ СПУСТЯ", "sub": "Рэнди рассказывал о бессоннице · связь с рекордом не доказана"}, emo="thinking", tired=0.75)

# ---------------------------------------------------------------- ГДЕ ПРЕДЕЛ
add("limit", "Где предел?", "card", emo="scared", pose="hands_up", tired=0.75)
add("limit", "Можно ли умереть от бессонницы? Ставить такие опыты на людях никто не станет, а Книга рекордов Гиннесса давно перестала регистрировать такие рекорды — слишком опасно.",
    {"kind": "bigtext", "text": "РЕКОРД БОЛЬШЕ НЕ ПРИНИМАЮТ", "sub": "Книга рекордов Гиннесса: слишком опасно"}, emo="thinking")
add("limit", "Зато есть опыты на животных. Крысы, которым полностью не давали спать, погибали в срок от одиннадцати до тридцати двух дней.",
    {"kind": "factcard", "title": "ОПЫТЫ НА КРЫСАХ", "photo": "lab_rat",
     "rows": [["Полностью без сна", "11–32 дня"], ["Где", "Чикагский университет"], ["Журнал", "Sleep, 1989"]]}, emo="scared")
add("limit", "Почему — долго было загадкой. В две тысячи двадцатом году в Гарварде выяснили: у мушек без сна в кишечнике копятся вредные молекулы — активные формы кислорода. Мушки без сна жили примерно вдвое меньше обычного, а антиоксиданты их спасали. Похожее накопление нашли и у мышей.",
    "img:fruit_fly", "ГАРВАРД, 2020 · ЖУРНАЛ CELL", emo="surprised", pose="point")
add("limit", "А у людей есть редчайшая наследственная болезнь — фатальная семейная бессонница. Человек постепенно теряет способность спать, и болезнь длится в среднем около полутора лет.",
    {"kind": "bigtext", "text": "ФАТАЛЬНАЯ СЕМЕЙНАЯ БЕССОННИЦА", "sub": "редчайшая прионная болезнь · в среднем ≈ 18 месяцев"}, emo="scared")
add("limit", "Так, это уже не смешно. Давайте разберёмся, зачем вообще нужен сон.",
    {"kind": "bigtext", "text": "ЗАЧЕМ НАМ СОН?", "sub": "разбираемся"}, emo="thinking", pose="think", tired=0.8)

# ---------------------------------------------------------------- ЗАЧЕМ МЫ СПИМ
add("why", "Зачем мы спим.", "card", emo="neutral", pose="hands_up", tired=0.8)
add("why", "Сон — это ночная уборка мозга. В две тысячи тринадцатом году учёные заметили: у спящих мышей пространство между клетками мозга становится на шестьдесят процентов больше, и отходы вымываются быстрее.",
    {"kind": "counter", "label": "БОЛЬШЕ МЕСТА МЕЖДУ КЛЕТКАМИ МОЗГА", "from": 0, "to": 60, "prefix": "+", "suffix": "%", "note": "у спящих мышей · Science, 2013"},
    emo="happy", pose="point")
add("why", "А у людей одна бессонная ночь повышала в мозге уровень бета-амилоида — белка, связанного с болезнью Альцгеймера, — примерно на пять процентов.",
    "img:brain_mri", "+5% БЕТА-АМИЛОИДА ЗА ОДНУ НОЧЬ · PNAS, 2018", emo="surprised")
add("why", "А ещё во сне мозг сортирует память: то, что ты узнал за день, закрепляется ночью. Поэтому перед экзаменом полезнее выспаться, чем сидеть до утра.",
    {"kind": "bigtext", "text": "СОН СОХРАНЯЕТ ПАМЯТЬ", "sub": "новое закрепляется ночью"}, emo="happy")
add("why", "Похоже, сон защищает и от простуды. Когда добровольцам закапывали в нос вирус, те, кто спал шесть часов и меньше, заболевали в тридцати девяти процентах случаев, а те, кто спал больше семи, — в восемнадцати.",
    {"kind": "bars", "title": "ЗАБОЛЕЛИ ПРОСТУДОЙ", "unit": "%", "bars": [["Сон ≤ 6 часов", 39], ["Сон > 7 часов", 18]], "note": "журнал Sleep, 2015"},
    emo="thinking")
add("why", "Хорошая новость: организм умеет восстанавливаться. В большинстве исследований странности восприятия проходили после нормального сна.",
    "img:morning_light", "СОН ВСЁ ИСПРАВЛЯЕТ", emo="happy", tired=0.85)

# ---------------------------------------------------------------- КАК ВЫСЫПАТЬСЯ
add("how", "Как высыпаться.", "card", emo="happy", pose="hands_up", tired=0.85)
add("how", "Взрослым нужно от семи до девяти часов сна. Вот пять простых правил.",
    {"kind": "list", "title": "КАК ВЫСЫПАТЬСЯ", "color": "blue",
     "items": ["Подъём в одно время", "Утром — дневной свет", "За час до сна — без экранов", "Кофеин — до обеда", "Темно, тихо, прохладно"]},
    emo="happy", pose="point")
add("how", "Первое: ложись и вставай в одно и то же время, даже в выходные. Второе: утром выходи на дневной свет — он настраивает внутренние часы.",
    "img:alarm_clock", "1–2 · РЕЖИМ И УТРЕННИЙ СВЕТ", emo="neutral")
add("how", "Третье: за час до сна отложи телефон. Четвёртое: кофе и энергетики — только в первой половине дня.",
    "img:phone_night", "3–4 · БЕЗ ЭКРАНОВ И КОФЕИНА", emo="sleepy")
add("how", "Пятое: в спальне должно быть темно, тихо и прохладно. Как в хорошей коробке.",
    "img:bedroom", "5 · ТЕМНО, ТИХО, ПРОХЛАДНО", emo="happy", tired=0.9)
add("how", "А если неделями не получается уснуть — это повод сходить к врачу, а не ставить рекорды.",
    "img:doctor_talk", "БЕССОННИЦА НЕДЕЛЯМИ — К ВРАЧУ", emo="neutral")
add("how", "Рэнди продержался одиннадцать дней. Я — одно видео. Если было интересно, подпишись и напиши в комментариях, сколько ты спал сегодня. А я… пожалуй, вздремну.",
    {"kind": "endcard"}, "ПОДПИШИСЬ", emo="sleepy", pose="wave", tired=0.95, fall_asleep=True)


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
    rows = [f"# Раскадровка: «{TITLE}»", "", "Ведущий в кадре весь ролик — кот Шрёди (левый нижний угол).", "",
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
        cat = f"{s.get('emo', 'neutral')} / {s.get('pose', 'idle')}" + (f" · усталость {s['tired']}" if "tired" in s else "")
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
