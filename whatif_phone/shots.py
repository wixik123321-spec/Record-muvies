"""Сценарий и раскадровка «Что если месяц прожить без смартфона?» — единый источник.

python shots.py  →  build/shots.json, script_voiceover.txt, storyboard.md
Визуал: "img:<ключ>" — реальное фото (PD12M: Public Domain / CC0), "card" — заставка раздела,
или словарь инфографики {"kind": ...}. Каждый ключ фото используется один раз — фото не повторяются.
Здесь же поиск фото для шортса «Что если неделю не трогать телефон?» (ключи sh_*).
"""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TITLE = "Что если месяц прожить без смартфона?"

PHONE = r"smartphones?|mobile phones?|cell ?phones?|iphone|\bphones?\b"
NOART = r"painting|drawing|toy|logo|sign|billboard|advertisement|poster|museum|black and white|old photo|vintage|rotary|landline|telephone booth|payphone"
PD_QUERIES = {
    # --- длинный ролик
    "tablet": {"all": [r"\bipad\b|tablet computer|\btablets?\b", r"hand|holding|table|screen|desk|using"], "not": NOART + r"|pill|medicine|stone|clay|cuneiform|inscription"},
    "family_dinner": {"all": [r"(family|families|friends|people) (are |is )?(having|eating|sharing|enjoying) (a )?(dinner|meal|lunch|breakfast)|family dinner|dinner table with|eating together"], "not": NOART + r"|statue|sculpture|figurine|wedding|military|soldiers|politician|president|ceremony"},
    "people_phones": {"all": [r"(people|passengers|commuters|young people|teenagers|women|men) (are )?(looking at|using|on|staring at|checking) (their )?(smart|mobile |cell )?phones"], "not": NOART + r"|statue|protest|politician|president|soldiers"},
    "bedside": {"all": [r"bedside|nightstand|night stand|alarm clock", r"bed|bedroom|table|lamp|clock"], "not": NOART + r"|hotel lobby"},
    "phone_hand": {"all": [r"(hand|hands) holding (a )?(smart)?phone|holding (a|her|his) (smart)?phone|phone in (his|her|a) hand"], "not": NOART},
    "phone_pocket": {"all": [r"pocket", PHONE], "not": NOART},
    "waiting": {"all": [r"bus stop|waiting|queue|line of people|waiting room|platform", r"people|passengers|commuters|bench"], "not": NOART + r"|protest|soldiers|refugees"},
    "reading_bed": {"all": [r"reading|book", r"\bbed\b|bedroom|pillow|blanket|lamp|night"], "not": NOART + r"|bookstore|library shelves"},
    "sleeping": {"all": [r"sleeping|asleep|sleeps|napping", r"\bbed\b|pillow|blanket|bedroom"], "not": NOART + r"|dog|cat|baby|animal|hospital|homeless|street"},
    "phone_table": {"all": [PHONE, r"on (a |the )?(wooden )?(table|desk)|lying on|next to (a )?(laptop|cup|coffee|notebook)"], "not": NOART + r"|hand|holding"},
    "neck_phone": {"all": [r"looking down at|texting|staring at|scrolling", PHONE], "not": NOART},
    "laptop_social": {"all": [r"laptop|computer screen|desktop computer", r"social media|facebook|website|browsing|typing|scrolling"], "not": NOART},
    "friends_outdoors": {"all": [r"(group of )?(friends|young people|family)", r"(sitting|lying|relaxing|having a picnic|playing|laughing) (on|in) (the )?(grass|park|beach|field|meadow)|picnic"], "not": NOART + r"|statue|sculpture|soldiers|protest|politician|meeting"},
    "students": {"all": [r"students?", r"campus|university|college|lecture|study|studying"], "not": NOART + r"|protest|graduation|soldiers|uniform"},
    "books_reading": {"all": [r"(woman|man|girl|boy|person|child) (is )?(reading|holding) (a )?book|(woman|man|girl|boy|person) with a book"], "not": NOART + r"|statue|sculpture|bookstore|library shelves|bed|church|priest|bible"},
    "paper_map": {"all": [r"paper map|reading a map|holding a map|tourist map|looking at a map|street map in"], "not": r"painting|drawing|poster|museum|antique map|old map"},
    "bank_card": {"all": [r"credit card|bank card|debit card|payment terminal|contactless|card reader|paying with"], "not": NOART},
    "phone_call": {"all": [r"talking on (the|a|his|her) (mobile |cell |smart)?phone|on the phone|phone call|making a call"], "not": NOART},
    "classroom": {"all": [r"classroom|school class|lesson", r"students|pupils|children|kids|teacher"], "not": NOART + r"|soldiers|military"},
    "notifications": {"all": [r"(phone|smartphone) screen|screen of (a|the) (smart)?phone|home screen|apps on|app icons|notifications?"], "not": NOART + r"|tv|television|cinema|computer monitor"},
    "sunrise_window": {"all": [r"sunrise|morning light|sunlight", r"window|bedroom|curtains"], "not": NOART + r"|church|stained|cathedral"},
    "hiking": {"all": [r"(people|person|man|woman|hikers?|couple|friends|family) (is |are )?(hiking|walking|trekking)", r"mountains?|forest|trail|path|hills|nature|woods"], "not": NOART + r"|soldiers|military|dog|horse|tiger|lion|statue"},
    # --- шортс «Что если неделю не трогать телефон?»
    "classroom_chalk": {"all": [r"chalkboard|blackboard|chalk", r"classroom|school|children|pupils|students|teacher|lesson"], "not": NOART + r"|menu|cafe|restaurant"},
    "eyes_outdoors": {"all": [r"looking at the horizon|looking into the distance|looking out|gazing at", r"mountains?|sea|ocean|lake|landscape|horizon|valley"], "not": NOART + r"|binoculars|telescope"},
    "sh_scroll": {"all": [r"scrolling|texting|typing on|using (a|her|his|the) (smart)?phone|looking at (a|her|his|the) (smart)?phone"], "not": NOART},
    "sh_night_phone": {"all": [PHONE, r"night|dark|bed|glow|light of"], "not": NOART + r"|city lights|street"},
    "sh_crowd_phones": {"all": [r"crowd|people|tourists|concert|audience", r"(taking (photos|pictures|selfies)|holding up|filming) .*phones?|selfie"], "not": NOART},
    "sh_alarm": {"all": [r"alarm clock|wake up|waking up"], "not": NOART + r"|tower|church"},
    "sh_nature_walk": {"all": [r"walking|stroll|hike|path", r"forest|park|beach|meadow|autumn|lake"], "not": NOART + r"|dog walk|horse|soldiers"},
    "sh_talk_friends": {"all": [r"friends|people|couple|family", r"talking|conversation|chatting|laughing|coffee"], "not": NOART + r"|phone|meeting|conference|politician|protest|soldiers"},
}
PD_BAD = (r"painting|drawing|illustration|engraving|lithograph|sketch|diagram|poster|postcard|stamp|cartoon|"
          r"watercolor|etching|woodcut|print of|map of|logo|coin|toy|miniature|lego|figurine|artist's|rendering|concept art")
