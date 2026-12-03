"""Сценарий и раскадровка «10 000 шагов каждый день: что изменится на самом деле» — единый источник.

python shots.py  →  build/shots.json, script_voiceover.txt, storyboard.md
Визуал: "img:<ключ>" — реальное фото (PD12M: Public Domain / CC0), "card" — заставка раздела,
или словарь инфографики {"kind": ...}. Каждый ключ фото используется один раз — фото не повторяются.
Здесь же поиск фото для шортса «Сколько бы ты весил на других планетах?» (ключи sh_*).
"""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TITLE = "10 000 шагов каждый день: что изменится на самом деле"

NOART = r"painting|drawing|toy|logo|sign|billboard|advertisement|poster|museum|black and white|old photo|vintage|statue|sculpture"
NOPPL = r"people|\bman\b|woman|person|crowd"
PD_QUERIES = {
    # --- длинный ролик
    "tokyo_olympics": {"all": [r"tokyo|japan|japanese", r"stadium|olympic|street|crosswalk|shibuya|city|crowd"], "not": NOART + r"|temple|shrine|map|garden|food"},
    "pedometer": {"all": [r"pedometer|step counter|fitness tracker|smartwatch|smart watch|fitness band|activity tracker"], "not": NOART},
    "walk_city": {"all": [r"(people|man|woman|pedestrians|commuters) (are |is )?walking", r"street|city|sidewalk|crosswalk|downtown"], "not": NOART + r"|protest|march|parade|soldiers|military"},
    "sneakers": {"all": [r"sneakers|running shoes|trainers|walking shoes|shoes on (the )?(pavement|road|trail|path)|feet walking"], "not": NOART + r"|store|shop|display|museum|brand"},
    "office_sitting": {"all": [r"office|desk|workplace|cubicle", r"(sitting|working)", r"computer|laptop|monitor"], "not": NOART + r"|military|soldiers|president|politician"},
    "walk_meeting": {"all": [r"(two|couple of|pair of|group of) (people|friends|colleagues|women|men)", r"walking (together|side by side|and talking)|walk and talk|stroll"], "not": NOART + r"|protest|march|soldiers|politician|president|wedding"},
    "park_path": {"all": [r"park|garden|alley|promenade|boulevard", r"path|walkway|pathway|footpath|trail", r"trees|autumn|green|leaves"], "not": NOART + r"|map|cemetery|grave"},
    "stairs": {"all": [r"stairs|staircase|steps|stairway"], "not": NOART + r"|escalator|ladder|step function|dance|museum"},
    "sleep_morning": {"all": [r"sleeping|asleep|waking up|bedroom|bed", r"morning|sunlight|pillow|window|blanket"], "not": NOART + r"|dog|cat|baby|hospital|homeless|street|animal"},
    "meal_table": {"all": [r"(plate|plates|bowl) of|lunch|dinner|meal", r"table|restaurant|kitchen|food"], "not": NOART + r"|menu|sign|market|shop|statue"},
    "dog_walk": {"all": [r"walking (a|the|his|her) dogs?|dog walker|walks (a|the|his|her) dogs?|with (a|his|her) dog on a leash"], "not": NOART},
    "hikers_trail": {"all": [r"hikers?|hiking|trekking", r"mountains?|trail|path|valley|hills|forest"], "not": NOART + r"|soldiers|military|tiger|lion"},
    "elderly_walk": {"all": [r"(elderly|older|senior|old) (man|woman|couple|people)", r"walking|walk|stroll"], "not": NOART + r"|wheelchair|hospital"},
    "brain_idea": {"all": [r"(woman|man|person|student) (is )?(writing|thinking|taking notes)|notebook|sketchbook", r"pen|pencil|notes|ideas|paper"], "not": NOART + r"|old book|manuscript|archive|ledger"},
    "scale_weight": {"all": [r"bathroom scale|weighing scale|scales? (on|in) (the )?(floor|bathroom)|stepping on (a|the) scale"], "not": NOART},
    "heart_doctor": {"all": [r"stethoscope|blood pressure|doctor|physician|cardiologist", r"patient|checkup|check-up|measuring|examin"], "not": NOART + r"|military|soldiers|veterinar|dog|cat|animal"},
    "road_long": {"all": [r"long (straight )?road|road stretching|empty road|country road|highway stretching", r"horizon|distance|landscape|fields|desert"], "not": NOART + r"|car|cars|truck|traffic|sign|map"},
    "friends_walk": {"all": [r"(friends|family|couple|people)", r"walking (along|on|through|in) (the )?(beach|park|forest|street|path|river)"], "not": NOART + r"|protest|march|soldiers|parade"},
    "bus_stop": {"all": [r"bus stop|tram stop|bus station|public transport|bus shelter"], "not": NOART + r"|map|timetable"},
    "phone_call_walk": {"all": [r"(talking|speaking) on (the|a|his|her) phone|phone call", r"walking|street|outside|outdoors|park"], "not": NOART + r"|car|driving"},
    "river_walk": {"all": [r"embankment|riverside|waterfront|promenade|boardwalk|pier", r"walking|people|evening|sunset|city"], "not": NOART + r"|map|ship|boat show"},
    # --- шортс «Сколько бы ты весил на других планетах?»
    "sh_earth": {"all": [r"\bearth\b", r"from space|from orbit|international space station|blue marble|planet earth|full disk"], "not": r"map|globe|model|painting|drawing|earthquake|moon|toy|ball"},
    "sh_moon": {"all": [r"\bmoon\b|lunar", r"full moon|surface|craters?|close-up|close up|night sky"], "not": r"painting|drawing|map|model|toy|cake|lamp|honeymoon|astronaut|lander"},
    "sh_mars": {"all": [r"\bmars\b|martian|red planet", r"planet|globe|full disk|hubble|view of"], "not": r"model|toy|museum|drawing|painting|candy|chocolate|bar|street|city|champ"},
    "sh_mercury": {"all": [r"\bmercury\b", r"planet|messenger|craters?|surface|nasa|orbit"], "not": r"thermometer|element|liquid|metal|car|automobile|statue|god|freddie|painting|drawing|coin"},
    "sh_venus": {"all": [r"\bvenus\b", r"planet|clouds|atmosphere|surface|nasa|magellan|transit|venus express"], "not": r"statue|sculpture|painting|drawing|goddess|birth|milo|flytrap|razor|beach|figurine"},
    "sh_jupiter": {"all": [r"\bjupiter\b", r"planet|great red spot|juno|clouds|storms?|bands|voyager|cassini"], "not": r"statue|sculpture|painting|drawing|god|temple|coin|zeus"},
    "sh_saturn": {"all": [r"\bsaturn\b", r"planet|rings|cassini|voyager|hexagon"], "not": r"statue|sculpture|painting|drawing|car|automobile|rocket|v rocket|launch|god|devouring|goya"},
    "sh_sun": {"all": [r"\bsun\b", r"solar dynamics|solar observatory|solar flare|sunspots?|corona|surface of the sun|prominence"], "not": r"boat|sunset|sunrise|beach|flower"},
    "sh_scale": {"all": [r"bathroom scale|weighing scale|scale (on|in) (the )?(floor|bathroom)|stepping on (a|the) scale|scale with"], "not": NOART + r"|fish|reptile|snake|kitchen"},
    "sh_jump_moon": {"all": [r"apollo|astronaut", r"moon|lunar surface|lunar rover"], "not": r"painting|drawing|toy|statue|museum|model|replica|mural"},
}
PD_BAD = (r"painting|drawing|illustration|engraving|lithograph|sketch|diagram|poster|postcard|stamp|cartoon|"
          r"watercolor|etching|woodcut|print of|map of|logo|coin|toy|miniature|lego|figurine|artist's|rendering|concept art")
