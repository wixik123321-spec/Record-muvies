"""python3 make_clips.py — раскладка кадров «Аляски» по таймингам голоса (build/words.json) → clips.json.
R = src/rescue.mp4 (DVIDS 884516, съёмка с вертолёта и камера лебёдки), C = src/crew.mp4 (DVIDS 884892, рассказ экипажа).
Склейки ставятся чуть раньше начала фразы/слова, цитата спасателя идёт синхронно со своим звуком."""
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
    return next(k for k, w in enumerate(ws) if w["w"].strip("«»,.—…?!").lower().startswith(text))


def at(sid, text, lead=0.12):
    return start(sid, word_idx(sid, text), lead)


q = Q[0]
end = round(wj["dur"], 2)
R, C = "rescue", "crew"
clips = [
    {"at": 0.0, "src": R, "t": 52.7, "lim": 54.2, "cx": 0.5, "cy": 0.5, "z": 1.12, "speed": 0.62, "note": "лодку бьёт о скалы"},
    {"at": at("s01", "а"), "src": R, "t": 39.0, "lim": 52.6, "cx": 0.5, "cy": 0.5, "z": 1.0, "note": "лебёдка: подъём человека"},
    {"at": at("s01", "и"), "src": C, "t": 199.5, "lim": 209.2, "cx": 0.5, "cy": 0.5, "z": 1.0, "note": "в проёме вертолёта"},
    {"at": start("s02"), "src": R, "t": 0.3, "lim": 3.4, "cx": 0.5, "cy": 0.5, "z": 1.0, "note": "скалы Аляски с воздуха"},
    {"at": at("s02", "у"), "src": R, "t": 8.3, "lim": 11.05, "cx": 0.5, "cy": 0.5, "z": 1.0, "note": "судно в прибое"},
    {"at": at("s02", "и"), "src": R, "t": 11.2, "lim": 14.0, "cx": 0.55, "cy": 0.5, "z": 1.0, "note": "волна у скал"},
    {"at": start("s03"), "src": C, "t": 116.6, "lim": 119.38, "cx": 0.55, "cy": 0.5, "z": 1.0, "note": "«Privateer» крупно"},
    {"at": at("s03", "и"), "src": R, "t": 3.6, "lim": 8.1, "cx": 0.5, "cy": 0.5, "z": 1.0, "note": "судно у заснеженных скал"},
    {"at": start("s04"), "src": C, "t": 114.75, "lim": 116.48, "cx": 0.6, "cy": 0.5, "z": 1.0, "note": "буксир в волнах"},
    {"at": at("s04", "судно"), "src": C, "t": 119.5, "lim": 122.48, "cx": 0.4, "cy": 0.5, "z": 1.0, "note": "судно и буксир у скал"},
    {"at": at("s04", "и"), "src": C, "t": 147.95, "lim": 151.2, "cx": 0.5, "cy": 0.5, "z": 1.0, "note": "белая пена у скал"},
    {"at": start("s05"), "src": C, "t": 156.5, "lim": 161.5, "cx": 0.5, "cy": 0.45, "z": 1.0, "note": "MH-60 в воздухе"},
    {"at": at("s05", "чтобы"), "src": C, "t": 64.3, "lim": 70.58, "cx": 0.5, "cy": 0.5, "z": 1.0, "note": "над облаками"},
    {"at": at("s05", "над"), "src": C, "t": 91.1, "lim": 96.28, "cx": 0.4, "cy": 0.5, "z": 1.0, "note": "кабина, горы"},
    {"at": start("s06"), "src": R, "t": 14.1, "lim": 18.4, "cx": 0.5, "cy": 0.5, "z": 1.0, "note": "вертолёт над судном"},
    {"at": at("s06", "спасатель"), "src": C, "t": 171.8, "lim": 176.08, "cx": 0.5, "cy": 0.5, "z": 1.0, "note": "лебёдка над палубой"},
    {"at": at("s06", "и"), "src": R, "t": 26.1, "lim": 30.38, "cx": 0.5, "cy": 0.5, "z": 1.0, "note": "подъём на тросе"},
    {"at": start("s07"), "src": C, "t": 195.0, "lim": 209.2, "cx": 0.5, "cy": 0.5, "z": 1.0, "note": "спасённый у двери"},
    {"at": at("s07", "на"), "src": R, "t": 30.5, "lim": 34.3, "cx": 0.5, "cy": 0.5, "z": 1.0, "note": "человек на палубе у скал"},
    {"at": start("s08"), "src": C, "t": 161.6, "lim": 166.38, "cx": 0.5, "cy": 0.5, "z": 1.0, "note": "вертолёт и судно"},
    {"at": at("s08", "и"), "src": C, "t": 183.0, "lim": 187.5, "cx": 0.5, "cy": 0.4, "z": 1.1, "note": "спасатель Дэвид Макклюр"},
    {"at": round(q["t"] - 0.05, 3), "src": C, "t": round(q["ss"] - 0.05, 3), "lim": 191.88, "cx": 0.5, "cy": 0.5, "z": 1.0, "note": "цитата (синхронно)"},
    {"at": round(q["t"] + (191.85 - q["ss"]), 3), "src": C, "t": 201.0, "lim": 209.2, "cx": 0.5, "cy": 0.5, "z": 1.0, "speed": 0.85, "note": "последний подъём"},
    {"at": at("s09", "их"), "src": R, "t": 44.0, "lim": 52.6, "cx": 0.5, "cy": 0.5, "z": 1.0, "note": "у двери вертолёта"},
    {"at": start("s10"), "src": C, "t": 148.5, "lim": 151.2, "cx": 0.5, "cy": 0.5, "z": 1.0, "note": "судно у скал"},
    {"at": at("s10", "судно"), "src": R, "t": 52.7, "lim": 54.2, "cx": 0.5, "cy": 0.5, "z": 1.0, "speed": 0.62, "note": "удар о скалы"},
    {"at": start("s11"), "src": C, "t": 226.9, "lim": 229.2, "cx": 0.5, "cy": 0.5, "z": 1.0, "speed": 0.85, "note": "MH-60 на базе"},
    {"at": start("s12"), "src": C, "t": 229.3, "lim": 233.7, "cx": 0.5, "cy": 0.5, "z": 1.0, "note": "вертолёт на закате"},
]
sources = {R: {"file": str(P / "src" / "rescue.mp4")}, C: {"file": str(P / "src" / "crew.mp4")}}
pills = [{"s": start("s02"), "e": at("s02", "у") - 0.05, "text": "12 ДЕКАБРЯ 2022", "right": True, "size": 40}]
cfg = {"sources": sources, "end": end, "clips": clips, "pills": pills}
(P / "clips.json").write_text(json.dumps(cfg, ensure_ascii=False, indent=1), encoding="utf-8")
for i, c in enumerate(clips):
    e = clips[i + 1]["at"] if i + 1 < len(clips) else end
    need = c["t"] + (e - c["at"]) * c.get("speed", 1.0)
    warn = f"  !!! выходит за кадр на {need - c['lim']:.2f} с" if need > c.get("lim", 1e9) else ""
    print(f"{c['at']:6.2f}–{e:6.2f} ({e - c['at']:4.2f})  {c['src']:7s} t={c['t']}  {c['note']}{warn}")