ASSETS = {k: k for k in PD_QUERIES}

KEYWORDS = ["телефон", "смартфон", "экран", "уведомлен", "сон", "мелатонин", "соцсет", "фейсбук", "джобс", "гейтс",
            "вибрац", "шея", "час", "минут", "внимани", "одиночеств", "мозг", "привычк", "школ"]

SECTIONS = [
    ("hook", "", "mystery"),
    ("day1", "ДЕНЬ 1", "tense"),
    ("week1", "НЕДЕЛЯ 1", "mystery"),
    ("month1", "МЕСЯЦ", "upbeat"),
    ("minus", "МИНУСЫ", "tense"),
    ("myths", "МИФЫ", "mystery"),
    ("how", "КАК ПРИРУЧИТЬ ТЕЛЕФОН", "upbeat"),
]
S = {k: [] for k, _, _ in SECTIONS}


def add(sec, text, visual, onscreen="", **kw):
    S[sec].append({"text": text, "visual": visual, "onscreen": onscreen, **kw})


# ---------------------------------------------------------------- ХУК: Джобс и Гейтс
add("hook", "Две тысячи десятый год. Стив Джобс только что показал миру планшет. Журналист «Нью-Йорк Таймс» спрашивает его: «Ваши дети, наверное, от него в восторге?»",
    "img:tablet", "ДЖОБС, 2010")
add("hook", "Джобс отвечает: «Они им не пользовались. Мы ограничиваем, сколько техники дети используют дома».",
    {"kind": "bigtext", "text": "«ОНИ ИМ НЕ ПОЛЬЗОВАЛИСЬ»", "sub": "Стив Джобс о своих детях и планшете"})
add("hook", "По словам его биографа, за ужином в доме Джобса никто не доставал гаджеты. А Билл Гейтс рассказывал, что его дети получили телефоны только в четырнадцать лет.",
    "img:family_dinner", "ТЕЛЕФОН — С 14 ЛЕТ")
