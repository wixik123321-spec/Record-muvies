import sys, os, re, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mouth import *
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "project")); os.makedirs(ROOT + "/slides", exist_ok=True)
FULL = dict(w=960, h=1080, s=1.1, tx=30, ty=110)
CSS = """:root{--ink:#12302E;--soft:#35504D;--light:#F3F7F4;--mint:#DDEBE6;--skin:#F5D3BC;--red:#C2383F;--blue:#1860BE;--sky:#6CC6FF}
body{font-family:'Golos Text',Arial,sans-serif;color:#12302E}
section{padding:128px;background:#F3F7F4}
h1,h2,h3{font-family:'Unbounded',Verdana,sans-serif;color:#12302E}
h1{font-size:96px;line-height:1.08;font-weight:800}
h2{font-size:52px;line-height:1.16;font-weight:700}
h3{font-size:32px;line-height:1.25;font-weight:700}
p,li{font-size:32px;line-height:1.38;color:#35504D}
.kick{font-size:28px;line-height:1.3;font-weight:600;color:#C2383F}
.col{position:relative;width:752px;height:824px;display:flex;flex-direction:column;justify-content:space-between}
.head{display:flex;flex-direction:column;gap:16px}
.steps{padding-left:44px}
.steps li{margin-bottom:18px}
.steps li::marker{color:#C2383F;font-weight:700}
.t{color:#C2383F;font-weight:700}
.a{color:#1860BE;font-weight:700}
.check{background:#DDEBE6;border-radius:20px;padding:26px 32px;font-size:28px;line-height:1.38;color:#12302E}
.panel{position:absolute;left:960px;top:0;width:960px;height:1080px;overflow:hidden;background:#DDEBE6}
.panel p,.mini p{position:absolute;margin:0;white-space:nowrap;font-size:28px;line-height:34px;font-weight:600;color:#12302E}
.panel .on,.mini .on{color:#FFF9F5}
.panel .sky{color:#8FD4FF}
.grid4{display:grid;grid-template-columns:repeat(4,392px);gap:32px}
.grid3{display:grid;grid-template-columns:repeat(3,533px);gap:32px}
.item{display:flex;flex-direction:column;gap:16px}
.mini{position:relative;height:360px;border-radius:24px;overflow:hidden;background:#DDEBE6}
.item p{font-size:28px;line-height:1.38}
.body{position:relative;height:824px;display:flex;flex-direction:column;justify-content:space-between}
.lead{font-size:32px;line-height:1.4}
.prep{display:grid;grid-template-columns:repeat(2,800px);gap:56px 64px}
.prep .item{gap:12px;border-top:4px solid #12302E;padding-top:24px}
.prep p{font-size:32px}
.src{position:absolute;left:128px;bottom:64px;width:1664px;font-size:24px;line-height:1.3}
table{font-size:30px;line-height:1.35;color:#12302E;width:1664px}
td,th{padding:18px 18px}
.stairs{display:grid;grid-template-columns:repeat(4,392px);gap:32px;align-items:end}
.stair{display:flex;flex-direction:column;gap:24px}
.stair p{font-size:28px;line-height:1.38}
.bar{border-radius:16px 16px 0 0;background:#1860BE;width:392px}
.dark{background:#12302E}
.dark h1,.dark h2,.dark h3{color:#F3F7F4}
.dark p{color:#C4DAD4}
.red{background:#C2383F}
"""
S = {}
def sec(id, inner, cls="", note=""): S[id] = f'<section id="{id}" lang="uk"{f" class={chr(34)}{cls}{chr(34)}" if cls else ""} data-transition="fade">\n{inner}\n{f"<aside>{note}</aside>" if note else ""}\n</section>\n'
def lab(x, y, t, cls=""): return f'<p{f" class={chr(34)}{cls}{chr(34)}" if cls else ""} style="left:{x}px; top:{y}px">{t}</p>'
def steps(L): return '<ol class="steps">' + "".join(f"<li>{x}</li>" for x in L) + "</ol>"
def lesson(id, kick, h, L, check, panel, note=""):
    sec(id, f'<div class="col">\n<div class="head"><p class="kick">{kick}</p><h2>{h}</h2></div>\n{steps(L)}\n<p class="check"><b>Перевір себе.</b> {check}</p>\n</div>\n<div class="panel">{panel}</div>', note=note)
