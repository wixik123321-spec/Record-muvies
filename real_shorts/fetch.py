"""python3 fetch.py PROJECT — вырезает нужные секунды из видео NASA (поиск по HTTP, без скачивания целиком) → src/cNN.mp4.
Источник в clips.json: ["nasa_id", "orig"] или {"file": "/путь/к/локальному/видео"}.
Исходники больше Full HD (4K) уменьшаются до ширины 1920."""
import json, subprocess, sys, urllib.parse
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
UA = "WhatIfLabBot/1.0 (educational video research)"


def url(nid, v):
    q = urllib.parse.quote(nid)
    return f"https://images-assets.nasa.gov/video/{q}/{q}~{v}.mp4"


def main(proj):
    proj = Path(proj); cfg = json.loads((proj / "clips.json").read_text(encoding="utf-8"))
    src = proj / "src"; src.mkdir(exist_ok=True)
    cl = cfg["clips"]; ends = [c["at"] for c in cl[1:]] + [cfg["end"]]

    def job(i):
        c = cl[i]; dur = ends[i] - c["at"] + 0.4
        out = src / f"c{i:02d}.mp4"
        sp = c.get("speed", 1.0)   # <1 — замедление (например, 0.85)
        key = f"{c['src']}|{c['t']}|{dur:.2f}|{sp}"
        meta = out.with_suffix(".key")
        if out.exists() and meta.exists() and meta.read_text() == key:
            return i, "cached"
        s = cfg["sources"][c["src"]]
        inp = ["-i", s["file"]] if isinstance(s, dict) else ["-user_agent", UA, "-i", url(*s)]
        r = subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(c["t"]), *inp,
                            "-t", f"{dur:.2f}", "-an", "-vf", ("" if sp == 1.0 else f"setpts=PTS/{sp},") + "fps=30,scale='min(1920,iw)':-2:flags=lanczos", "-c:v", "libx264", "-crf", "14", "-preset", "fast",
                            str(out)], capture_output=True, text=True, timeout=900)
        if r.returncode:
            return i, "ERR " + r.stderr[-300:]
        meta.write_text(key)
        return i, "ok"
    with ThreadPoolExecutor(6) as ex:
        for i, s in ex.map(job, range(len(cl))):
            print(i, cl[i]["note"], s, flush=True)


if __name__ == "__main__":
    main(sys.argv[1])
