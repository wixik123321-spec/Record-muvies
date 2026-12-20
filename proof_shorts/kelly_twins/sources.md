# Источники — «Один близнец улетел в космос на год» (эксперимент NASA с близнецами Келли)

## Факты
| Утверждение | Источник |
|---|---|
| Астронавт NASA Скотт Келли стартовал на МКС 27 марта 2015 года и вернулся 2 марта 2016 года — 340 дней подряд на орбите (вместе с Михаилом Корниенко). Его однояйцевый брат-близнец Марк Келли, тоже астронавт NASA, всё это время был на Земле | [NASA](https://www.nasa.gov/humans-in-space/nasas-twins-study-results-published-in-science-journal/) · [Wikipedia](https://en.wikipedia.org/wiki/ISS_year-long_mission) |
| NASA Twins Study: братьев сравнили по анализам крови, генам, микробиому, когнитивным тестам; результаты — Garrett-Bakelman et al., Science, 12 апреля 2019 (84 исследователя, 12 университетов, 10 исследований) | [Science](https://www.science.org/doi/10.1126/science.aau8650) · [NASA](https://www.nasa.gov/humans-in-space/nasas-twins-study-results-published-in-science-journal/) |
| В космосе теломеры («колпачки» на концах хромосом) у Скотта удлинились; вскоре после возвращения быстро укоротились | [Science](https://www.science.org/doi/10.1126/science.aau8650) · [Space.com](https://www.space.com/nasa-twins-study-kelly-astronauts-results.html) |
| В полёте изменилась активность (экспрессия) тысяч генов, в том числе связанных с иммунитетом; через 6 месяцев на Земле 91,3% изменений вернулись к норме | [NASA](https://www.nasa.gov/humans-in-space/nasas-twins-study-results-published-in-science-journal/) · [Science](https://www.science.org/doi/10.1126/science.aau8650) |
| Скотт вернулся выше на 2 дюйма (≈ 5 см) — в невесомости позвоночник расправляется; рост вернулся через несколько дней | [STAT](https://www.statnews.com/2016/03/04/scott-kelly-space/) · [Phys.org](https://phys.org/news/2016-03-sorebut-tallerastronaut-scott-kelly-adjusts.pdf) |
| ДНК Скотта не изменилась: 15 марта 2018 года NASA уточнило, что «7%» в новостях — это экспрессия генов, а не последовательность ДНК; братья остаются однояйцевыми близнецами | [Space.com](https://www.space.com/40007-astronauts-scott-mark-kelly-still-identical.html) · [TIME](https://time.com/5201064/scott-kelly-mark-nasa-dna-study/) |

Оговорка: «на 5 см выше» — временно, позвоночник сжимается обратно за несколько дней на Земле. Изменения у Скотта —
в работе генов, а не в самих генах.

## Фото (Wikimedia Commons, все Public Domain — работы NASA и DOE как федеральных ведомств США)
| Кадр | Файл | Автор / лицензия |
|---|---|---|
| Марк и Скотт Келли в Космическом центре Джонсона | [Mark and Scott Kelly at the Johnson Space Center, Houston Texas.jpg](https://commons.wikimedia.org/wiki/File:Mark_and_Scott_Kelly_at_the_Johnson_Space_Center,_Houston_Texas.jpg) | Robert Markowitz / NASA, Public Domain |
| Скотт Келли в «Куполе» МКС | [ISS-44 Scott Kelly seen inside the Cupola.jpg](https://commons.wikimedia.org/wiki/File:ISS-44_Scott_Kelly_seen_inside_the_Cupola.jpg) | NASA / Scott Kelly, Public Domain |
| Хромосомы, на концах светятся теломеры | [Telomere caps.gif](https://commons.wikimedia.org/wiki/File:Telomere_caps.gif) | U.S. Department of Energy Human Genome Program, Public Domain (раскрашено) |
| Спускаемая капсула «Союза ТМА-18М» на парашюте, Казахстан, 2 марта 2016 | [Expedition 46 Landing (NHQ201603020001).jpg](https://commons.wikimedia.org/wiki/File:Expedition_46_Landing_(NHQ201603020001).jpg) | Bill Ingalls / NASA, Public Domain |
| Скотт Келли в кресле сразу после посадки | [Expedition 46 Landing (NHQ201603020006).jpg](https://commons.wikimedia.org/wiki/File:Expedition_46_Landing_(NHQ201603020006).jpg) | Bill Ingalls / NASA, Public Domain |

Изменения: кадрирование, наезд/панорама, контраст, приглушённый цвет, зерно, виньетка, вспышки на склейках
(`make_story.py`); микрофотография теломер раскрашена в синий. Использование фото NASA не означает одобрения со стороны NASA.

## Музыка
Готовая запись, не синтез и не фонк: Иоганн Штраус (сын) — вальс «На прекрасном голубом Дунае» (An der schönen
blauen Donau), op. 314 (1867) — тот самый вальс из сцены стыковки в «Космической одиссее 2001 года» Кубрика.
Исполняет оркестр Морской пехоты США (United States Marine Band, «The President's Own»). Запись — работа федерального
ведомства США, **Public Domain**:
[«An der schönen, blauen Donau», performed by the US Marine Band.mp3](https://commons.wikimedia.org/wiki/File:%22An_der_sch%C3%B6nen,_blauen_Donau%22,_performed_by_the_US_Marine_Band.mp3)
(взята OGG-версия этого файла, которую раздаёт Commons).
Фрагмент 1:19,26–1:29,90 записи — кульминация первой темы вальса: 4 такта нарастания + 8 тактов форте до каденции
(12 тактов 3/4, ≈ 203 доли/мин); темп подогнан на +0,04 % (atempo 1,00042), чтобы такты легли на целые кадры;
фейд 0,02 с в начале и 0,15 с в конце — `music_cut.py --meter 3`, параметры в `music.json`. Склейки фото — на
сильных долях («раз») вальса.

