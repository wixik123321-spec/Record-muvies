"""Сценарий и раскадровка «Что если это случится завтра? 5 катастроф» — единый источник.

python shots.py  →  build/shots.json, script_voiceover.txt, storyboard.md
Визуал: "img:<ключ>" — реальное фото (PD12M: Public Domain / CC0), "card" — заставка раздела,
или словарь инфографики {"kind": ...}. Каждый ключ фото используется один раз — фото не повторяются.
"""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TITLE = "Что если это случится завтра? 5 катастроф"

NOPPL = r"people|\bman\b|woman|person|crowd|tourists?"
PD_QUERIES = {
    # --- хук: 1816, «Франкенштейн»
    "snow_summer": {"all": [r"snow", r"flowers|green leaves|blossom|tulips|crops|corn|garden|roses"], "not": NOPPL},
    "geneva_lake": {"all": [r"lake geneva|lac l[eé]man|lausanne|montreux|vevey|geneva"], "not": r"map|fountain|bus|car|street|people"},
    "diodati": [r"residence of lord byron|villa diodati"],
    "manuscript": {"all": [r"quill|manuscript|handwritten|old letter|ink pen"], "not": r"map|painting|printed|newspaper"},
    "eruption": {"all": [r"volcano|volcanic", r"erupt|eruption|lava|ash plume|ash cloud|plume of smoke"], "not": r"black and white|map|model|toy"},
    # --- супервулкан
    "crater": {"all": [r"crater|caldera", r"volcano|volcanic|rim|lake"], "not": r"moon|map|impact|people"},
    "geyser": {"all": [r"geyser|old faithful"], "not": r"black and white|old photo|map|people|crowd"},
    "hot_spring": {"all": [r"grand prismatic|hot springs?|hydrothermal|thermal pool|thermal spring", r"yellowstone|steam|colorful|pool|terrace"], "not": NOPPL + r"|bath|spa|hotel"},
    "ash": [r"volcanic ash|covered (in|with) ash|ash fall|ashfall|ash cloud|ash plume|ash-covered"],
    "airport": {"all": [r"airliners?|passenger (jets?|planes?|aircraft)|commercial (jets?|airplanes?|aircraft)|airplanes", r"parked|gates?|terminal|tarmac|apron|lined up|row"], "not": NOPPL + r"|helicopter|truck|military|museum|toy|model|fire"},
    "frost": {"all": [r"frost|frozen|ice crystals|hoarfrost", r"crops?|corn|wheat|field|plants|leaves|grass|berries|apples?"], "not": NOPPL},
    "volcanologist": {"all": [r"scientists?|geologists?|volcanologists?|researchers?", r"volcano|lava|crater|volcanic"], "not": r"painting|drawing"},
    # --- астероид
    "fireball": {"all": [r"shooting star|meteor shower|fireball|bolide|streak of light|meteor streak|perseid|geminid"], "not": r"meteorite|rock|stone|fireworks"},
    "broken_glass": [r"broken (window|glass)|shattered (window|glass)|cracked (window|glass)|smashed (window|glass)"],
    "meteorite": {"all": [r"meteorite"], "not": r"ruler|scale|label|text"},
    "fallen_trees": {"all": [r"(fallen|uprooted|toppled|flattened|broken|downed) trees|windthrow|blown down|tree trunks lying"], "not": NOPPL + r"|street|road|picnic|car"},
    "dinosaur": {"all": [r"dinosaur|tyrannosaurus|t\. rex", r"skeleton|fossil|bones"], "not": r"toy|statue|model|painting|cartoon|drawing|people|children"},
    "asteroid": {"all": [r"asteroid|bennu|itokawa|ryugu|\bvesta\b|\bceres\b|\beros\b"], "not": r"three different|meteorite|map|drawing|black and white photo"},
    "observatory": {"all": [r"observatory|telescope", r"night|stars|dome|sky|milky way"], "not": NOPPL},
    "earth_orbit": {"all": [r"international space station|from space|from orbit", r"earth|clouds|ocean|planet|city lights|coast"], "not": r"astronaut|spacesuit|map|model"},
    # --- солнечная буря
    "sun": {"all": [r"\bsun\b", r"sunspots?|solar flare|solar disk|corona|surface of the sun|solar dynamics|solar observatory"], "not": r"boat|sunset|sunrise|beach|flower"},
    "aurora": {"all": [r"aurora|northern lights"], "not": r"map|illinois|colorado|city of aurora|street|building|text"},
    "aurora2": {"all": [r"aurora borealis|northern lights", r"lake|water|mountains|reflection|forest|trees"], "not": r"map|illinois|colorado|text"},
    "telegraph": {"all": [r"telegraph", r"key|instrument|machine|apparatus|device"], "not": r"pole|map|building|office|people|man"},
    "power_lines": {"all": [r"power lines|transmission lines|pylons?|high[- ]voltage|electricity towers?"], "not": NOPPL + r"|map"},
    "substation": {"all": [r"substation|transformers?|power station|electrical grid"], "not": NOPPL + r"|toy|map|robot"},
    "rocket": {"all": [r"rocket|falcon 9", r"launch|lift ?off|launching|smoke|flame"], "not": r"model|toy|museum|firework|people"},
    "satellite": {"all": [r"satellite|space station|spacecraft", r"orbit|space|earth|solar panels?"], "not": r"dish|antenna on|map|view of a|model|museum|astronaut"},
    # --- мегацунами
    "alaska_bay": {"all": [r"alaska", r"fjord|bay|glacier|mountains|inlet|cove"], "not": NOPPL + r"|map|cruise ship|town"},
    "fishing_boat": {"all": [r"fishing boats?|trawler|fishing vessel|small boat", r"bay|harbou?r|anchored|mountains|fjord"], "not": NOPPL + r"|painting"},
    "rockslide": {"all": [r"rockslide|landslide|rock ?fall|rock slide|scree slope|collapsed cliff|mountain slope"], "not": NOPPL + r"|map|sign|road"},
    "big_wave": {"all": [r"waves?", r"crashing|breaking|large|tall|huge|giant|stormy|massive"], "not": NOPPL + r"|surfer|surfing|beach umbrella|painting|pool|hair"},
    "stormy_sea": {"all": [r"stormy|rough sea|storm|choppy", r"sea|ocean|waves|water"], "not": NOPPL + r"|painting|ship|boat"},
    "fjord": {"all": [r"fjord|fiord|geiranger|milford sound|sognefjord|naeroy|lysefjord"], "not": NOPPL + r"|map|book|page|ship|cruise|town|village|drawing"},
    "glacier": {"all": [r"glacier", r"calving|ice wall|ice cliff|icebergs?|blue ice|crevasses?"], "not": NOPPL + r"|map"},
    "canary_coast": {"all": [r"canary islands|la palma|tenerife|lanzarote|gran canaria", r"coast|cliffs?|ocean|volcan"], "not": NOPPL + r"|map|bird|hotel"},
    # --- магнитные полюса
    "compass": {"all": [r"\bcompass\b", r"hand|needle|magnetic|close-up|close up|wooden|brass|table"], "not": r"map|rose|drawing|painting|people|book"},
    "sea_ice": {"all": [r"sea ice|ice floes?|pack ice|arctic ocean|polar ice|icebergs?"], "not": NOPPL + r"|map|ship|penguin"},
    "birds_flock": {"all": [r"flock of|birds flying|migrating|migration|v[- ]formation", r"birds|geese|cranes|starlings|swans"], "not": r"painting|drawing|map|chickens"},
    "sea_turtle": {"all": [r"sea turtle|green turtle|loggerhead|hawksbill"], "not": r"painting|drawing|statue|toy|shell only"},
    # --- финал
    "radio_telescope": {"all": [r"radio telescope|antenna array|large satellite dish|radio observatory|parabolic antenna"], "not": NOPPL + r"|roof|house|map"},
    "stargazers": {"all": [r"people|person|man|woman|couple|friends", r"looking (up )?at|watching|gazing", r"stars|night sky|milky way|meteor|aurora"], "not": r"painting|drawing|telescope shop"},
}
PD_BAD = (r"painting|drawing|illustration|engraving|lithograph|sketch|diagram|poster|postcard|stamp|cartoon|"
          r"watercolor|etching|woodcut|print of|map of|logo|coin|toy|miniature|lego|figurine|insect|spider")
