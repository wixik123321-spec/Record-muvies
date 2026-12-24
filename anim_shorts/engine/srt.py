"""python3 engine/srt.py ПАПКА OUTDIR → субтитры_ru.srt из build/data.json; у героев (не narr/fem) в начале реплики — имя."""
import json, sys
from pathlib import Path
R = Path(__file__).resolve().parent.parent; D = json.loads((R / sys.argv[1] / "build/data.json").read_text())
WHO = {"col": "Полковник: ", "kid": "Ребёнок: ", "max": "Солдат: ", "komet": "Комета: "} | (json.loads(sys.argv[3]) if len(sys.argv) > 3 else {})  # третий аргумент — свои имена, JSON
ts = lambda t: f"{int(t // 3600):02d}:{int(t // 60 % 60):02d}:{int(t % 60):02d},{int(round(t % 1 * 1000)) % 1000:03d}"
out, cur, last, first = [], [], None, True
def flush():
    if cur: out.append([cur[0]["s"], cur[-1]["e"] + .12, (WHO.get(cur[0]["who"], "") if first else "") + " ".join(w["w"] for w in cur)]); cur.clear()
for w in D["cap"]:
    n = len(" ".join(c["w"] for c in cur))
    if w["line"] != last: flush(); first, last = True, w["line"]
    elif n + len(w["w"]) > 46 or cur and cur[-1]["w"][-1] in ".!?…" and n > 16: flush(); first = False
    cur.append(w)
flush()
for a, b in zip(out, out[1:]): a[1] = min(a[1], b[0] - .02)
(Path(sys.argv[2]) / "субтитры_ru.srt").write_text("\n".join(f"{i + 1}\n{ts(a)} --> {ts(b)}\n{t.replace('*', '')}\n" for i, (a, b, t) in enumerate(out))); print(len(out), "субтитров")
