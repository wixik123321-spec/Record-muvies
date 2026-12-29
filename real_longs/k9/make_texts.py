"""Тексты для YouTube по chapters.json: python3 -I make_texts.py OUT_DIR TOTAL_SECONDS"""
import json, os, sys
OUT, TOTAL = sys.argv[1], float(sys.argv[2])
HERE = os.path.dirname(os.path.abspath(__file__))
ch = json.load(open(f"{HERE}/chapters.json", encoding="utf-8"))
S = json.load(open(f"{HERE}/script.json", encoding="utf-8"))
def tc(x): x = int(x); return f"{x // 60}:{x % 60:02d}"
def at(n): return next(c["t"] for c in ch if c["n"] == n)
DV = "https://www.dvidshub.net"
VIDEOS = [
    ("Фото щенков программы разведения, JBSA-Лэкленд (2022)", f"{DV}/image/7105738/national-puppy-day-with-military-working-dogs"),
    ("Мемориал служебных собак и учебный центр 341-й эскадрильи, Лэкленд (2022)", f"{DV}/video/870330/gold-star-family-visits-military-working-dog-training"),
    ("Курс кинологов, 341-я учебная эскадрилья (2024)", f"{DV}/video/937596/341st-mwd-graduation-video"),
    ("Аттестация служебных собак, Графенвёр, Германия (2024)", f"{DV}/video/935357/combined-military-working-dog-detachment-europe-certifications-video"),
    ("Поиск взрывчатки и задержание, Кэмп-Арифджан, Кувейт (2019)", f"{DV}/video/715402/b-roll-military-working-dog"),
    ("Кинолог 82-й эскадрильи сил безопасности, Шеппард (2022)", f"{DV}/video/868393/military-working-dog-b-roll"),
    ("Тренировка с защитным рукавом, Ф. Э. Уоррен (2023)", f"{DV}/video/878696/military-working-dog-b-roll-fe-warren-afb-cheyenne-wy"),
    ("Тренировка задержания, Шабелле, Джибути (2024)", f"{DV}/video/932936/canine-bite-training-chabelley-airfield"),
    ("Кинолог и собака Бобба, авиабаза Оффатт (2022)", f"{DV}/video/866142/military-working-dog"),
    ("Вертолёт UH-1N и служебные собаки, авиабаза Фэрчайлд (2022)", f"{DV}/video/862578/military-working-dogs-participate-uh-1n-huey-training-b-roll"),
    ("Демонстрация служебных собак, авиабаза Тиндалл (2024)", f"{DV}/video/916718/military-working-dogs-demo-b-roll"),
    ("Штаб-сержант Джолли, Форт-Карсон (2022)", f"{DV}/video/833336/jolly-retired-military-working-dog"),
    ("Ветеринарный осмотр собаки (2025)", f"{DV}/video/974042/k9-care-combat-medical-assessment-demonstration"),
    ("Медики учатся помогать собакам (2022)", f"{DV}/video/870123/army-medics-train-care-military-working-dogs"),
    ("Вольеры авиабазы Оффатт (2021)", f"{DV}/video/806200/military-working-dog-kennels"),
    ("Сириус и семья его кинолога (2016)", f"{DV}/video/451808/bringing-part-josh-home-mwd-fallen-handler-adopted-family"),
    ("Боги уходит на пенсию и встречается с кинологом (2021)", f"{DV}/video/786107/military-working-dog-retires-and-reunited-with-former-handler"),
]
MUSIC = ["Холст, «Меркурий, крылатый вестник» — Concert Band, оркестр ВВС США: https://commons.wikimedia.org/wiki/File:Mercury,_the_Winged_Messenger_-_Concert_Band_-_United_States_Air_Force_Band.mp3",
         "Григ, «Утро» — Musopen Symphony Orchestra: https://commons.wikimedia.org/wiki/File:Musopen_-_Morning.ogg",
         "Григ, «В пещере горного короля» — Musopen Symphony Orchestra: https://commons.wikimedia.org/wiki/File:Musopen_-_In_the_Hall_Of_The_Mountain_King.ogg",
         "Вивальди, «Зима», ч. 1 — оркестр ВВС США",
         "Чайковский, «Вальс цветов» — оркестр армии США (U.S. Army Band): https://commons.wikimedia.org/wiki/File:P.I._Tchaikovsky%27s_Waltz_of_the_Flowers_Performed_by_The_U.S._Army_Band,_c._2019.mp3",
         "Дебюсси, «Лунный свет» — фортепиано Л. Гудхарт: https://commons.wikimedia.org/wiki/File:Clair_de_lune_(Claude_Debussy)_Suite_bergamasque.ogg"]
