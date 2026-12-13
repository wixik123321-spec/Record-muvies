"""Субтитры .srt из config.py + build/timing.json готового ролика:  python3 make_srt.py ПАПКА [выход.srt]"""
import importlib.util
import json
import sys
from pathlib import Path


def ts(t):
    ms = int(round(t * 1000))
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


def main():
    d = Path(sys.argv[1])
    spec = importlib.util.spec_from_file_location("cfg", d / "config.py")
    c = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(c)
    segs = json.loads((d / "build" / "timing.json").read_text())["segments"]
    cues = []
    for s in segs:
        end = s["t0"] + s["n"] / 30
        if s["speed"] == 1:
            for a, b, txt in getattr(c, "SUBS", []):
                a, b = max(a, s["s0"]), min(b, s["s1"])
                if b > a:
                    cues.append((s["t0"] + a - s["s0"], min(end, s["t0"] + b - s["s0"]), txt))
        else:
            for k, txt in getattr(c, "REPLAY_SUBS", []):
                if k == s["k"]:
                    cues.append((s["t0"], end, txt))
    cues.sort()
    out = Path(sys.argv[2]) if len(sys.argv) > 2 else d / "subtitles_ru.srt"
    out.write_text("".join(f"{i}\n{ts(a)} --> {ts(b - 0.02)}\n{t}\n\n" for i, (a, b, t) in enumerate(cues, 1)),
                   encoding="utf-8")
    print(out, len(cues), "реплик")


if __name__ == "__main__":
    main()
