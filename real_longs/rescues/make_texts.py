"""Тексты для YouTube по chapters.json: python3 -I make_texts.py OUT_DIR TOTAL_SECONDS"""
import json, os, sys
OUT, TOTAL = sys.argv[1], float(sys.argv[2])
HERE = os.path.dirname(os.path.abspath(__file__))
ch = json.load(open(f"{HERE}/chapters.json", encoding="utf-8"))
S = json.load(open(f"{HERE}/script.json", encoding="utf-8"))
def tc(x): x = int(x); return f"{x // 60}:{x % 60:02d}"
def at(n): return next(c["t"] for c in ch if c["n"] == n)

DV = "https://www.dvidshub.net"
VIDEOS = [  # история, что, ссылка
    (1, "Спасатель Ричард Хефли о четырёх спасениях 2022 года (интервью и кадры)", f"{DV}/video/875502/rescue-swimmer-responded-four-high-profile-rescue-2022"),
    (1, "Пассажир круизного лайнера за бортом, Мексиканский залив", f"{DV}/video/865516/coast-guard-rescues-overboard-cruise-ship-passenger-near-southwest-pass-la"),
    (2, "Трое рыбаков у Эмпайра, Луизиана", f"{DV}/video/860114/coast-guard-rescues-3-overdue-boaters-offshore-empire-la"),
    (3, "Отец и сыновья у острова Ланаи, Гавайи", f"{DV}/video/941517/coast-guard-rescues-father-sons-after-boat-capsizes-south-lanai"),
    (3, "Фото: тепловизор вертолёта", f"{DV}/image/8721008"),
    (3, "Фото: спасённые вместе с экипажем", f"{DV}/image/8721003"),
    (4, "Санибел после урагана «Иэн» (камера на шлеме)", f"{DV}/video/859101/coast-guard-crew-rescues-2-people-1-dog-around-sanibel-florida"),
    (5, "Льдина на озере Эри", f"{DV}/video/910895/coast-guard-rescues-nine-ice-floe-lake-erie"),
    (6, "Моряк и кот, Аляска (тепловизор)", f"{DV}/video/941477/coast-guard-mh-60-jayhawk-crew-conducts-rescue-hoist"),
    (6, "Фото: моряк и кот на базе Кодьяк", f"{DV}/image/8719921/survivors-coast-guard-rescue-return-base-kodiak"),
    (7, "«Прайватир»: съёмка с вертолёта и камера лебёдки", f"{DV}/video/884516/air-station-kodiak-sar-case-dec-12-2022-aerial-footage-and-hoist-camera"),
    (7, "«Прайватир»: рассказ экипажа", f"{DV}/video/884892/us-coast-guard-air-station-kodiak-rescue-dec-12th-2022-crew-perspective"),
]
MUSIC = ["Григ, «В пещере горного короля» — Musopen Symphony Orchestra",
         "Холст, «Сатурн, вестник старости» из сюиты «Планеты» — «The President's Own» U.S. Marine Band",
         "Григ, «Утро» — Musopen Symphony Orchestra",
         "Чайковский, «Вальс цветов» — U.S. Army Band",
         "Вивальди, «Зима» — U.S. Air Force Band",
         "Дебюсси, «Лунный свет» — Laurens Goedhart"]