ASSETS = {k: k for k in PD_QUERIES}

KEYWORDS = ["вулкан", "тамбор", "йеллоустоун", "пепел", "астероид", "челябинск", "тунгус", "динозавр", "апофис",
            "солнц", "буря", "кэррингтон", "сияни", "квебек", "спутник", "волн", "литуй", "ульрих", "цунами",
            "полюс", "магнит", "компас", "франкенштейн", "шанс"]

SECTIONS = [
    ("hook", "", "mystery"),
    ("volcano", "СУПЕРВУЛКАН", "tense"),
    ("asteroid", "АСТЕРОИД", "epic"),
    ("sun", "СОЛНЕЧНАЯ БУРЯ", "tense"),
    ("wave", "МЕГАЦУНАМИ", "tense"),
    ("poles", "МАГНИТНЫЕ ПОЛЮСА", "mystery"),
    ("odds", "ШАНСЫ", "upbeat"),
]
S = {k: [] for k, _, _ in SECTIONS}


def add(sec, text, visual, onscreen="", **kw):
    S[sec].append({"text": text, "visual": visual, "onscreen": onscreen, **kw})


# ---------------------------------------------------------------- ХУК: 1816
add("hook", "Июнь тысяча восемьсот шестнадцатого года. В Америке идёт снег, в Европе гибнет урожай, и никто не понимает, куда пропало лето.",
    "img:snow_summer", "1816: ГОД БЕЗ ЛЕТА")
