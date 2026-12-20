"""python3 clipsheet.py PROJECT — лист: начало/середина/конец каждого клипа с рамкой кадра 4:3."""
import json, subprocess, sys
from pathlib import Path
from PIL import Image, ImageDraw
proj = Path(sys.argv[1]); cfg = json.loads((proj / "clips.json").read_text(encoding="utf-8"))
cl = cfg["clips"]; ends = [c["at"] for c in cl[1:]] + [cfg["end"]]
st = json.loads((proj / "style.json").read_text(encoding="utf-8")) if (proj / "style.json").exists() else {}
sw, sh = st.get("src_wh", (16, 9))
W, H = (320, 180) if sw * 9 >= sh * 16 else (round(320 * sw / sh), 320)
rows = []
for i, c in enumerate(cl):
    d = ends[i] - c["at"]; ims = []
    for f in (0.05, d / 2, d - 0.05):
        p = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{f:.2f}", "-i", str(proj / "src" / f"c{i:02d}.mp4"), "-frames:v", "1",
                            "-vf", f"scale={W}:{H}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
        im = Image.frombytes("RGB", (W, H), p) if len(p) == W * H * 3 else Image.new("RGB", (W, H))
        cw, ch = (H * 4 / 3 / c["z"], H / c["z"]) if W * 3 >= H * 4 else (W / c["z"], W * 3 / 4 / c["z"])
        x0 = min(max(c["cx"] * W - cw / 2, 0), W - cw); y0 = min(max(c["cy"] * H - ch / 2, 0), H - ch)
        ImageDraw.Draw(im).rectangle([x0, y0, x0 + cw - 1, y0 + ch - 1], outline=(255, 220, 0), width=2)
        ims.append(im)
    rows.append((i, c, ims))
cols = 2
S = Image.new("RGB", (cols * (3 * W + 10), ((len(rows) + 1) // cols) * (H + 16)), "white")
for k, (i, c, ims) in enumerate(rows):
    x, y = (k % cols) * (3 * W + 10), (k // cols) * (H + 16)
    ImageDraw.Draw(S).text((x + 2, y + 2), f"{i} @{c['at']} {c['src']} t={c['t']}", fill="black")
    for j, im in enumerate(ims):
        S.paste(im, (x + j * W, y + 16))
S.save(proj / "build" / "clipsheet.jpg", quality=80); print(proj / "build" / "clipsheet.jpg")
