"""Собрать папку доставки deliveries/2026-12-09/2_LONG_god_v_kosmose + zip."""
import json, re, shutil, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import project_meta as M
OUT = ROOT.parent / "deliveries" / "2026-12-09" / "2_LONG_god_v_kosmose"
OUT.mkdir(parents=True, exist_ok=True)
shutil.copy(ROOT / "output" / "video_1080p.mp4", OUT / "video_1080p.mp4")
shutil.copy(ROOT / "thumbnail.png", OUT / "thumbnail_1280x720.png")
shutil.copy(ROOT / "subtitles.srt", OUT / "subtitles_ru.srt")
shutil.copy(ROOT / "sources.md", OUT / "sources.md")
shutil.copy(ROOT / "script_voiceover.txt", OUT / "script.txt")
yt = (ROOT / "youtube.md").read_text(encoding="utf-8")
desc = (ROOT / "youtube_description.txt").read_text(encoding="utf-8")
pinned = re.search(r"## Закреплённый комментарий.*?```\n(.*?)```", yt, re.S).group(1).strip()
dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                            str(OUT / "video_1080p.mp4")], capture_output=True, text=True).stdout)
def ts(t):
    t = int(round(t)); return f"{t // 60}:{t % 60:02d}"
txt = ["НАЗВАНИЕ (выбери одно, ≤ 60 символов)"]
txt += [f"{i}. {t}" for i, t in enumerate(M.TITLES, 1)]
txt += ["", f"Рекомендую: {M.TITLES[0]}", "(реальная история + «Что если» + неожиданная цифра — такой формат лучше всего цепляет)", "",
        "ОПИСАНИЕ (копировать целиком, таймкоды станут главами)", desc, "",
        "ТЕГИ (поле «Теги» в YouTube Studio)", ", ".join(M.TAGS), "",
        "ХЕШТЕГИ (уже в конце описания)", M.HASHTAGS, "",
        "КОНЕЧНАЯ ЗАСТАВКА",
        f"Последние ~16 с ({ts(dur - 16)}–{ts(dur)}): слева рамка «Смотри дальше», справа «Лучшее на канале», по центру "
        "кнопка подписки — поставьте туда элементы YouTube. Кот Шрёди в это время сидит в космическом шлеме в левом нижнем углу — элементы его не закрывают.",
        "Совет: в рамку «Смотри дальше» поставь «Что если не есть?» или «Что если не спать 11 дней?» — тоже про то, на что способно тело, с тем же ведущим.", "",
        "ПЕРСОНАЖ",
        "Шрёди — кот-учёный в коробке, ведущий ролика: весь ролик в левом нижнем углу, говорит голосом озвучки, "
        "весь выпуск в прозрачном космическом шлеме (в финале признаётся, что у него чешется нос). Тот же ведущий, что в роликах про сон, мытьё и голод, — "
        "постоянный ведущий канала.", "",
        "ФАЙЛЫ",
        f"video_1080p.mp4 — 1920×1080, 30 fps, H.264 + AAC, {ts(dur)}, −16 LUFS",
        "thumbnail_1280x720.png — превью",
        "subtitles_ru.srt — русские субтитры (YouTube Studio → Субтитры → Русский)",
        "ЗАКРЕПЛЁННЫЙ_КОММЕНТАРИЙ.txt — источники и ссылки, опубликовать и закрепить под видео",
        "sources.md — проверка фактов и лицензии фото",
        "script.txt — текст озвучки", ""]
(OUT / "НАЗВАНИЕ_ОПИСАНИЕ_ТЕГИ.txt").write_text("\n".join(txt), encoding="utf-8")
(OUT / "ЗАКРЕПЛЁННЫЙ_КОММЕНТАРИЙ.txt").write_text(pinned + "\n", encoding="utf-8")
z = OUT.parent / (OUT.name + ".zip")
z.unlink(missing_ok=True)
subprocess.run(["zip", "-qr", z.name, OUT.name], cwd=OUT.parent, check=True)
print("готово:", OUT, f"{dur:.1f} с", z.stat().st_size // 1024 // 1024, "МБ zip")
