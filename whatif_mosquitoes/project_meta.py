# Тексты публикации для «Что если исчезнут все комары?» (читается docs.py)

VIDEO_TITLE = "Что если исчезнут все комары?"

TITLES = [
    "Что если исчезнут все комары?",
    "Мир без комаров: что будет с людьми и природой",
    "Комары исчезли. Спасение или катастрофа?",
]

TAGS = ["что если", "комары", "мир без комаров", "исчезновение комаров", "малярия", "денге", "самое опасное животное",
        "что будет если", "экология", "насекомые", "научпоп", "интересные факты", "природа", "болезни", "вольбахия"]

HASHTAGS = "#ЧтоЕсли #Комары #Природа"

CHAPTER_NAMES = {
    "hook": "Комары исчезли",
    "day1": "День 1: тишина над ухом",
    "summer": "Первое лето: конец малярии",
    "year1": "Год 1: новый шанс для тропиков",
    "nature": "Природа без комаров",
    "real": "Это уже делают: Флорида, Индонезия, Исландия",
    "now": "Как защититься от комаров",
}

DESC_INTRO = (
    "Что будет, если однажды все комары исчезнут — везде и навсегда? Ведь комар — самое смертоносное животное на "
    "планете. Проживём этот сценарий шаг за шагом: первый день, первое лето, год — и что станет с природой.\n\n"
    "В ролике: почему кусают только самки; сколько жизней уносят малярия и денге; что произойдёт с птицами тундры, "
    "оленями, рыбами и орхидеями; правда ли, что без комаров рухнет экосистема; как во Флориде выпускают генетически "
    "изменённых комаров, как в Индонезии бактерия вольбахия сократила денге на 77% и почему в 2025 году комары "
    "впервые появились даже в Исландии.\n\n"
    "А в конце — простые правила, как защититься от комаров уже сейчас. Пиши в комментариях: ты бы хотел, чтобы "
    "комары исчезли навсегда?")

SOURCES_LINE = ("ВОЗ (World Malaria Report 2024 и 2025, денге, болезни-переносчики) · Britannica · Nature (2010) · "
                "NEJM (2021) · Oxitec / EPA · Природоведческий институт Исландии (2025). Полный список ссылок — "
                "в закреплённом комментарии.")

PHOTO_LINE = "Фото: открытый набор PD12M (Public Domain / CC0). Музыка: оригинальная. Голос: синтез речи."

PHOTO_SECTION = ("Все фото — реальные снимки из открытого набора PD12M (Spawning / Source.Plus, лицензия набора "
                 "CDLA-Permissive-2.0): только Public Domain и CC0 (Wikimedia Commons, iNaturalist и др.). "
                 "Коммерческое использование разрешено, указание авторства не требуется — источники всё равно "
                 "перечислены. Каждое фото используется в ролике один раз.")

SCENARIO_NOTE = ("Сценарные элементы (исчезновение всех комаров разом, разгрузка больниц, рост туризма, ход событий "
                 "«день / лето / год») — мысленный эксперимент. Числа — из источников выше.")

VOICE_NOTE = ("Озвучка: офлайн-синтез Vosk TTS 0.9 (голос male_1, лицензия Apache 2.0); ударения проверены по словарю "
              "модели и исправлены вручную (stress.json); нормализация до −16 LUFS.")

THUMB = {"top": "ЧТО ЕСЛИ ИСЧЕЗНУТ КОМАРЫ?", "line1": ("МИР БЕЗ", 190, (255, 255, 255)),
         "line2": ("КОМАРОВ", 190, (255, 45, 75)), "bottom": "спасение или катастрофа?"}

FACTS = [
    ("ВОЗ: болезни, передаваемые переносчиками (комары, клещи и др.), — более 17% инфекционных болезней и более "
     "700 000 смертей в год",
     ["https://www.who.int/news-room/fact-sheets/detail/vector-borne-diseases"]),
    ("ВОЗ, World Malaria Report 2025: в 2024 году — 282 млн случаев малярии и 610 000 смертей; большинство "
     "погибших — дети до 5 лет в Африке (World Malaria Report 2024: 263 млн случаев и 597 000 смертей в 2023 году)",
     ["https://www.who.int/news/item/04-12-2025-new-tools-saved-a-million-lives-from-malaria-last-year-but-progress-under-threat-as-drug-resistance-rises",
      "https://www.who.int/teams/global-malaria-programme/reports/world-malaria-report-2024"]),
    ("ВОЗ: с 2000 года меры против малярии предотвратили около 2,2 млрд случаев и 12,7 млн смертей (оценка)",
     ["https://www.who.int/news/item/11-12-2024-reinvigorated-global-efforts-needed-to-curb-rising-malaria-threat"]),
    ("ВОЗ: 2024 год — рекорд по денге, более 14 млн случаев",
     ["https://www.who.int/publications/i/item/who-wer10052-665-678",
      "https://www.who.int/news-room/fact-sheets/detail/dengue-and-severe-dengue"]),
    ("Более 3500 видов комаров; кусают только самки (белок крови нужен для яиц), самцы питаются нектаром",
     ["https://kids.britannica.com/students/article/mosquito/275947"]),
    ("Комары находят людей по выдыхаемому CO₂ (на расстоянии), вблизи — по теплу и запаху кожи",
     ["https://www.sciencenews.org/blog/science-ticker/targeting-single-set-nerve-cells-may-block-mosquitoes"]),
    ("Nature (2010), «A world without mosquitoes»: по мнению многих экологов, исчезновение комаров не нанесёт "
     "экосистемам серьёзного вреда; оценка о сокращении числа гнездящихся в тундре птиц более чем вдвое оспаривается",
     ["https://doi.org/10.1038/466432a", "https://www.mprnews.org/story/2010/07/28/what-are-mosquitoes-for"]),
    ("Oxitec, Флорида-Кис, 2021: первый в США выпуск генетически изменённых самцов Aedes aegypti; самцы не кусают, "
     "их потомство женского пола не доживает до взрослой стадии",
     ["https://www.livescience.com/first-genetically-modified-mosquitoes-us.html",
      "https://www.smithsonianmag.com/smart-news/first-us-open-air-test-of-genetically-modified-mosquitoes-deemed-a-success-180979960/"]),
    ("Джокьякарта (Индонезия), NEJM 2021: комары с бактерией Wolbachia — на 77% меньше случаев денге и на 86% "
     "меньше госпитализаций",
     ["https://worldmosquitoprogram.org/en/news-stories/media-releases/wolbachia-dramatically-reduces-dengue-cases-peer-reviewed-and",
      "https://pmc.ncbi.nlm.nih.gov/articles/PMC8103655"]),
    ("Октябрь 2025: комаров (Culiseta annulata) впервые нашли в Исландии; теперь Антарктида — единственное место "
     "без комаров",
     ["https://www.npr.org/2025/10/22/nx-s1-5582748/iceland-mosquitoes-first-time",
      "https://e360.yale.edu/digest/iceland-mosquitoes"]),
    ("ВОЗ рекомендовала вакцины от малярии RTS,S (2021) и R21 (2023)",
     ["https://www.who.int/news/item/19-12-2024-2024-highlights-from-the-who-global-malaria-programme"]),
    ("Сравнение: акулы — 47 неспровоцированных укусов и 4 смерти за 2024 год (ISAF); змеи — 81–138 тыс. смертей в год (ВОЗ)",
     ["https://www.floridamuseum.ufl.edu/science/unprovoked-shark-bites-plummeted-in-2024",
      "https://www.who.int/news-room/fact-sheets/detail/snakebite-envenoming"]),
]
