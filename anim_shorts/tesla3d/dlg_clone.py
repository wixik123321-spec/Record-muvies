"""Озвучка диалога несколькими голосами за одну загрузку модели Qwen3-TTS Base (клон по образцу каждого персонажа).
Запуск из venv с qwen_tts:  VENV/bin/python -I dlg_clone.py job.json
job.json: {"voices": {"tema": {"ref": "refs/tema.wav", "text": "..."}, ...},
           "items": [{"who": "tema", "text": "...", "out": "voice/t001.wav", "seed": 7}, ...]}
Готовые файлы пропускаются — чтобы переозвучить реплику, удалите её wav (и задайте другой seed)."""
import json, os, sys, time
import soundfile as sf
import torch
from qwen_tts import Qwen3TTSModel

job = json.load(open(sys.argv[1], encoding="utf-8"))
torch.set_num_threads(int(job.get("threads", 4)))
t0 = time.time()
m = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-Base", dtype=torch.float32, device_map="cpu")
prompts = {}
print("load", round(time.time() - t0, 1), flush=True)
for it in job["items"]:
    if os.path.exists(it["out"]):
        continue
    w = it["who"]
    if w not in prompts:
        v = job["voices"][w]
        prompts[w] = m.create_voice_clone_prompt(ref_audio=v["ref"], ref_text=v["text"])
    torch.manual_seed(int(it.get("seed", 7)))
    t1 = time.time()
    wavs, sr = m.generate_voice_clone(text=it["text"], language="Russian", voice_clone_prompt=prompts[w])
    sf.write(it["out"] + ".tmp.wav", wavs[0], sr); os.replace(it["out"] + ".tmp.wav", it["out"])
    print("gen", os.path.basename(it["out"]), w, round(time.time() - t1, 1), "s ->", round(len(wavs[0]) / sr, 2), "s", flush=True)
print("DONE", flush=True)
