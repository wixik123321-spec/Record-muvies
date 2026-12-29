"""Сценарий и раскадровка «Что если не мыться?» — единый источник.

python shots.py  →  build/shots.json, script_voiceover.txt, storyboard.md
Ведущий — кот-учёный Шрёди (живёт в коробке): весь ролик в левом нижнем углу, рот двигается под голос.
"emo"/"pose" — эмоция и поза в кадре (тема мытья: "disgust" — «фу», "soap" — мыло с пузырями, "lick" — умывается лапой).
Визуал: "img:<ключ>" — реальное фото (PD12M: Public Domain / CC0), "card" — заставка раздела,
или словарь инфографики {"kind": ...}. Каждый ключ фото используется один раз.
"""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TITLE = "Что если не мыться?"
MASCOT = {"key": "shredi", "scale": 0.58, "x": 20, "sink": 16, "ss": 2}

NOART = r"painting|drawing|toy|logo|billboard|advertisement|poster|museum|statue|sculpture|figurine|netsuke|carved"
NOBW = r"|black and white|old photo|vintage"
PEOPLE = r"|\bman\b|\bwoman\b|person|people|girl|boy|child"
PD_QUERIES = {
    "tobacco_pipe": {"all": [r"smoking pipes?|tobacco pipe|pipe tobacco|briar pipe"], "not": NOART + NOBW + PEOPLE + r"|men |paper"},
    "cat_grooming": {"all": [r"\bcats?\b|kitten", r"tongue out|its tongue|licking|grooming"], "not": NOART + NOBW + r"|serval|nebula|dog|lion|tiger|leopard|human|drawing"},
    "soap_bar": {"all": [r"\bsoaps?\b", r"\bbar\b|bars of|handmade|soap dish|bubbles|lather|foam"], "not": NOART + NOBW + PEOPLE + r"|soap opera|soapstone|box|label|wrapper|factory"},
    "bacteria_dish": {"all": [r"petri dish|agar plate|bacterial culture|bacteria colonies|colonies of bacteria|culture plate"], "not": NOART + NOBW + r"|plant|seedling"},
    "cat_paw": {"all": [r"\bcats?\b|kitten", r"\bpaws?\b"], "not": NOART + NOBW + r"|dog|lion|tiger|bear|print|footprint|snow"},
    "hairbrush": {"all": [r"hairbrush|hair brush|\bcomb\b|combs"], "not": NOART + NOBW + PEOPLE + r"|honeycomb|rooster|bee|chicken|hen|jellyfish|comb jelly"},
    "sneakers": {"all": [r"sneakers|trainers|running shoes|old shoes|worn shoes|pair of shoes|\bsocks\b"], "not": NOART + NOBW + r"|store|shop|display|legs|feet of|wall|hanging"},
    "cheese": {"all": [r"\bcheeses?\b", r"wheel|slice|board|aged|platter|blue cheese|camembert|brie|wedge"], "not": NOART + NOBW + PEOPLE + r"|pizza|sandwich|burger|pasta|cake|market stall"},
    "cat_sink": {"all": [r"\bcats?\b|kitten", r"\bsink\b|bathtub|bath tub|\bbath\b|washbasin"], "not": NOART + NOBW + r"|dog|woman|\bman\b"},
    "bathroom": {"all": [r"bathroom", r"sink|mirror|washbasin|tiles|towel"], "not": NOART + NOBW + PEOPLE + r"|hotel|store|construction|ruin"},
    "skin_closeup": {"all": [r"close-up|closeup|close up|macro", r"\bskin\b", r"human|hand|arm|texture|pores|wrinkl"], "not": NOART + NOBW + r"|snake|reptile|lizard|fish|leather|fruit|animal|frog|crocodile"},
    "loofah": {"all": [r"loofah|luffa|bath sponge|sea sponge|washcloth|wash cloth|scrub brush|body brush"], "not": NOART + NOBW + PEOPLE + r"|plant|vine|flower|growing|underwater|reef"},
    "iss": {"all": [r"international space station|\biss\b"], "not": NOART + r"|interior|crew|astronaut|inside|module|cupola|launch|rocket|logo|patch|mission control"},
    "towel_white": {"all": [r"towels? (is )?folded|folded (white |green )?towels?|stack of (\w+ )?towels"], "not": NOART + NOBW + PEOPLE + r"|paper towel|kitchen"},
    "adobe_ruin": {"all": [r"mud brick|mudbrick|adobe|clay walls|mud walls", r"ruin|ancient|old|abandoned|walls|arch"], "not": NOART + NOBW + PEOPLE + r"|temple|church|castle"},
    "towel": {"all": [r"\btowels?\b", r"folded|stack|hanging|white|rolled|bathroom"], "not": NOART + NOBW + PEOPLE + r"|beach|paper towel|dish towel|kitchen"},
    "glass_water": {"all": [r"glass of water|water glass|drinking water|glass of clear water"], "not": NOART + NOBW + PEOPLE + r"|bottle factory|ocean|lake|river|ice"},
    "desert_house": {"all": [r"desert|arid", r"house|hut|shack|ruin|mud brick|adobe|dwelling"], "not": NOART + NOBW + PEOPLE + r"|cactus garden|hotel|resort|castle|mosque|temple|church"},
    "vienna": {"all": [r"vienna|wien\b", r"hospital|krankenhaus|old|historic|building|street|square|palace"], "not": NOART + r"|opera house interior|concert|ball|night|christmas market|people"},
    "old_hospital": {"all": [r"hospital|infirmary|ward|clinic", r"old|historic|19th century|abandoned|beds|corridor"], "not": NOART + r"|ruin|soldier|war|military|graffiti|horror"},
    "hand_washing": {"all": [r"washing (his |her |their |the )?hands|hand washing|handwashing|wash(es)? (his |her |your |their )?hands|soapy hands|hands with soap"], "not": NOART + NOBW + r"|cartoon|surgeon|surgical|ritual"},
    "shower_head": {"all": [r"shower head|showerhead|hand shower"], "not": NOART + NOBW + PEOPLE + r"|men |sign"},
    "sink_tap": {"all": [r"\btap\b|\bfaucet\b|water tap|kitchen tap", r"water|running|sink|drop"], "not": NOART + NOBW + PEOPLE + r"|beer|wine|outdoor|garden|rusty pipe"},
    "bathtub": {"all": [r"bathtub|bath tub|clawfoot|freestanding tub|\bbath\b"], "not": NOART + NOBW + PEOPLE + r"|bird bath|birdbath|roman bath|thermal|spa resort|hotel|baths of|cat|dog"},
    "laundry": {"all": [r"laundry|clothesline|clothes line|washing line|clean clothes|folded clothes|washing machine"], "not": NOART + NOBW + PEOPLE + r"|store|shop|laundromat sign|street"},
    "doctor_skin": {"all": [r"doctor|physician", r"stethoscope|white coat"], "not": NOART + NOBW + r"|cartoon|military|soldier|document|letter|globe|sign|baby|child|gurney|bandage"},
}
PD_BAD = (r"painting|drawing|illustration|engraving|lithograph|sketch|diagram|poster|postcard|stamp|cartoon|"
          r"watercolor|etching|woodcut|print of|map of|logo|coin|toy|miniature|lego|figurine|artist's|rendering|concept art|"
          r"specimen|herbarium")