ASSETS = {k: k for k in PD_QUERIES}

KEYWORDS = ["шаг", "ходьб", "прогулк", "километр", "калори", "сахар", "сон", "сердц", "деменци", "смертност", "япони",
            "минут", "лестниц", "вес", "мозг", "идеи", "креатив", "настроени"]

SECTIONS = [
    ("hook", "", "mystery"),
    ("day1", "ДЕНЬ 1", "upbeat"),
    ("week1", "НЕДЕЛЯ 1", "mystery"),
    ("month1", "МЕСЯЦ", "upbeat"),
    ("year1", "ГОД", "epic"),
    ("myths", "МИФЫ", "tense"),
    ("how", "КАК НАБРАТЬ ШАГИ", "upbeat"),
]
S = {k: [] for k, _, _ in SECTIONS}


def add(sec, text, visual, onscreen="", **kw):
    S[sec].append({"text": text, "visual": visual, "onscreen": onscreen, **kw})


# ---------------------------------------------------------------- ХУК: откуда взялись 10 000 шагов
add("hook", "Япония, середина шестидесятых. Страна только что приняла Олимпийские игры в Токио, и все вдруг увлеклись спортом и здоровьем.",
    "img:tokyo_olympics", "ЯПОНИЯ, 1960-Е")
add("hook", "Японская компания «Ямаса» выпускает шагомер и называет его «Манпо кэй» — «измеритель десяти тысяч шагов».",
    "img:pedometer", "«ИЗМЕРИТЕЛЬ 10 000 ШАГОВ»")
