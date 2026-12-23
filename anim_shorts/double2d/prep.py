"""python3 prep.py → build/data.json: тайминги слов из build/words.json + пунктуация сценария (тире прикрепляется к предыдущему слову)."""
import json, re, sys
from pathlib import Path
P = Path(__file__).resolve().parent; sys.path.insert(0, str(P.parent.parent / "real_shorts"))
from voice import parse  # noqa: E402
items = json.loads((P / "script.json").read_text())["items"]; wj = json.loads((P / "build/words.json").read_text()); out, cap = {}, []
for i, it in enumerate(items):
    ws = [w for w in wj["words"] if w["sent"] == i]; k = 0
    for tk in parse(it["text"])[1]:
        if not re.search(r"[\wЁё]", tk["disp"]): cap[-1]["w"] += " " + tk["disp"]; continue
        w = ws[k]; k += 1; cap.append({"w": w["w"], "s": w["s"], "e": w["e"], "who": "narr", "hl": w["hl"], "line": it["id"]})
    assert k == len(ws), it["id"]; out[it["id"]] = {"s": ws[0]["s"], "e": ws[-1]["e"], "who": "narr"}
    print(f"{it['id']} {ws[0]['s']:6.2f}–{ws[-1]['e']:6.2f} {' '.join(c['w'] for c in cap if c['line'] == it['id'])}")
(P / "build/data.json").write_text(json.dumps({"items": out, "lines": {}, "cap": cap, "dur": round(wj["dur"] + 1.0, 3)}, ensure_ascii=False)); print("dur", round(wj["dur"] + 1.0, 3))
