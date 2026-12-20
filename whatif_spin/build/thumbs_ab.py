"""Варианты превью для A/B-теста YouTube («Тест и сравнение», до 3 превью): A — основное, B — ветер, C — полгода ночь."""
import importlib.util, os, shutil, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
os.environ["WHATIF_ROOT"] = str(ROOT)
spec = importlib.util.spec_from_file_location("docs", ROOT.parent / "whatif_ai_jobs" / "docs.py")
docs = importlib.util.module_from_spec(spec)
spec.loader.exec_module(docs)
BASE = dict(docs.THUMB)
VARIANTS = {
    "B": ("tornado_0.jpg", {
        "top": "ЕСЛИ ЗЕМЛЯ ОСТАНОВИТСЯ", "line1": ("ВЕТЕР", 150, (255, 255, 255)),
        "line2": ("1670 КМ/Ч", 116, (255, 150, 40)), "bottom": "Быстрее звука: сдует всё",
        "tone": (1.0, 0.98, 1.02), "grad": ((14, 10, 26), (30, 10, 14)), "spots": ((255, 120, 40), (255, 60, 60)),
        "mascot": {**BASE["mascot"], "emotion": "scared", "pose": "hands_up", "glow": (255, 150, 80)}}),
    "C": ("night_europe_0.jpg", {
        "top": "ЕСЛИ ЗЕМЛЯ ОСТАНОВИТСЯ", "line1": ("ПОЛГОДА", 140, (255, 214, 40)),
        "line2": ("НОЧЬ", 150, (110, 200, 255)), "bottom": "А потом полгода день без заката",
        "tone": (1.0, 1.0, 1.08), "grad": ((6, 8, 26), (14, 6, 30)), "spots": ((60, 140, 255), (255, 190, 60)),
        "mascot": {**BASE["mascot"], "emotion": "surprised", "pose": "point", "glow": (255, 214, 120)}}),
}
for name, (img, th) in VARIANTS.items():
    docs.THUMB.clear(); docs.THUMB.update(th)
    docs.thumbnail(str(ROOT / "assets" / "images" / img))
    shutil.move(ROOT / "thumbnail.png", ROOT / f"thumbnail_{name}.png")
docs.THUMB.clear(); docs.THUMB.update(BASE)
docs.thumbnail(str(ROOT / "assets" / "images" / "epic_earth_0.jpg"))
shutil.copy(ROOT / "thumbnail.png", ROOT / "thumbnail_A.png")
print("готово: thumbnail_A/B/C.png")
