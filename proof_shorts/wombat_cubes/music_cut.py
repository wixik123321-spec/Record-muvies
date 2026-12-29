"""Вырезать из готового трека фрагмент по долям (бит-трекинг по онсетам) → src/music.wav + music.json.

python3 music_cut.py SRC BEATS.npy FIRST LAST --cuts 0,8,12,16,20,28
  SRC       — исходная запись (src/cand/…)
  BEATS.npy — времена долей в исходнике, с (темп у Грига плавно растёт, поэтому доли — не сетка, а трекинг)
  FIRST/LAST — номера долей начала и конца фрагмента
  --cuts    — склейки фото: номера долей от начала фрагмента (последняя = LAST − FIRST)
Темп не трогаем (запись звучит как есть); склейки и «вздрагивания» кадра make_story.py ставит на кадры долей.
Края — короткие фейды, чтобы петля шортса не щёлкала.
"""
import argparse
import json
import subprocess
from pathlib import Path

import numpy as np

D = Path(__file__).resolve().parent
FPS = 30
ap = argparse.ArgumentParser()
ap.add_argument("src")
ap.add_argument("beats")
ap.add_argument("first", type=int)
ap.add_argument("last", type=int)
ap.add_argument("--cuts", required=True)
a = ap.parse_args()

b = np.load(a.beats)
t0 = float(b[a.first])
frames = round((b[a.last] - t0) * FPS)
dur = frames / FPS
af = (f"atrim=start={t0 - 0.012:.3f}:duration={dur:.4f},asetpts=PTS-STARTPTS,"
      f"afade=t=in:d=0.012,afade=t=out:st={dur - 0.12:.4f}:d=0.12")
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", a.src, "-af", af, "-ar", "48000", "-ac", "2",
                str(D / "src" / "music.wav")], check=True)
beat_frames = [round((x - t0) * FPS) for x in b[a.first:a.last + 1]]
cuts = [int(x) for x in a.cuts.split(",")]
assert cuts[0] == 0 and cuts[-1] == a.last - a.first
meta = {"src": Path(a.src).name, "start": round(t0, 3), "bpm_from": round(60 / (b[a.first + 1] - b[a.first]), 1),
        "bpm_to": round(60 / (b[a.last] - b[a.last - 1]), 1), "frames": frames, "seconds": round(dur, 3),
        "beat_frames": beat_frames, "cuts": cuts, "cut_frames": [beat_frames[c] for c in cuts]}
(D / "music.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1) + "\n")
print(meta)
