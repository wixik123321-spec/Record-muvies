"""python3 finish_texts.py OUTDIR → субтитры_ru.srt и script.txt"""
import json, re, sys
from pathlib import Path
P = Path(__file__).resolve().parent; O = Path(sys.argv[1]); D = json.loads((P / "build/data.json").read_text())
ts = lambda t: f"{int(t // 3600):02d}:{int(t // 60 % 60):02d}:{int(t % 60):02d},{int(round(t % 1 * 1000)) % 1000:03d}"
out, cur, last = [], [], None
def flush():
    if cur: out.append([cur[0]["s"], cur[-1]["e"] + .12, " ".join(w["w"] for w in cur)]); cur.clear()
for w in D["cap"]:
    n = len(" ".join(c["w"] for c in cur))
    if w["line"] != last: flush(); last = w["line"]
    elif n + len(w["w"]) > 40 or cur and cur[-1]["w"][-1] in ".!?" and n > 14: flush()
    cur.append(w)
flush()
for a, b in zip(out, out[1:]): a[1] = min(a[1], b[0] - .02)
(O / "субтитры_ru.srt").write_text("\n".join(f"{i + 1}\n{ts(a)} --> {ts(b)}\n{t}\n" for i, (a, b, t) in enumerate(out)))
s = ["ТЕКСТ ШОРТА «КАК РАБОТАЕТ NFC-ЧИП И КТО ЕГО ПРИДУМАЛ?»", "Читает один голос за кадром.", ""]
for l in (P / "lines.txt").read_text().splitlines():
    if l and l[0] != "#": s.append(re.sub(r"\{([^|}]*)\|[^}]*\}", r"\1", l.split("|", 2)[2]).replace("*", ""))
(O / "script.txt").write_text("\n".join(s) + "\n"); print(len(out), "субтитров")
