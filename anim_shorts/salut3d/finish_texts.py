"""python3 finish_texts.py OUTDIR → субтитры_ru.srt и script.txt"""
import json, re, sys
from pathlib import Path
P = Path(__file__).resolve().parent; O = Path(sys.argv[1]); D = json.loads((P / "build/data.json").read_text()); WHO = {"fem": "", "prof": "Алхимик: ", "lust": "Мастер: ", "zina": "Баба Зина: "}
ts = lambda t: f"{int(t // 3600):02d}:{int(t // 60 % 60):02d}:{int(t % 60):02d},{int(round(t % 1 * 1000)) % 1000:03d}"
out, cur, first, last = [], [], True, None
def flush():
    if cur: out.append([cur[0]["s"], cur[-1]["e"] + .12, (WHO[cur[0]["who"]] if first else "") + " ".join(w["w"] for w in cur)]); cur.clear()
for w in D["cap"]:
    if w["line"] != last: flush(); first, last = True, w["line"]
    elif len(" ".join(c["w"] for c in cur)) + len(w["w"]) > 40 or cur and cur[-1]["w"][-1] in ".!?…" and len(" ".join(c["w"] for c in cur)) > 14: flush(); first = False
    cur.append(w)
flush()
for a, b in zip(out, out[1:]): a[1] = min(a[1], b[0] - .02)
(O / "субтитры_ru.srt").write_text("\n".join(f"{i + 1}\n{ts(a)} --> {ts(b)}\n{t.replace('*', '')}\n" for i, (a, b, t) in enumerate(out)))
s = ["ТЕКСТ ШОРТА «САЛЮТ» (рассказывает Искорка)", ""]
for l in (P / "lines.txt").read_text().splitlines():
    if l and l[0] != "#": r = l.split("|", 2); s.append(WHO[r[1]].upper() + re.sub(r"\{([^|}]*)\|[^}]*\}", r"\1", r[2]).replace("*", ""))
(O / "script.txt").write_text("\n".join(s) + "\n"); print(len(out), "субтитров")