FACTS = {
    1: ["https://abc7.com/carnival-cruise-overboard-us-coast-guard-ship-rescue-missing-person/12493734/",
        "https://www.cbsnews.com/news/man-missing-from-carnival-cruise-ship-rescued-by-coast-guard-in-gulf-of-mexico/",
        "https://www.nbcnews.com/news/us-news/overboard-cruise-passenger-spent-hours-gulf-mexico-was-rescued-rcna58793",
        "https://www.foxbusiness.com/lifestyle/carnival-cruise-ship-passenger-had-seconds-left-we-lost-him-completely-coast-guard-diver-says",
        "https://www.militarytimes.com/news/your-military/2022/11/28/coasties-rescue-cruise-passenger-who-went-overboard-a-full-day-before/"],
    2: ["https://www.nbcnews.com/news/us-news/coast-guard-rescues-boaters-found-fending-sharks-rcna51601",
        "https://abc7.com/coast-guard-shark-attack-louisiana-rescue/12311855/",
        "https://gcaptain.com/coast-guard-rescues-overdue-boaters-from-shark-infested-gulf-of-mexico/",
        "https://wjla.com/news/nation-world/boaters-survive-28-hours-sharks-after-craft-sinks-in-gulf-of-mexico-phong-le-luan-nguyen-son-nguyen-mississippi-delta-southeast-of-new-orleans-coast-guard"],
    3: ["https://www.news.uscg.mil/Press-Releases/Article/3947340/coast-guard-rescues-father-sons-after-boat-capsizes-south-of-lanai/",
        "https://www.hawaiinewsnow.com/2024/10/27/coast-guard-rescues-man-2-sons-capsized-boat-off-lanai/",
        "https://www.foxweather.com/extreme-weather/video-hawaii-us-coast-guard-saves-father-sons-clinging-capsized-boat"],
    4: ["https://www.fox13news.com/news/hurricane-ian-coast-guard-rescues-dog-woman-grandson-florida",
        "https://www.wtsp.com/article/weather/hurricane/coast-guard-hurricane-ian-rescues/67-7877f382-cac3-4141-ac6f-35a47c34b465",
        "https://foxweather.com/weather-news/dog-rescue-coast-guard-sanibel-florida"],
    5: ["https://www.news.uscg.mil/Press-Releases/Article/3652682/coast-guard-rescues-9-from-ice-floe-on-lake-erie/",
        "https://www.cbsnews.com/news/lake-erie-rescue-coast-guard-ice-floe-catawba-island",
        "https://www.nbcnews.com/news/us-news/20-people-stranded-lake-erie-ice-floe-ohio-need-rescued-coast-guard-rcna135096"],
    6: ["https://www.foxweather.com/extreme-weather/sailor-cat-rescued-coast-guard-alaska"],
    7: ["https://content.govdelivery.com/accounts/USDHSCG/bulletins/33d00a6",
        "https://adn.com/alaska-news/2022/12/28/a-team-of-rescuers-plucked-3-men-and-a-dog-from-a-boat-near-whittier-seconds-later-it-was-gone",
        "https://alaskapublic.org/2022/12/14/coast-guard-rescues-3-men-dog-from-fishing-vessel-near-whittier",
        "https://www.foxweather.com/extreme-weather/coast-guard-rescue-alaska-fishermen-privateer"],
}
TITLE = {c["n"]: c["title"] for c in ch}

timecodes = "\n".join(f"{tc(c['t'])} {c['title'] if c['n'] in (0, 10) else str(c['n']) + '. ' + c['title']}" for c in ch)
end0 = TOTAL - 6

desc = f"""Семь настоящих спасений, снятых камерами береговой охраны США: на шлемах спасателей, на лебёдках вертолётов и тепловизорами. Человек почти 20 часов держался на воде после падения с круизного лайнера. Рыбаки отбивались от акул голыми руками. Отец с двумя сыновьями держался за перевёрнутую лодку. Двадцать человек унесло на льдине. А рыболовное судно разбило о скалы через полминуты после того, как с него сняли троих мужчин и собаку.

В ролике звучат голоса настоящих спасателей, с русским переводом прямо в кадре. Во всех семи историях все люди выжили.

А какое спасение поразило тебя больше всего? Напиши в комментариях!

Таймкоды:
{timecodes}

Видео и фото: береговая охрана США (U.S. Coast Guard) через DVIDS, общественное достояние (Public Domain). Ссылка на каждое видео — в закреплённом комментарии. Появление военной символики не означает одобрения канала. Музыка: записи оркестров Морской пехоты, ВВС и армии США, Musopen и Л. Гудхарта (Public Domain). Голос: синтез речи.

#ЧтоЕсли #Спасение #БереговаяОхрана"""

