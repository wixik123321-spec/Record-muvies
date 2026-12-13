"""Скачать фото в assets/images/<ключ>_0.jpg и записать build/images.json + build/commons_picks.json.

python fetch_photos.py          — только то, чего ещё нет

NASA Image and Video Library — Public Domain.
COMMONS — Wikimedia Commons (Public Domain / CC0 / CC BY / CC BY-SA); метаданные (автор, лицензия, страница)
лежат в build/commons_src.json (собраны через API Commons). Авторы указаны в описании ролика.
"""
import io
import json
import re
import sys
import time
import urllib.request
from pathlib import Path

from PIL import Image

Image.MAX_IMAGE_PIXELS = None
ROOT = Path(__file__).resolve().parent
IMG = ROOT / "assets" / "images"
UA = {"User-Agent": "WhatIfLabBot/1.0 (educational video research)"}

PICKS = {
    "iss_tree": "iss046e002700",                    # ёлка в модуле «Купол» МКС, 25.12.2015
    "solstice_goes": "GSFC_20171208_Archive_e001807",  # Земля в день зимнего солнцестояния, GOES-13, 22.12.2011
    "blue_marble": "GSFC_20171208_Archive_e001386",    # Blue Marble 2012
    "moscow_night": "iss064e046345",                # ночная Москва, закат и полярное сияние с МКС, 2021
}

# ключи из build/commons_src.json, которые берём в ролик
COMMONS = ["saturnalia", "newgrange", "newgrange_entr", "stonehenge", "hunters", "pig_degrey", "february", "wedding",
           "temple_saturn", "janus", "caesar", "chronograph", "nativity", "sol_coin", "gregory", "peter",
           "fireworks_1704", "nutcracker", "xmas_lights", "tree_lights", "candles", "orthodox", "hanukkah", "lanterns",
           "moscow_tree2", "polar_night", "winter_sun", "windsor_tree", "chorus_loc", "leontovych3"]


def get(url, tries=4):
    for k in range(tries):
        try:
            return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=180).read()
        except Exception as e:  # noqa: BLE001
            if k == tries - 1:
                raise
            print("  повтор:", str(e)[:80])
            time.sleep(6 * (k + 1))


def save(im, out):
    w, h = im.size
    if max(w, h) > 3840:
        im.thumbnail((3840, 3840), Image.LANCZOS)
    im.save(out, quality=93)
    return w, h


def commons_urls(c):
    """Только стандартные миниатюры Commons (оригиналы часто отдают 429): 3840 px, 1920 px; оригинал — в конце."""
    w, th = c.get("w") or 0, c.get("thumb")
    th = th and th.split("?")[0].replace("https://thumb.wikimedia.org/", "https://upload.wikimedia.org/")
    orig = c["url"].split("?")[0]
    if th and "/thumb/" not in th:   # Commons не дал миниатюру — соберём путь сами
        a = orig.split("/wikipedia/commons/")[1]
        th = f"https://upload.wikimedia.org/wikipedia/commons/thumb/{a}/1920px-{a.split('/')[-1]}"
    out = []
    for px in (3840, 1920, 1280):
        if th and w > px:
            out.append(re.sub(r"/(\d+)px-", f"/{px}px-", th))
    return out + [orig]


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
        w, h = save(Image.open(io.BytesIO(get(src.replace("http://", "https://")))).convert("RGB"), out)
        meta[key] = [{
            "id": nid, "url": src, "caption": (m.get("AVAIL:Description") or "")[:400],
            "width": str(w), "height": str(h), "license": "Public domain", "license_url": "",
            "source": "NASA Image and Video Library", "author": m.get("AVAIL:Photographer") or "NASA",
            "title": f"{nid} — {m.get('AVAIL:Title', '')}", "page": f"https://images.nasa.gov/details/{nid}"}]
        print(key, nid, (w, h))
        meta_p.write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")
    src = json.loads((ROOT / "build" / "commons_src.json").read_text(encoding="utf-8"))
    for key in COMMONS:
        c = src[key]
        out = IMG / f"{key}_0.jpg"
        if (out.exists() and key in meta) or (only and key not in only):
            continue
        data = None
        for u in commons_urls(c):
            try:
                data = get(u)
                break
            except Exception as e:  # noqa: BLE001
                print("  не вышло:", key, u[-50:], str(e)[:60])
        if data is None:
            print("ПРОПУСК", key)
            continue
        w, h = save(Image.open(io.BytesIO(data)).convert("RGB"), out)
        meta[key] = [{
            "id": c["title"], "url": c["url"], "caption": c.get("desc", ""), "width": str(w), "height": str(h),
            "license": c["lic"], "license_url": c.get("lic_url", ""), "source": "Wikimedia Commons",
            "author": c.get("artist") or "—", "title": c["title"][5:], "page": c["page"]}]
        print(key, (w, h), c["lic"])
        meta_p.write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")
        time.sleep(5)
    picks = {k: meta[k] for k in list(PICKS) + COMMONS if k in meta}
    (ROOT / "build" / "commons_picks.json").write_text(json.dumps(picks, ensure_ascii=False, indent=1), encoding="utf-8")
    print("всего:", len(picks))


if __name__ == "__main__":
    main()
