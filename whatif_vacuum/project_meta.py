# Тексты публикации для «Что если оказаться в открытом космосе без скафандра?» (читается docs.py)

VIDEO_TITLE = "Что если оказаться в открытом космосе без скафандра?"

TITLES = [
    "Что если оказаться в открытом космосе без скафандра?",
    "15 секунд без скафандра: что будет с телом в космосе",
    "Взорвёшься или замёрзнешь? Космос без скафандра",
]

TAGS = ["что если", "открытый космос", "без скафандра", "вакуум", "что будет в космосе без скафандра", "скафандр",
        "джим леблан", "союз 11", "алексей леонов", "лука пармитано", "джозеф киттинджер", "граница армстронга",
        "космос", "наса", "научпоп"]

HASHTAGS = "#ЧтоЕсли #Космос #Скафандр"

CHAPTER_NAMES = {
    "hook": "1966: человек в вакуумной камере",
    "myths": "Мифы: взорвёшься, закипишь, замёрзнешь?",
    "seconds": "Первые 15 секунд и предел в 90 секунд",
    "limit": "Граница Армстронга и прыжок Киттинджера",
    "accidents": "Настоящие аварии: Леонов, «Союз-11», Пармитано",
    "suit": "Как спасает скафандр",
    "end": "Что запомнить",
}

DESC_INTRO = (
    "1966 год, Хьюстон. Во время испытаний в вакуумной камере у инженера НАСА Джима Леблана отсоединился шланг "
    "скафандра. Последнее, что он помнил, — как закипает слюна на языке. Он выжил. Так что будет, если оказаться "
    "в открытом космосе без скафандра? Разбираем вместе с котом-учёным Шрёди — он весь выпуск в космическом шлеме.\n\n"
    "В ролике: почему человек в вакууме не взорвётся, кровь не закипит и мгновенно не замёрзнет; что на самом деле "
    "опасно и почему нельзя задерживать дыхание; через сколько секунд отключается сознание и почему важны первые "
    "90 секунд; граница Армстронга — высота, где вода кипит при 37 °C; прыжок Джозефа Киттинджера с 31 км с "
    "распухшей рукой; первый выход в открытый космос Алексея Леонова; трагедия «Союза-11»; как Лука Пармитано "
    "чуть не утонул в шлеме; как устроен скафандр: давление, чистый кислород, костюм с трубками охлаждения, "
    "золотой светофильтр и реактивный ранец SAFER.\n\n"
    "Напиши в комментариях: вышел бы ты в открытый космос?")

SOURCES_LINE = ("NASA · Bioastronautics Data Book · Smithsonian National Air and Space Museum · ВВС США · ESA · "
                "Scientific American · Space.com · Live Science · Wikipedia. Полный список ссылок — в закреплённом "
                "комментарии.")

PHOTO_LINE = ("Фото: NASA (Public Domain, NASA Image and Video Library), ВВС США (Public Domain, Wikimedia Commons). "
              "Кот Шрёди нарисован специально для канала. Музыка: оригинальная. Голос: синтез речи.")

PHOTO_SECTION = ("Все фото — реальные снимки NASA из NASA Image and Video Library и один снимок ВВС США (прыжок "
                 "Киттинджера, 1960) с Wikimedia Commons; по закону США работы федеральных служащих находятся в "
                 "общественном достоянии (Public Domain). Каждое фото используется в ролике один раз. Своих фото "
                 "аварии Леблана и «Союза-11» в свободном доступе нет, поэтому там — подписанные иллюстрации (барокамера "
                 "NASA 1961 года, «Союз» на входе в атмосферу в 2012 году) и инфографика. Использование фото NASA не "
                 "означает одобрения ролика со стороны NASA. Персонаж-ведущий кот Шрёди (в том числе его шлем) "
                 "нарисован кодом (Python/Pillow) специально для канала «Что Если Лаб».")

SCENARIO_NOTE = ("Время до потери сознания в вакууме в источниках разное: 9–11 с (Bioastronautics Data Book, NASA), "
                 "12–15 с у Леблана, «около 15 секунд» в популярных обзорах; в ролике — «десять–пятнадцать секунд». "
                 "Год аварии Леблана в большинстве источников — 1966 (в одном списке NASA — 1965). Сколько секунд "
                 "длилась разгерметизация до возвращения давления, источники называют по-разному, поэтому в ролике "
                 "без цифры. «Распухнуть почти вдвое» — оценка для эбуллизма без сдавливающей одежды. Опыты на "
                 "собаках (авиабаза Брукс, 1965) — по обзорам в Scientific American и Bioastronautics Data Book. "
                 "Эпизод Леонова описан по общепринятой версии; Смитсоновский музей отмечает, что, по записям самого "
                 "Леонова, снижение давления было предусмотрено заранее. Объём воды в шлеме Пармитано по итогам "
                 "расследования — 1–1,5 л (в первый день называли до 5 л). Температуры +120/−150 °C — для "
                 "поверхностей станции на солнце и в тени. Шрёди — нарисованный персонаж: настоящих котов в космос не "
                 "отправляйте.")

