"""Тексты для YouTube по chapters.json: python3 -I make_texts.py OUT_DIR TOTAL_SECONDS"""
import json, os, sys
OUT, TOTAL = sys.argv[1], float(sys.argv[2])
HERE = os.path.dirname(os.path.abspath(__file__))
ch = json.load(open(f"{HERE}/chapters.json", encoding="utf-8"))
S = json.load(open(f"{HERE}/script.json", encoding="utf-8"))
def tc(x): x = int(x); return f"{x // 60}:{x % 60:02d}"
def at(n): return next(c["t"] for c in ch if c["n"] == n)

FILMS = [  # id, оригинал, русское название, год, студия
    ("DatingDo1949", "Dating: Do's and Don'ts", "Свидания: что можно и что нельзя", 1949, "Coronet Instructional Films"),
    ("WhattoDo1950", "What to Do on a Date", "Что делать на свидании", 1950, "Coronet Instructional Films"),
    ("DateWith1950", "A Date with Your Family", "Свидание с семьёй", 1950, "Simmel-Meservey"),
    ("TableMan1947", "Table Manners", "Манеры за столом", 1947, "Christy Associates / Emily Post Institute"),
    ("HowtoBeW1949", "How to Be Well Groomed", "Как быть ухоженным", 1949, "Coronet Instructional Films"),
    ("HabitPat1954", "Habit Patterns", "Привычки", 1954, "Knickerbocker Productions для McGraw-Hill"),
    ("ShyGuy1947", "Shy Guy", "Стеснительный парень", 1947, "Coronet Instructional Films"),
    ("GoingSte1951", "Going Steady?", "Встречаться всерьёз?", 1951, "Coronet Instructional Films"),
    ("RelaxedW1957", "The Relaxed Wife", "Расслабленная жена", 1957, "On Film, Inc. для J. B. Roerig and Company (подразделение Chas. Pfizer & Co.)"),
]
MUSIC = ["Штраус, «На прекрасном голубом Дунае» — U.S. Marine Band",
         "Чайковский, «Вальс цветов» — U.S. Army Band",
         "Григ, «Утро» — Musopen Symphony Orchestra",
         "Вивальди, «Зима» — USAF Band",
         "Григ, «В пещере горного короля» — Musopen Symphony Orchestra",
         "Дебюсси, «Лунный свет» — Laurens Goedhart"]
FACTS = ["https://en.wikipedia.org/wiki/Coronet_Films",
         "https://collections.libraries.indiana.edu/IULMIA/exhibits/show/social-guidance-films/item/4230",
         "https://en.wikipedia.org/wiki/A_Date_with_Your_Family",
         "https://publicdomainreview.org/collection/shy-guy/",
         "https://en.wikipedia.org/wiki/The_Relaxed_Wife",
         "https://medicineonscreen.nlm.nih.gov/portfolio/the-relaxed-wife/",
         "https://publicdomainreview.org/collection/the-relaxed-wife-1957/"]

timecodes = "\n".join(f"{tc(c['t'])} {c['title'] if c['n'] in (0, 10) else str(c['n']) + '. ' + c['title']}" for c in ch)
end0 = TOTAL - 16

desc = f"""В конце 40-х и в 50-х американским школьникам прямо на уроках показывали короткие фильмы о том, как жить: как пригласить девушку на свидание, как вести себя за семейным ужином, как есть спагетти и как не опаздывать. Мы посмотрели девять таких фильмов — сегодня все они в общественном достоянии — и собрали самые странные советы. А последний фильм оказался рекламой… успокоительного.

В ролике: «Свидания: что можно и что нельзя» (1949) — три способа пригласить на свидание и папа, который не одобрит опоздавшую девушку; «Что делать на свидании» (1950) — почему лучшее первое свидание почти ничего не стоит; «Свидание с семьёй» (1950) — ужин, где спокойная беседа «помогает пищеварению»; «Манеры за столом» (1947) — спагетти, спаржа и мизинчики от самой Эмили Пост; «Как быть ухоженным» (1949); «Привычки» (1954) — диктор против Барбары; «Стеснительный парень» (1947) с молодым Диком Йорком; «Встречаться всерьёз?» (1951) и «Расслабленная жена» (1957) с неожиданным секретом.

Оригинальные фразы из фильмов звучат на английском — с русскими субтитрами прямо в кадре.

А какой совет из 50-х понравился тебе больше всего? Напиши в комментариях!

Таймкоды:
{timecodes}

Фильмы: архив Prelinger на Internet Archive, Public Domain — ссылка на каждый фильм в закреплённом комментарии. Музыка: записи оркестров армии, ВВС и Морской пехоты США, Musopen и Л. Гудхарта (Public Domain). Голос: синтез речи.

#ЧтоЕсли #50е #Ретро"""

