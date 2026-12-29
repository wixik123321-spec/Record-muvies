"""python3 finish_texts.py OUTDIR → субтитры .srt, script.txt, главы и НАЗВАНИЕ_ХЕШТЕГИ_ОПИСАНИЕ.txt из texts_template.txt"""
import json, re, sys
from pathlib import Path
P = Path(__file__).resolve().parent; O = Path(sys.argv[1]); D = json.loads((P / "build/data.json").read_text())
WHO = {"narr": "", "max": "Джо: ", "bern": "Бернард: ", "lust": "Джордж Лорер: ", "zina": "Баба Зина: ", "prof": "Профессор: ", "fem": "Аня: ", "kid": "Тёма: ", "komet": "Касса: "}
ts = lambda t: f"{int(t // 3600):02d}:{int(t // 60 % 60):02d}:{int(t % 60):02d},{int(round(t % 1 * 1000)) % 1000:03d}"; mm = lambda t: f"{int(t // 60)}:{int(t % 60):02d}"
out, cur = [], []
def flush():
    if cur: out.append([cur[0]["s"], cur[-1]["e"] + .12, (WHO[cur[0]["who"]] if first else "") + " ".join(w["w"] for w in cur)]); cur.clear()
first, last = True, None
for w in D["cap"]:
    if w["line"] != last: flush(); first, last = True, w["line"]
    elif len(" ".join(c["w"] for c in cur)) + len(w["w"]) > 62 or cur and cur[-1]["w"][-1] in ".!?…" and len(" ".join(c["w"] for c in cur)) > 18: flush(); first = False
    cur.append(w)
flush()
for a, b in zip(out, out[1:]): a[1] = min(a[1], b[0] - .02)
(O / "субтитры_ru.srt").write_text("\n".join(f"{i + 1}\n{ts(a)} --> {ts(b)}\n{t.replace('*', '')}\n" for i, (a, b, t) in enumerate(out)))
say = lambda s: re.sub(r"\{([^|}]*)\|([^}]*)\}", r"\1", s).replace("*", "").replace("\u0301", ""); s = ["ТЕКСТ ЛОНГА «КАК ПРИДУМАЛИ ШТРИХКОД»", ""]
for l in (P / "lines.txt").read_text().splitlines():
    if not l or l[0] == "#" or l.startswith(("CARD|title", "CARD|end")): continue
    r = l.split("|", 2); s.append("\n— " + r[2].replace("|", " · ") + " —\n" if r[0] == "CARD" else (WHO[r[1]].upper() + say(r[2])))
(O / "script.txt").write_text("\n".join(s) + "\n")
ch = ["0:00 Самый знакомый звук в мире"]
NAME = {"1": "Подслушанный разговор", "2": "Четыре линии на песке", "3": "Лампа, которая жгла бумагу", "4": "Полосатые вагоны", "5": "Круг против полосок", "6": "Как читать штрихкод: фокус со сторожем", "7": "Первый «пик» в истории", "8": "«Это провал!»", "9": "Откуда взялся QR-код", "10": "Что смыла волна"}
for c in D["cards"]:
    if c["id"] in NAME: ch.append(f"{mm(c['s'])} {NAME[c['id']]}")
(O / "НАЗВАНИЕ_ХЕШТЕГИ_ОПИСАНИЕ.txt").write_text((P / "texts_template.txt").read_text().replace("@@CHAPTERS@@", "\n".join(ch))); print("\n".join(ch)); print(len(out), "субтитров")
