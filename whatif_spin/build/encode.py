"""Два файла для телефона из final_video.mp4 (CRF 16): двухпроходный x264 под заданный размер.
HQ ≈ 178 МБ (preset slow, AAC 192k) и lite ≈ 98 МБ (preset medium, AAC 128k)."""
import subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
src, out = ROOT / "final_video.mp4", ROOT / "output"
out.mkdir(exist_ok=True)
dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(src)],
                           capture_output=True, text=True).stdout)
for name, mb, preset, abr in (("video_1080p_HQ.mp4", 178, "slow", 192), ("video_1080p_lite.mp4", 98, "medium", 128)):
    vk = int((mb * 1e6 * 8 * 0.985) / dur / 1000 - abr)
    log = str(ROOT / "build" / f"x264_{preset}")
    base = ["ffmpeg", "-y", "-v", "error", "-i", str(src), "-c:v", "libx264", "-preset", preset, "-b:v", f"{vk}k",
            "-maxrate", f"{int(vk * 2.2)}k", "-bufsize", f"{int(vk * 4)}k", "-pix_fmt", "yuv420p", "-profile:v", "high",
            "-g", "60", "-passlogfile", log]
    subprocess.run(base + ["-pass", "1", "-an", "-f", "mp4", "/dev/null"], check=True)
    subprocess.run(base + ["-pass", "2", "-c:a", "aac", "-b:a", f"{abr}k", "-ar", "48000", "-movflags", "+faststart",
                           str(out / name)], check=True)
    size = (out / name).stat().st_size
    print(f"{name}: {size / 1e6:.1f} МБ ({size / 2**20:.1f} МиБ), видео {vk} кбит/с, {dur:.1f} с", flush=True)
