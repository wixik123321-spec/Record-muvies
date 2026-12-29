"""python3 engine/uk2ru.py ПАПКА: script_uk.txt → lines.txt. Кожне слово: {показане українською|вимова російськими літерами}, бо у голосової моделі немає української."""
import re, sys
from pathlib import Path
P = Path(__file__).resolve().parent.parent / sys.argv[1]
EX = {l.split("=")[0].strip(): l.split("=")[1].strip() for l in (P / "vymova.txt").read_text().splitlines() if "=" in l} if (P / "vymova.txt").exists() else {}
VOW = "аеиіоуяюєї"
def say(w):
    k = w.lower()
    if k in EX: return EX[k]
    s = k.replace("’", "'")
    s = re.sub(r"ться\b", "цця", s); s = s.replace("ьо", "ё").replace("йо", "йо").replace("щ", "шч").replace("'ї", "ъйи").replace("ї", "йи").replace("'", "ъ")
    s = s.replace("и", "ы").replace("і", "и").replace("е", "э").replace("ґ", "г")
    return re.sub("є", "е", s)
out = []
for l in (P / "script_uk.txt").read_text().splitlines():
    if not l or l[0] == "#": out.append(l); continue
    i, who, t = l.split("|", 2); t = re.sub(r"\{([^|}]*)\|([^}]*)\}", lambda m: "{" + m[1] + "|" + m[2].replace(" ", "\x01") + "}", t); r = []
    for w in t.split():
        if "{" in w: r.append(w); continue
        m = re.match(r"([*«]*)([\w’'-]+)(.*)", w); a, b, c = m.groups() if m else (w, "", ""); r.append(a + (b if not b or say(b) == b.lower() and b == b.lower() else "{" + b + "|" + (say(b).capitalize() if b[0].isupper() else say(b)) + "}") + c)
    out.append(f"{i}|{who}|{' '.join(r)}".replace("\x01", " "))
(P / "lines.txt").write_text("\n".join(out) + "\n"); print("\n".join(out))