T = lambda t: f'<span class="t">{t}</span>'
A = lambda t: f'<span class="a">{t}</span>'
MOUTH = lab(500, 180, "Піднебіння") + lab(500, 540, "Язик", "on") + lab(748, 860, "Повітря", "sky")

sec("cover", '<div class="col" style="justify-content:center; gap:40px">\n<h1>Гучний свист язиком</h1>\n<p style="font-size:40px; line-height:1.4">Без пальців. Три положення язика, від найпростішого до найгучнішого, і&#160;план на 14&#160;днів.</p>\n</div>\n<div class="panel" style="background:#12302E">' + side("cv", **FULL, lips="tight", tongue="back", air="back", waves=True, wave_col=AIR, alt="Голова в розрізі: язик відтягнутий назад, повітря йде над ним на нижню губу, з рота виходить звук") + "</div>", "dark")

sec("learn", '<div class="body">\n<h2 style="color:#FFF9F5; font-size:84px; line-height:1.2; width:1560px">«Багато разів падаєш, а&#160;потім нарешті виходить»</h2>\n<div class="item" style="gap:28px; width:1400px"><p style="font-size:40px; line-height:1.4; color:#FFF9F5">Так про свист каже Франсіско Руїс, професор, який вивчає його акустику. Він порівнює це з їздою на велосипеді: справді не можуть свистіти одиниці, решті потрібна практика.</p><p style="font-size:32px; color:#FFF9F5">Комусь вистачає дня, комусь потрібні тижні. Обидва варіанти нормальні.</p></div>\n</div>', "red", "Джерело: Popular Science, «Why can’t some people whistle?», розмова з Франсіско Руїсом (Illinois Institute of Technology). Цитату перекладено з англійської.")

sec("sound", '<div class="col">\n<div class="head"><p class="kick">Як це працює</p><h2>Рот звучить, як пляшка, на яку дмухають</h2></div>\n' + steps([f"{A('Повітря')} проходить вузьким місцем між {T('язиком')} і піднебінням.", "Далі воно потрапляє в маленьку порожнину за зубами.", "Виходить крізь другий вузький отвір, біля губ, і порожнина починає гудіти."]) + f'\n<p class="check">Посунеш {T("язик")}, і порожнина стане більшою або меншою. Так змінюється висота звуку. Тому головне у свисті саме язик.</p>\n</div>\n<div class="panel">' + side("sd", **FULL, lips="tight", tongue="back", air="back", alt="Розріз рота: перше вузьке місце між язиком і піднебінням, порожнина за зубами, другий вузький отвір біля губ", extra=leader(575, 364, 560, 268) + leader(356, 566, 300, 860) + leader(226, 494, 110, 596)) + lab(440, 224, "1. Вузьке місце") + lab(24, 870, "2. Порожнина, що гуде") + lab(24, 600, "3. Отвір") + lab(500, 540, "Язик", "on") + "</div>", note="Дослідження з рентгеном і МРТ показують: висоту свисту задає розмір порожнини, а його змінює передусім язик (Azola та ін., 2018; Belyk та ін., 2019).")

prep = [("Попий води й змочи губи", "Сухі губи пропускають повітря нерівно, і звук зривається."), ("Стань перед дзеркалом", "Губи легше виставити очима, ніж навпомацки."), ("Дмухай тихо", "Спершу шукаєш положення, а не силу. Сильний видих тільки заважає."), ("Роби паузи", "Кілька спроб, потім звичайне дихання. Запаморочилося: сядь і зачекай, поки мине.")]
sec("prep", '<div class="body">\n<div class="head"><p class="kick">Перед кожним заняттям</p><h2>Чотири речі, які економлять час</h2></div>\n<div class="prep">' + "".join(f'<div class="item"><h3>{a}</h3><p>{b}</p></div>' for a, b in prep) + '</div>\n<p class="check">Достатньо 10 хвилин на день: двічі по п’ять. Коротко й щодня працює краще, ніж година раз на тиждень.</p>\n</div>')

