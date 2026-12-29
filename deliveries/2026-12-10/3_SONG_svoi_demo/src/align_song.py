import json, re, sys, difflib
from faster_whisper import WhisperModel
norm = lambda w: re.sub(r"[^а-яё0-9]", "", w.lower().replace("ё", "е"))
lines = [re.sub(r"\[[^\]]+\]", "", l).strip() for l in open("lyrics.txt", encoding="utf-8").read().splitlines() if l.strip()]
lw = [(norm(w), i) for i, l in enumerate(lines) for w in l.split() if norm(w)]
model = WhisperModel("small", device="cpu", compute_type="int8")
for take in sys.argv[1:]:
    import subprocess, numpy as np
    pcm = np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",take,"-ac","1","-ar","16000","-f","f32le","-"],capture_output=True).stdout, np.float32)
    segs, _ = model.transcribe(pcm, language="ru", word_timestamps=True, beam_size=5)
    ws = [(norm(w.word), w.start, w.end) for s in segs for w in s.words if norm(w.word)]
    sm = difflib.SequenceMatcher(None, [a for a, _ in lw], [a for a, _, _ in ws], autojunk=False)
    match = {}
    for a, b, n in sm.get_matching_blocks():
        for k in range(n):
            match[a + k] = b + k
    ratio = len(match) / len(lw)
    out = []
    for i in range(len(lines)):
        idx = [j for j, (_, li) in enumerate(lw) if li == i]
        m = [match[j] for j in idx if j in match]
        out.append({"i": i, "text": lines[i], "start": ws[m[0]][1] if m else None, "end": ws[m[-1]][2] if m else None,
                    "matched": f"{len(m)}/{len(idx)}"})
    print(take, f"match {ratio:.0%}")
    heard = " ".join(a for a, _, _ in ws)
    for o in out:
        print(f"{o['i']:2d} {o['start'] and round(o['start'],2)}-{o['end'] and round(o['end'],2)} {o['matched']:>6} {o['text'][:50]}")
    json.dump(out, open(take.replace(".mp3", "_lines.json"), "w"), ensure_ascii=False, indent=1)
    open(take.replace(".mp3", "_heard.txt"), "w").write(heard)
