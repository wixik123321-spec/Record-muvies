"""python3 sheet.py НОМЕР… → build/sh_N.jpg: по два кадра на реплику из готовых кусков рендера (.45 и .92 длины) + карточки"""
import json, subprocess, sys
from pathlib import Path
B = Path(__file__).resolve().parent / "build"; D = json.loads((B / "data.json").read_text())
T = sorted([(q["s"] + (q["e"] - q["s"]) * k, i) for i, q in D["items"].items() for k in (.45, .92)] + [(c["s"] + (c["e"] - c["s"]) * .55, "c" + c["id"]) for c in D["cards"]])
for n in map(int, sys.argv[1:]):
    f = [round(t * 30) - n * 900 for t, _ in T if n * 900 <= round(t * 30) < n * 900 + 900]; names = [i for t, i in T if n * 900 <= round(t * 30) < n * 900 + 900]
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(B / f"parts/p{n}.mp4"), "-vf", "select='" + "+".join(f"eq(n,{a})" for a in f) + "',scale=480:270,tile=5x" + str(-(-len(f) // 5)), "-fps_mode", "vfr", "-frames:v", "1", str(B / f"sh_{n}.jpg")], check=True); print(n, " ".join(names))