add("hook", "Цифра красивая, круглая и легко запоминается. Но научных исследований за ней тогда не было — это был удачный рекламный ход.",
    {"kind": "bigtext", "text": "РЕКЛАМНЫЙ ХОД", "sub": "исследований за цифрой 10 000 не было"})
add("hook", "Но идея прижилась. В Японии появилась целая ассоциация любителей десяти тысяч шагов с отделениями во всех сорока семи префектурах. А в девяностые цифру подхватил весь мир.",
    {"kind": "bigtext", "text": "47 ПРЕФЕКТУР", "sub": "клубы «10 000 шагов» по всей Японии"})
add("hook", "Прошло шестьдесят лет, а эта цифра до сих пор стоит в каждом фитнес-браслете и телефоне.", "img:walk_city",
    "60 ЛЕТ СПУСТЯ")
add("hook", "Так что будет, если каждый день проходить десять тысяч шагов? И сколько на самом деле нужно, чтобы жить дольше?",
    {"kind": "timeline", "title": "10 000 ШАГОВ В ДЕНЬ", "items": ["ДЕНЬ 1", "НЕДЕЛЯ", "МЕСЯЦ", "ГОД"]})
add("hook", "Проживём это шаг за шагом. А в конце разберём мифы и узнаем, как набрать шаги, даже если совсем нет времени.",
    "img:sneakers", "ШАГ ЗА ШАГОМ")

# ---------------------------------------------------------------- ДЕНЬ 1
add("day1", "День первый.", "card")
add("day1", "Десять тысяч шагов — это примерно семь-восемь километров. Спокойным шагом — около полутора часов ходьбы.",
    {"kind": "counter", "label": "КИЛОМЕТРОВ В 10 000 ШАГОВ", "from": 0, "to": 8, "prefix": "≈", "note": "при шаге ≈ 0,75 м · ≈ 1,5 часа ходьбы"})
add("day1", "При спокойной ходьбе человек делает примерно сто шагов в минуту. Значит, на десять тысяч уйдёт около ста минут, если идти без остановок.",
    {"kind": "bigtext", "text": "≈ 100 ШАГОВ В МИНУТУ", "sub": "10 000 шагов ≈ 100 минут ходьбы"})
add("day1", "А сколько мы проходим обычно? Учёные из Стэнфорда собрали данные смартфонов семисот тысяч человек из ста одиннадцати стран. В среднем вышло меньше пяти тысяч шагов в день.",
    {"kind": "counter", "label": "ШАГОВ В ДЕНЬ В СРЕДНЕМ", "from": 0, "to": 4961, "note": "717 000 человек, 111 стран · Nature, 2017"})
add("day1", "Так что в первый день ты пройдёшь вдвое больше обычного. Ноги к вечеру это почувствуют.", "img:office_sitting",
    "ВДВОЕ БОЛЬШЕ ОБЫЧНОГО")