FACTS = [
    ("Щенки программы разведения рождаются в 341-й учебной эскадрилье на базе Лэкленд; до 8 недель живут в питомнике; приёмные семьи берут щенков примерно на 5 месяцев (с 6 недель до 7 месяцев)", f"{DV}/video/897414/military-working-dog-puppy-foster-program"),
    ("Программа разводит бельгийских малинуа; имена щенков начинаются с двойной буквы", f"{DV}/news/511485/breeding-program-turns-puppies-into-troops"),
    ("Приёмные семьи — волонтёры; щенков возвращают на интенсивное обучение", f"{DV}/news/511490/families-foster-future-military-working-dogs"),
    ("Курс кинологов в Лэкленде — 55 дней", f"{DV}/video/937596/341st-mwd-graduation-video"),
    ("Аттестация: поиск взрывчатки, задержание, послушание (интервью Дуэйна Стинсона)", f"{DV}/video/935357/combined-military-working-dog-detachment-europe-certifications-video"),
    ("Вертолётная тренировка нужна, чтобы собаки привыкли к шуму при посадке и в полёте", f"{DV}/video/862578/military-working-dogs-participate-uh-1n-huey-training-b-roll"),
    ("Традиция «собака на звание выше кинолога» — неофициальная (армия США)", "https://www.army.mil/article/56965/military_working_dogs_guardians_of_the_night"),
    ("Традиция звания и её объяснение (Yahoo News, проверка фактов)", "https://news.yahoo.com/news/fact-check-yes-army-dogs-130000227.html"),
    ("Джолли — штаб-сержант, собака-поисковик взрывчатки на пенсии", f"{DV}/video/833336/jolly-retired-military-working-dog"),
    ("Ветеринары учат кинологов первой помощи: чистить уши, останавливать кровь", f"{DV}/news/243158/clinic-cares-k9s"),
    ("Медики отрабатывают первую помощь служебным собакам", f"{DV}/video/870123/army-medics-train-care-military-working-dogs"),
    ("Закон Робби (2000): списанных собак разрешили отдавать в семьи; приоритет у бывших кинологов", "https://www.army.mil/article/131288/new_lives_for_old_dogs"),
    ("Порядок усыновления списанных собак", f"{DV}/news/517963/adoption-program-lets-working-dogs-become-pets"),
    ("Боги: травма, пенсия, встреча с сержантом Анджелой Кардоне на Гавайях (17.02.2021)", f"{DV}/video/786107/military-working-dog-retires-and-reunited-with-former-handler"),
]
timecodes = "\n".join(f"{tc(c['t'])} {c['title'] if c['n'] == 0 else str(c['n']) + '. ' + c['title']}" for c in ch)
end0 = TOTAL - 6
desc = f"""Как обычный щенок становится служебной собакой? Проходим весь путь по настоящим съёмкам армии, ВВС и морской пехоты США: питомник на военной базе, приёмная семья, школа, поиск взрывчатки, тренировки с защитным рукавом, полёт на вертолёте, ветеринары — и пенсия.

Почему у служебной собаки звание выше, чем у её хозяина? Как собака сообщает, что нашла взрывчатку? И что происходит с собаками после службы? А в конце — история Боги, которая после травмы прилетела на Гавайи к своему бывшему кинологу.

Хотели бы вы такую собаку? Напишите в комментариях!

Таймкоды:
{timecodes}

Видео и фото: армия, ВВС и морская пехота США через DVIDS, общественное достояние (Public Domain). Ссылки на все видео — в закреплённом комментарии. Появление военной символики не означает одобрения канала. Музыка: записи оркестров ВВС и армии США, Musopen и Л. Гудхарта (Public Domain). Голос: синтез речи.

#ЧтоЕсли #Собаки #СлужебныеСобаки"""
titles = """НАЗВАНИЕ (выбери одно, ≤ 70 символов)
1. От щенка до героя: как растят служебных собак
2. Почему у этой собаки звание выше, чем у хозяина?
3. Как обычный щенок становится собакой-героем

Рекомендую: От щенка до героя: как растят служебных собак
(совпадает с превью A; второй — под превью B «ЗВАНИЕ ВЫШЕ, ЧЕМ У ХОЗЯИНА»)"""
tags = ("служебные собаки, служебная собака, собаки, собака герой, как дрессируют служебных собак, кинолог, кинология, "
        "военные собаки, собаки армии сша, малинуа, бельгийская овчарка, немецкая овчарка, щенки, щенок, "
        "собака ищет взрывчатку, поиск по запаху, дрессировка собак, собака на пенсии, собака и хозяин, "
        "military working dog, k9, что если")