ASSETS = {k: k for k in PD_QUERIES}

KEYWORDS = ["мыт", "мыл", "душ", "вод", "кож", "пот", "запах", "бактер", "волос", "перхот", "ног", "носк", "сыр",
            "руки", "рук", "аму", "хаджи", "земмельвейс", "мкс", "станци", "полотенц", "шрёди", "кот", "лап", "язык",
            "процент", "лет", "месяц", "недел"]

SECTIONS = [
    ("hook", "", "mystery"),
    ("day1", "1 ДЕНЬ", "calm"),
    ("week", "1 НЕДЕЛЯ", "tense"),
    ("month", "1 МЕСЯЦ", "mystery"),
    ("space", "НА ОРБИТЕ", "epic"),
    ("years", "60 ЛЕТ", "tense"),
    ("hands", "ГЛАВНОЕ — РУКИ", "mystery"),
    ("how", "КАК МЫТЬСЯ", "upbeat"),
]
S = {k: [] for k, _, _ in SECTIONS}


def add(sec, text, visual, onscreen="", **kw):
    S[sec].append({"text": text, "visual": visual, "onscreen": onscreen, **kw})


# ---------------------------------------------------------------- ХУК: Аму Хаджи
add("hook", "Иран, деревня Дежга. Здесь жил старик, которого журналисты прозвали самым грязным человеком на планете.",
    {"kind": "bigtext", "text": "САМЫЙ ГРЯЗНЫЙ ЧЕЛОВЕК НА ПЛАНЕТЕ", "sub": "Иран, деревня Дежга, провинция Фарс"}, emo="surprised")