titles = """НАЗВАНИЕ (выбери одно, ≤ 70 символов)
1. 7 невероятных спасений, снятых на камеру
2. Их спасли в последний момент: 7 настоящих спасений
3. Спасли за 30 секунд до крушения и ещё 6 невероятных спасений

Рекомендую: 7 невероятных спасений, снятых на камеру
(совпадает с превью A и C; второй — эмоциональный крючок; третий — под превью B «ЗА 30 СЕКУНД ДО КРУШЕНИЯ»)"""

tags = ("невероятные спасения, спасения снятые на камеру, спасение, спасатели, береговая охрана сша, береговая охрана, "
        "спасение в море, спасение с вертолёта, вертолёт спасатели, реальные спасения, настоящие спасения, "
        "акулы, человек за бортом, круизный лайнер, ураган иэн, льдина, озеро эри, аляска, спасли собаку, спасли кота, "
        "coast guard rescue, us coast guard, что если")

main = f"""{titles}

ОПИСАНИЕ (копировать целиком, таймкоды станут главами)
{desc}

ТЕГИ (поле «Теги» в YouTube Studio)
{tags}

ХЕШТЕГИ (уже в конце описания)
#ЧтоЕсли #Спасение #БереговаяОхрана

КОНЕЧНАЯ ЗАСТАВКА
Последние 6 с ({tc(end0)}–{tc(TOTAL)}): облака за окном вертолёта, сверху надпись «Спасибо за просмотр!», середина и низ кадра свободны — поставь туда шаблон «2 видео + подписка» (YouTube разрешает заставку от 5 до 20 с).

ФАЙЛЫ
video_1080p_HQ.mp4 — ОСНОВНОЙ: 1920×1080, 30 fps, H.264 + AAC 192k, {tc(TOTAL)}, −16 LUFS
video_1080p_lite.mp4 — запасной, если HQ не скачивается на телефон: то же видео, легче
thumbnail_1280x720.png — превью (= вариант A); thumbnail_A/B/C_1280x720.png — три варианта для A/B-теста
ОФОРМЛЕНИЕ_YOUTUBE.txt — превью, подсказки, конечная заставка, плейлист, настройки при загрузке
subtitles_ru.srt — русские субтитры к озвучке (слова спасателей уже переведены в кадре)
ЗАКРЕПЛЁННЫЙ_КОММЕНТАРИЙ.txt — все видео со ссылками, музыка
sources.md — видео, лицензии, проверка фактов по каждой истории
script.txt — текст озвучки и цитаты
"""
open(f"{OUT}/НАЗВАНИЕ_ОПИСАНИЕ_ТЕГИ.txt", "w", encoding="utf-8").write(main)

pinned = "Все видео и фото — береговая охрана США, общественное достояние (Public Domain), архив DVIDS:\n" + \
    "\n".join(f"• {n}. {TITLE[n]} — {w}: {u}" for n, w, u in VIDEOS) + \
    "\n\nМузыка (Public Domain):\n" + "\n".join(f"• {m}" for m in MUSIC) + \
    "\n\nА в какой из семи историй тебе было страшнее всего? 👇"
open(f"{OUT}/ЗАКРЕПЛЁННЫЙ_КОММЕНТАРИЙ.txt", "w", encoding="utf-8").write(pinned + "\n")

