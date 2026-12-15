"""Скачать фото в assets/images/<ключ>_0.jpg и записать build/images.json + build/commons_picks.json.

python fetch_photos.py          — только то, чего ещё нет

NASA Image and Video Library — Public Domain.
WIKI — Wikimedia Commons (CC BY / CC BY-SA); автор, лицензия и страница файла записаны ниже (найдены через Openverse
и проверены на странице Commons). Авторы указаны в описании ролика.
"""
import io
import json
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

from PIL import Image

Image.MAX_IMAGE_PIXELS = None
ROOT = Path(__file__).resolve().parent
IMG = ROOT / "assets" / "images"
UA = {"User-Agent": "WhatIfLabBot/1.0 (educational video research)"}

PICKS = {
    "iss_sunrise": "iss071e439624",                     # орбитальный рассвет с МКС, 06.08.2024
    "blue_marble": "as17-148-22727",                    # «Голубой шарик», «Аполлон-17», 07.12.1972
    "earthrise": "GSFC_20171208_Archive_e000496",       # восход Земли над Луной, снимок LRO
    "iss_array": "iss026e021530",                       # солнечная батарея МКС на фоне Земли, 01.01.2011
    "disk": "PIA20645",                                 # протопланетный диск, иллюстрация NASA/JPL-Caltech
    "storm": "GSFC_20171208_Archive_e002146",           # шторм «Ксинтия» над Западной Европой, 27.02.2010
    "waves": "PIA25522",                                # шторм в океане, экспедиция S-MODE, 2021
    "earth_west": "GSFC_20171208_Archive_e002131",      # Blue Marble 2007 West
    "ocean": "iss031e035310",                           # солнечный блик на Тихом океане у Южной Америки, МКС
    "night_europe": "iss062e103874",                    # ночные огни на стыке Европы и Азии, МКС, 2020
    "terminator": "iss059e025207",                      # МКС пересекает границу дня и ночи, 2019
    "sahara": "iss066e137392",                          # Сахара (Алжир) с МКС, 2022
    "antarctica": "GSFC_20171208_Archive_e001267",      # мозаика Антарктиды
    "venus": "PIA23791",                                # Венера, «Маринер-10» (обработка 2020)
    "hurricane": "iss072e001650",                       # ураган «Хелен» с МКС, 25.09.2024
    "magnetosphere": "GSFC_20171208_Archive_e002115",   # выброс с Солнца и магнитосфера Земли, иллюстрация
    "aurora": "iss044e012986",                          # северное сияние, Скотт Келли, МКС, 2015
    "aurora2": "iss043e059141",                         # сияние, огни городов и рассвет, МКС, 2015
    "venus_radar": "PIA00104",                          # поверхность Венеры, радар «Магеллана»
    "mars_wind": "PIA22076",                            # солнечная буря сдувает атмосферу Марса, иллюстрация
    "artemis_moon": "art002e021283",                    # Земля из-за края Луны, «Артемида-2», 06.04.2026
    "lrrr": "PIA13037",                                 # отражатель «Аполлона-15», снимок LRO
    "sun": "GSFC_20171208_Archive_e000818",             # Солнце, обсерватория SDO
    "epic_earth": "GSFC_20171208_Archive_e000678",      # первый снимок камеры EPIC (DSCOVR), 2015
    "clock": "PIA24573",                                 # атомные часы NASA для дальнего космоса (Deep Space Atomic Clock)
}

WIKI = {
    "foucault": {
        "file": "5/54/Paris_Panthéon_Innen_Foucaultsches_Pendel_1.jpg", "w": 4358,
        "author": "Zairon", "license": "CC BY-SA 4.0", "license_url": "https://creativecommons.org/licenses/by-sa/4.0/",
        "caption": "Маятник Фуко в Пантеоне, Париж"},
    "tornado": {
        "file": "9/98/F5_tornado_Elie_Manitoba_2007.jpg", "w": 2592,
        "author": "Justin Hobson", "license": "CC BY-SA 3.0", "license_url": "https://creativecommons.org/licenses/by-sa/3.0/",
        "caption": "Торнадо F5 у Эли, Манитоба, 22 июня 2007"},
    "trex": {
        "file": "f/fc/Sues_skeleton.jpg", "w": 3610,
        "author": "Connie Ma", "license": "CC BY-SA 2.0", "license_url": "https://creativecommons.org/licenses/by-sa/2.0/",
        "caption": "Скелет тираннозавра Сью, Филдовский музей, Чикаго"},
}


