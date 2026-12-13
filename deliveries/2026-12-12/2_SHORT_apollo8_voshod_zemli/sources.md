# Источники — «Самое знаменитое фото Земли сделали в сочельник» («Аполлон-8», 1968)

## Факты
| Утверждение | Источник |
|---|---|
| «Аполлон-8» (Фрэнк Борман, Джеймс Ловелл, Уильям Андерс): старт 21.12.1968, 24.12.1968 — первые люди на орбите Луны | [Apollo 8 — Wikipedia](https://en.wikipedia.org/wiki/Apollo_8) · [NASA APPEL — Apollo 8 changes the world's perspective](https://appel.nasa.gov/2018/12/18/this-month-in-nasa-history-apollo-8-changes-the-worlds-perspective) |
| 24 декабря из-за лунного горизонта показалась Земля; Андерс сначала снял её на чёрно-белую плёнку (AS08-13-2329), затем попросил цветную: «Hand me a roll of color, quick, would you?» — и сделал цветные кадры «Восхода Земли» | [NASA — The Story Behind Apollo 8's Famous Earthrise Photo](https://solarsystem.nasa.gov/resources/2234/the-story-behind-apollo-8s-famous-earthrise-photo) · [NASA Earth Observatory — Earthrise Revisited](https://science.nasa.gov/earth/earth-observatory/earthrise-revisited-82693) · [Earthrise — Wikipedia](https://en.wikipedia.org/wiki/Earthrise) |
| Автор ч/б кадра — тоже Андерс (Борман в автобиографии 1988 года приписывал его себе, но позже согласился с реконструкцией NASA Goddard, Эрни Райт) | [Earthrise — Wikipedia](https://en.wikipedia.org/wiki/Earthrise) · [NASA SVS — Earthrise](https://svs.gsfc.nasa.gov/10951) |
| После возвращения экипаж получил миллионы телеграмм; Борман запомнил одну: «…You saved 1968» («Вы спасли 1968-й») | [PBS American Experience — The Event That Saved 1968](https://www.pbs.org/wgbh/americanexperience/features/moon-event-saved-1968) · [Smithsonian NASM, 2018](https://airandspace.si.edu/stories/editorial/apollo-8-astronaut-remembers-looking-down-earth) |

Оговорки: точная формулировка телеграммы в источниках разная — «Congratulations to the crew of Apollo 8. You saved
1968» (Борман, PBS), «Thank you Apollo 8. You saved 1968» (Fox News), «Thank you for saving 1968» (NASA); отправитель
неизвестен. Поэтому в шорте — только общая часть: «Вы спасли 1968-й». Через сколько секунд после ч/б кадра был сделан
цветной, источники называют по-разному («около минуты» / «через несколько минут»), в тексте без цифры. Слова «Дайте
цветную!» — короткий пересказ «Hand me a roll of color, quick».

## Фото (NASA Image and Video Library, Public Domain)
| Кадр | Файл | Автор / лицензия |
|---|---|---|
| Старт «Сатурна-5» с «Аполлоном-8», 21.12.1968, справа — серп Луны | [S68-56001](https://images.nasa.gov/details/S68-56001) | NASA, Public Domain |
| Экипаж в скафандрах у тренажёра: Ловелл, Андерс, Борман (13.11.1968) | [S68-50265](https://images.nasa.gov/details/S68-50265) | NASA, Public Domain |
| Первый, чёрно-белый кадр восхода Земли, 24.12.1968 | [AS08-13-2329](https://images.nasa.gov/details/as08-13-2329) | NASA (снимал У. Андерс), Public Domain |
| «Восход Земли» — цветной кадр, 24.12.1968 | [AS08-14-2383](https://images.nasa.gov/details/as08-14-2383) | NASA (снимал У. Андерс), Public Domain |
| Капсулу «Аполлона-8» поднимают на авианосец «Йорктаун», 27.12.1968 | [S68-56304](https://images.nasa.gov/details/S68-56304) | NASA, Public Domain |

Изменения: кадрирование, наезды/отъезды и панорама, чуть ярче цвет, мягкая виньетка, лёгкое зерно, вспышки на
склейках (`make_story.py`). Использование фото NASA не означает одобрения со стороны NASA.

## Музыка
Готовая запись, не синтез и не фонк: Эдвард Григ — «Утро» (Morning Mood), сюита «Пер Гюнт» № 1, op. 46. Исполняет
Чешский национальный симфонический оркестр как Musopen Symphony Orchestra (проект Musopen, 2012), запись —
**Public Domain** (PD-author, Musopen): [Musopen - Morning.ogg](https://commons.wikimedia.org/wiki/File:Musopen_-_Morning.ogg)
(источник — [musopen.org](https://musopen.org/music/777-peer-gynt-suite-no-1-op-46/)).
Фрагмент 0:42,6–0:57,6 записи: нарастание и кульминация темы (весь оркестр вступает на 0:50,3 — ровно на кадре
цветного «Восхода Земли»). Темп не меняли; склейки — на начале тактов, найденных по сильным онсетам
(`music_cut.py`, параметры в `music.json`; такты — `build/bars_src.npy`). Фейды 0,012 с в начале и 0,12 с в конце.