titles = """НАЗВАНИЕ (выбери одно, ≤ 60 символов)
1. Как в 50-х учили жить: самые странные советы
2. Этому учили в школе? Странные советы из 1950-х
3. Правила свиданий 1950-х: настоящие школьные фильмы

Рекомендую: Как в 50-х учили жить: самые странные советы
(совпадает с превью A и с тем, что обещает ролик; второй — вопрос-крючок под превью C; третий — под поиск «свидания 1950-х», подходит к превью B)"""

tags = ("как в 50-х учили жить, советы 50-х, советы из 1950-х, учебные фильмы 1950-х, школьные фильмы сша, "
        "социальные фильмы 50-х, правила свиданий 1950-х, свидания в 50-х, этикет 1950-х, америка 50-х, ретро, "
        "странные советы, старые фильмы, Coronet, Prelinger, The Relaxed Wife, Эмили Пост, что если")

main = f"""{titles}

ОПИСАНИЕ (копировать целиком, таймкоды станут главами)
{desc}

ТЕГИ (поле «Теги» в YouTube Studio)
{tags}

ХЕШТЕГИ (уже в конце описания)
#ЧтоЕсли #50е #Ретро

КОНЕЧНАЯ ЗАСТАВКА
Последние 16 с ({tc(end0)}–{tc(TOTAL)}): кадры с карнавала, сверху надпись «Спасибо за просмотр!», середина и низ кадра свободны — поставь туда шаблон «2 видео + подписка». Подробно — в ОФОРМЛЕНИЕ_YOUTUBE.txt.

ФАЙЛЫ
video_1080p_HQ.mp4 — ОСНОВНОЙ: 1920×1080, 30 fps, H.264 + AAC 192k, {tc(TOTAL)}, −16 LUFS
video_1080p_lite.mp4 — запасной, если HQ не скачивается на телефон: то же видео, легче
thumbnail_1280x720.png — превью (= вариант A); thumbnail_A/B/C_1280x720.png — три варианта для A/B-теста
ОФОРМЛЕНИЕ_YOUTUBE.txt — превью, подсказки, конечная заставка, плейлист, настройки при загрузке
subtitles_ru.srt — русские субтитры к озвучке (цитаты из фильмов уже подписаны в кадре)
ЗАКРЕПЛЁННЫЙ_КОММЕНТАРИЙ.txt — список фильмов со ссылками, музыка, источники
sources.md — фильмы, лицензии, проверка фактов
script.txt — текст озвучки и цитаты
"""
open(f"{OUT}/НАЗВАНИЕ_ОПИСАНИЕ_ТЕГИ.txt", "w", encoding="utf-8").write(main)

pinned = "Все 9 фильмов — общественное достояние (Public Domain), архив Prelinger на Internet Archive:\n" + \
    "\n".join(f"• {o} ({y}) — «{r}» — https://archive.org/details/{i}" for i, o, r, y, _ in FILMS) + \
    "\n\nМузыка (Public Domain):\n" + "\n".join(f"• {m}" for m in MUSIC) + \
    "\n\nПро фильмы:\n" + "\n".join(f"• {u}" for u in FACTS) + \
    "\n\nА какой совет из 50-х ты бы оставил? 👇"
open(f"{OUT}/ЗАКРЕПЛЁННЫЙ_КОММЕНТАРИЙ.txt", "w", encoding="utf-8").write(pinned + "\n")

