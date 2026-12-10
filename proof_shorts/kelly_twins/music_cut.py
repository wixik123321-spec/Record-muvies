"""Вырезать из готового трека фрагмент ровно на 6 тактов монтажа и записать src/music.wav + music.json.

python3 music_cut.py SRC START_S SRC_BPM [--bars 6] [--meter 3]
  SRC      — исходная запись (src/cand/…)
  START_S  — начало фрагмента в исходнике, с (на сильную долю)
  SRC_BPM  — темп исходника (доли в минуту), измеренный по онсетам
  --meter  — долей в такте: 4 (по умолчанию) или 3 для вальса
Темп чуть подгоняется (atempo ≈ 1), чтобы 6 тактов легли ровно на целое число кадров: склейки фото и «вздрагивания»
make_story.py попадают в доли музыки. Края — короткие фейды, чтобы петля шортса не щёлкала.
"""
import argparse
import json
import subprocess
from pathlib import Path

D = Path(__file__).resolve().parent
FPS = 30

ap = argparse.ArgumentParser()
ap.add_argument("src")
ap.add_argument("start", type=float)
ap.add_argument("bpm", type=float)
ap.add_argument("--bars", type=int, default=6)
ap.add_argument("--meter", type=int, default=4)
ap.add_argument("--cuts", default="", help="такты склеек через запятую, напр. 0,4,8,10,12,16 (последний = --bars)")
a = ap.parse_args()

frames = round(a.bars * a.meter * 60 * FPS / a.bpm)  # длина монтажа в кадрах
bpm = a.bars * a.meter * 60 * FPS / frames                    # темп после подгонки
tempo = bpm / a.bpm                                  # atempo: >1 — чуть быстрее исходника
dur = frames / FPS
src_dur = dur * tempo
af = (f"atrim=start={a.start:.3f}:duration={src_dur + 0.05:.3f},asetpts=PTS-STARTPTS,atempo={tempo:.5f},"
      f"atrim=duration={dur:.4f},afade=t=in:d=0.02,afade=t=out:st={dur - 0.15:.4f}:d=0.15")
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", a.src, "-af", af, "-ar", "48000", "-ac", "2",
                str(D / "src" / "music.wav")], check=True)
meta = {"src": Path(a.src).name, "start": a.start, "src_bpm": a.bpm, "atempo": round(tempo, 5),
        "bpm": bpm, "meter": a.meter, "bar_frames": frames / a.bars, "frames": frames, "seconds": round(dur, 3)}
if a.cuts:
    meta["cuts"] = [int(x) for x in a.cuts.split(",")]
    assert meta["cuts"][-1] == a.bars
(D / "music.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1) + "\n")
print(meta)
