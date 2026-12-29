"""build/photos/*.jpg → photos.js (data: URI, чтобы WebGL/канвас не считали картинки «чужими»). python3 -I mkphotos.py"""
import base64, io, json, subprocess, sys
from pathlib import Path
P = Path(__file__).resolve().parent
MAP = {"edison": "Thomas_Edison2.jpg", "edison_phono": "Edison_and_phonograph_edit1.jpg", "tesla": "Tesla_circa_1890.jpeg", "lodygin": "Lodygin.jpg",
       "westing": "George_Westinghouse.jpg", "colorado": "Tesla_colorado_adjusted.jpg", "menlo": "Edison's_Menlo_Park_Lab.jpg",
       "niagara": "Westinghouse_Generators_at_Niagara_Falls.jpg", "blizzard": "Blizzard_1888_01.jpg", "jumbo": "Edisons_Jumbo_dynamo_in_Pearl_Street_NYC.jpg",
       "tower": "Tesla_Broadcast_Tower_1904.jpeg", "boat": "Tesla_boat1.jpg", "swan": "A_Portrait_of_Joseph_Swan_(9672405418).jpg"}
out = {}
for k, f in MAP.items():
    src = P / "build/photos" / f
    if not src.exists():
        print("нет", f); continue
    jpg = subprocess.run(["ffmpeg", "-v", "error", "-i", str(src), "-vf", "scale='min(1024,iw)':-2", "-q:v", "3", "-f", "image2", "-c:v", "mjpeg", "-"], capture_output=True, check=True).stdout
    out[k] = "data:image/jpeg;base64," + base64.b64encode(jpg).decode()
    print(k, len(jpg) // 1024, "KB")
(P / "photos.js").write_text("const PH = " + json.dumps(out) + ";\n", encoding="utf-8")