def first_t(n): return at(n)
design = f"""ОФОРМЛЕНИЕ РОЛИКА В YOUTUBE STUDIO

1. ПРЕВЬЮ — A/B-ТЕСТ (Видео → Превью → «Тест и сравнение», до 3 вариантов)
A — thumbnail_A_1280x720.png: «КАК В 50-Х УЧИЛИ ЖИТЬ» — гримаса мужа из «Расслабленной жены», совпадает с названием (основное).
B — thumbnail_B_1280x720.png: «ПРАВИЛА СВИДАНИЙ ИЗ 50-Х» — Энн у телефона из «Свиданий» 1949 года.
C — thumbnail_C_1280x720.png: «ЭТОМУ УЧИЛИ В ШКОЛЕ?!» — два кадра рядом, крючок-вопрос.
YouTube сам покажет варианты разным зрителям и оставит тот, у которого больше время просмотра. Если функции «Тест и сравнение» на канале пока нет — ставь A.

2. ПОДСКАЗКИ (Редактор → Подсказки → Видео) — по желанию, на свои ролики:
{tc(at(1) + 20)} — ролик про милых животных (например, реальный шорт про пса Лео) — «Ещё одна история с хорошим концом»
{tc(at(6) + 30)} — любой «Что если…» лонг — «А что если…?»
Если подходящего ролика нет — подсказки можно не ставить.

3. КОНЕЧНАЯ ЗАСТАВКА ({tc(end0)}–{tc(TOTAL)}, шаблон «2 видео + подписка»)
Слева — «Последнее загруженное», справа — «Наиболее подходящее для зрителя», по центру — кнопка подписки. Верх кадра занят надписью «Спасибо за просмотр!», элементы ставь ниже неё.

4. ПЛЕЙЛИСТ
Создай плейлист «Истории из прошлого» (или «Ретро») и добавь туда этот ролик — следующие ролики про старые фильмы и историю пойдут туда же.

5. НАСТРОЙКИ ПРИ ЗАГРУЗКЕ
Аудитория: «Нет, это видео не для детей» (ролик для всех возрастов; с пометкой «для детей» отключатся комментарии и подсказки).
Категория: «Развлечения» (или «Образование»). Язык видео и субтитров: русский. Субтитры: загрузить subtitles_ru.srt.
Изменённый или синтетический контент: «Нет» — все кадры настоящие (фильмы 1947–1957 годов), сгенерированных людей и событий нет; голос озвучки синтезирован, но не копирует голос реального человека (это указано в описании).
Лицензия: стандартная лицензия YouTube. Разрешить встраивание: да.
Главы: включатся сами — таймкоды уже в описании (первый 0:00).

6. АВТОРСКИЕ ПРАВА (Content ID)
Фильмы — общественное достояние, но иногда чужие каналы регистрируют такие же старые фильмы в Content ID, и YouTube может показать «заявку о нарушении». Если она появится: Studio → Контент → Ограничения → «Оспорить» → причина «Общественное достояние» и ссылка на фильм на archive.org (все ссылки — в закреплённом комментарии). На монетизацию до решения это не влияет, канал не получает предупреждений.

7. КОММЕНТАРИИ
Сразу после публикации опубликуй и закрепи ЗАКРЕПЛЁННЫЙ_КОММЕНТАРИЙ.txt (фильмы со ссылками).
Вторым комментарием можно спросить: «Кто бы прошёл проверку папы Вуди и не опоздал на свидание? 😄» — вопросы поднимают число комментариев.
"""
open(f"{OUT}/ОФОРМЛЕНИЕ_YOUTUBE.txt", "w", encoding="utf-8").write(design)

# script.txt — текст озвучки с цитатами
lines = []
for it in S["items"]:
    if it.get("chapter"): lines.append(f"\n== {tc(at(it['chapter']['n']))} {it['chapter']['title']} ==")
    if it["kind"] == "narr": lines.append(it["text"].replace(" | ", " ").replace("|", ""))
    elif it["kind"] == "quote": lines.append(f"[цитата из фильма {it['src']}, {it['t0']:.1f}–{it['t1']:.1f} с] {it['ru']}".replace("\n", " "))
open(f"{OUT}/script.txt", "w", encoding="utf-8").write("\n".join(lines).strip() + "\n")

src = ["# Источники и лицензии — «Как в 50-х учили жить»", "",
       "## Фильмы (архив Prelinger, Internet Archive — Public Domain)", "",
       "| Фильм | Год | Студия | Ссылка | Лицензия |", "|---|---|---|---|---|"]
src += [f"| {o} («{r}») | {y} | {st} | https://archive.org/details/{i} | Public Domain |" for i, o, r, y, st in FILMS]
src += ["", "Файлы скачаны с открытого зеркала архива на Hugging Face: https://huggingface.co/datasets/davanstrien/prelinger-archives-open "
        "(в метаданных у всех девяти: licenseurl creativecommons.org/licenses/publicdomain/).", "",
        "## Музыка (Public Domain)", ""] + [f"- {m}" for m in MUSIC] + [
        "", "## Проверка фактов", "",
        "- Учебные «социальные» фильмы показывали в американских школах, пик — конец 1940-х – 1950-е; Coronet — один из главных производителей: Wikipedia «Coronet Films», Indiana University Libraries Moving Image Archive.",
        "- «A Date with Your Family» (1950), Simmel-Meservey, реж. Эдвард Симмел — титры фильма; Wikipedia.",
        "- «Table Manners» (1947): «Narrated by Emily Post», «Produced in collaboration with the Emily Post Institute» — титры фильма.",
        "- «Shy Guy» (1947), Coronet: главную роль играет Дик Йорк (1928–1992), позже Даррин в сериале «Моя жена меня приворожила» / «Bewitched» (с 1964 года, через 17 лет) — Public Domain Review.",
        "- «The Relaxed Wife» (1957): «A Public Service Presentation of J. B. Roerig and Company, a Division of Chas. Pfizer & Co., Inc.»; в конце — «If you have tension problems discuss them with your doctor» (титры фильма). Фильм продвигал транквилизатор Atarax (гидроксизин) — Wikipedia, NLM Medicine on Screen, Public Domain Review.",
        "- Все цитаты — по оригинальной звуковой дорожке (сверены по распознаванию речи пословно), время указано в script.txt.",
        "", "Ссылки:"] + [f"- {u}" for u in FACTS]
open(f"{OUT}/sources.md", "w", encoding="utf-8").write("\n".join(src) + "\n")
print("texts ok")