add("hook", "На Женевском озере из-за бесконечных гроз компания друзей сидит взаперти на вилле у поэта Байрона.",
    "img:geneva_lake", "ЖЕНЕВСКОЕ ОЗЕРО")
add("hook", "От скуки они устраивают спор: кто напишет самую страшную историю.", "img:diodati", "ВИЛЛА ДИОДАТИ")
add("hook", "И восемнадцатилетняя Мэри Шелли придумывает «Франкенштейна» — роман, который читают до сих пор.",
    "img:manuscript", "ТАК РОДИЛСЯ «ФРАНКЕНШТЕЙН»")
add("hook", "А виноват во всём вулкан Тамбора в Индонезии. Годом раньше он выбросил в небо столько пепла и газов, что похолодало на всей планете.",
    "img:eruption", "ВУЛКАН ТАМБОРА, 1815")
add("hook", "Одно извержение на другом конце света изменило погоду, судьбы людей и даже литературу.",
    {"kind": "bigtext", "text": "ОДНО ИЗВЕРЖЕНИЕ", "sub": "изменило погоду, судьбы и литературу"})
add("hook", "Сегодня разберём пять катастроф, которые могут начаться в любой день: супервулкан, астероид, солнечную бурю, мегацунами и переворот магнитных полюсов.",
    {"kind": "list", "title": "5 КАТАСТРОФ", "color": "red",
     "items": ["Супервулкан", "Астероид", "Солнечная буря", "Мегацунами", "Переворот полюсов"]})
add("hook", "Для каждой — реальная история, что будет, если это случится завтра, и насколько это вероятно. А в конце узнаем, какая из них на самом деле самая опасная.",
    {"kind": "timeline", "title": "ДЛЯ КАЖДОЙ", "items": ["ИСТОРИЯ", "ЕСЛИ ЗАВТРА", "ШАНСЫ"]})

# ---------------------------------------------------------------- СУПЕРВУЛКАН
add("volcano", "Супервулкан.", "card")
add("volcano", "Тамбора сразу убила не меньше десяти тысяч человек, а потом от голода и болезней погибли ещё десятки тысяч.",
    {"kind": "counter", "label": "ПОГИБЛИ СРАЗУ", "from": 0, "to": 10000, "prefix": ">",
     "note": "и ещё десятки тысяч — от голода и болезней"})
add("volcano", "И всё же это был не супервулкан. Супервулканом называют вулкан, который хотя бы раз выбросил больше тысячи кубических километров породы. Тамбора выбросила около ста пятидесяти.",
    {"kind": "bars", "title": "ВЫБРОС ПОРОДЫ, КМ³", "unit": "",
     "bars": [["Тамбора, 1815", 150], ["Супервулкан", 1000]], "note": "USGS · Britannica"})
add("volcano", "Самый известный супервулкан — Йеллоустоун в США. Под знаменитым парком с гейзерами лежит огромный резервуар магмы.",
    "img:geyser", "ЙЕЛЛОУСТОУН")