add("day1", "Зато уже в первый день голова работает иначе. В эксперименте Стэнфорда люди во время ходьбы придумывали в среднем на шестьдесят процентов больше необычных идей, чем сидя.",
    "img:walk_meeting", "+60% ИДЕЙ")
add("day1", "Не зря многие любят думать и договариваться на ходу.",
    {"kind": "bigtext", "text": "ДУМАЙ НА ХОДУ", "sub": "ходьба помогает придумывать идеи (Стэнфорд, 2014)"})
add("day1", "А ещё десять тысяч шагов сжигают примерно триста–четыреста килокалорий. Это как хороший обед. Точная цифра зависит от веса и скорости.",
    "img:meal_table", "≈ 300–400 ККАЛ")

# ---------------------------------------------------------------- НЕДЕЛЯ 1
add("week1", "Неделя первая.", "card")
add("week1", "Неделя ходьбы — и меняется то, что происходит после еды. Учёные сравнили, что лучше: сидеть, стоять или чуть-чуть походить после обеда.",
    "img:park_path", "ПОСЛЕ ЕДЫ")
add("week1", "Даже короткие лёгкие прогулки по нескольку минут снижали скачок сахара в крови после еды примерно на семнадцать процентов. Стоять было тоже полезно, но слабее.",
    {"kind": "bars", "title": "СКАЧОК САХАРА ПОСЛЕ ЕДЫ", "unit": "%", "bars": [["Стоять", 10], ["Ходить", 17]],
     "note": "снижение против сидения · Sports Medicine, 2022"})
add("week1", "Так что прогулка после обеда — простой способ помочь своему телу.",
    {"kind": "bigtext", "text": "ПРОГУЛКА ПОСЛЕ ОБЕДА", "sub": "даже 2–5 минут — уже польза"})
add("week1", "Многие замечают и другое: вечером легче уснуть. Регулярная активность в течение дня, по данным исследований, улучшает качество сна.",
    "img:sleep_morning", "СОН КРЕПЧЕ")
add("week1", "К тому же ходьба днём — это дневной свет. А он помогает настроить внутренние часы организма, и вечером спать хочется вовремя.",
    {"kind": "bigtext", "text": "ДНЕВНОЙ СВЕТ", "sub": "настраивает внутренние часы"})
add("week1", "Кстати, Всемирная организация здравоохранения советует взрослым от ста пятидесяти до трёхсот минут умеренной активности в неделю. Получасовая прогулка каждый день — это уже почти норма.",
    {"kind": "bars", "title": "МИНУТ В НЕДЕЛЮ", "unit": "", "bars": [["Минимум ВОЗ", 150], ["30 мин прогулки × 7", 210], ["Максимум пользы", 300]], "note": "умеренная активность · ВОЗ, 2020"})
add("week1", "А ещё лестница перестаёт казаться горой.", "img:stairs", "ЛЕСТНИЦА — НЕ ГОРА")

# ---------------------------------------------------------------- МЕСЯЦ
add("month1", "Месяц.", "card")
add("month1", "За месяц набирается около трёхсот тысяч шагов — больше двухсот километров.",
    {"kind": "counter", "label": "ШАГОВ ЗА МЕСЯЦ", "from": 0, "to": 300000, "note": "≈ 225 км"})
add("month1", "Похудеешь ли ты? Честно: ходьба помогает, но немного. В теории за месяц можно сжечь энергию одного–полутора килограммов жира, но тело хитрое — аппетит тоже растёт.",
    "img:scale_weight", "ПОХУДЕНИЕ? НЕМНОГО")
add("month1", "Главное для веса — всё-таки еда. А ходьба помогает удерживать результат.",
    {"kind": "bigtext", "text": "ВЕС — ЭТО ЕДА", "sub": "ходьба помогает удержать результат"})
add("month1", "Суставы тоже любят умеренное движение: хрящ в колене получает питание, когда сустав работает, а не стоит без дела.",
    {"kind": "bigtext", "text": "СУСТАВЫ ЛЮБЯТ ДВИЖЕНИЕ", "sub": "хрящ питается, когда сустав работает"})