main = f"""{titles}

ОПИСАНИЕ (копировать целиком, таймкоды станут главами)
{desc}

ТЕГИ (поле «Теги» в YouTube Studio)
{tags}

ХЕШТЕГИ (уже в конце описания)
#ЧтоЕсли #Собаки #СлужебныеСобаки

КОНЕЧНАЯ ЗАСТАВКА
Последние 6 с ({tc(end0)}–{tc(TOTAL)}): сверху надпись «Спасибо за просмотр!», середина и низ кадра свободны — поставь туда шаблон «2 видео + подписка».

ФАЙЛЫ
video_1080p_HQ.mp4 — ОСНОВНОЙ: 1920×1080, 30 fps, H.264 + AAC 192k, {tc(TOTAL)}, −16 LUFS
video_1080p_lite.mp4 — запасной, легче
thumbnail_1280x720.png — превью (= вариант A); thumbnail_A/B/C_1280x720.png — три варианта для A/B-теста
subtitles_ru.srt — русские субтитры к озвучке
ЗАКРЕПЛЁННЫЙ_КОММЕНТАРИЙ.txt — все видео со ссылками, музыка
sources.md — видео, лицензии, проверка фактов
script.txt — текст озвучки и цитаты
"""
open(f"{OUT}/НАЗВАНИЕ_ОПИСАНИЕ_ТЕГИ.txt", "w", encoding="utf-8").write(main)
pinned = ("А вы знали, что у служебной собаки звание выше, чем у её хозяина? 🐕\n\n"
          "Все видео и фото — армия, ВВС и морская пехота США, общественное достояние (Public Domain), архив DVIDS:\n" +
          "\n".join(f"• {w}: {u}" for w, u in VIDEOS) + "\n\nМузыка (Public Domain):\n" + "\n".join(f"• {m}" for m in MUSIC))
open(f"{OUT}/ЗАКРЕПЛЁННЫЙ_КОММЕНТАРИЙ.txt", "w", encoding="utf-8").write(pinned + "\n")
lines = []
for it in S["items"]:
    if it.get("chapter"): lines.append(f"\n== {tc(at(it['chapter']['n']))} {it['chapter']['title']} ==")
    if it["kind"] == "narr": lines.append(it["text"].replace(" | ", " ").replace("|", ""))
    elif it["kind"] == "quote":
        lines.append(f"[{it.get('label', 'ОРИГИНАЛЬНЫЙ ЗВУК')} — {it['src']}, {tc(it['t0'])}–{tc(it['t1'])}] {it['ru']}")
open(f"{OUT}/script.txt", "w", encoding="utf-8").write("\n".join(lines).strip() + "\n")
src = ["# Источники и лицензии — «От щенка до героя: как растят служебных собак»", "",
       "## Видео и фото (армия, ВВС и морская пехота США, DVIDS — Public Domain)", "",
       "Работы федерального правительства США находятся в общественном достоянии. Эмблемы в кадре — часть съёмки и не означают одобрения канала. "
       "Социальный ролик о приёмных семьях (с телефоном и надписями) использован только как источник фактов, его кадров в ролике нет.", "",
       "| Что | Ссылка |", "|---|---|"] + [f"| {w} | {u} |" for w, u in VIDEOS]
src += ["", "## Проверка фактов", ""] + [f"- {t}: {u}" for t, u in FACTS]
src += ["", "## Цитаты (оригинальный звук, перевод на плашке)", ""]
src += [f"- {it['label']}: «{it['ru']}» — {it['src']}, {it['t0']}–{it['t1']} с" for it in S["items"] if it["kind"] == "quote"]
src += ["", "## Музыка (Public Domain)", ""] + [f"- {m}" for m in MUSIC] + [
        "", "## Голос", "", "Клон голоса Qwen3-TTS (Base) по тому же образцу, что в других роликах канала. Голоса кинологов — оригинальный звук из видео DVIDS."]
open(f"{OUT}/sources.md", "w", encoding="utf-8").write("\n".join(src) + "\n")
print("texts ok")
