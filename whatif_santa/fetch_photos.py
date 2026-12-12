"""Скачать фото в assets/images/<ключ>_0.jpg и записать build/images.json + build/commons_picks.json.

python fetch_photos.py          — только то, чего ещё нет

NASA Image and Video Library — Public Domain.
EXTRA — фото с Flickr / Wikimedia Commons (CC BY / CC0 / PD), подобранные через Openverse; авторы указаны в описании.
"""
import io
import json
import time
import urllib.request
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent
IMG = ROOT / "assets" / "images"
UA = {"User-Agent": "WhatIfLabBot/1.0 (educational video research)"}

PICKS = {
    "earth_night": "iss070e062746",           # ночная Земля с МКС
    "fireworks": "NHQ202204040109",           # фейерверк, Колорадо-Спрингс, 2022
    "city_lights": "iss062e096115",           # огни Токио с МКС
    "night_lights": "iss062e082060",          # ночной город с МКС
    "parker": "NHQ201808120017",              # старт «Паркера», 12.08.2018
    "moon": "GSFC_20171208_Archive_e000868",  # полная Луна (LRO)
    "limb": "iss030e007397",                  # горизонт Земли с орбиты
    "stapp": "GRC-1956-C-41773",              # демонстрация модели ракетных саней Стаппа, 1956
    "meteor": "NHQ202108100009",              # Персеиды, 2021
    "radar": "AFRC2020-0025-08",              # радары слежения Армстронга
    "reindeer_run": "GSFC_20171208_Archive_e000249",  # олени у ракетного полигона Эсрейндж, Швеция
    "norad": "iss029e012564",                 # Средний Запад США ночью и полярное сияние, 2011
    "iss_xmas": "iss012e14244",               # Новый год на МКС, 2005: Токарев и Макартур
}

# key -> (url, meta)
EXTRA = {
    "kiritimati": ("https://upload.wikimedia.org/wikipedia/commons/1/10/Kiritimati_or_Christmas_Island_%2814190109048%29.jpg", {
        "id": "File:Kiritimati or Christmas Island (14190109048).jpg",
        "title": "Kiritimati or Christmas Island", "author": "Calvin Smith from Madrid, Spain",
        "license": "CC BY 2.0", "license_url": "https://creativecommons.org/licenses/by/2.0/",
        "source": "Wikimedia Commons",
        "page": "https://commons.wikimedia.org/wiki/File:Kiritimati_or_Christmas_Island_(14190109048).jpg"}),
    "cook": ("https://upload.wikimedia.org/wikipedia/commons/thumb/7/76/Captainjamescookportrait.jpg/1280px-Captainjamescookportrait.jpg", {
        "id": "File:Captainjamescookportrait.jpg",
        "title": "Captain James Cook (Nathaniel Dance-Holland, 1775–1776)", "author": "Nathaniel Dance-Holland",
        "license": "Public domain", "license_url": "", "source": "Wikimedia Commons (National Maritime Museum)",
        "page": "https://commons.wikimedia.org/wiki/File:Captainjamescookportrait.jpg"}),
    "reindeer_sled": ("https://live.staticflickr.com/2624/5725564408_e01703e29d_b.jpg", {
        "id": "flickr:5725564408",
        "title": "Reindeer sleigh ride, Kuusamo, Lapland", "author": "RukaKuusamo.com",
        "license": "CC BY 2.0", "license_url": "https://creativecommons.org/licenses/by/2.0/",
        "source": "Flickr (via Openverse)", "page": "https://www.flickr.com/photos/rukakuusamo/5725564408"}),
    "reindeer_antlers": ("https://live.staticflickr.com/7469/15842503347_85dc201dfb_b.jpg", {
        "id": "flickr:15842503347",
        "title": "The Other 364 Days of the Year: The Real Lives of Wild Reindeer", "author": "U.S. Geological Survey",
        "license": "CC0 / Public domain", "license_url": "https://creativecommons.org/publicdomain/zero/1.0/",
        "source": "Flickr (via Openverse)", "page": "https://www.flickr.com/photos/27784370@N05/15842503347"}),
    "gifts": ("https://live.staticflickr.com/3794/11790510795_a2c654c8b1_b.jpg", {
        "id": "flickr:11790510795",
        "title": "Presents Under the Tree", "author": "edenpictures",
        "license": "CC BY 2.0", "license_url": "https://creativecommons.org/licenses/by/2.0/",
        "source": "Flickr (via Openverse)", "page": "https://www.flickr.com/photos/edenpictures/11790510795"}),
    "ship": ("https://live.staticflickr.com/4185/34201586040_283b7bb633_b.jpg", {
        "id": "flickr:34201586040",
        "title": "MSC ASTRID Container Ship", "author": "Bernard Spragg",
        "license": "CC0 / Public domain", "license_url": "https://creativecommons.org/publicdomain/zero/1.0/",
        "source": "Flickr (via Openverse)", "page": "https://www.flickr.com/photos/88123769@N02/34201586040"}),
    "tree": ("https://live.staticflickr.com/7473/16114981585_ce47dd3607_b.jpg", {
        "id": "flickr:16114981585",
        "title": "Presents under the tree on Christmas morning", "author": "Patrick Gillespie",
        "license": "CC BY 2.0", "license_url": "https://creativecommons.org/licenses/by/2.0/",
        "source": "Flickr (via Openverse)", "page": "https://www.flickr.com/photos/40423570@N07/16114981585"}),
}