design = f"""ОФОРМЛЕНИЕ РОЛИКА В YOUTUBE STUDIO

1. ПРЕВЬЮ — A/B-ТЕСТ (Видео → Превью → «Тест и сравнение», до 3 вариантов)
A — thumbnail_A_1280x720.png: «7 НЕВЕРОЯТНЫХ СПАСЕНИЙ» — спасатель на тросе над льдиной озера Эри, совпадает с названием (основное).
B — thumbnail_B_1280x720.png: «ЗА 30 СЕКУНД ДО КРУШЕНИЯ» — спасатель на палубе «Прайватира» и то же судно на скалах.
C — thumbnail_C_1280x720.png: «7 СПАСЕНИЙ, СНЯТЫХ НА КАМЕРУ» — четыре кадра из разных историй.
YouTube сам покажет варианты разным зрителям и оставит тот, у которого больше время просмотра. Если функции «Тест и сравнение» на канале пока нет — ставь A.

2. ПОДСКАЗКИ (Редактор → Подсказки → Видео), на свои ролики:
{tc(at(7) + 5)} — ріл шорт «Спасли собаку за 30 секунд до крушения» — «Эта история в 60 секунд»
{tc(at(4) + 10)} — ріл шорт про пса Лео — «Ещё одно спасение собаки»
Если ролики ещё не опубликованы — подсказки можно добавить позже.

3. КОНЕЧНАЯ ЗАСТАВКА ({tc(end0)}–{tc(TOTAL)}, шаблон «2 видео + подписка»)
Слева — «Последнее загруженное», справа — «Наиболее подходящее для зрителя», по центру — кнопка подписки. Верх кадра занят надписью «Спасибо за просмотр!», элементы ставь ниже неё.

4. ПЛЕЙЛИСТ
Создай плейлист «Настоящие спасения» и добавь туда этот ролик и ріл шорты про спасения (Лео, остров, Аляска).

5. НАСТРОЙКИ ПРИ ЗАГРУЗКЕ
Аудитория: «Нет, это видео не для детей».
Категория: «Люди и блоги» или «Развлечения». Язык видео и субтитров: русский. Субтитры: загрузить subtitles_ru.srt.
Изменённый или синтетический контент: «Нет» — все кадры настоящие, сгенерированных людей и событий нет; голос озвучки синтезирован, но не копирует голос реального человека (это указано в описании).
Лицензия: стандартная лицензия YouTube. Разрешить встраивание: да.
Главы: включатся сами — таймкоды уже в описании (первый 0:00).

6. АВТОРСКИЕ ПРАВА (Content ID)
Видео береговой охраны США — общественное достояние, но телеканалы иногда показывали те же кадры, и YouTube может ошибочно показать «заявку о нарушении». Если она появится: Studio → Контент → Ограничения → «Оспорить» → причина «Общественное достояние» и ссылка на видео DVIDS (все ссылки — в закреплённом комментарии). В ролике нет ни одного кадра из телепередач.

7. КОММЕНТАРИИ
Сразу после публикации опубликуй и закрепи ЗАКРЕПЛЁННЫЙ_КОММЕНТАРИЙ.txt.
Вторым комментарием можно спросить: «Кто знал, что кот тоже может спастись с тонущей яхты? 🐈» — вопросы поднимают число комментариев.
"""
open(f"{OUT}/ОФОРМЛЕНИЕ_YOUTUBE.txt", "w", encoding="utf-8").write(design)

lines = []
for it in S["items"]:
    if it.get("chapter"): lines.append(f"\n== {tc(at(it['chapter']['n']))} {it['chapter']['title']} ==")
    if it["kind"] == "narr": lines.append(it["text"].replace(" | ", " ").replace("|", ""))
    elif it["kind"] == "quote":
        dv = {"hoefle": "DVIDS 875502", "ian": "DVIDS 859101", "alc": "DVIDS 884892"}.get(it["src"], it["src"])
        lines.append(f"[{it.get('label', 'ОРИГИНАЛЬНЫЙ ЗВУК')} — {dv}, {tc(it['t0'])}–{tc(it['t1'])}] {it['ru']}")
open(f"{OUT}/script.txt", "w", encoding="utf-8").write("\n".join(lines).strip() + "\n")

