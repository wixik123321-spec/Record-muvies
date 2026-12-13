# Тексты публикации для «Что если не мыться?» (читается docs.py)

VIDEO_TITLE = "Что если не мыться?"

TITLES = [
    "Что если не мыться? Он не мылся 60 лет",
    "Что будет, если не мыться: день, неделя, месяц… 60 лет",
    "Самый грязный человек в мире: что будет, если не мыться",
]

TAGS = ["что если", "что будет если не мыться", "не мыться", "аму хаджи", "самый грязный человек в мире",
        "гигиена", "запах пота", "перхоть", "как часто мыться", "душ каждый день", "мытьё рук", "земмельвейс",
        "душ на мкс", "научпоп", "интересные факты"]

HASHTAGS = "#ЧтоЕсли #Гигиена #Наука"

CHAPTER_NAMES = {
    "hook": "Аму Хаджи: 60 лет без мытья",
    "day1": "1 день: миллион бактерий и запах пота",
    "week": "1 неделя: перхоть, носки и сыр",
    "month": "1 месяц: эксперименты и дерматит",
    "space": "Как моются на МКС",
    "years": "60 лет: чем закончилась история",
    "hands": "Главное — руки: доктор Земмельвейс",
    "how": "Как мыться правильно: 5 правил",
}

DESC_INTRO = (
    "В иранской деревне Дежга жил Аму Хаджи — его прозвали самым грязным человеком на планете: он не мылся больше "
    "полувека. Что на самом деле происходит с человеком без душа? Разбираем по дням вместе с котом-учёным Шрёди, "
    "который моется каждый день — языком.\n\n"
    "В ролике: сколько бактерий живёт на коже; почему свежий пот не пахнет и кто на самом деле виноват в запахе; "
    "откуда перхоть и почему носки пахнут как сыр; правда ли, что прыщи — от грязи; месяц без мыла и пять лет почти "
    "без душа; дерматит «от пренебрежения»; как моются на МКС и куда девается вода; чем закончилась история Аму Хаджи; "
    "как доктор Земмельвейс спасал рожениц мытьём рук.\n\n"
    "А в конце — 5 простых правил, как мыться правильно. Напиши в комментариях: как часто ты принимаешь душ?\n\n"
    "Не медицинская консультация.")

SOURCES_LINE = ("CBS News · Wikipedia · J Am Acad Dermatol (2013) · Scientific Reports (2020) · Can J Microbiol (2006) · "
                "NYT Magazine (2014) · Yale SPH · DermNet · Smithsonian · NASA (2023) · CDC · Harvard Health. "
                "Полный список ссылок — в закреплённом комментарии.")

PHOTO_LINE = ("Фото: открытый набор PD12M (Public Domain / CC0). Кот Шрёди нарисован специально для канала. "
              "Музыка: оригинальная. Голос: синтез речи.")

PHOTO_SECTION = ("Все фото — реальные снимки из открытого набора PD12M (Spawning / Source.Plus, лицензия набора "
                 "CDLA-Permissive-2.0): только Public Domain и CC0 (Wikimedia Commons, iNaturalist). "
                 "Коммерческое использование разрешено, указание авторства не требуется — источники всё равно "
                 "перечислены. Каждое фото используется в ролике один раз. Фото Аму Хаджи в ролике нет: его снимки "
                 "защищены авторским правом, поэтому история рассказана словами и инфографикой. Персонаж-ведущий кот "
                 "Шрёди нарисован кодом (Python/Pillow) специально для канала «Что Если Лаб».")

SCENARIO_NOTE = ("Хронология «день / неделя / месяц» — обобщение: у разных людей всё по-разному. История Аму Хаджи — "
                 "редкое исключение, а не пример; причина его смерти не сообщалась, связь с мытьём не доказана. "
                 "Не медицинская консультация: при зуде, шелушении и стойком запахе обратитесь к дерматологу. "
                 "Шрёди — нарисованный персонаж; людям умываться языком не нужно.")