add("volcano", "Последнее такое извержение было там около шестисот тридцати тысяч лет назад.",
    "img:hot_spring", "631 000 ЛЕТ НАЗАД")
add("volcano", "Что будет, если он проснётся завтра? По модели геологической службы США, пепел накроет почти всю страну: рядом с вулканом — слоем больше метра, а на побережьях — от миллиметров до сантиметров.",
    "img:ash", "ПЕПЕЛ ПО ВСЕЙ СТРАНЕ")
add("volcano", "Встанут самолёты, пострадают посевы, а планета может похолодать на несколько лет — как в тысяча восемьсот шестнадцатом, только сильнее.",
    "img:airport", "САМОЛЁТЫ НА ЗЕМЛЕ")
add("volcano", "Без урожая останутся целые регионы.", "img:frost", "ВУЛКАНИЧЕСКАЯ ЗИМА")
add("volcano", "Но шанс такого извержения в ближайший год, по оценке геологической службы США, — примерно один к семистам тридцати тысячам.",
    {"kind": "bigtext", "text": "1 : 730 000", "sub": "шанс супер-извержения Йеллоустоуна за год (USGS)"})
add("volcano", "Йеллоустоун вовсе не «просрочен», как пишут в страшилках, а за ним круглосуточно следят учёные и приборы.",
    "img:volcanologist", "ЗА НИМ СЛЕДЯТ")

# ---------------------------------------------------------------- АСТЕРОИД
add("asteroid", "Астероид.", "card")
add("asteroid", "Утро пятнадцатого февраля две тысячи тринадцатого года, Челябинск. Небо прорезает вспышка ярче Солнца.",
    "img:fireball", "ЧЕЛЯБИНСК, 2013")
add("asteroid", "Люди подходят к окнам посмотреть, что случилось, — и через пару минут приходит ударная волна.",
    "img:broken_glass", "УДАРНАЯ ВОЛНА")
add("asteroid", "Осколки стёкол ранили около полутора тысяч человек. А сделал всё это камень около двадцати метров в поперечнике.",
    {"kind": "counter", "label": "ПОСТРАДАВШИХ В ЧЕЛЯБИНСКЕ", "from": 0, "to": 1500, "prefix": "≈",
     "note": "в основном от осколков стекла"})
add("asteroid", "Его обломки собрали, и учёные изучают их до сих пор.", "img:meteorite", "ОБЛОМКИ МЕТЕОРИТА")
add("asteroid", "В тысяча девятьсот восьмом году над сибирской рекой Подкаменная Тунгуска взорвалось тело покрупнее. Оно повалило около восьмидесяти миллионов деревьев на площади больше двух тысяч квадратных километров.",
    "img:fallen_trees", "ТУНГУСКА, 1908")
add("asteroid", "А шестьдесят шесть миллионов лет назад десятикилометровый астероид упал у полуострова Юкатан и помог закончить эпоху динозавров.",
    "img:dinosaur", "КОНЕЦ ДИНОЗАВРОВ")
add("asteroid", "Что будет, если камень прилетит завтра? Двадцатиметровый выбьет окна, как в Челябинске. Пятидесятиметровый повалит лес, как на Тунгуске. А удар километрового почувствует вся планета.",
    {"kind": "list", "title": "ЕСЛИ АСТЕРОИД ЗАВТРА", "color": "red",
     "items": ["20 м — выбитые окна", "50 м — повален лес", "1 км — удар по всей планете", "10 км — массовое вымирание"]})
add("asteroid", "Но тут у людей уже есть план. Почти все околоземные астероиды крупнее километра найдены, и, по расчётам астрономов, ни один из них не столкнётся с Землёй как минимум ближайшую тысячу лет.",
    "img:observatory", "КРУПНЫЕ — НАЙДЕНЫ")
add("asteroid", "А в две тысячи двадцать втором году аппарат «Дарт» специально врезался в астероид Диморф и сократил его оборот на тридцать три минуты. Впервые люди сдвинули небесное тело.",
    {"kind": "factcard", "title": "МИССИЯ DART, 2022", "rows": [["Цель", "астероид Диморф"], ["Удар", "≈ 6 км/с"],
                                                               ["Итог", "оборот короче на 33 минуты"]],
     "photo": "asteroid"})
