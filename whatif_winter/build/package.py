"""Собрать папку доставки deliveries/2026-12-13/2_LONG_pochemu_prazdniki_zimoy + zip (без видео — оно отдельными файлами)."""
import json, re, shutil, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import project_meta as M
OUT = ROOT.parent / "deliveries" / "2026-12-13" / "2_LONG_pochemu_prazdniki_zimoy"
OUT.mkdir(parents=True, exist_ok=True)
for v in ("video_1080p_HQ.mp4", "video_1080p_lite.mp4"):
    shutil.copy(ROOT / "output" / v, OUT / v)
shutil.copy(ROOT / "thumbnail.png", OUT / "thumbnail_1280x720.png")
shutil.copy(ROOT / "subtitles.srt", OUT / "subtitles_ru.srt")
shutil.copy(ROOT / "sources.md", OUT / "sources.md")
shutil.copy(ROOT / "script_voiceover.txt", OUT / "script.txt")
yt = (ROOT / "youtube.md").read_text(encoding="utf-8")
desc = (ROOT / "youtube_description.txt").read_text(encoding="utf-8")
pinned = re.search(r"## Закреплённый комментарий.*?```\n(.*?)```", yt, re.S).group(1).strip()
dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                            str(OUT / "video_1080p_HQ.mp4")], capture_output=True, text=True).stdout)
def ts(t):
    t = int(round(t)); return f"{t // 60}:{t % 60:02d}"
txt = ["НАЗВАНИЕ (выбери одно, ≤ 60 символов)"]
txt += [f"{i}. {t}" for i, t in enumerate(M.TITLES, 1)]
txt += ["", f"Рекомендую: {M.TITLES[0]}", "(вопрос, который задаёт себе каждый в декабре: простой, понятный и без кликбейта; второй вариант — если хочется конкретики про даты)", "",
        "ОПИСАНИЕ (копировать целиком, таймкоды станут главами)", desc, "",
        "ТЕГИ (поле «Теги» в YouTube Studio)", ", ".join(M.TAGS), "",
        "ХЕШТЕГИ (уже в конце описания)", M.HASHTAGS, "",
        "КОНЕЧНАЯ ЗАСТАВКА",
        f"Последние ~16 с ({ts(dur - 16)}–{ts(dur)}): слева рамка «Смотри дальше», справа «Лучшее на канале», по центру "
        "кнопка подписки — поставьте туда элементы YouTube. Кот Шрёди в это время сидит в новогоднем колпаке в левом нижнем углу — элементы его не закрывают.",
        "Совет: в рамку «Смотри дальше» поставь «Что если Дед Мороз развезёт подарки всем детям Земли?» — это пара к этому ролику. "
        "Шортсы «Последний на Луне оставил инициалы дочери» и «Кусочек первого самолёта долетел до Марса» можно связать с любым из двух новогодних лонгов. "
        "Лучше выложить 16–20 декабря: до солнцестояния (21 декабря) и Рождества запросы про праздники на пике.", "",
        "ПЕРСОНАЖ",
        "Шрёди — кот-учёный в коробке, ведущий ролика: весь ролик в левом нижнем углу, говорит голосом озвучки, "
        "весь выпуск в новогоднем колпаке. Тот же ведущий, что в роликах про космос, океан, сон, голод и Деда Мороза, — "
        "постоянный ведущий канала.", "",
        "ФАЙЛЫ",
        f"video_1080p_HQ.mp4 — ОСНОВНОЙ: 1920×1080, 30 fps, H.264 + AAC 192k, {ts(dur)}, −16 LUFS, {(OUT / 'video_1080p_HQ.mp4').stat().st_size / 1e6:.0f} МБ",
        f"video_1080p_lite.mp4 — запасной, если HQ не скачивается на телефон: то же видео, {(OUT / 'video_1080p_lite.mp4').stat().st_size / 1e6:.0f} МБ",
        "Музыка — записи оркестров ВВС, Армии и Морской пехоты США (Public Domain), список — в sources.md и закреплённом комментарии",
        "thumbnail_1280x720.png — превью",
        "subtitles_ru.srt — русские субтитры (YouTube Studio → Субтитры → Русский)",
        "ЗАКРЕПЛЁННЫЙ_КОММЕНТАРИЙ.txt — источники и ссылки, опубликовать и закрепить под видео",
        "sources.md — проверка фактов и лицензии фото",
        "script.txt — текст озвучки", ""]
(OUT / "НАЗВАНИЕ_ОПИСАНИЕ_ТЕГИ.txt").write_text("\n".join(txt), encoding="utf-8")
(OUT / "ЗАКРЕПЛЁННЫЙ_КОММЕНТАРИЙ.txt").write_text(pinned + "\n", encoding="utf-8")
z = OUT.parent / (OUT.name + ".zip")
z.unlink(missing_ok=True)
subprocess.run(["zip", "-qr", z.name, OUT.name, "-x", "*.mp4"], cwd=OUT.parent, check=True)
print("готово:", OUT, f"{dur:.1f} с", round(z.stat().st_size / 1e6, 1), "МБ zip (без видео)")