add("hook", "А в Кремниевой долине есть школа, куда инженеры технологических гигантов отдают своих детей. В младших классах там нет компьютеров: мел, доска, бумажные книги и работа руками.",
    "img:classroom_chalk", "ШКОЛА БЕЗ КОМПЬЮТЕРОВ")
add("hook", "Люди, которые создали эти устройства, берегли от них собственных детей. А мы в среднем проводим в мобильном интернете почти четыре часа в день.",
    "img:people_phones", "≈ 4 ЧАСА В ДЕНЬ")
add("hook", "Это больше суток каждую неделю.",
    {"kind": "counter", "label": "ЧАСОВ В НЕДЕЛЮ В ТЕЛЕФОНЕ", "from": 0, "to": 26, "prefix": "≈", "note": "3 ч 46 мин в день · Digital 2025"})
add("hook", "Так что будет, если месяц прожить без смартфона? Пройдём этот путь по шагам: первый день, первая неделя и целый месяц.",
    {"kind": "timeline", "title": "БЕЗ СМАРТФОНА", "items": ["ДЕНЬ 1", "НЕДЕЛЯ", "МЕСЯЦ"]})
add("hook", "А в конце честно поговорим о минусах, разберём мифы и узнаем, как приручить телефон, не выбрасывая его.",
    {"kind": "bigtext", "text": "НЕ ВЫБРАСЫВАЯ ТЕЛЕФОН", "sub": "минусы, мифы и пять простых правил"})

# ---------------------------------------------------------------- ДЕНЬ 1
add("day1", "День первый.", "card")
add("day1", "Утро. Будильник звонит не с телефона, и рука по привычке тянется к тумбочке. А там пусто.",
    "img:bedside", "РУКА ТЯНЕТСЯ САМА")
add("day1", "Привычка очень сильная. В одном исследовании люди касались телефона в среднем две тысячи шестьсот раз в день, а самые активные — больше пяти тысяч.",
    {"kind": "counter", "label": "КАСАНИЙ ТЕЛЕФОНА В ДЕНЬ", "from": 0, "to": 2617, "note": "в среднем · самые активные — 5 427 · dscout, 2016"})
add("day1", "Днём начинается странное: телефон «вибрирует» в кармане, хотя его там нет.", "img:phone_pocket",
    "ФАНТОМНАЯ ВИБРАЦИЯ")
add("day1", "Это не выдумка. В одном опросе фантомную вибрацию хотя бы раз замечали восемьдесят девять процентов студентов.",
    {"kind": "counter", "label": "СТУДЕНТОВ ЗАМЕЧАЛИ ФАНТОМНУЮ ВИБРАЦИЮ", "from": 0, "to": 89, "suffix": "%", "note": "Computers in Human Behavior, 2012"})
add("day1", "Потом приходит тревога: а вдруг я что-то пропускаю? У этого чувства даже есть название — страх упустить.",
    {"kind": "bigtext", "text": "СТРАХ УПУСТИТЬ", "sub": "по-английски его называют FOMO"})
add("day1", "А страх остаться без телефона называют номофобией. Если при мысли, что телефон разрядился, тебе становится не по себе, — это она.",
    {"kind": "bigtext", "text": "НОМОФОБИЯ", "sub": "страх остаться без телефона"})
add("day1", "А к вечеру замечаешь, что время тянется дольше. Очередь, остановка, ожидание — без экрана они кажутся вечностью.",
    "img:waiting", "ВРЕМЯ ТЯНЕТСЯ")

# ---------------------------------------------------------------- НЕДЕЛЯ 1
add("week1", "Неделя первая.", "card")
add("week1", "Первое, что меняется, — сон. В эксперименте Гарвардской медицинской школы люди несколько вечеров подряд перед сном читали с яркого планшета или с бумажной книги.",
    "img:reading_bed", "ПЛАНШЕТ ИЛИ КНИГА")
add("week1", "После планшета гормона сна мелатонина вечером было примерно вдвое меньше. Люди засыпали дольше, а утром чувствовали себя более сонными.",
    {"kind": "bigtext", "text": "МЕЛАТОНИН ≈ ВДВОЕ НИЖЕ", "sub": "чтение с планшета перед сном · PNAS, 2015"})
add("week1", "Без телефона в спальне вечер заканчивается раньше, и уснуть проще.", "img:sleeping", "СОН ВОЗВРАЩАЕТСЯ")
add("week1", "Кстати, дело не только в синем свете. Ночной режим экрана помогает меньше, чем кажется: мозг остаётся занят лентой и сообщениями до последней минуты.",
    {"kind": "bigtext", "text": "НЕ ТОЛЬКО СИНИЙ СВЕТ", "sub": "мозг занят лентой до последней минуты"})