add("hook", "Соседи звали его Аму Хаджи — «дядюшка Хаджи». Больше полувека, а по многим данным и все шестьдесят лет, он не мылся. Вообще. Он был уверен, что от воды и мыла заболеет.",
    "img:desert_house", "60 ЛЕТ БЕЗ МЫТЬЯ", emo="scared")
add("hook", "Он ел мясо сбитых на дороге животных, пил воду из старой жестяной канистры и курил трубку, набитую сухим навозом.",
    "img:tobacco_pipe", "ЕДА С ДОРОГИ И ТРУБКА С НАВОЗОМ", emo="disgust")
add("hook", "И при этом дожил до девяноста четырёх лет.",
    {"kind": "bigtext", "text": "94 ГОДА", "sub": "столько прожил человек, который не мылся"}, emo="surprised")
add("hook", "Так что будет, если перестать мыться? Через день, через неделю, через месяц? Сегодня разберём, что происходит с кожей, волосами и запахом, как обходятся без душа на космической станции и почему мыть руки важнее всего. А в конце — пять правил, как мыться правильно.",
    {"kind": "timeline", "title": "БЕЗ МЫТЬЯ", "items": ["1 ДЕНЬ", "1 НЕДЕЛЯ", "1 МЕСЯЦ", "60 ЛЕТ"]}, emo="thinking", pose="think")
add("hook", "Привет, я Шрёди, кот-учёный из коробки. Я, между прочим, моюсь каждый день — языком. Кошки тратят на умывание от четверти до половины времени, когда не спят.",
    "img:cat_grooming", "КОШКИ УМЫВАЮТСЯ ¼–½ ВРЕМЕНИ БОДРСТВОВАНИЯ", emo="happy", pose="lick")
add("hook", "Так что за людьми без душа я буду следить с профессиональным интересом. Мыло на всякий случай я взял. Поехали!",
    "img:soap_bar", "ЧТО ЕСЛИ НЕ МЫТЬСЯ?", emo="excited", pose="soap")

# ---------------------------------------------------------------- 1 ДЕНЬ
add("day1", "Один день.", "card", emo="excited", pose="hands_up")
add("day1", "Первые сутки без душа почти ничего не меняют. Но на коже и так кипит жизнь: на каждом квадратном сантиметре — около миллиона бактерий, и это сотни разных видов.",
    {"kind": "counter", "label": "БАКТЕРИЙ НА 1 СМ² КОЖИ", "from": 0, "to": 1000000, "prefix": "≈ ", "note": "сотни видов · J Am Acad Dermatol, 2013"},
    emo="surprised", pose="point")
add("day1", "Большинство из них — мирные соседи: они даже защищают кожу от вредных микробов. Отмывать их до стерильности не нужно, да и невозможно.",
    "img:bacteria_dish", "БОЛЬШИНСТВО БАКТЕРИЙ НАМ ПОМОГАЮТ", emo="happy")
add("day1", "А теперь главный секрет запаха. Свежий пот почти ничем не пахнет. Пахнут бактерии, которые его едят.",
    {"kind": "bigtext", "text": "ПОТ НЕ ПАХНЕТ", "sub": "пахнут бактерии, которые его едят"}, emo="thinking", pose="think")
add("day1", "В две тысячи двадцатом году учёные из Йоркского университета нашли главного виновника — бактерию стафилококк хоминис. Она перерабатывает вещества из пота подмышек в тиоспирты — самые едкие молекулы запаха тела.",
    {"kind": "bigtext", "text": "STAPHYLOCOCCUS HOMINIS", "sub": "делает из пота тиоспирты · Scientific Reports, 2020"}, emo="disgust")
add("day1", "Фу. Хорошо, что коты потеют в основном подушечками лап.",
    "img:cat_paw", "КОТЫ ПОТЕЮТ В ОСНОВНОМ ЛАПАМИ", emo="disgust", pose="shrug")

