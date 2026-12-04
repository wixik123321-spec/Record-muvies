"""Поиск и загрузка свободных видео с Wikimedia Commons (PD / CC0 / CC BY / CC BY-SA).

python3 commons.py search "запрос" [N]      — список видео с размером, длиной и лицензией
python3 commons.py info "File:Имя.webm"      — полные метаданные одного файла
python3 commons.py get "File:Имя.webm" OUT   — скачать оригинал
"""
import json, subprocess, sys, time, urllib.parse, re, html

UA = "FactShortsResearch/1.0 (educational short videos; contact via repository)"
API = "https://commons.wikimedia.org/w/api.php?"


def _curl(url, out=None):
    for i in range(8):
        cmd = ["curl", "-sL", "-A", UA, "--max-time", "600", "-w", "%{http_code}"]
        if out:
            cmd += ["-o", out]
        r = subprocess.run(cmd + [url], capture_output=True, text=True)
        body, code = (r.stdout[:-3], r.stdout[-3:]) if not out else ("", r.stdout[-3:])
        if code == "200":
            return body
        time.sleep(12 * (i + 1))
    raise RuntimeError(f"HTTP {code} for {url}")


def api(**p):
    p["format"] = "json"
    return json.loads(_curl(API + urllib.parse.urlencode(p)))


def clean(s):
    return html.unescape(re.sub(r"<[^>]+>", "", s or "")).strip()


def info(titles):
    r = api(action="query", titles="|".join(titles), prop="imageinfo",
            iiprop="url|size|mime|extmetadata|metadata")
    out = []
    for pg in r["query"]["pages"].values():
        ii = (pg.get("imageinfo") or [{}])[0]
        em = ii.get("extmetadata", {})
        md = {m.get("name"): m.get("value") for m in (ii.get("metadata") or []) if isinstance(m, dict)}
        out.append(dict(title=pg["title"], w=ii.get("width"), h=ii.get("height"), size=ii.get("size"),
                        mime=ii.get("mime"), length=md.get("length") or md.get("playtime_seconds"),
                        license=clean(em.get("LicenseShortName", {}).get("value")),
                        artist=clean(em.get("Artist", {}).get("value"))[:160],
                        credit=clean(em.get("Credit", {}).get("value"))[:200],
                        desc=clean(em.get("ImageDescription", {}).get("value"))[:400],
                        url=ii.get("url"), page=ii.get("descriptionurl")))
    return out


def search(q, n=20):
    r = api(action="query", list="search", srsearch=q + " filetype:video", srnamespace=6, srlimit=n)
    titles = [x["title"] for x in r["query"]["search"]]
    return info(titles) if titles else []


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "search":
        for f in search(sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 20):
            print(f"{f['title']}\n   {f['w']}x{f['h']} {f['length']}s {round((f['size'] or 0)/1e6,1)}MB {f['license']} | {f['artist'][:60]}")
    elif cmd == "info":
        print(json.dumps(info([sys.argv[2]])[0], ensure_ascii=False, indent=1))
    elif cmd == "get":
        f = info([sys.argv[2]])[0]
        _curl(f["url"], sys.argv[3])
        print("saved", sys.argv[3], f["license"])
