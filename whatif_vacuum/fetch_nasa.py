"""Скачать фото NASA (NASA Image and Video Library, Public Domain) в assets/images/<ключ>_0.jpg и записать build/images.json.

python fetch_nasa.py          — только то, чего ещё нет
Кроме NASA — одно фото ВВС США с Wikimedia Commons (Киттинджер, 1960, PD), оно уже лежит в assets/images.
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

    "glenn_chamber": "m61_00150",       # Гленн в скафандре в барокамере, 1961
    "morgan_eva": "iss061e065379",      # Эндрю Морган на тросе, Земля в 400 км под ним
    "meir_eva": "iss061e011882",        # Джессика Меир в открытом космосе
    "rubio_eva": "iss068e022435",       # Фрэнк Рубио в открытом космосе
    "sunrise": "iss071e439624",         # орбитальный рассвет
    "parmitano_prep": "iss036e019886",  # Пармитано в шлюзе «Квест» перед выходом EVA-23, 16.07.2013
    "parmitano_eva": "iss036e020862",   # EVA-23, 16.07.2013
    "leonov": "ast-3-191",              # Стаффорд и Леонов, «Союз — Аполлон», 1975
    "soyuz_reentry": "iss034e005037",   # спускаемый аппарат «Союза» входит в атмосферу, 2012
    "sokol": "iss059e103489",           # проверка скафандров «Сокол», 2019
    "lcvg": "s31-03-024",               # Маккэндлесс в костюме с трубками охлаждения, 1990
    "visor": "sts113-305-007",          # золотой светофильтр шлема, 2002
    "safer": "9412846",                 # испытание ранца SAFER, 1994
    "toolbag": "s126e008155",           # сумка с инструментами улетает от МКС, 2008
    "earth_sunrise": "iss072e487315",   # рассвет над Намибией с МКС
}


def get(url, tries=4):
    for k in range(tries):
        try:
            return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120).read()
        except Exception as e:  # noqa: BLE001
            if k == tries - 1:
                raise
            print("  повтор:", e)
            time.sleep(5 * (k + 1))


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
        im = Image.open(io.BytesIO(get(src.replace("http://", "https://")))).convert("RGB")
        w, h = im.size
        if max(w, h) > 3200:
            im.thumbnail((3200, 3200), Image.LANCZOS)
        im.save(out, quality=92)
        meta[key] = [{
            "id": nid, "url": src, "caption": (m.get("AVAIL:Description") or "")[:400],
            "width": str(w), "height": str(h), "license": "Public domain", "license_url": "",
            "source": "NASA Image and Video Library", "author": m.get("AVAIL:Photographer") or "NASA",
            "title": f"{nid} — {m.get('AVAIL:Title', '')}", "page": f"https://images.nasa.gov/details/{nid}"}]
        print(key, nid, (w, h), "→", im.size)
    meta["kittinger"] = [{
        "id": "File:Kittinger-jump.jpg", "url": "https://upload.wikimedia.org/wikipedia/commons/8/81/Kittinger-jump.jpg",
        "caption": "On Aug. 16, 1960, Col. Kittinger stepped from a balloon-supported gondola at the altitude of 102,800 feet.",
        "width": "1417", "height": "1800", "license": "Public domain", "license_url": "", "source": "Wikimedia Commons",
        "author": "U.S. Air Force / Volkmar Wentzel", "title": "Kittinger-jump.jpg",
        "page": "https://commons.wikimedia.org/wiki/File:Kittinger-jump.jpg"}]
    meta_p.write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")
    (ROOT / "build" / "commons_picks.json").write_text(
        json.dumps({k: v[0]["id"] for k, v in meta.items()}, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
