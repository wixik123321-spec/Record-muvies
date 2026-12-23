"""python3 mkjob.py id=seed,seed … — дописывает дубли в engine/build/job.json. Без аргументов: первый дубль (seed 7) каждой фразы обоих роликов."""
import json, re, sys
from pathlib import Path
R = Path(__file__).resolve().parent.parent; sys.path.insert(0, str(R.parent / "real_shorts"))
from voice import parse  # noqa: E402
VD = json.loads((R / "voices/voice_designs.json").read_text())
V = {"narr": {"ref": str(R / "double2d/build/ref.wav"), "text": json.loads((R / "double2d/script.json").read_text())["ref_text"]},
     "max": {"ref": str(R / "castle3d/build/ref.wav"), "text": VD["text"]},
     "zina": {"ref": str(R / "tesla3d/build/refs/zina.wav"), "text": json.loads((R / "tesla3d/build/refs/texts.json").read_text())["zina"]}}
L = [(i["id"], "narr", i["text"], "quiet2d") for i in json.loads((R / "quiet2d/script.json").read_text())["items"]]
for l in (R / "jobs2d/lines.txt").read_text().splitlines():
    r = l.split("|", 2)
    if l and l[0] != "#" and r[0] != "CARD": L.append((r[0], r[1], r[2], "jobs2d"))
F = R / "engine/build/job.json"; F.parent.mkdir(exist_ok=True); job = json.loads(F.read_text()) if F.exists() else {"items": []}
job.update({"dtype": "bfloat16", "threads": 4, "max_new_tokens": 420, "voices": V}); want = dict(a.split("=") for a in sys.argv[1:]); have = {i["out"] for i in job["items"]}
for id_, who, text, d in L:
    if want and id_ not in want: continue
    (R / d / "build/takes").mkdir(parents=True, exist_ok=True); sp = parse(text)[0].replace("«", "").replace("»", "").replace("…", "...")
    for s in (want.get(id_, "7")).split(","):
        o = str(R / d / f"build/takes/{id_}_{s}.wav")
        if o not in have: job["items"].append({"who": who, "text": sp, "out": o, "seed": int(s)})
F.write_text(json.dumps(job, ensure_ascii=False, indent=1)); print(len(job["items"]), "дублей")
