"""Тайминг ролика-знакомства: intro, 5 сегментов (вход, реплика, пауза), финал → build/timeline.json"""
import json
from pathlib import Path
P = Path(__file__).resolve().parent
L = json.loads((P / "build/cast.json").read_text())
WHO = ["tema", "anya", "prof", "zina", "kolbik"]
t, segs = 1.5, []
for who, ln in zip(WHO, L):
    ta = t + .95; te = ta + ln["dur"]; t1 = te + .55
    segs.append({"id": ln["id"], "who": who, "t0": round(t, 3), "ta": round(ta, 3), "te": round(te, 3), "t1": round(t1, 3)}); t = t1
out = {"segs": segs, "final": round(t, 3), "dur": round(t + 3.4, 3), "lines": L}
(P / "build/timeline.json").write_text(json.dumps(out, ensure_ascii=False))
print("dur", out["dur"]); [print(s) for s in segs]