VOICE_NOTE = ("Озвучка: офлайн-синтез Vosk TTS 0.9 (голос male_1, лицензия Apache 2.0); ударения проверены по словарю "
              "модели и исправлены вручную (stress.json); нормализация до −16 LUFS.")

THUMB = {"top": "РЕАЛЬНАЯ НАУКА", "line1": ("15 СЕКУНД", 150, (255, 255, 255)),
         "line2": ("БЕЗ СКАФАНДРА", 104, (255, 196, 40)), "bottom": "что будет с телом в открытом космосе",
         "tone": (0.92, 0.98, 1.12),
         "grad": ((6, 10, 34), (2, 4, 18)), "spots": ((40, 140, 255), (255, 90, 60)),   # космический синий фон
         "mascot": {"key": "shredi", "emotion": "scared", "pose": "helmet", "tired": 0.0, "t": 1.1, "h": 640,
                    "x": 790, "y": 90, "glow": (110, 180, 255)}}

FACTS = [
    ("Авария Джима Леблана: 14 декабря 1966 года, Центр пилотируемых полётов NASA (Хьюстон), испытание прототипа "
     "скафандра «Аполлона» в вакуумной камере; отсоединился шланг, давление в скафандре упало с 3,8 до ≈ 0,1 psi; "
     "Леблан запомнил, как пузырилась слюна на языке, и потерял сознание через ≈ 12–15 с; камеру быстро "
     "загерметизировали обратно, он поправился",
     ["https://www.popsci.com/how-nasa-goes-to-space-without-leaving-earth/",
      "https://awesci.com/2410",
      "https://www.scientificamerican.com/article/survival-in-space-unprotected-possible/"]),
    ("Человек в вакууме не взрывается: ткани раздуваются от пара (эбуллизм), тело может увеличиться почти вдвое, "
     "но кожа достаточно прочна и не рвётся",
     ["https://en.wikipedia.org/wiki/Ebullism",
      "https://gizmodo.com/what-would-really-happen-if-you-were-exposed-to-vacuum-5709637",
      "https://www.livescience.com/human-body-no-spacesuit"]),
    ("Кровь в сосудах не закипает (её держит давление кровообращения); закипают открытые жидкости — слюна, слёзы, "
     "влага в альвеолах",
     ["https://en.wikipedia.org/wiki/Armstrong_limit",
      "https://en.wikipedia.org/wiki/Ebullism"]),
    ("В вакууме нет конвекции и теплопроводности: тело теряет тепло в основном излучением и остывает часами; быстро "
     "подмерзают лишь места, где испаряется влага (губы, глаза); на солнце опасен ультрафиолет",
     ["https://www.livescience.com/human-body-no-spacesuit",
      "https://www.space.com/30066-what-happens-to-unprotected-body-in-outer-space.html"]),
    ("Поверхности МКС на солнце нагреваются примерно до +121 °C, в тени остывают примерно до −157 °C",
     ["https://letstalkscience.ca/educational-resources/backgrounders/temperature-on-earth-and-on-space-station",
      "https://www.airandspace.si.edu/stories/editorial/how-extreme-temperatures-affect-spacewalks"]),
    ("Нельзя задерживать дыхание: расширяющийся воздух разрывает лёгкие (баротравма); сознание сохраняется "
     "≈ 9–11 с, на самопомощь — не больше 5–10 с (Bioastronautics Data Book, NASA)",
     ["https://www.scientificamerican.com/article/survival-in-space-unprotected-possible/",
      "https://en.wikipedia.org/wiki/Uncontrolled_decompression",
      "https://gizmodo.com/what-would-really-happen-if-you-were-exposed-to-vacuum-5709637"]),
    ("Собаки (авиабаза Брукс, 1965), побывавшие в почти полном вакууме (1/380 атмосферы) до 90 с, всегда выживали; "
     "после более долгого воздействия реанимация не удавалась",
     ["https://www.scientificamerican.com/article/survival-in-space-unprotected-possible/",
      "https://gizmodo.com/what-would-really-happen-if-you-were-exposed-to-vacuum-5709637"]),
    ("Граница Армстронга: ≈ 18–19 км, давление ≈ 6,3 кПа — вода кипит при 37 °C; названа в честь генерала ВВС США, "
     "врача Гарри Армстронга",
     ["https://en.wikipedia.org/wiki/Armstrong_limit"]),
    ("Джозеф Киттинджер, «Эксельсиор III», 16 августа 1960 года: прыжок с 31 300 м; на подъёме отказала герметизация "
     "правой перчатки, рука распухла вдвое; свободное падение ≈ 4 мин 36 с, до 988 км/ч (614 миль/ч)",
     ["https://en.wikipedia.org/wiki/Project_Excelsior",
      "https://airandspace.si.edu/stories/editorial/long-lonely-leap",
      "https://www.holloman.af.mil/News/Display/Article/663718/august-16-marks-kittingers-historic-step/"]),
    ("Алексей Леонов, «Восход-2», 18 марта 1965 года — первый выход в открытый космос (≈ 12 мин); скафандр раздулся, "
     "и, чтобы вернуться в шлюз, Леонов снизил в нём давление",
     ["https://www.space.com/28858-first-spacewalk-alexei-leonov-50th-anniversary.html",
      "https://www.airandspace.si.edu/stories/editorial/how-two-cold-war-spacewalks-came-common-technological-solution",
      "https://www.smithsonianmag.com/air-space-magazine/turns-out-alexei-leonovs-first-spacewalk-wasnt-quite-dramatic-we-thought-180974522/"]),
    ("«Союз-11», 30 июня 1971 года: при разделении отсеков преждевременно открылся клапан выравнивания давления, "
     "кабина разгерметизировалась; Г. Добровольский, В. Волков, В. Пацаев были без скафандров и погибли — "
     "единственные люди, погибшие в космосе; после этого на взлёте и посадке обязательны скафандры «Сокол»",
     ["https://www.nasa.gov/feature/50-years-ago-remembering-the-crew-of-soyuz-11",
      "https://sma.nasa.gov/news/safety-messages/safety-message-item/descent-into-the-void",
      "https://en.wikipedia.org/wiki/Soyuz_11",
      "https://en.wikipedia.org/wiki/Sokol_space_suit"]),
    ("Лука Пармитано, выход EVA-23, 16 июля 2013 года: в шлем натекло 1–1,5 л воды из системы охлаждения, она "
     "закрыла глаза, нос и уши; до шлюза он добрался по страховочному тросу, выход прекращён досрочно",
     ["https://www.nasa.gov/history/10-years-ago-eva-23-how-a-high-visibility-close-call-cut-short-a-spacewalk/",
      "https://www.esa.int/Science_Exploration/Human_and_Robotic_Exploration/Volare/Astronaut_in_a_fishbowl",
      "https://www.pbs.org/wgbh/nova/article/whats-it-like-to-have-your-spacesuit-fill-with-water"]),
    ("Американский скафандр EMU: ≈ 4,3 psi (≈ 0,3 атм) чистого кислорода; перед выходом — предварительное дыхание "
     "кислородом, чтобы вывести азот и избежать кессонной болезни",
     ["https://nasa.gov/wp-content/uploads/2023/03/gernhardt-eva-ops-chp-5.4-2013.pdf",
      "https://asc-csa.gc.ca/eng/sciences/osm/decomp.asp"]),
    ("Костюм жидкостного охлаждения (LCVG) с трубками с водой; светофильтр шлема с тонким слоем золота отражает "
     "солнечный свет и инфракрасное излучение",
     ["https://www.nasa.gov/centers-and-facilities/johnson/spacewalk-spacesuit-basics/",
      "https://si.edu/object/gold-visor-apollo-extravehicular:nasm_A20050453000"]),
    ("Сумка с инструментами, упущенная 18 ноября 2008 года (STS-126), больше восьми месяцев была на орбите, за ней "
     "следили астрономы-любители; сгорела в атмосфере в августе 2009 года",
     ["https://www.space.com/7088-tool-bag-lost-space-meets-fiery.html",
      "https://www.scientificamerican.com/blog/news-blog/tool-kit-dropped-from-space-station-2009-08-03/"]),
]

PHOTO_CREDITS_HEADER = "Фото (NASA Image and Video Library; Киттинджер — ВВС США, Wikimedia Commons):"
