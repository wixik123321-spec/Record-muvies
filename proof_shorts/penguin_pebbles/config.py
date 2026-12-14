# Пингвин дарит камушек «как кольцо»? Популярная история про «предложение руки» почти не подтверждена: камни —
# стройматериал. Адели и папуанские пингвины строят гнёзда из гальки, чтобы яйца не лежали в талой воде; камней мало,
# и пингвины воруют их у соседей — чаще из крайних гнёзд колонии (Discover Wildlife; Africa Check; Yorkshire Post;
# IFLScience; USAP «The Antarctic Sun»).
# Фото (Flickr): gift — cameronfreer (CC BY 2.0); skeptic — Gregory «Slobirdr» Smith (CC BY-SA 2.0); nest — Grant.C
# (CC BY 2.0); sneak, colony — Christopher.Michel (CC BY 2.0); chick — Liam Quinn (CC BY-SA 2.0).
# Музыка: готовый трек, не синтез и не фонк — Г. Холст, «Меркурий, крылатый вестник» («Планеты»), оркестр ВВС США
# (USAF Concert Band), Public Domain. Фрагмент с 0:01,2, 72 доли; склейки каждые 12 долей (music_cut.py → music.json).
import json
from pathlib import Path

_M = json.loads((Path(__file__).resolve().parent / "music.json").read_text())   # пишет music_cut.py: склейки
STYLE = "legend"
CLIP = "src/story.mp4"
CROP = (0, 0, 1080, 1106)          # make_story.py рендерит ровно размер окна видео (VH из вывода «история»)
FPS = 30
BPM = 0                             # темп — в music.json (склейки по долям)
CUT = _M["cut_frames"]
T = [0.0] + [(f - 0.25) / FPS for f in CUT[1:]]                        # чуть раньше кадра склейки — без «потери» вспышки
SEGMENTS = [
    (T[0], T[1], 1.0, None, "КАМЕНЬ ВМЕСТО КОЛЬЦА?"),
    (T[1], T[2], 1.0, None, "УЧЁНЫЕ: НЕ СОВСЕМ"),
    (T[2], T[3], 1.0, None, "ГНЕЗДО ИЗ ГАЛЬКИ"),
    (T[3], T[4], 1.0, None, "ВОРУЮТ У СОСЕДЕЙ"),
    (T[4], T[5], 1.0, None, "ГРАБЯТ КРАЙНИХ"),
    (T[5], T[6], 1.0, None, "ЗАТО ПТЕНЦЫ В СУХОСТИ"),
]
LABEL_BG = {"КАМЕНЬ ВМЕСТО КОЛЬЦА?": (190, 140, 20), "УЧЁНЫЕ: НЕ СОВСЕМ": (235, 35, 45),
            "ГНЕЗДО ИЗ ГАЛЬКИ": (30, 140, 60), "ВОРУЮТ У СОСЕДЕЙ": (235, 35, 45),
            "ГРАБЯТ КРАЙНИХ": (235, 35, 45), "ЗАТО ПТЕНЦЫ В СУХОСТИ": (190, 140, 20)}
WATERMARK = "top-right"
HEADLINE = "Пингвин дарит камушек как кольцо? 💍🐧"
TEXT = ("Красиво, но [[это не предложение]]: камни — стройматериал. Гнездо из гальки поднимает яйца над талой водой. "
        "Камней мало, поэтому пингвины [[воруют их у соседей]], пока те отвернулись. "
        "Чаще грабят крайние гнёзда: там [[некому заступиться]].")
CAPTION = ""
SUBS = []
MOOD, MUSIC_DB = "calm", 0
MUSIC_FILE = "src/music.wav"
VIDEO_BOTTOM = 1700
NAME, HANDLE = "Что Если Лаб", "@ChtoEsliLab0"
AVATAR = "deliveries/2026-11-29/CHANNEL_BRANDING/logo_800x800.png"
