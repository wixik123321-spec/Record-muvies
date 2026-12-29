"""Озвучка несколькими голосами и несколькими дублями за одну загрузку Qwen3-TTS Base (клон по образцам).
VENV/bin/python -I voices_gen.py job.json
job.json: {"dtype": "bfloat16", "max_new_tokens": 420, "voices": {"narr": {"ref": "…wav", "text": "…"}},
           "items": [{"who": "narr", "text": "…", "out": "takes/n01_7.wav", "seed": 7}]}
Готовые файлы пропускаются; список items можно дополнять, пока идёт генерация (job.json перечитывается)."""
import json, os, sys, time
import soundfile as sf
import torch
from qwen_tts import Qwen3TTSModel

J = sys.argv[1]; job = json.load(open(J, encoding="utf-8")); torch.set_num_threads(int(job.get("threads", 4))); t0 = time.time()
m = Qwen3TTSModel.from_pretrained(job.get("model", "Qwen/Qwen3-TTS-12Hz-1.7B-Base"), dtype=getattr(torch, job.get("dtype", "float32")), device_map="cpu")
print("load", round(time.time() - t0, 1), flush=True); prompts = {}
while True:
    job = json.load(open(J, encoding="utf-8")); it = next((i for i in job["items"] if not os.path.exists(i["out"])), None)
    if it is None: break
    w = it["who"]
    if w not in prompts: v = job["voices"][w]; prompts[w] = m.create_voice_clone_prompt(ref_audio=v["ref"], ref_text=v["text"])
    torch.manual_seed(int(it.get("seed", 7))); t1 = time.time()
    kw = {"max_new_tokens": int(job["max_new_tokens"])} if "max_new_tokens" in job else {}
    wavs, sr = m.generate_voice_clone(text=it["text"], language="Russian", voice_clone_prompt=prompts[w], **kw)
    sf.write(it["out"] + ".tmp.wav", wavs[0], sr); os.replace(it["out"] + ".tmp.wav", it["out"])
    print("gen", os.path.basename(it["out"]), round(time.time() - t1, 1), "s ->", round(len(wavs[0]) / sr, 2), "s", flush=True)
print("DONE", flush=True)