warm = [("t_palate", "До піднебіння", "Почни казати «р»: кінчик сам іде туди."), ("t_teeth", "До верхніх зубів", "Скажи «т» і затримай язик."), ("t_low", "До нижніх зубів", "Скажи «с»: кінчик лягає вниз."), ("t_lip", "До нижньої губи", "Дістань її кінчиком і одразу поверни язик.")]
WALT = {"t_palate": "Кінчик язика торкається піднебіння", "t_teeth": "Кінчик язика торкається верхніх зубів ззаду", "t_low": "Кінчик язика торкається нижніх зубів", "t_lip": "Кінчик язика лежить на нижній губі"}
sec("warmup", '<div class="body">\n<div class="head"><p class="kick">Розминка</p><h2>Чотири дотики язиком</h2></div>\n<div class="grid4">' + "".join(f'<div class="item"><div class="mini">{side("w" + k, 392, 360, .82, -60, -130, tongue=k, eye=False, alt=WALT[k])}</div><h3 style="font-size:28px">{i}. {a}</h3><p>{b}</p></div>' for i, (k, a, b) in enumerate(warm, 1)) + '</div>\n<p class="check">Пройди всі чотири точки по колу 10 разів, спершу повільно. Язик звикає рухатися на міліметри, а це і є половина свисту.</p>\n</div>')

three = [("low", "pucker", "low", "Положення 1", "Язик біля нижніх зубів", "Губи трубочкою. Звук неголосний, зате з’являється найшвидше."), ("ridge", "smile", "ridge", "Положення 2", "Язик до піднебіння", "Губи в легкій усмішці. Звук тихий, але вчить тримати вузький струмінь."), ("back", "tight", "back", "Положення 3", "Язик назад, нижня губа на зубах", "Ось він, гучний свист. До нього й ідемо.")]
sec("map", '<div class="body">\n<div class="head"><p class="kick">Маршрут</p><h2>Три положення, від тихого до гучного</h2></div>\n<div class="grid3">' + "".join(f'<div class="item"><div class="mini" style="height:380px">{side("p" + t, 533, 380, .84, -30, -118, lips=l, tongue=t, air=a, waves=t == "back", eye=False, alt=h)}</div><p class="kick">{k}</p><h3>{h}</h3><p>{b}</p></div>' for t, l, a, k, h, b in three) + "</div>\n</div>")

lesson("pos1", "Положення 1. Перший звук", "Язик біля нижніх зубів", [f"Змочи губи й витягни їх трубочкою, ніби кажеш «у». Отвір завтовшки з олівець.", f"Кінчиком {T('язика')} легко торкнися нижніх зубів зсередини.", f"Середину {T('язика')} трохи підніми до піднебіння.", f"{A('Дмухай')} тихо, ніби остуджуєш чай. Рухай язик на міліметр, доки шипіння не стане тоном."], "Є чистий тон хоча б на секунду? Завмри й запам’ятай, де лежить язик.", side("s1", **FULL, lips="pucker", tongue="low", air="low", alt="Розріз рота: губи трубочкою, кінчик язика торкається нижніх зубів, повітря йде над язиком і виходить між губами", extra=leader(326, 548, 250, 830)) + MOUTH + lab(24, 836, "Кінчик торкається зубів") + lab(24, 600, "Губи «у»"))

lesson("pos2", "Положення 2. Вузький струмінь", "Язик до піднебіння", ["Трохи усміхнися. Губи м’які, між зубами щілина в кілька міліметрів.", f"Підніми кінчик {T('язика')} до горбика за верхніми зубами, туди, де починається «р».", f"Не притискай його: лиши тоненьку щілину. Краї {T('язика')} притисни до бокових зубів.", f"{A('Дмухай')} легко й рівно. Шипить: опусти кінчик на міліметр."], "Піднеси долоню до губ. Має бути вузький прохолодний струмінь, а не широкий подих.", side("s2", **FULL, lips="smile", tongue="ridge", air="ridge", alt="Розріз рота: кінчик язика піднятий до горбика за верхніми зубами, між ними тонка щілина, повітря йде крізь неї", extra=leader(352, 446, 250, 830)) + MOUTH + lab(24, 836, "Щілина 1–2 мм") + lab(24, 600, "Губи м’які"))

