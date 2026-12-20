"""Загрузка ролика на YouTube (YouTube Data API v3, resumable upload).
Токен OAuth подставляет прокси окружения (секрет для www.googleapis.com) — в скрипте только заглушка.
python3 upload_yt.py VIDEO.mp4 TEXTS.txt [--dry]"""
import json, os, re, sys, urllib.request, urllib.error

video, texts = sys.argv[1], sys.argv[2]; dry = "--dry" in sys.argv
T = open(texts, encoding="utf-8").read()


def block(name):  # текст раздела до следующего заголовка из заглавных букв (у заголовка может быть пояснение в скобках)
    m = re.search(rf"^{name}(?: \(.*?\))?\n(.*?)(?=\n[А-ЯЁ /]{{4,}}(?: \(.*?\))?\n|\Z)", T, re.S | re.M)
    return m.group(1).strip()


tb = block("НАЗВАНИЕ")  # шорт: первая строка; лонг: строка «Рекомендую: …»
rec = re.search(r"^Рекомендую:\s*(.+)$", tb, re.M)
title = (rec.group(1) if rec else re.sub(r"^\d+\.\s*", "", tb.split("\n")[0])).strip()
desc = block("ОПИСАНИЕ")
tags_all = [t.strip() for t in block(r"ТЕГИ \(поле.*?\)").split(",") if t.strip()]
tags, used = [], 0
for t in tags_all:  # лимит YouTube: 500 символов, теги с пробелами считаются в кавычках
    c = len(t) + (2 if " " in t else 0) + (1 if tags else 0)
    if used + c > 480: break
    tags.append(t); used += c
meta = {"snippet": {"title": title, "description": desc, "tags": tags, "categoryId": "27",
                    "defaultLanguage": "ru", "defaultAudioLanguage": "ru"},
        "status": {"privacyStatus": "public", "embeddable": True, "license": "youtube"}}
# --schedule-min N: загрузить приватным и опубликовать автоматически через N минут
# (успеть проверить канал в ответе и удалить, если он не тот)
if "--schedule-min" in sys.argv:
    import datetime
    n = int(sys.argv[sys.argv.index("--schedule-min") + 1])
    at = datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(minutes=n)
    meta["status"].update(privacyStatus="private", publishAt=at.strftime("%Y-%m-%dT%H:%M:%S.000Z"))
# --publish-at 2026-12-20T18:00:00Z: загрузить приватным и опубликовать в указанное время (UTC)
if "--publish-at" in sys.argv:
    meta["status"].update(privacyStatus="private", publishAt=sys.argv[sys.argv.index("--publish-at") + 1])
print("title:", title, len(title)); print("desc chars:", len(desc), "bytes:", len(desc.encode()))
print("tags:", len(tags), "of", len(tags_all), "len", used)
if dry: print(json.dumps(meta, ensure_ascii=False)[:600]); sys.exit()

size = os.path.getsize(video)
H = {"Authorization": "Bearer proxy-injects-token"}
req = urllib.request.Request("https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status",
                             data=json.dumps(meta).encode(), method="POST",
                             headers={**H, "Content-Type": "application/json; charset=UTF-8",
                                      "X-Upload-Content-Length": str(size), "X-Upload-Content-Type": "video/mp4"})
try:
    r = urllib.request.urlopen(req, timeout=60); loc = r.headers["Location"]
except urllib.error.HTTPError as e:
    print("INIT ERROR", e.code, e.read().decode()[:1500]); sys.exit(1)
print("session ok")
with open(video, "rb") as f:
    up = urllib.request.Request(loc, data=f.read(), method="PUT", headers={**H, "Content-Type": "video/mp4"})
try:
    r = urllib.request.urlopen(up, timeout=900); res = json.loads(r.read())
except urllib.error.HTTPError as e:
    print("UPLOAD ERROR", e.code, e.read().decode()[:1500]); sys.exit(1)
print("CHANNEL", res.get("snippet", {}).get("channelTitle"), res.get("snippet", {}).get("channelId"))
print("VIDEO_ID", res["id"]); print("status", json.dumps(res.get("status"), ensure_ascii=False))
print("https://youtu.be/" + res["id"])