# ---------------------------------------------------------------- 1 НЕДЕЛЯ
add("week", "Одна неделя.", "card", emo="neutral", pose="hands_up")
add("week", "Через несколько дней волосы становятся жирными. Сальные железы работают без выходных, а кожное сало никто не смывает.",
    "img:hairbrush", "САЛЬНЫЕ ЖЕЛЕЗЫ РАБОТАЮТ БЕЗ ВЫХОДНЫХ", emo="thinking")
add("week", "На этом сале пируют дрожжевые грибки малассезия. Они расщепляют жир, кожа головы раздражается — и появляется перхоть. Хотя эти грибки живут и на здоровой голове, так что дело не только в них.",
    {"kind": "bigtext", "text": "ПЕРХОТЬ", "sub": "грибок малассезия ест кожное сало"}, emo="disgust")
add("week", "Ноги — отдельная история. На стопах очень много потовых желёз, а бактерия стафилококк эпидермидис превращает аминокислоту лейцин из пота в изовалериановую кислоту.",
    "img:sneakers", "ИЗОВАЛЕРИАНОВАЯ КИСЛОТА", emo="disgust")
add("week", "Это и есть запах потных носков. А ещё изовалериановая кислота есть в некоторых сырах — поэтому их запах так похож.",
    "img:cheese", "ЗАПАХ НОСКОВ ≈ ЗАПАХ СЫРА", emo="surprised", pose="point")
add("week", "Зато вот что интересно: прыщи — не от грязи. Дерматологи называют это мифом. Наоборот, если тереть лицо слишком часто, раздражение может их усилить.",
    {"kind": "bigtext", "text": "ПРЫЩИ — НЕ ОТ ГРЯЗИ", "sub": "слишком частое умывание может их даже усилить"}, emo="thinking", pose="think")
add("week", "Мне неделя без душа нипочём: я умываюсь языком по несколько часов в день. Вот, смотрите.",
    "img:cat_sink", "ШРЁДИ НЕ НУЖЕН ДУШ", emo="happy", pose="lick")

# ---------------------------------------------------------------- 1 МЕСЯЦ
add("month", "Один месяц.", "card", emo="surprised", pose="hands_up")
add("month", "Журналистка Джулия Скотт проверила это на себе. В две тысячи четырнадцатом году она целый месяц не пользовалась мылом, шампунем и дезодорантом — только коротко ополаскивалась водой.",
    "img:bathroom", "ЭКСПЕРИМЕНТ ДЛЯ NEW YORK TIMES · 2014", emo="surprised")
add("month", "Зато дважды в день брызгалась спреем с живыми бактериями, которые питаются аммиаком из пота. Кожа, по её словам, стала даже лучше, а вот волосы — жирными.",
    {"kind": "bigtext", "text": "СПРЕЙ С ЖИВЫМИ БАКТЕРИЯМИ", "sub": "вместо мыла, шампуня и дезодоранта · 4 недели"}, emo="thinking")
add("month", "А когда эксперимент закончился, хватило всего трёх душей с обычным мылом, чтобы смыть всю колонию, которую она растила месяц.",
    {"kind": "bigtext", "text": "3 ДУША С МЫЛОМ", "sub": "и месячная колония бактерий смыта"}, emo="surprised", pose="point")
add("month", "Врач Джеймс Хэмблин пошёл дальше: около пяти лет он почти не принимал душ. Руки мыл, а если пачкался — ополаскивался водой. Он написал об этом книгу и считает ежедневный душ скорее привычкой, чем необходимостью.",
    {"kind": "bigtext", "text": "≈ 5 ЛЕТ ПОЧТИ БЕЗ ДУША", "sub": "врач Джеймс Хэмблин · книга «Clean», 2020"}, emo="thinking", pose="think")
add("month", "Но если не мыться совсем, кожа обрастает коркой. У дерматологов есть даже диагноз — дерматит неглекта, то есть «от пренебрежения». Кожное сало, пот, отмершие клетки и бактерии слипаются в бурые чешуйчатые бляшки.",
    "img:skin_closeup", "DERMATITIS NEGLECTA — «ОТ ПРЕНЕБРЕЖЕНИЯ»", emo="disgust")
add("month", "Лечится он проще некуда: мылом, водой и мочалкой.",
    "img:loofah", "ЛЕЧЕНИЕ: МЫЛО, ВОДА, МОЧАЛКА", emo="happy", pose="soap")