add("month1", "Зато сердце и лёгкие за месяц заметно привыкают к нагрузке: тот же путь даётся легче, и меньше одышки.",
    "img:heart_doctor", "СЕРДЦЕ КРЕПЧЕ")
add("month1", "Особенно ходьба нужна тем, кто много сидит: она включает в работу самые большие мышцы тела — мышцы ног и ягодиц.",
    {"kind": "bigtext", "text": "ПРОТИВОЯДИЕ ОТ СТУЛА", "sub": "работают самые большие мышцы тела"})
add("month1", "А прогулки с собакой, друзьями или родными из обязанности быстро превращаются в любимую привычку.", "img:dog_walk",
    "НОВАЯ ПРИВЫЧКА")

# ---------------------------------------------------------------- ГОД
add("year1", "Год.", "card")
add("year1", "За год набегает больше двух с половиной тысяч километров — примерно как пешком от Москвы до Парижа.",
    "img:road_long", "≈ 2 700 КМ ЗА ГОД")
add("year1", "А по времени это больше шестисот часов на ногах, и почти все — на свежем воздухе.",
    {"kind": "counter", "label": "ЧАСОВ ХОДЬБЫ ЗА ГОД", "from": 0, "to": 600, "prefix": ">", "note": "≈ 100 минут в день × 365"})
add("year1", "Но главное — здоровье. В две тысячи двадцать пятом году учёные из Сиднея объединили десятки исследований о шагах и здоровье.",
    "img:hikers_trail", "БОЛЬШОЙ АНАЛИЗ, 2025")
add("year1", "По сравнению с двумя тысячами шагов в день, семь тысяч шагов были связаны с риском ранней смерти почти вдвое ниже.",
    {"kind": "counter", "label": "НИЖЕ РИСК РАННЕЙ СМЕРТИ", "from": 0, "to": 47, "prefix": "−", "suffix": "%", "note": "7 000 против 2 000 шагов · Lancet Public Health, 2025"})
add("year1", "Риск деменции — на тридцать восемь процентов ниже, а симптомов депрессии — на двадцать два процента меньше.",
    {"kind": "bars", "title": "7 000 ШАГОВ В ДЕНЬ: РИСК НИЖЕ", "unit": "%",
     "bars": [["Ранняя смерть", 47], ["Деменция", 38], ["Депрессия", 22]], "note": "по сравнению с 2 000 шагов · 2025"})
add("year1", "Это связь, а не стопроцентное доказательство: активные люди и так часто здоровее. Но результаты разных исследований совпадают.",
    {"kind": "bigtext", "text": "СВЯЗЬ, НЕ ГАРАНТИЯ", "sub": "но исследования сходятся"})
add("year1", "И больше всего польза растёт в самом начале. Переход от двух тысяч шагов к четырём–пяти тысячам даёт больше, чем от восьми к десяти.",
    {"kind": "bigtext", "text": "ГЛАВНОЕ — НАЧАТЬ", "sub": "первые тысячи шагов дают больше всего"})
add("year1", "А в исследовании Гарвардской медицинской школы пожилые женщины, которые проходили всего четыре тысячи четыреста шагов, умирали заметно реже тех, кто проходил две тысячи семьсот.",
    "img:elderly_walk", "ДАЖЕ 4 400 — УЖЕ ПОЛЬЗА")

# ---------------------------------------------------------------- МИФЫ
add("year1", "И при этом ходьба — самый доступный спорт: не нужен ни абонемент, ни форма. Только удобная обувь и немного времени.",
    {"kind": "bigtext", "text": "САМЫЙ ДОСТУПНЫЙ СПОРТ", "sub": "нужна только удобная обувь"})
add("myths", "Мифы.", "card")
add("myths", "Миф первый: нужно ровно десять тысяч. Нет. Польза растёт уже с первых тысяч шагов, а у пожилых людей она почти перестаёт расти после шести–восьми тысяч.",
    {"kind": "bars", "title": "ГДЕ ПОЛЬЗА ВЫХОДИТ НА ПЛАТО", "unit": "",
     "bars": [["Старше 60 лет", 7000], ["Младше 60 лет", 9000]], "note": "середина диапазонов 6–8 и 8–10 тыс. · Lancet Public Health, 2022"})
