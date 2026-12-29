import sys, os, re, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mouth import *
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "project2")); os.makedirs(ROOT + "/slides", exist_ok=True)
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
.steps{padding-left:60px}
.steps li{margin-bottom:32px;font-size:42px;line-height:1.3;color:#12302E}
.steps li::marker{color:#C2383F;font-weight:700}
.t{color:#C2383F;font-weight:700}
.a{color:#1860BE;font-weight:700}
.check{background:#DDEBE6;border-radius:20px;padding:30px 36px;font-size:34px;line-height:1.38;color:#12302E}
.panel{position:absolute;left:960px;top:0;width:960px;height:1080px;overflow:hidden;background:#DDEBE6}
.panel p,.mini p{position:absolute;margin:0;white-space:nowrap;font-size:32px;line-height:38px;font-weight:600;color:#12302E}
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

sec("cover", '<div class="col" style="justify-content:center; gap:40px">\n<h1>Гучний свист язиком</h1>\n<p style="font-size:44px; line-height:1.4">Без пальців. Три кроки.</p>\n</div>\n<div class="panel" style="background:#12302E">' + side("cv", **FULL, lips="tight", tongue="back", air="back", waves=True, wave_col=AIR, alt="Голова в розрізі: язик відтягнутий назад, повітря йде над ним на нижню губу, з рота виходить звук") + "</div>", "dark")

lesson("lips", "Крок 1. Губи", "Сховай нижні зуби", ["Загорни нижню губу на нижні зуби.", "Розтягни кутики рота в боки.", "Лиши між губами вузьку щілину."], "У дзеркалі не видно нижніх зубів.", front("Губи спереду: угорі розслаблені, внизу натягнуті, кутики розтягнуті в боки, нижня губа закриває нижні зуби") + lab(420, 60, "Звичайно") + lab(420, 556, "Для свисту"))
S["lips"] = S["lips"].replace('<div class="panel">', '<div class="panel" style="background:#F5D3BC">')

lesson("tongue", "Крок 2. Язик", "Відтягни язик назад", [f"Відсунь {T('язик')} від нижніх зубів на 1&#160;см.", "Зроби його широким і пласким.", "Кінчик опусти. Він нічого не торкається."], "Втягни повітря ротом. Холодно посередині язика, а не з боків.", topv("Язик, вигляд згори: широкий, відсунутий від нижніх зубів на сантиметр, повітря йде посередині") + lab(388, 60, "Вигляд згори") + lab(398, 274, "Нижня губа", "on") + lab(508, 428, "1 см", "on") + lab(560, 900, "Язик", "on"))

lesson("air", "Крок 3. Повітря", "Дмухни на нижню губу", [f"{A('Дмухай')} над язиком униз, на нижню губу.", "Спершу тихо. Шипить? Так і має бути.", f"Рухай {T('язик')} по міліметру, поки не засвистить."], "Засвистіло? Запам’ятай, де язик, і дмухни сильніше.", side("s3", **FULL, lips="tight", tongue="back", air="back", waves=True, alt="Розріз рота: нижня губа загорнута на зуби, язик відтягнутий назад, повітря йде над язиком униз на нижню губу", extra=leader(306, 506, 250, 830)) + lab(500, 540, "Язик", "on") + lab(748, 860, "Повітря", "sky") + lab(24, 836, "Дмухай сюди"))

rows = [("Лише шипить", "Звузь щілину між губами"), ("Повітря не йде", "Відсунь язик назад і вниз"), ("Звук зривається", "Змочи губи, сильніше розтягни кутики"), ("Паморочиться в голові", "Зупинись і відпочинь")]
sec("fix", '<div class="body">\n<div class="head"><p class="kick">Якщо не виходить</p><h2>Що змінити</h2></div>\n<table style="font-size:40px"><tr><th style="width:42%">Що не так</th><th style="width:58%">Що зробити</th></tr>' + "".join(f"<tr><td><b>{a}</b></td><td>{b}</td></tr>" for a, b in rows) + '</table>\n<p class="check" style="font-size:36px">Тренуйся 10 хвилин на день. Змінюй щоразу тільки щось одне.</p>\n</div>')

order = ["cover", "lips", "tongue", "air", "fix"]
FONT = "https://fonts.googleapis.com/css2?family={}:wght@400..800&display=swap"
json.dump({"v": 5, "createdOnFiles": {"v": 1, "at": "2026-12-29T15:49:08Z"}, "lists": "css", "format": {"v": 1, "shared": ["project/deck.css"]}, "title": "Гучний свист язиком: три кроки", "order": order, "cover": "cover",
  "sections": {"s1": {"description": "Гучний свист без пальців: губи, язик, повітря", "start": "cover"}, "s2": {"description": "Що змінити, якщо не виходить", "start": "fix"}},
  "faces": {"unbounded": {"family": "Unbounded", "href": FONT.format("Unbounded")}, "golos-text": {"family": "Golos Text", "href": FONT.format("Golos+Text")}}, "designSystems": []}, open(ROOT + "/deck.json", "w"), ensure_ascii=False, indent=1)
open(ROOT + "/deck.css", "w").write(CSS)
for k in order: open(f"{ROOT}/slides/{k}.html", "w").write(S[k])
assert set(order) == set(S)
links = "".join(f'<link rel="stylesheet" href="{FONT.format(f)}">' for f in ("Unbounded", "Golos+Text"))
open("preview.html", "w").write(f'<!doctype html><meta charset="utf-8">{links}<style>*{{margin:0}}section{{position:relative;width:1920px;height:1080px;box-sizing:border-box;overflow:hidden}}aside{{display:none}}td,th{{text-align:left;border-bottom:1px solid #9bb5ae}}table{{border-collapse:collapse}}{CSS}</style>' + "".join(S[k] for k in order))
print({k: len(S[k]) for k in order})