# ---------------------------------------------------------------- НА ОРБИТЕ
add("space", "А как же космонавты?", "card", emo="thinking", pose="hands_up")
add("space", "На Международной космической станции нет душа. В невесомости вода не стекает, а липнет к телу и разлетается шариками — прямо в электронику.",
    "img:iss", "НА МКС НЕТ ДУША", emo="surprised")
add("space", "Поэтому на орбите моются влажными полотенцами, жидким мылом и специальным шампунем, который не надо смывать. Голову просто протирают полотенцем.",
    "img:towel", "ПОЛОТЕНЦЕ + ШАМПУНЬ БЕЗ СМЫВАНИЯ", emo="neutral")
add("space", "Настоящий душ в космосе однажды был — на американской станции «Скайлэб» в семьдесят третьем году. Воду из него собирали пылесосом, и, по рассказам, на одно мытьё уходило около двух часов. Поэтому чаще экипажи обходились мокрыми полотенцами.",
    {"kind": "bigtext", "text": "SKYLAB, 1973", "sub": "душ в космосе: ≈ 2 часа на одно мытьё"}, emo="happy", pose="shrug")
add("space", "А вся влага на станции — пот, дыхание и даже моча — очищается и снова становится питьевой водой. В две тысячи двадцать третьем году НАСА довело переработку до девяноста восьми процентов.",
    {"kind": "counter", "label": "ВОДЫ НА МКС ВОЗВРАЩАЕТСЯ В ДЕЛО", "from": 0, "to": 98, "suffix": "%", "note": "пот, дыхание, моча → питьевая вода · NASA, 2023"},
    emo="surprised", pose="point")
add("space", "Пить вчерашний пот? Нет уж. Я лучше умоюсь.",
    "img:glass_water", "ВЧЕРАШНИЙ ПОТ → СЕГОДНЯШНЯЯ ВОДА", emo="disgust", pose="lick")

# ---------------------------------------------------------------- 60 ЛЕТ
add("years", "Шестьдесят лет.", "card", emo="scared", pose="hands_up")
add("years", "Вернёмся к Аму Хаджи. Он жил отшельником на краю деревни: то в яме, то в маленьком домике, который ему построили соседи.",
    "img:adobe_ruin", "ЖИЛ ОТШЕЛЬНИКОМ", emo="thinking")
add("years", "Говорят, в молодости он пережил тяжёлое потрясение и с тех пор сторонился людей. А от воды и мыла, как он считал, можно только заболеть.",
    {"kind": "bigtext", "text": "«ОТ ВОДЫ Я ЗАБОЛЕЮ»", "sub": "так считал Аму Хаджи"}, emo="neutral")
add("years", "Соседи не раз пытались его уговорить. И в две тысячи двадцать втором году им это удалось: впервые за десятилетия его отвели помыться.",
    "img:bathtub", "ПЕРВОЕ МЫТЬЁ ЗА ДЕСЯТИЛЕТИЯ", emo="surprised")
add("years", "А через несколько месяцев, двадцать третьего октября, Аму Хаджи умер в возрасте девяноста четырёх лет. От чего именно — так и не сообщили.",
    {"kind": "bigtext", "text": "23 ОКТЯБРЯ 2022", "sub": "умер в 94 года, через несколько месяцев после мытья"}, emo="scared")
add("years", "Интернет тут же решил, что его погубило мытьё. Но давайте честно: ему было девяносто четыре года. Совпадение по времени — ещё не причина.",
    {"kind": "bigtext", "text": "СОВПАДЕНИЕ ≠ ПРИЧИНА", "sub": "ему было 94 года"}, emo="thinking", pose="think")
add("years", "И его история — редкое исключение, а не пример. Для большинства людей грязная вода и испорченная еда — прямой путь к кишечным инфекциям.",
    {"kind": "bigtext", "text": "ИСКЛЮЧЕНИЕ, А НЕ ПРИМЕР", "sub": "грязная вода — главный путь кишечных инфекций"}, emo="neutral")

# ---------------------------------------------------------------- ГЛАВНОЕ — РУКИ
add("hands", "Главное — руки.", "card", emo="excited", pose="hands_up")
add("hands", "Вена, тысяча восемьсот сорок седьмой год. Врач Игнац Земмельвейс замечает страшное: в отделении, где роды принимают врачи и студенты, женщины умирают от родильной горячки намного чаще, чем там, где работают акушерки.",
    "img:vienna", "ВЕНА, 1847", emo="scared")