CHECK = {
    1: ["Джеймс Майкл Граймс, 28 лет, упал за борт лайнера Carnival Valor вечером 23 ноября 2022 года (канун Дня благодарения), этого никто не видел; сестра сообщила о пропаже на следующий день около полудня.",
        "Вечером 24 ноября его заметил экипаж проходящего грузового судна; в воде он провёл около 20 часов; вертолёт MH-60 поднял его на борт; переохлаждение, обезвоживание, шок.",
        "СМИ назвали спасение «чудом на День благодарения» (ABC7: «A Thanksgiving miracle»).",
        "Цитаты Ричарда Хефли — по его интервью в DVIDS 875502 (2:04,7–2:09,3 и 2:10,1–2:23,7), сверены распознаванием речи."],
    2: ["9 октября 2022 года, около 40 км (25 миль) от Эмпайра, Луизиана, затонула 7-метровая (24 фута) лодка, трое мужчин оказались в воде; тревогу поднял родственник; на всех были спасательные жилеты.",
        "Экипаж катера станции Venice увидел, как двое отбиваются от акул, руки у них были ранены; третьего забрал вертолёт MH-60; провели в воде более суток (около 28 часов, по данным WJLA).",
        "Кадр с порванным жилетом и цитата Хефли (2:47,4–2:53,1) — DVIDS 875502."],
    3: ["26 октября 2024 года, 16-футовая лодка перевернулась примерно в 7 милях (11 км) к югу от острова Ланаи; отец и сыновья 8 и 12 лет без жилетов; сигнал бедствия в 12:10, нашли вскоре после 17:00; пострадавших нет."],
    4: ["29 сентября 2022 года, остров Санибел после урагана «Иэн», мост на остров разрушен; вертолёт MH-65 авиабазы Майами; камера на шлеме спасателя Тайлера Килбейна; спасены бабушка, её внук (прилетел переждать ураган с ней) и собака.",
        "«You'll be okay, I promise» — DVIDS 859101, 2:22,6–2:24,9, сверено распознаванием речи."],
    5: ["22 января 2024 года, озеро Эри у острова Катоба (Огайо): на оторвавшейся льдине около 20 человек; береговая охрана спасла 9, пожарные Пут-ин-Бей — 4, ещё 7 выбрались сами на аэроглиссере; пострадавших нет."],
    6: ["25 октября 2024 года, 11-метровая (36 футов) парусная яхта у островов Баррен (Аляска), вызов в 6:30; проблемы с двигателем и погода; экипаж MH-60 с базы Кодьяк поднял мужчину и его кота; фото DVIDS 8719921 — они на базе Кодьяк."],
    7: ["12 декабря 2022 года, район Уиттиера (Аляска), судно «Privateer», трое мужчин и собака; буксир, обрезанный якорь, полёт на высоте около 3 км (10 000 футов) над горами — по рассказу экипажа DVIDS 884892.",
        "Цитаты Дэвида Макклюра (3:09,7–3:12,0) и пилота Эрика Бономи (3:29,3–3:43,0) — DVIDS 884892; пострадавших нет, судно потеряно (USCG)."],
}
src = ["# Источники и лицензии — «7 невероятных спасений, снятых на камеру»", "",
       "## Видео и фото (береговая охрана США, DVIDS — Public Domain)", "",
       "Работы федерального правительства США находятся в общественном достоянии. Эмблемы в кадре — часть съёмки и не означают одобрения канала. "
       "Видео взяты с DVIDS в оригинальном качестве. Кадры с телеэфиром и плашками с именами в ролик не попали (в видео 875502 первые 38 с — фрагменты телепередач, они не использованы).", "",
       "| История | Что | Ссылка |", "|---|---|---|"]
src += [f"| {n}. {TITLE[n]} | {w} | {u} |" for n, w, u in VIDEOS]
src += ["", "## Проверка фактов", ""]
for n in range(1, 8):
    src += [f"### {n}. {TITLE[n]}", ""] + [f"- {x}" for x in CHECK[n]] + [""] + [f"- {u}" for u in FACTS[n]] + [""]
src += ["## Музыка (Public Domain)", ""] + [f"- {m}" for m in MUSIC] + [
        "", "## Голос", "",
        "Клон голоса Qwen3-TTS (Base) по тому же образцу, что в ріл шортах канала. Голоса спасателей — оригинальный звук из видео DVIDS, перевод на плашке в кадре."]
open(f"{OUT}/sources.md", "w", encoding="utf-8").write("\n".join(src) + "\n")
print("texts ok")
