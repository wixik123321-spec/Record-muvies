"""python3 kid_durs.py PROJECT — обрезает тишину в build/kids/*_raw.wav → build/kids/<id>.wav (48 кГц) и пишет их длину
в "dur" соответствующих реплик-«цитат» в script.json (тогда voice_clone.py build оставит под них место)."""
import json, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, "/home/user/Record-muvies/real_shorts")
from voice import _read_wav, _write_wav, _resample, SR  # noqa: E402
from voice_clone import trim  # noqa: E402

proj = Path(sys.argv[1]); cfg = json.loads((proj / "script.json").read_text(encoding="utf-8"))
for it in cfg["items"]:
    if it.get("kind") != "quote":
        continue
    raw = (proj / it["src"]).with_name(f"{it['id']}_raw.wav")
    x, sr = _read_wav(raw); x = trim(_resample(x, sr, SR), .01)
    x = x / (np.abs(x).max() + 1e-9) * .9
    _write_wav(proj / it["src"], x.astype(np.float32)); it["dur"] = round(len(x) / SR, 3)
    print(it["id"], it["dur"], "s")
(proj / "script.json").write_text(json.dumps(cfg, ensure_ascii=False, indent=1), encoding="utf-8")