add("week1", "Отдыхает и внимание. Психологи из Флориды выяснили: даже просто получить уведомление, не отвечая на него, отвлекает почти так же, как ответить на звонок.",
    "img:phone_table", "ОДНО УВЕДОМЛЕНИЕ")
add("week1", "После сигнала телефона ошибок в задании становилось заметно больше. Мысли уже убежали к сообщению.",
    {"kind": "bigtext", "text": "МЫСЛИ УБЕГАЮТ", "sub": "уведомление отвлекает, даже если не отвечать"})
add("week1", "А вернуться к делу после такого отвлечения потом тоже непросто. Поэтому без телефона под рукой работа и учёба идут заметно спокойнее.",
    {"kind": "bigtext", "text": "РАБОТА СПОКОЙНЕЕ", "sub": "меньше поводов отвлечься"})
add("week1", "Скажет спасибо и шея. Когда мы склоняем голову к экрану на шестьдесят градусов, нагрузка на шею, по одной модели, вырастает примерно до двадцати семи килограммов.",
    "img:neck_phone", "ШЕЯ: ДО 27 КГ")
add("week1", "А когда голова держится прямо, это всего около пяти.",
    {"kind": "bars", "title": "НАГРУЗКА НА ШЕЮ, КГ", "unit": "", "bars": [["Голова прямо", 5], ["Наклон 30°", 18], ["Наклон 60°", 27]],
     "note": "модель позвоночника, 2014"})

# ---------------------------------------------------------------- МЕСЯЦ
add("month1", "Месяц.", "card")
add("month1", "Через месяц главный вопрос: стало ли на душе лучше? Тут есть настоящие эксперименты.",
    {"kind": "bigtext", "text": "СТАЛО ЛИ ЛУЧШЕ?", "sub": "отвечают эксперименты"})
add("month1", "Экономисты из Стэнфорда и Нью-Йоркского университета заплатили случайной части почти из трёх тысяч пользователей фейсбука, чтобы те на четыре недели отключили аккаунт.",
    "img:laptop_social", "4 НЕДЕЛИ БЕЗ СОЦСЕТИ")
add("month1", "Итог: люди стали чуть счастливее, меньше тревожились и больше времени проводили с семьёй и друзьями. А после эксперимента сами стали меньше сидеть в соцсети.",
    {"kind": "list", "title": "ЧТО ИЗМЕНИЛОСЬ ЗА 4 НЕДЕЛИ", "color": "blue",
     "items": ["Чуть больше счастья", "Меньше тревоги", "Больше времени с близкими", "Меньше соцсетей и после"]})
add("month1", "В Пенсильванском университете студентам на три недели ограничили соцсети: десять минут на каждое приложение в день.",
    "img:students", "10 МИНУТ НА ПРИЛОЖЕНИЕ")
add("month1", "Одиночества и подавленности стало меньше. Сильнее всего помогло тем, кому сначала было хуже всего.",
    "img:friends_outdoors", "МЕНЬШЕ ОДИНОЧЕСТВА")
add("month1", "Честно скажем: эффекты небольшие, а участников было немного. Но разные исследования показывают одно и то же направление.",
    {"kind": "bigtext", "text": "ЭФФЕКТ НЕБОЛЬШОЙ", "sub": "но направление у исследований одно"})
add("month1", "И главное — время. Почти четыре часа в день за месяц складываются больше чем в сто часов.",
    {"kind": "counter", "label": "ЧАСОВ ЗА МЕСЯЦ", "from": 0, "to": 113, "prefix": "≈", "note": "3 ч 46 мин × 30 дней"})
add("month1", "Это несколько прочитанных книг, основы нового языка, спорт или просто нормальный сон.", "img:books_reading",
    "100+ ЧАСОВ СВОБОДЫ")

# ---------------------------------------------------------------- МИНУСЫ
add("month1", "И ещё одно: многие замечают, что снова начинают скучать. А скука — полезная штука: именно в такие минуты в голову приходят новые идеи.",
    {"kind": "bigtext", "text": "СКУКА ПОЛЕЗНА", "sub": "мозг начинает придумывать сам"})
add("minus", "Минусы.", "card")
add("minus", "Но давай честно: прожить без смартфона сегодня очень непросто.",
    {"kind": "bigtext", "text": "ЭТО НЕПРОСТО", "sub": "смартфон давно стал инструментом"})
add("minus", "Без карт легко заблудиться в незнакомом городе, а без мессенджера можно пропустить важное сообщение от близких.",
    "img:paper_map", "БЕЗ КАРТ И СВЯЗИ")