add("asteroid", "А тринадцатого апреля двадцать девятого года астероид Апофис пролетит ближе многих спутников связи — примерно в тридцати двух тысячах километров от Земли. Он пройдёт мимо, а миллионы людей увидят его без телескопа.",
    "img:earth_orbit", "АПОФИС, 2029")

# ---------------------------------------------------------------- СОЛНЕЧНАЯ БУРЯ
add("sun", "Солнечная буря.", "card")
add("sun", "Первое сентября тысяча восемьсот пятьдесят девятого года. Английский астроном Ричард Кэррингтон зарисовывает пятна на Солнце и вдруг видит ослепительную вспышку.",
    "img:sun", "1859: ВСПЫШКА")
add("sun", "Меньше чем через сутки на Землю обрушивается магнитная буря. Полярное сияние видят даже на Кубе и Гавайях.",
    "img:aurora", "СИЯНИЕ НАД ТРОПИКАМИ")
add("sun", "Телеграфы искрят, а операторы линии Бостон — Портленд отключают батареи и ещё два часа передают сообщения на токе, который навела буря.",
    "img:telegraph", "ТЕЛЕГРАФ БЕЗ БАТАРЕЙ")
add("sun", "В тысяча девятьсот восемьдесят девятом году буря послабее меньше чем за полторы минуты обесточила канадскую провинцию Квебек: миллионы людей остались без света на девять часов.",
    "img:power_lines", "КВЕБЕК, 1989")
add("sun", "А в феврале двадцать второго года даже слабая буря сбросила с орбиты тридцать восемь новых спутников «Старлинк».",
    "img:rocket", "38 СПУТНИКОВ")
add("sun", "Что будет, если буря, как в тысяча восемьсот пятьдесят девятом, ударит завтра? Под угрозой трансформаторы, спутники, навигация и связь. Где-то свет может пропасть на недели.",
    {"kind": "list", "title": "ЕСЛИ БУРЯ ЗАВТРА", "color": "blue",
     "items": ["Энергосети и трансформаторы", "Спутники и GPS", "Радиосвязь", "Авиаперелёты"]})
add("sun", "Шанс такой бури, по разным оценкам, — от долей процента до двенадцати процентов за десять лет. Из катастроф планетного масштаба в нашем списке это самая вероятная.",
    {"kind": "bigtext", "text": "ДО 12% ЗА 10 ЛЕТ", "sub": "шанс бури уровня 1859 года (оценки от долей процента)"})
add("sun", "Зато сегодня за Солнцем круглосуточно следят спутники, и о буре мы обычно узнаём за день-три — есть время подготовить сети.",
    "img:satellite", "ЗА СОЛНЦЕМ СЛЕДЯТ")

# ---------------------------------------------------------------- МЕГАЦУНАМИ
add("wave", "Мегацунами.", "card")
add("wave", "Девятое июля тысяча девятьсот пятьдесят восьмого года, Аляска. В бухте Литуйя на якоре стоят три рыбацкие лодки.",
    "img:alaska_bay", "БУХТА ЛИТУЙЯ, 1958")
add("wave", "На одной из них — рыбак Говард Ульрих и его семилетний сын.", "img:fishing_boat", "ОТЕЦ И СЫН")
add("wave", "Около десяти вечера землетрясение обрушивает в бухту около тридцати миллионов кубометров скалы.",
    "img:rockslide", "30 МЛН М³ СКАЛЫ")
add("wave", "Волна выплёскивается на склон напротив и сносит лес на высоте пятисот двадцати четырёх метров. Это выше любого небоскрёба Европы.",
    {"kind": "counter", "label": "ВЫСОТА ЗАПЛЕСКА", "from": 0, "to": 524, "suffix": " М",
     "note": "самая высокая волна в истории наблюдений"})
add("wave", "Ульрих разворачивает лодку носом к волне. Её подбрасывает на гребень, якорная цепь лопается, но отец и сын выживают.",
    "img:big_wave", "ОНИ ВЫЖИЛИ")
add("wave", "Ещё одна пара тоже спасается, а третью лодку волна уносит навсегда.", "img:stormy_sea")
add("wave", "Такие волны рождаются там, где в воду рушатся горы или ледники, — в узких фьордах.", "img:fjord", "УЗКИЕ ФЬОРДЫ")
add("wave", "В две тысячи двадцать третьем году обвал в гренландском фьорде поднял волну высотой двести метров. Вода качалась в нём ещё девять дней, и эти колебания уловили сейсмографы по всему миру.",
    "img:glacier", "ГРЕНЛАНДИЯ, 2023")
