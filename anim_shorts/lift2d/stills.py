"""python3 stills.py OUT [cols] id[@доля] … — кадры внутри реплик (доля 0..1 от длины, по умолчанию .5; >1 — секунды после конца) одним листом."""
import json, os, subprocess, sys, shutil
D = json.load(open("build/data.json")); out = sys.argv[1]; cols = sys.argv[2]; T = []
C = {c["id"]: c for c in D["cards"]}
for a in sys.argv[3:]:
    i, _, f = a.partition("@"); f = float(f or .5); r = D["items"].get(i) or C[i[1:]]; s, e = r["s"], r["e"]
    T.append(round(s + (e - s) * f if f <= 1 else e + f - 1, 2))
shutil.rmtree(f"build/{out}", ignore_errors=True)
env = dict(os.environ, STILLS=",".join(map(str, T)), NODE_PATH=subprocess.run(["npm", "root", "-g"], capture_output=True, text=True).stdout.strip())
r = subprocess.run(["node", "../engine/render16.js", "scene.html", "build/data.json", f"build/{out}"], env=env, capture_output=True, text=True, timeout=115)
print("\n".join(sorted({l for l in (r.stderr + r.stdout).splitlines() if "rror" in l or "ERR" in l or "[page]" in l})[:8]))
subprocess.run(["montage", *[f"build/{out}/t{t:.2f}.jpg" for t in T], "-tile", f"{cols}x", "-geometry", "640x360+4+4", f"build/{out}.jpg"])
