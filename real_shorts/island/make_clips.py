"""python3 make_clips.py — раскладка кадров «острова» по таймингам голоса (build/words.json) → clips.json.
Склейки ставятся чуть раньше начала фразы/слова, цитата пилота идёт синхронно со своим звуком."""
import json
from pathlib import Path

P = Path(__file__).resolve().parent
wj = json.loads((P / "build" / "words.json").read_text(encoding="utf-8"))
W, Q = wj["words"], wj["quotes"]
ids = [it["id"] for it in json.loads((P / "script.json").read_text(encoding="utf-8"))["items"]]


def sent(i):
    return [w for w in W if w["sent"] == i]


def start(sid, word=0, lead=0.12):
    """Время склейки: начало фразы sid (или её слова №word) минус lead."""
    return round(max(0.0, sent(ids.index(sid))[word]["s"] - lead), 3)


def word_idx(sid, text):
    ws = sent(ids.index(sid))
    return next(k for k, w in enumerate(ws) if w["w"].strip("«»,.—").lower().startswith(text))


q = Q[0]
s09 = start("s09", lead=0.25)
end = round(wj["dur"], 2)
src = P / "src"
SOS = "sos"
clips = [
    {"at": 0.0, "src": SOS, "t": 7.0, "cx": 0.5, "cy": 0.5, "z": 1.0, "note": "атолл из иллюминатора"},
    {"at": start("s01", word_idx("s01", "но")), "src": SOS, "t": 27.6, "cx": 0.5, "cy": 0.5, "z": 1.0, "note": "SOS крупно (2020)"},
    {"at": start("s01", word_idx("s01", "оба")), "src": "p_help", "t": 4.0, "cx": 0.44, "cy": 0.5, "z": 1.0, "note": "HELP (2024)"},
    {"at": start("s02"), "src": SOS, "t": 0.0, "cx": 0.55, "cy": 0.5, "z": 1.0, "speed": 0.8, "note": "океан из самолёта"},
    {"at": start("s03"), "src": SOS, "t": 10.0, "cx": 0.55, "cy": 0.5, "z": 1.0, "note": "остров Пикелот"},
    {"at": start("s04"), "src": SOS, "t": 19.4, "cx": 0.5, "cy": 0.5, "z": 1.0, "note": "SOS на пляже"},
    {"at": start("s05"), "src": SOS, "t": 14.2, "cx": 0.5, "cy": 0.5, "z": 1.0, "note": "над островом"},
    {"at": start("s05", word_idx("s05", "им")), "src": SOS, "t": 42.0, "cx": 0.5, "cy": 0.5, "z": 1.0, "note": "сброс груза с HC-130"},
    {"at": start("s06"), "src": SOS, "t": 48.3, "cx": 0.5, "cy": 0.5, "z": 1.0, "note": "остров, 4 года спустя"},
    {"at": start("s07"), "src": "p_beach", "t": 0.0, "cx": 0.45, "cy": 0.5, "z": 1.0, "note": "пляж, лодка рыбаков (2024)"},
    {"at": start("s08"), "src": "p_help", "t": 0.0, "cx": 0.44, "cy": 0.5, "z": 1.0, "note": "HELP из листьев"},
    {"at": s09, "src": "arnold", "t": round(q["ss"] - (q["t"] - s09), 3), "cx": 0.5, "cy": 0.42, "z": 1.12, "note": "пилот Кит Арнольд"},
    {"at": start("s10", word_idx("s10", "а")), "src": "p_crew", "t": 0.0, "cx": 0.6, "cy": 0.5, "z": 1.0, "note": "катер идёт к острову"},
    {"at": start("s11"), "src": "p_speed", "t": 0.0, "cx": 0.5, "cy": 0.5, "z": 1.0, "note": "спасённые в лодке"},
    {"at": start("s11", word_idx("s11", "но")), "src": "p_selfie", "t": 0.0, "cx": 0.5, "cy": 0.5, "z": 1.0, "note": "селфи со спасёнными"},
    {"at": start("s12"), "src": SOS, "t": 29.0, "cx": 0.5, "cy": 0.5, "z": 1.0, "note": "надпись на песке"},
]
sources = {"sos": {"file": str(src / "sos2020.mp4")}, "arnold": {"file": str(src / "arnold.mp4")}}
for c in clips:
    if c["src"].startswith("p_"):
        sources[c["src"]] = {"file": str(src / f"{c['src']}.mp4")}
y2020 = (start("s02"), start("s06"))
pills = [{"s": y2020[0], "e": y2020[1] - 0.05, "text": "2020", "right": True, "size": 46},
         {"s": start("s06"), "e": s09 - 0.05, "text": "2024", "right": True, "size": 46}]
cfg = {"sources": sources, "end": end, "clips": clips, "pills": pills}
(P / "clips.json").write_text(json.dumps(cfg, ensure_ascii=False, indent=1), encoding="utf-8")
for i, c in enumerate(clips):
    e = clips[i + 1]["at"] if i + 1 < len(clips) else end
    print(f"{c['at']:6.2f}–{e:6.2f} ({e - c['at']:4.2f})  {c['src']:8s} t={c['t']}  {c['note']}")
