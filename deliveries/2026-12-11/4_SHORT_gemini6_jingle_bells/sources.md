# Источники — «Астронавты доложили об НЛО… а потом сыграли „Jingle Bells“» («Джемини-6», 1965)

## Факты
| Утверждение | Источник |
|---|---|
| 15 декабря 1965 года «Джемини-6» (Уолтер Ширра, Томас Стаффорд) и «Джемини-7» впервые в истории сблизились на орбите — до ≈ 30 см | [NASA History — The Spirit of '76: the first rendezvous in space](https://nasa.gov/history/55-years-ago-the-spirit-of-76-the-first-rendezvous-in-space) |
| 16 декабря экипаж «Джемини-6» доложил на Землю о «неизвестном объекте»: летит с севера на юг, очень низко, «похоже, пытается подать нам сигнал» | Запись радиопереговоров NASA: [Gemini VI Jingle Bells.ogg](https://commons.wikimedia.org/wiki/File:Gemini_VI_Jingle_Bells.ogg) (Public Domain) · [Smithsonian Magazine](https://www.smithsonianmag.com/history/christmas-cards-109444898/) |
| Сразу после этого в эфире зазвучала «Jingle Bells»: Ширра играл на губной гармошке Hohner «Little Lady» (8 нот), Стаффорд — на бубенцах | [Smithsonian NASM — Harmonica, Gemini 6](https://www.airandspace.si.edu/collection-objects/harmonica-gemini-6/nasm_A19670148000) · [Bells, Gemini 6](https://www.airandspace.si.edu/es/collection-objects/bells-gemini-6/nasm_A19670148001) · [Smithsonian Music](https://music.si.edu/story/smithsonian-year-music-object-day-december-2-harmonica-used-aboard-gemini-6) |
| Инструменты взяли на борт без разрешения, в шутку | [Guinness World Records — First musical instrument in space](https://www.guinnessworldrecords.com/world-records/674112-first-musical-instrument-in-space) · [List of items smuggled into space](https://en.wikipedia.org/wiki/List_of_items_smuggled_into_space) |
| Это первая песня, сыгранная в космосе; гармошка и бубенцы хранятся в Национальном музее авиации и космонавтики (Вашингтон) | [Guinness World Records — First song played in space](https://guinnessworldrecords.com/world-records/105444-first-song-played-in-space) · [Smithsonian Magazine, 2025](https://www.smithsonianmag.com/smithsonian-institution/sixty-years-ago-when-instruments-were-played-in-space-for-the-first-time-it-was-jingle-bells-all-the-way-180987851/) |

Оговорки: часто цитируют доклад Стаффорда про «командный модуль, восемь маленьких модулей впереди и пилота в красном
костюме» — в найденных источниках и на записи NASA этих слов дословно нет, поэтому в тексте шорта только то, что
слышно на записи («объект летит с севера на юг… пытается подать сигнал»). Встреча кораблей — 15 декабря, «Jingle
Bells» — 16 декабря (в некоторых материалах Смитсоновского института обе даты слиты в одну).

## Фото (NASA Image and Video Library, Public Domain)
| Кадр | Файл | Автор / лицензия |
|---|---|---|
| «Джемини-7» над Землёй, снято с «Джемини-6» 15.12.1965 (корабли в ≈ 11 м друг от друга) | [S65-63220](https://images.nasa.gov/details/S65-63220) | NASA, Public Domain |
| «Джемини-7» носом к камере, там же | [S65-63189](https://images.nasa.gov/details/S65-63189) | NASA, Public Domain |
| Томас Стаффорд (слева) и Уолтер Ширра — экипаж «Джемини-6», 6.04.1965 | [S65-19406](https://images.nasa.gov/details/s65-19406) | NASA, Public Domain |
| Ширра и Стаффорд в скафандрах перед посадкой в корабль, стартовый комплекс 19 (25.10.1965, первая попытка старта) | [S65-56196](https://images.nasa.gov/details/s65-56196) | NASA, Public Domain |
| Палуба авианосца «Уосп» при встрече экипажа 16.12.1965: «SEASONS GREETINGS FROM WASP», «SCHIRRA · STAFFORD» | [S65-59990](https://images.nasa.gov/details/s65-59990) | NASA, Public Domain |

Изменения: кадрирование, наезды/отъезды и панорама, чуть ярче цвет, мягкая виньетка, лёгкое зерно, вспышки на
склейках (`make_story.py`). Использование фото NASA не означает одобрения со стороны NASA.

## Музыка
Готовая запись, не синтез и не фонк: «Jingle Bells» (Джеймс Лорд Пирпонт, 1857) — Starlifter and Roots in Blue,
оркестр ВВС США «Mid-America» (United States Air Force Band of Mid-America), альбом «The Spirit of the Season» (2020).
Запись — работа федерального ведомства США, **Public Domain** (PD-USGov-Military-Air Force; мелодия — PD по сроку):
[Jingle Bells (2020) — USAF Band of Mid-America.mp3](https://commons.wikimedia.org/wiki/File:Jingle_Bells_(2020)_-_Starlifter_and_Roots_in_Blue_-_United_States_Air_Force_Band_of_Mid-America.mp3)
(источник — [music.af.mil, Public Domain Music](https://www.music.af.mil/Multimedia/Music/Public-Domain-Music/)).
Фрагмент 1:18,6–1:30,8 записи — припев (8 тактов 4/4, ≈ 157 долей/мин), найден по нотам на долях (ми-ми-ми,
ми-ми-ми…). Темп не меняли, склейки — по долям (`music_cut.py`, параметры в `music.json`; доли — `beats_src.npy`).