lesson("lips", "Положення 3, крок 1. Губи", "Сховай нижні зуби", ["Підгорни нижню губу на нижні зуби, щоб їх не було видно.", "Відтягни кутики рота до вух. Губа стає тугою, як гумка.", "Верхню губу притисни до верхніх зубів. Їхній край може бути видно.", "Між губами лиши щілину в кілька міліметрів."], "У дзеркалі нижніх зубів не видно, щоки не надуваються, губа не тремтить.", front("Губи спереду: угорі розслаблені, внизу натягнуті, кутики відтягнуті в боки, нижня губа закриває нижні зуби") + lab(394, 60, "Розслаблені") + lab(346, 556, "Для гучного свисту") + lab(204, 900, "Нижню губу підгорнуто на зуби") + lab(24, 850, "До вуха") + lab(832, 850, "До вуха"))
S["lips"] = S["lips"].replace('<div class="panel">', '<div class="panel" style="background:#F5D3BC">')

lesson("tongue", "Положення 3, крок 2. Язик", "Відтягни язик назад", [f"Відведи {T('язик')} від нижніх зубів приблизно на сантиметр.", f"Зроби його широким і пласким, щоб краї торкалися бокових зубів.", "Кінчик опусти. Він ні до чого не торкається.", "Посередині лиши неглибокий жолобок, дорогу для повітря."], "Втягни повітря ротом. Холодно має бути посередині язика, а не з боків.", topv("Язик, вигляд згори: широкий, краї торкаються бокових зубів, від нижньої губи до кінчика близько сантиметра, повітря йде посередині") + lab(388, 60, "Вигляд згори") + lab(398, 274, "Нижня губа", "on") + lab(508, 428, "1 см", "on") + lab(560, 900, "Язик", "on") + lab(24, 700, "Краї до") + lab(24, 734, "зубів"), note="")

lesson("air", "Положення 3, крок 3. Повітря", "Дмухни вниз, на губу", ["Тримай губи й язик так, як у кроках 1 і 2.", f"{A('Дмухни')} над {T('язиком')} униз, на внутрішній край нижньої губи.", "Починай тихо. Спершу буде лише шипіння, це нормально.", "Міняй щось одне: язик на міліметр, потім підборіддя нижче чи вище, потім натяг губи."], "З’явився тон, навіть на мить? Зупинись і повтори те саме п’ять разів.", side("s3", **FULL, lips="tight", tongue="back", air="back", waves=True, alt="Розріз рота: нижня губа підгорнута на зуби, язик відтягнутий назад, повітря йде над язиком униз на край нижньої губи", extra=leader(306, 506, 250, 830)) + MOUTH + lab(24, 836, "Струмінь б’є сюди"))

rows = [("Лише шипіння", "Щілина завелика або язик зависоко", "Стисни щілину між губами, опусти язик на міліметр"), ("Тиша, повітря не йде", "Язик перекрив прохід", "Відведи язик назад і вниз"), ("Дме з боків", "Краї язика не дістають до зубів", "Зроби язик ширшим, притисни краї"), ("Тон зривається", "Губа ослабла або висохла", "Змочи губи, знову відтягни кутики"), ("Паморочиться в голові", "Забагато глибоких видихів", "Сядь, дихай звичайно, повернися пізніше")]
sec("fix", '<div class="body">\n<div class="head"><p class="kick">Якщо не виходить</p><h2>Що чуєш і що змінити</h2></div>\n<table><tr><th style="width:26%">Що відбувається</th><th style="width:34%">Чому</th><th style="width:40%">Що зробити</th></tr>' + "".join(f"<tr><td><b>{a}</b></td><td>{b}</td><td>{c}</td></tr>" for a, b, c in rows) + '</table>\n<p class="check">Щоразу міняй тільки щось одне. Інакше не зрозумієш, що саме спрацювало.</p>\n</div>')

st = [("1. Чистий тон", "Один і той самий звук п’ять разів поспіль. Без цього гучність не росте.", 110), ("2. Туга губа", "Сильніше відтягни кутики. Тугий край дає різкіший звук.", 220), ("3. Вужчий отвір", "Стисни щілину ще трохи, щоб повітря летіло швидше.", 330), ("4. Сильний видих", "Додавай поступово й животом, а не щоками.", 420)]
sec("loud", '<div class="body">\n<div class="head"><p class="kick">Коли тон уже є</p><h2>Гучність додають у такому порядку</h2><p style="width:1250px; font-size:30px">Не свисти впритул до чийогось вуха: гучний свист може зашкодити слуху.</p></div>\n<div class="stairs">' + "".join(f'<div class="stair"><h3>{a}</h3><p>{b}</p><div class="bar" style="height:{h}px; opacity:{o}"></div></div>' for (a, b, h), o in zip(st, (.45, .62, .8, 1))) + "</div>\n</div>")

