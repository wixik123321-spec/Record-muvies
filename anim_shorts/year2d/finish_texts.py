"""python3 finish_texts.py OUTDIR → субтитры .srt, script.txt, главы и НАЗВАНИЕ_ХЕШТЕГИ_ОПИСАНИЕ.txt из texts_template.txt"""
import json, re, sys
from pathlib import Path
P = Path(__file__).resolve().parent; O = Path(sys.argv[1]); D = json.loads((P / "build/data.json").read_text()); WHO = {"narr": "", "max": "Рыба: ", "zina": "Баба Зина: ", "prof": "Профессор: ", "fem": "Аня: ", "kid": "Тёма: ", "lust": "Микроб: ", "komet": "Луна: ", "col": "Тираннозавр: "}
ts = lambda t: f"{int(t // 3600):02d}:{int(t // 60 % 60):02d}:{int(t % 60):02d},{int(round(t % 1 * 1000)) % 1000:03d}"; mm = lambda t: f"{int(t // 60)}:{int(t % 60):02d}"
out, cur = [], []
def flush():
    if cur: out.append([cur[0]["s"], cur[-1]["e"] + .12, (("Птичка: " if cur[0]["line"] == "O08" else WHO[cur[0]["who"]]) if first else "") + " ".join(w["w"] for w in cur)]); cur.clear()
first, last = True, None
for w in D["cap"]:
    if w["line"] != last: flush(); first, last = True, w["line"]
    elif len(" ".join(c["w"] for c in cur)) + len(w["w"]) > 62 or cur and cur[-1]["w"][-1] in ".!?…" and len(" ".join(c["w"] for c in cur)) > 18: flush(); first = False
    cur.append(w)
flush()
for a, b in zip(out, out[1:]): a[1] = min(a[1], b[0] - .02)
clean = lambda s: re.sub(r"\*", "", s)
(O / "субтитры_ru.srt").write_text("\n".join(f"{i + 1}\n{ts(a)} --> {ts(b)}\n{clean(t)}\n" for i, (a, b, t) in enumerate(out)))
say = lambda s: re.sub(r"\{([^|}]*)\|([^}]*)\}", r"\1", s).replace("*", "").replace("\u0301", ""); s = ["ТЕКСТ ЛОНГА «ВСЯ ИСТОРИЯ ЗЕМЛИ ЗА ОДИН ГОД»", ""]
for l in (P / "lines.txt").read_text().splitlines():
    if not l or l[0] == "#" or l.startswith(("CARD|title", "CARD|end")): continue
    r = l.split("|", 2); s.append("\n— " + r[2].replace("|", " · ") + " —\n" if r[0] == "CARD" else ({"narr": "", "max": "РЫБА: ", "zina": "БАБА ЗИНА: ", "prof": "ПРОФЕССОР: ", "fem": "АНЯ: ", "kid": "ТЁМА: ", "lust": "МИКРОБ: ", "komet": "ЛУНА: ", "col": "ТИРАННОЗАВР: "}[r[1]] + say(r[2])))
(O / "script.txt").write_text("\n".join(s) + "\n")
ch = ["0:00 Один год = 4,5 миллиарда лет"]
NAME = {"1": "Январь: планета из огня и рождение Луны", "2": "Март: кто здесь первый?", "3": "Июнь: ядовитый воздух", "4": "Июль — октябрь: скучный миллиард", "5": "Ноябрь: планета-снежок и пять глаз", "6": "1 декабря: рыба выходит погулять", "7": "11 декабря: самый страшный день", "8": "13–26 декабря: динозавры", "9": "26 декабря, 16:36: камень с неба", "10": "27 декабря: кит, который бегал", "11": "31 декабря: а где же люди?", "12": "Последняя минута года", "13": "Новая страница"}
for c in D["cards"]:
    if c["id"] in NAME: ch.append(f"{mm(c['s'])} {NAME[c['id']]}")
(O / "НАЗВАНИЕ_ХЕШТЕГИ_ОПИСАНИЕ.txt").write_text((Path(__file__).parent / "texts_template.txt").read_text().replace("@@CHAPTERS@@", "\n".join(ch))); print("\n".join(ch)); print(len(out), "субтитров")