add("wave", "А вот страшилку, будто остров Ла-Пальма может обрушиться и смыть побережье Америки, большинство учёных считает сильно преувеличенной.",
    "img:canary_coast", "МИФ ПРО ЛА-ПАЛЬМУ")
add("wave", "Если завтра где-то сорвётся гора, беда будет местной. Главное — не оказаться в этот момент в узкой бухте под отвесными склонами.",
    {"kind": "bigtext", "text": "ОПАСНОСТЬ МЕСТНАЯ", "sub": "узкие бухты и фьорды под отвесными склонами"})

# ---------------------------------------------------------------- МАГНИТНЫЕ ПОЛЮСА
add("poles", "Магнитные полюса.", "card")
add("poles", "Магнитное поле Земли — невидимый щит, который отклоняет заряженные частицы с Солнца. По нему ориентируются компасы, птицы и морские черепахи.",
    "img:compass", "НЕВИДИМЫЙ ЩИТ")
add("poles", "Черепахи даже возвращаются откладывать яйца на тот самый пляж, где родились.", "img:sea_turtle",
    "НАВИГАТОР ВНУТРИ")
add("poles", "Но полюса не стоят на месте. Северный магнитный полюс уже много лет ползёт из Канады в сторону Сибири, в отдельные годы — больше чем на пятьдесят километров.",
    "img:sea_ice", "ПОЛЮС УХОДИТ В СИБИРЬ")
add("poles", "А за последние двести лет поле ослабло примерно на девять процентов.",
    {"kind": "counter", "label": "ПОЛЕ ОСЛАБЛО", "from": 0, "to": 9, "suffix": "%", "note": "за ~200 лет · ESA, спутники Swarm"})
add("poles", "Иногда полюса вообще меняются местами: север становится югом. Последний раз это случилось около семисот восьмидесяти тысяч лет назад.",
    "img:aurora2", "780 000 ЛЕТ НАЗАД")
add("poles", "Что будет, если переворот начнётся завтра? Ничего резкого: он растягивается на сотни и тысячи лет.",
    {"kind": "bigtext", "text": "СОТНИ И ТЫСЯЧИ ЛЕТ", "sub": "так долго идёт переворот полюсов"})
add("poles", "Поле ослабнет, но не исчезнет. Спутникам придётся сложнее, полярные сияния станут видны южнее, а компасам и перелётным птицам придётся привыкать.",
    "img:birds_flock", "СИЯНИЯ ЮЖНЕЕ")
add("poles", "И главное: в окаменелостях нет следов массовых вымираний во время прошлых переворотов.",
    {"kind": "bigtext", "text": "ВЫМИРАНИЙ НЕ БЫЛО", "sub": "NASA: окаменелости не показывают резких изменений"})

# ---------------------------------------------------------------- ШАНСЫ
add("odds", "Так что опаснее?", "card")
add("odds", "Подведём итог.",
    {"kind": "list", "title": "ЧТО ОПАСНЕЕ", "color": "blue",
     "items": ["Солнечная буря — самая вероятная", "Мегацунами — опасность местная", "Астероиды — под наблюдением",
               "Супервулкан — 1 к 730 000 в год", "Полюса — растянется на века"]})
add("odds", "Самая реальная угроза — солнечная буря. Она не уничтожит жизнь, но может надолго оставить нас без света и связи.",
    "img:substation", "ГЛАВНАЯ УГРОЗА")
add("odds", "Остальные катастрофы либо очень редки, либо мы уже умеем замечать их заранее.", "img:radio_telescope",
    "МЫ УМЕЕМ ЗАМЕЧАТЬ")
add("odds", "Вспомни лето тысяча восемьсот шестнадцатого: тогда люди не понимали, что происходит. Сегодня за вулканами, небом и Солнцем следят тысячи приборов.",
    "img:stargazers", "МЫ СЛЕДИМ")
add("odds", "Если было интересно, подпишись на канал и напиши в комментариях: какая из этих катастроф пугает тебя больше всего?",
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