plan = [("1–2", "Чотири дотики й положення 1", "Є тон хоча б на секунду"), ("3–5", "Положення 2: вузький струмінь", "Долонею відчуваєш тонкий струмінь"), ("6–9", "Положення 3: губи, язик, повітря", "Гучний тон з’явився бодай раз"), ("10–12", "Те саме положення, знову й знову", "П’ять тонів поспіль"), ("13–14", "Гучність за чотирма сходинками", "Чути з іншої кімнати")]
sec("plan", '<div class="body">\n<div class="head"><p class="kick">10 хвилин на день</p><h2>План на 14 днів</h2></div>\n<table><tr><th style="width:14%">Дні</th><th style="width:44%">Що робиш</th><th style="width:42%">Іди далі, коли</th></tr>' + "".join(f"<tr><td><b>{a}</b></td><td>{b}</td><td>{c}</td></tr>" for a, b, c in plan) + '</table>\n<p class="check">Терміни приблизні. Не встигаєш: лишайся на своєму етапі ще кілька днів, це не провал.</p>\n</div>')

sheet = [("Губи", "Нижня на зубах, кутики до вух."), ("Язик", "Назад на сантиметр, широкий, кінчик униз."), ("Повітря", "Над язиком, униз, на край нижньої губи."), ("Пошук", "Міняй щось одне, по міліметру.")]
sec("sheet", '<div class="col">\n<div class="head"><p class="kick" style="color:#FF9A94">Зроби знімок екрана</p><h2>Гучний свист, коротко</h2></div>\n' + "".join(f'<div class="item" style="gap:8px"><h3>{a}</h3><p style="font-size:32px">{b}</p></div>' for a, b in sheet) + '\n</div>\n<div class="panel" style="background:#12302E">' + side("sh", **FULL, lips="tight", tongue="back", air="back", waves=True, wave_col=AIR, alt="Розріз рота в положенні для гучного свисту: губа на зубах, язик назад, повітря вниз на губу") + lab(500, 540, "Язик", "on") + lab(748, 860, "Повітря", "sky") + "</div>", "dark")

order = ["cover", "learn", "sound", "prep", "warmup", "map", "pos1", "pos2", "lips", "tongue", "air", "fix", "loud", "plan", "sheet"]
FONT = "https://fonts.googleapis.com/css2?family={}:wght@400..800&display=swap"
json.dump({"v": 5, "createdOnFiles": {"v": 1, "at": "2026-12-29T15:49:08Z"}, "lists": "css", "format": {"v": 1, "shared": ["project/deck.css"]}, "title": "Як навчитися свистіти язиком без пальців", "order": order, "cover": "cover",
  "sections": {"s1": {"description": "Свисту вчаться: чому це реально і як виникає звук", "start": "cover"}, "s2": {"description": "Підготовка й розминка язика", "start": "prep"}, "s3": {"description": "Три положення язика крок за кроком", "start": "map"}, "s4": {"description": "Виправлення помилок, гучність, план і пам’ятка", "start": "fix"}},
  "faces": {"unbounded": {"family": "Unbounded", "href": FONT.format("Unbounded")}, "golos-text": {"family": "Golos Text", "href": FONT.format("Golos+Text")}}, "designSystems": []}, open(ROOT + "/deck.json", "w"), ensure_ascii=False, indent=1)
open(ROOT + "/deck.css", "w").write(CSS)
for k in order: open(f"{ROOT}/slides/{k}.html", "w").write(S[k])
assert set(order) == set(S)
links = "".join(f'<link rel="stylesheet" href="{FONT.format(f)}">' for f in ("Unbounded", "Golos+Text"))
open("preview.html", "w").write(f'<!doctype html><meta charset="utf-8">{links}<style>*{{margin:0}}section{{position:relative;width:1920px;height:1080px;box-sizing:border-box;overflow:hidden}}aside{{display:none}}td,th{{text-align:left;border-bottom:1px solid #9bb5ae}}table{{border-collapse:collapse}}{CSS}</style>' + "".join(S[k] for k in order))
print({k: len(S[k]) for k in order})