add("myths", "Для молодых плато наступает позже — около восьми–десяти тысяч. Так что десять тысяч не вредны, просто это не магическое число.",
    {"kind": "bigtext", "text": "НЕ МАГИЧЕСКОЕ ЧИСЛО", "sub": "10 000 — хорошо, но и 7 000 — отлично"})
add("myths", "Миф второй: шаги считаются, только если пройти их разом. Нет. Всемирная организация здравоохранения прямо говорит: важно любое движение.",
    "img:bus_stop", "ВАЖНО ЛЮБОЕ ДВИЖЕНИЕ")
add("myths", "Миф третий: главное — скорость. В большом анализе после учёта общего числа шагов темп ходьбы почти не влиял на риск ранней смерти. Сначала — количество.",
    {"kind": "bigtext", "text": "СНАЧАЛА — КОЛИЧЕСТВО", "sub": "темп важен меньше, чем число шагов"})
add("myths", "Миф четвёртый: ходьба — это не спорт. Для большинства людей быстрая ходьба — как раз та самая умеренная активность, которую советуют врачи.",
    {"kind": "bigtext", "text": "ХОДЬБА — ЭТО СПОРТ", "sub": "быстрая ходьба = умеренная активность"})
add("myths", "Миф пятый: если не ходишь каждый день, смысла нет. Японские учёные из Киото выяснили: даже те, кто проходил восемь тысяч шагов всего один–два дня в неделю, реже умирали в ближайшие десять лет, чем те, кто не проходил столько никогда.",
    {"kind": "bigtext", "text": "ДАЖЕ 1–2 ДНЯ В НЕДЕЛЮ", "sub": "8 000 шагов — уже польза (JAMA Network Open, 2023)"})
add("myths", "А вот и неприятная правда: по данным ВОЗ, почти треть взрослых в мире двигаются меньше нормы.",
    {"kind": "counter", "label": "ВЗРОСЛЫХ ДВИГАЮТСЯ МЕНЬШЕ НОРМЫ", "from": 0, "to": 31, "suffix": "%", "note": "≈ 1,8 млрд человек · ВОЗ, 2024"})

# ---------------------------------------------------------------- КАК НАБРАТЬ ШАГИ
add("how", "Как набрать шаги.", "card")
add("how", "Вот пять простых способов.",
    {"kind": "list", "title": "КАК НАБРАТЬ ШАГИ", "color": "blue",
     "items": ["Выходи на остановку раньше", "Лестница вместо лифта", "Разговор — на ходу", "Прогулка после еды",
               "Вечер с друзьями — пешком"]})
add("how", "Первое: выходи из автобуса на одну остановку раньше. Второе: выбирай лестницу вместо лифта.",
    "img:river_walk", "1–2 · ОСТАНОВКА И ЛЕСТНИЦА")
add("how", "Третье: разговаривай по телефону на ходу.", "img:phone_call_walk", "3 · ГОВОРИ НА ХОДУ")
add("how", "А посчитать шаги просто: шагомер есть почти в каждом смартфоне — тот самый «Манпо кэй», только у тебя в кармане.",
    {"kind": "bigtext", "text": "ШАГОМЕР В КАРМАНЕ", "sub": "есть почти в каждом смартфоне"})
add("how", "Четвёртое: гуляй хотя бы несколько минут после еды. И пятое: встречайся с друзьями не в кафе, а на прогулке.",
    "img:friends_walk", "4–5 · ПОСЛЕ ЕДЫ И С ДРУЗЬЯМИ")
add("how", "Начни с того, что есть, и добавляй по тысяче шагов в неделю. Семь тысяч — уже отличная цель, а десять — для тех, кому нравится.",
    {"kind": "bigtext", "text": "+1 000 ШАГОВ В НЕДЕЛЮ", "sub": "7 000 — отличная цель, 10 000 — по желанию"})
add("how", "Если было интересно, подпишись на канал и напиши в комментариях: сколько шагов ты прошёл сегодня?",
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