VOICE_NOTE = ("Озвучка: офлайн-синтез Vosk TTS 0.9 (голос male_1, лицензия Apache 2.0); ударения проверены по словарю "
              "модели и исправлены вручную (stress.json); нормализация до −16 LUFS.")

THUMB = {"top": "РЕАЛЬНАЯ ИСТОРИЯ", "line1": ("60 ЛЕТ", 150, (255, 255, 255)),
         "line2": ("БЕЗ МЫТЬЯ", 124, (255, 45, 75)), "bottom": "что будет с телом — по дням",
         "tone": (1.0, 1.0, 1.0),
         "mascot": {"key": "shredi", "emotion": "disgust", "pose": "soap", "tired": 0.0, "t": 2.2, "h": 700,
                    "x": 742, "y": 40, "glow": (120, 230, 160)}}

FACTS = [
    ("Аму Хаджи (Amou Haji) из деревни Дежга (провинция Фарс, Иран) не мылся больше полувека — по многим данным около "
     "60 лет, считая, что вода и мыло сделают его больным; ел падаль и сбитых животных, пил из старой канистры, курил "
     "трубку с сухим навозом; жил отшельником — в яме и в домике, который построили соседи; по словам односельчан, "
     "в юности пережил эмоциональное потрясение. За несколько месяцев до смерти соседи впервые уговорили его помыться. "
     "Умер 23 октября 2022 года в 94 года (IRNA); причина смерти не сообщалась",
     ["https://www.cbsnews.com/news/iran-dirtiest-man-in-the-world-amou-haji-dead-at-94",
      "https://en.wikipedia.org/wiki/Amou_Haji",
      "https://www.timesofisrael.com/iran-hermit-eschews-showers-for-60-years/"]),
    ("Кошки тратят на груминг, по разным оценкам, от четверти до половины времени бодрствования; потеют в основном "
     "подушечками лап (Purina, PetMD, Catster)",
     ["https://www.catster.com/cat-behavior/how-many-hours-do-cats-groom/",
      "https://purina.com/articles/cat/health/skin-fur-ears/do-cats-sweat",
      "https://www.petmd.com/cat/general-health/how-do-cats-sweat"]),
    ("На 1 см² кожи — около миллиона бактерий сотен видов; большинство безвредны или полезны и защищают кожу от "
     "патогенов (Chen & Tsao, J Am Acad Dermatol, 2013; Grice & Segre, Nat Rev Microbiol, 2011)",
     ["https://pmc.ncbi.nlm.nih.gov/articles/PMC3686918", "https://pmc.ncbi.nlm.nih.gov/articles/PMC3535073/"]),
    ("Свежий пот почти не пахнет; бактерия Staphylococcus hominis с помощью особого фермента превращает вещества из "
     "пота подмышек в тиоспирты — самые едкие компоненты запаха тела (Rudden et al., Scientific Reports, 2020; "
     "Йоркский университет)",
     ["https://www.nature.com/articles/s41598-020-68860-z",
      "https://york.ac.uk/news-and-events/news/2020/research/enzyme-body-odour"]),
    ("Дрожжи Malassezia питаются кожным салом и участвуют в появлении перхоти, но живут и на здоровой коже головы, "
     "поэтому одни они перхоть не вызывают (обзоры в PubMed)",
     ["https://pmc.ncbi.nlm.nih.gov/articles/PMC3494381", "https://pubmed.ncbi.nlm.nih.gov/18004291/"]),
    ("Запах ног: Staphylococcus epidermidis превращает лейцин из пота в изовалериановую кислоту (Ara et al., "
     "Canadian Journal of Microbiology, 2006); та же кислота есть в сырах и даёт часть их аромата",
     ["https://pubmed.ncbi.nlm.nih.gov/16699586/", "https://en.wikipedia.org/wiki/Isovaleric_acid"]),
    ("Прыщи не вызываются грязью; слишком частое и грубое умывание может усилить раздражение (MSD Manuals; "
     "дерматологи в CBS News)",
     ["https://msdmanuals.com/home/news/editorial/2021/04/22/21/14/acne-myths-and-misconceptions",
      "https://www.cbsnews.com/news/acne-myths-persist"]),
    ("Джулия Скотт, New York Times Magazine, май 2014: 4 недели без мыла, шампуня и дезодоранта, дважды в день — спрей "
     "AOBiome с бактериями Nitrosomonas eutropha, которые питаются аммиаком из пота; после эксперимента колонию смыли "
     "три душа с мылом",
     ["https://gizmodo.com/a-woman-replaced-her-soap-with-a-daily-mist-of-bacteria-1580161219",
      "https://ksj.mit.edu/tracker-archive/what-happens-when-you-try-wash-yourself/"]),
    ("Врач и журналист Джеймс Хэмблин около пяти лет почти не принимал душ (руки мыл, грязь смывал водой) и написал "
     "книгу «Clean: The New Science of Skin» (2020)",
     ["https://ysph.yale.edu/news-article/26481/", "https://www.sciencefriday.com/articles/book-showering/"]),
    ("Дерматит неглекта (dermatitis/dermatosis neglecta) — корка из кожного сала, пота, кератина и бактерий при "
     "недостаточном очищении кожи; лечится мытьём и мягким трением мочалкой (DermNet)",
     ["https://dermnetnz.org/topics/dermatitis-neglecta", "https://pmc.ncbi.nlm.nih.gov/articles/PMC8906309"]),
    ("На МКС нет душа: моются влажными полотенцами, жидким мылом и шампунем без смывания; в невесомости вода липнет "
     "к телу и может повредить электронику (Smithsonian NASM; CSA)",
     ["https://airandspace.si.edu/stories/editorial/how-shower-space",
      "https://asc-csa.gc.ca/eng/astronauts/living-hygiene.asp"]),
    ("Душ на станции «Скайлэб» (1973): вода собиралась пылесосом, мытьё в среднем занимало около двух часов, поэтому "
     "чаще обтирались полотенцами (Smithsonian NASM; Книга рекордов Гиннесса)",
     ["https://guinnessworldrecords.com/world-records/100987-first-shower-in-space",
      "https://airandspace.si.edu/stories/editorial/how-shower-space"]),
    ("2023: система жизнеобеспечения МКС возвращает 98% воды, включая пот, влагу дыхания и мочу (NASA)",
     ["https://www.nasa.gov/missions/station/iss-research/nasa-achieves-water-recovery-milestone-on-international-space-station"]),
    ("Игнац Земмельвейс, Вена, 1847: мытьё рук раствором хлорной извести; смертность от родильной горячки в первой "
     "клинике — 18,3% в апреле 1847 года и ≈ 1,3% в 1848 году",
     ["https://en.wikipedia.org/wiki/Ignaz_Semmelweis", "https://pmc.ncbi.nlm.nih.gov/articles/PMC3807776",
      "https://www.sciencehistory.org/education/scientific-biographies/ignaz-semmelweis/"]),
    ("Обучение мытью рук снижает число заболевших кишечными инфекциями на 23–40%, простудами и другими респираторными "
     "болезнями — на 16–21% (CDC)",
     ["https://www.cdc.gov/clean-hands/data-research/facts-stats",
      "https://www.cdc.gov/handwashing/show-me-the-science-handwashing.html"]),
    ("Ежедневный душ — скорее привычка, чем медицинская необходимость; частое мытьё горячей водой с мылом сушит "
     "кожу; советуют короткий тёплый душ и мыло для главных зон (Harvard Health Publishing)",
     ["https://www.health.harvard.edu/blog/showering-daily-is-it-necessary-2019062617193"]),
    ("Мыть руки с мылом не меньше 20 секунд (CDC)", ["https://www.cdc.gov/clean-hands/"]),
]