def get(url, tries=5):
    for k in range(tries):
        try:
            return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120).read()
        except Exception as e:  # noqa: BLE001
            if k == tries - 1:
                raise
            print("  повтор:", e)
            time.sleep(8 * (k + 1))


def save(im, out):
    w, h = im.size
    if max(w, h) > 3200:
        im.thumbnail((3200, 3200), Image.LANCZOS)
    im.save(out, quality=92)
    return w, h


def main():
    IMG.mkdir(parents=True, exist_ok=True)
    (ROOT / "build").mkdir(exist_ok=True)
    meta_p = ROOT / "build" / "images.json"
    meta = json.loads(meta_p.read_text(encoding="utf-8")) if meta_p.exists() else {}
    for key, nid in PICKS.items():
        out = IMG / f"{key}_0.jpg"
        if out.exists() and key in meta:
            continue
        m = json.loads(get(f"https://images-assets.nasa.gov/image/{nid}/metadata.json"))
        files = json.loads(get(f"https://images-api.nasa.gov/asset/{nid}"))["collection"]["items"]
        hrefs = [f["href"] for f in files]
        src = next((h for h in hrefs if "~orig." in h), None) or next(h for h in hrefs if "~large." in h)
        w, h = save(Image.open(io.BytesIO(get(src.replace("http://", "https://")))).convert("RGB"), out)
        meta[key] = [{
            "id": nid, "url": src, "caption": (m.get("AVAIL:Description") or "")[:400],
            "width": str(w), "height": str(h), "license": "Public domain", "license_url": "",
            "source": "NASA Image and Video Library", "author": m.get("AVAIL:Photographer") or "NASA",
            "title": f"{nid} — {m.get('AVAIL:Title', '')}", "page": f"https://images.nasa.gov/details/{nid}"}]
        print(key, nid, (w, h))
    for key, (url, info) in EXTRA.items():
        out = IMG / f"{key}_0.jpg"
        if not out.exists():
            w, h = save(Image.open(io.BytesIO(get(url))).convert("RGB"), out)
        else:
            w, h = Image.open(out).size
        meta[key] = [{"url": url, "caption": info["title"], "width": str(w), "height": str(h), **info}]
        print(key, info["id"], (w, h))
    meta_p.write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")
    (ROOT / "build" / "commons_picks.json").write_text(
        json.dumps({k: v[0]["id"] for k, v in meta.items()}, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