add("minus", "Банк, билеты, такси, учёба и работа — всё давно переехало в телефон.", "img:bank_card", "ВСЁ В ТЕЛЕФОНЕ")
add("minus", "А ещё смартфон выручает в беде: вызвать помощь, найти дорогу, срочно перевести деньги. Так что полный отказ — скорее эксперимент, чем образ жизни.",
    {"kind": "bigtext", "text": "ВЫРУЧАЕТ В БЕДЕ", "sub": "полный отказ — скорее эксперимент"})
add("minus", "Поэтому большинству из нас нужен не полный отказ, а контроль: чтобы телефон работал на тебя, а не ты на него.",
    {"kind": "bigtext", "text": "НЕ ОТКАЗ, А КОНТРОЛЬ", "sub": "телефон — инструмент, а не хозяин"})

# ---------------------------------------------------------------- МИФЫ
add("myths", "Мифы.", "card")
add("myths", "Миф первый: телефон вызывает рак мозга. Большой обзор исследований, сделанный по заказу ВОЗ в две тысячи двадцать четвёртом году, такой связи не нашёл.",
    "img:phone_call", "РАК МОЗГА? НЕТ")
add("myths", "Миф второй: телефон рядом крадёт ум, даже если он выключен. В две тысячи семнадцатом году такое исследование наделало шуму, но повторить результат у других учёных в основном не получилось.",
    {"kind": "bigtext", "text": "НЕ ПОДТВЕРДИЛОСЬ", "sub": "повторные эксперименты эффекта не нашли"})
add("myths", "Миф третий: экран навсегда портит зрение. Офтальмологи говорят, что усталость глаз от экрана временная: мы просто реже моргаем. Помогает правило двадцать — двадцать — двадцать: каждые двадцать минут смотри вдаль двадцать секунд.",
    "img:eyes_outdoors", "ПРАВИЛО 20-20-20")
add("myths", "А вот детям важно больше гулять: время на улице, по данным исследований, замедляет развитие близорукости.",
    {"kind": "bigtext", "text": "БОЛЬШЕ ГУЛЯТЬ", "sub": "время на улице замедляет близорукость у детей"})
add("myths", "Миф четвёртый: пара дней «дофаминового детокса» перезагрузит мозг. Это не научный термин, и никакой волшебной перезагрузки нет. Работают привычки.",
    {"kind": "bigtext", "text": "ДЕТОКС — НЕ ВОЛШЕБСТВО", "sub": "работают привычки, а не перезагрузка"})
add("myths", "Зато школы в мире телефоны уже ограничивают. В две тысячи двадцать третьем году так делала примерно каждая четвёртая страна, а сейчас, по данным ЮНЕСКО, — больше половины.",
    "img:classroom", "ШКОЛЫ БЕЗ ТЕЛЕФОНОВ")

# ---------------------------------------------------------------- КАК ПРИРУЧИТЬ
add("how", "Как приручить телефон.", "card")
add("how", "Вот пять простых правил.",
    {"kind": "list", "title": "КАК ПРИРУЧИТЬ ТЕЛЕФОН", "color": "blue",
     "items": ["Выключи лишние уведомления", "Телефон — не в спальне", "Обычный будильник", "Лимиты на приложения",
               "Вечер без экрана"]})
add("how", "Первое: выключи все уведомления, кроме самых важных. Меньше сигналов — меньше поводов взять телефон.",
    "img:notifications", "1 · БЕЗ УВЕДОМЛЕНИЙ")
add("how", "Второе: заряжай телефон не у кровати, а в другой комнате. Третье: купи обычный будильник, и утро не начнётся с ленты новостей.",
    "img:sunrise_window", "2–3 · СПАЛЬНЯ БЕЗ ЭКРАНА")
add("how", "Четвёртое: поставь дневные лимиты на соцсети — это умеет почти любой смартфон.", "img:phone_hand",
    "4 · ЛИМИТЫ")
add("how", "И пятое: устрой себе один вечер в неделю без экрана. Прогулка, друзья, книга — и ты удивишься, какой длинный бывает вечер.",
    "img:hiking", "5 · ВЕЧЕР БЕЗ ЭКРАНА")
add("how", "Смартфон — отличный инструмент. Главное, чтобы он оставался инструментом.",
    {"kind": "bigtext", "text": "ТЕЛЕФОН — ИНСТРУМЕНТ", "sub": "а не хозяин твоего времени"})
add("how", "Если было интересно, подпишись на канал и напиши в комментариях: сколько часов в день показывает твоё экранное время?",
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
