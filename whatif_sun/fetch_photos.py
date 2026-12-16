"""Скачать фото в assets/images/<ключ>_0.jpg и записать build/images.json + build/commons_picks.json.

python fetch_photos.py          — только то, чего ещё нет

NASA Image and Video Library — Public Domain.
Все кадры — NASA и NOAA (общественное достояние); снимок NOAA взят с Wikimedia Commons.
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
    "sun_cme": "GSFC_20171208_Archive_e001770",         # Солнце, выброс плазмы (SDO)
    "eclipse": "NHQ201708210104",                       # полное солнечное затмение 21.08.2017, Мадрас, Орегон
    "sunrise_namibia": "iss072e487315",                 # рассвет с МКС
    "eclipse_watch": "NHQ201708210112",                 # люди смотрят затмение 2017 года
    "sun_disk": "GSFC_20171208_Archive_e002035",        # Солнце целиком, SDO, 21.06.2010
    "eclipse_spain": "NHQ202608120205",                 # затмение над полем подсолнухов, Испания, 12.08.2026
    "neutron": "GSFC_20171208_Archive_e001099",         # слияние нейтронных звёзд, моделирование NASA Goddard
    "roman": "NHQ20260830_admin_0002",                  # запуск телескопа «Нэнси Грейс Роман» на фоне Солнца, 30.08.2026
    "moon": "201202070005HQ",                           # полная Луна над Капитолием
    "jupiter": "PIA01594",                              # Юпитер, «Хаббл»
    "milkyway": "PIA26718",                             # антенна DSS-15 в Голдстоуне и Млечный Путь
    "night_lights": "GSFC_20171208_Archive_e001591",    # ночная Земля, Black Marble
    "antarctica": "GSFC_20171208_Archive_e000911",      # Антарктида
    "sea_ice": "GSFC_20171208_Archive_e001605",         # морской лёд
    "pluto": "PIA19952",                                # Плутон в усиленных цветах, «Новые горизонты»
    "forest": "iss074e0492148",                         # река среди лесов, МКС
    "enceladus": "PIA14599",                            # гейзеры Энцелада, «Кассини»
    "iceland": "cloud-free-view-of-iceland_17168825861_o",  # Исландия из космоса
    "veggie": "KSC-20171027-PH_AAG01_0001",             # растения под лампами, установка Veggie
    "sun_filament": "GSFC_20171208_Archive_e002069",    # протуберанец на Солнце (SDO)
    "betelgeuse": "PIA16680",                           # красный сверхгигант
    "nebula": "GSFC_20171208_Archive_e001465",          # туманность Кольцо
    "dying": "GSFC_20171208_Archive_e000675",           # планетарная туманность NGC 6565
    "sunrise_end": "iss073e0988954",                    # рассвет с МКС
    "parker": "NHQ201808120017",                        # запуск зонда «Паркер», 12.08.2018
    "iss_sunset": "iss075e0155884",                     # МКС уходит в орбитальный закат, 2026
    "aurora": "iss072e159172",                          # полярное сияние с МКС, 2024
    "europa": "PIA25330",                               # Европа, снимок «Юноны», 2022
}

WIKI = {
    "tubeworms": {
        "file": "f/f6/Riftia_tube_worm_colony_Galapagos_2011.jpg", "w": 1280,
        "author": "NOAA Okeanos Explorer Program, Galapagos Rift Expedition 2011", "license": "Public domain",
        "license_url": "", "caption": "Трубчатые черви рифтии у горячего источника, Галапагосский рифт, 2011"},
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
