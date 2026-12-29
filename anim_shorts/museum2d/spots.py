"""python3 spots.py → по два кадра на каждую реплику и карточку: списки для stills.py (чтобы ничего не пропустить на проверке)"""
import json; D = json.load(open("build/data.json")); L = []
for i, q in D["items"].items():
    n = 3 if q["e"] - q["s"] > 9 else 2 if q["e"] - q["s"] > 3 else 1; L += [f"{i}@{(k + .62) / n:.2f}" for k in range(n)]
    if i in ("c18", "c2a", "c39", "c47", "c5a", "c67", "c77", "c87", "c9a"): L.append(f"{i}@1.9")
L += [f"C{c['id']}@.6" for c in D["cards"]]
for k in range(0, len(L), 28): print(" ".join(L[k:k + 28]))