def get(url, tries=5):
    for k in range(tries):
        try:
            return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=180).read()
        except Exception as e:  # noqa: BLE001
            if k == tries - 1:
                raise
            print("  повтор:", str(e)[:80], flush=True)
            time.sleep(15 * (k + 1))


def save(im, out):
    w, h = im.size
    if max(w, h) > 3840:
        im.thumbnail((3840, 3840), Image.LANCZOS)
    im.save(out, quality=93)
    return w, h


def wiki_urls(c):
    """Миниатюры Commons (оригиналы чаще отдают 429): 3840 / 1920 px, оригинал — в конце."""
    path = urllib.parse.quote(c["file"])
    name = path.split("/")[-1]
    out = [f"https://upload.wikimedia.org/wikipedia/commons/thumb/{path}/{px}px-{name}" for px in (3840, 1920)
           if c["w"] > px]
    return out + [f"https://upload.wikimedia.org/wikipedia/commons/{path}"]


def main():
    only = set(sys.argv[1:])
    IMG.mkdir(parents=True, exist_ok=True)
    meta_p = ROOT / "build" / "images.json"
    meta = json.loads(meta_p.read_text(encoding="utf-8")) if meta_p.exists() else {}
    for key, nid in PICKS.items():
        out = IMG / f"{key}_0.jpg"
        if (out.exists() and key in meta) or (only and key not in only):
            continue
        m = json.loads(get(f"https://images-assets.nasa.gov/image/{nid}/metadata.json"))
        files = json.loads(get(f"https://images-api.nasa.gov/asset/{nid}"))["collection"]["items"]
        hrefs = [f["href"] for f in files]
        src = next((h for h in hrefs if "~orig." in h), None) or next(h for h in hrefs if "~large." in h)
        w, h = save(Image.open(io.BytesIO(get(src.replace("http://", "https://").replace(" ", "%20")))).convert("RGB"), out)
        meta[key] = [{
            "id": nid, "url": src, "caption": (m.get("AVAIL:Description") or "")[:400],
            "width": str(w), "height": str(h), "license": "Public domain", "license_url": "",
            "source": "NASA Image and Video Library", "author": m.get("AVAIL:Photographer") or "NASA",
            "title": f"{nid} — {m.get('AVAIL:Title', '')}", "page": f"https://images.nasa.gov/details/{nid}"}]
        print(key, nid, (w, h), flush=True)
        meta_p.write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")
    for key, c in WIKI.items():
        out = IMG / f"{key}_0.jpg"
        if (out.exists() and key in meta) or (only and key not in only):
            continue
        data = None
        for u in wiki_urls(c):
            try:
                data = get(u)
                break
            except Exception as e:  # noqa: BLE001
                print("  не вышло:", key, u[-50:], str(e)[:60], flush=True)
        if data is None:
            print("ПРОПУСК", key)
            continue
        w, h = save(Image.open(io.BytesIO(data)).convert("RGB"), out)
        name = c["file"].split("/")[-1]
        meta[key] = [{
            "id": "File:" + name, "url": "https://upload.wikimedia.org/wikipedia/commons/" + urllib.parse.quote(c["file"]),
            "caption": c["caption"], "width": str(w), "height": str(h), "license": c["license"],
            "license_url": c["license_url"], "source": "Wikimedia Commons", "author": c["author"],
            "title": name, "page": "https://commons.wikimedia.org/wiki/File:" + urllib.parse.quote(name.replace(" ", "_"))}]
        print(key, (w, h), c["license"], flush=True)
        meta_p.write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")
        time.sleep(5)
    picks = {k: meta[k] for k in list(PICKS) + list(WIKI) if k in meta}
    (ROOT / "build" / "commons_picks.json").write_text(json.dumps(picks, ensure_ascii=False, indent=1), encoding="utf-8")
    print("всего:", len(picks))


if __name__ == "__main__":
    main()
