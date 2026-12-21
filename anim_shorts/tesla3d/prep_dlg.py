"""Сборка таймлайна диалога: lines.txt + build/voice/<id>.wav → build/data.json (тайминги, огибающая для губ, «гласные»),
build/dialogue.wav (когда все реплики есть) и build/subs.srt. Нет файла — длительность оценивается по тексту (для черновых тестов).
python3 -I prep_dlg.py [--final]"""
import json, subprocess, sys, wave
from pathlib import Path
import numpy as np

P = Path(__file__).resolve().parent
B = P / "build"
SR, FPS = 48000, 24
FINAL = "--final" in sys.argv
NAMES = {"tema": "ТЁМА", "anya": "АНЯ", "prof": "ПРОФЕССОР", "zina": "БАБА ЗИНА", "kolbik": "КОЛБИК"}
PRE = {"t002": 1.75, "k009": .7, "t034": .2}
POST = {"a014": 1.0, "t027": .8, "t028": .5, "t030": .9, "p035": 1.3, "p036": 1.5, "k007": .7, "z009": .9, "t038": .4, "p031": .7,
        "t040": .5, "a033": .4, "t042": .7, "k002": .5, "t032": .4, "p011": .5, "t012": .3, "a012": .4, "p021": .4, "t013": .3}
CARD_DUR = {"0": 4.8}


def load(f):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(f), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).copy()


def trim(a):
    thr = 10 ** (-42 / 20) * max(1e-4, np.abs(a).max())
    idx = np.where(np.abs(a) > thr)[0]
    if not len(idx): return a
    i0, i1 = max(0, idx[0] - int(.03 * SR)), min(len(a), idx[-1] + int(.06 * SR))
    b = a[i0:i1].copy(); f = int(.01 * SR); b[:f] *= np.linspace(0, 1, f); b[-f:] *= np.linspace(1, 0, f)
    return b


def feats(a):
    hop = SR // FPS; n = int(np.ceil(len(a) / hop)); env = np.zeros(n, np.float32); vow = np.zeros(n, np.int8)
    win = np.hanning(2048).astype(np.float32); fr = np.fft.rfftfreq(2048, 1 / SR)
    for i in range(n):
        s = a[i * hop:(i * hop) + hop]
        env[i] = np.sqrt(np.mean(s ** 2)) if len(s) else 0
        c = a[max(0, i * hop + hop // 2 - 1024): i * hop + hop // 2 + 1024]
        if len(c) == 2048 and env[i] > 1e-3:
            sp = np.abs(np.fft.rfft(c * win)); band = (fr > 150) & (fr < 5000); cen = (sp[band] * fr[band]).sum() / (sp[band].sum() + 1e-9)
            vow[i] = 1 if cen < 1100 else (2 if cen > 2100 else 0)
    ref = np.percentile(env[env > 1e-4], 90) if (env > 1e-4).any() else 1
    e = np.clip(env / (ref * 1.05), 0, 1) ** .8
    e = np.convolve(e, [.25, .5, .25], mode="same")
    return [round(float(v), 3) for v in e], [int(v) for v in vow]


items, cur, voice = [], .8, []
rows = [l.rstrip("\n").split("|") for l in open(P / "lines.txt", encoding="utf-8") if l.strip() and not l.startswith("#")]
missing = 0
for n, r in enumerate(rows):
    if r[0] == "CARD":
        d = CARD_DUR.get(r[1], 3.4); t0 = cur + .25
        items.append({"type": "card", "id": r[1], "title": r[2], "sub": r[3], "t0": round(t0, 3), "t1": round(t0 + d, 3)}); cur = t0 + d + .35; continue
    lid, who, emo, text = r[0], r[1], r[2], r[3]
    cur += PRE.get(lid, 0)
    f = B / "voice" / f"{lid}.wav"
    if f.exists():
        a = trim(load(f)); d = len(a) / SR; env, vow = feats(a); voice.append((cur, a))
    else:
        missing += 1; d = len(text) / 14.5 + .4; nf = int(d * FPS)
        env = [round(.55 + .35 * np.sin(i * 1.7) * np.sin(i * .43), 3) if (i % 9) else .1 for i in range(nf)]; vow = [i % 3 for i in range(nf)]
    items.append({"type": "line", "id": lid, "who": who, "emo": emo, "text": text, "t0": round(cur, 3), "t1": round(cur + d, 3), "env": env, "vow": vow})
    nxt = next((x for x in rows[n + 1:] if x[0] != "CARD"), None)
    gap = .22 if (nxt and nxt[1] == who and rows[n + 1][0] != "CARD") else .32
    cur += d + gap + POST.get(lid, 0)
t0 = cur + .4
items.append({"type": "card", "id": "end", "title": "ЧТО ЕСЛИ ЛАБ", "sub": "Спасибо за просмотр!", "t0": round(t0, 3), "t1": round(t0 + 4.6, 3)})
dur = round(t0 + 4.6 + .4, 3)
json.dump({"dur": dur, "fps": FPS, "items": items}, open(B / "data.json", "w", encoding="utf-8"), ensure_ascii=False)
print(f"длительность {dur:.1f} с ({dur / 60:.1f} мин), реплик {sum(i['type'] == 'line' for i in items)}, нет озвучки: {missing}")

# субтитры
def ts(s):
    ms = int(round(s * 1000)); return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"
cues = []
for it in items:
    if it["type"] != "line": continue
    words = it["text"].split(); parts = [it["text"]]
    if len(it["text"]) > 90:
        half, acc = len(it["text"]) / 2, 0
        for k, w in enumerate(words):
            acc += len(w) + 1
            if acc >= half and k < len(words) - 1: parts = [" ".join(words[:k + 1]), " ".join(words[k + 1:])]; break
    a, total = it["t0"], sum(len(p) for p in parts)
    for k, p in enumerate(parts):
        b = it["t1"] if k == len(parts) - 1 else a + (it["t1"] - it["t0"]) * len(p) / total
        cues.append((a, b, (NAMES[it["who"]] + ": " if k == 0 else "") + p)); a = b
with open(B / "subs.srt", "w", encoding="utf-8") as f:
    for i, (a, b, s) in enumerate(cues, 1): f.write(f"{i}\n{ts(a)} --> {ts(b)}\n{s}\n\n")

if FINAL:
    assert missing == 0, "не все реплики озвучены"
    buf = np.zeros(int((dur + 1) * SR), np.float32)
    for t, a in voice: i = int(t * SR); buf[i:i + len(a)] += a
    pk = np.abs(buf).max(); buf *= .89 / max(pk, 1e-6)
    with wave.open(str(B / "dialogue.wav"), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((buf * 32767).astype(np.int16).tobytes())
    print("dialogue.wav записан")