add("hands", "Разгадка оказалась жуткой: врачи шли к роженицам прямо после вскрытий и переносили заразу на руках. Тогда Земмельвейс заставил всех мыть руки раствором хлорной извести.",
    "img:old_hospital", "МЫТЬЁ РУК ХЛОРНОЙ ИЗВЕСТЬЮ", emo="thinking", pose="think")
add("hands", "Смертность в его клинике упала с восемнадцати процентов почти до одного. Но многие коллеги ему не поверили, а после его ухода из Вены мыть руки там перестали.",
    {"kind": "bars", "title": "СМЕРТНОСТЬ РОЖЕНИЦ В КЛИНИКЕ", "unit": "%", "bars": [["Апрель 1847: без мытья рук", 18.3], ["1848: с мытьём рук", 1.3]],
     "note": "Первая акушерская клиника Вены"}, emo="surprised", pose="point")
add("hands", "Сегодня польза доказана много раз. По данным американского Центра по контролю заболеваний, мытьё рук с мылом предотвращает примерно треть кишечных инфекций и около пятой части простуд и других респираторных болезней.",
    {"kind": "bars", "title": "МЫТЬЁ РУК ПРЕДОТВРАЩАЕТ", "unit": "%", "bars": [["Кишечные инфекции", 30], ["Простуды и ОРВИ", 20]],
     "note": "CDC (США)"}, emo="happy", pose="point")
add("hands", "Так что если мыть что-то одно — мойте руки. Я свои лапы мою постоянно. Правда, языком — вам так не советую.",
    "img:hand_washing", "ЕСЛИ МЫТЬ ЧТО-ТО ОДНО — РУКИ", emo="happy", pose="lick")

# ---------------------------------------------------------------- КАК МЫТЬСЯ
add("how", "Как мыться правильно.", "card", emo="happy", pose="hands_up")
add("how", "Хорошая новость: мыться с ног до головы каждый день не обязательно. В Гарвардской медицинской школе пишут, что ежедневный душ — скорее привычка, чем медицинская необходимость, а частое мытьё горячей водой с мылом сушит кожу.",
    "img:shower_head", "ЕЖЕДНЕВНЫЙ ДУШ — СКОРЕЕ ПРИВЫЧКА · HARVARD HEALTH", emo="happy")
add("how", "Но если ты вспотел, занимался спортом или испачкался — в душ обязательно. Вот пять простых правил.",
    {"kind": "list", "title": "КАК МЫТЬСЯ", "color": "blue",
     "items": ["Руки с мылом — 20 секунд", "После спорта — в душ", "Мыло: подмышки, пах, стопы", "Вода тёплая, не горячая", "Свежие носки и бельё"]},
    emo="happy", pose="point")
add("how", "Первое: мой руки с мылом не меньше двадцати секунд — перед едой, после туалета и улицы. Второе: после спорта и жары — сразу в душ.",
    "img:sink_tap", "1–2 · РУКИ 20 СЕКУНД · ДУШ ПОСЛЕ СПОРТА", emo="neutral", pose="soap")
add("how", "Третье: с мылом мой прежде всего подмышки, пах и стопы — там живут главные любители пота. Четвёртое: вода тёплая, а не горячая, и душ покороче — так кожа меньше сохнет.",
    "img:towel_white", "3–4 · ГЛАВНЫЕ ЗОНЫ · ТЁПЛАЯ ВОДА", emo="thinking")
add("how", "Пятое: каждый день — свежие носки и бельё.",
    "img:laundry", "5 · СВЕЖИЕ НОСКИ И БЕЛЬЁ", emo="happy")
add("how", "А если кожа чешется, шелушится или пахнет даже после мытья — это повод сходить к дерматологу.",
    "img:doctor_skin", "ЧЕШЕТСЯ И ШЕЛУШИТСЯ — К ВРАЧУ", emo="neutral")
add("how", "Аму Хаджи не мылся больше полувека. Я моюсь каждый день, хоть и языком. Если было интересно, подпишись и напиши в комментариях, как часто ты принимаешь душ. А я пойду умоюсь.",
    {"kind": "endcard"}, "ПОДПИШИСЬ", emo="happy", pose="lick")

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
    rows = [f"# Раскадровка: «{TITLE}»", "", "Ведущий в кадре весь ролик — кот Шрёди (левый нижний угол): «фу», мыло с пузырями, умывается лапой.", "",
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
