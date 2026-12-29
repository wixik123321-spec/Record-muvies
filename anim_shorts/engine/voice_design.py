"""Несколько реплик голосами Qwen3-TTS VoiceDesign за одну загрузку модели (Apache-2.0). Запуск из venv с qwen_tts:
    VENV/bin/python -I voice_design.py job.json
job.json: {"items": [{"text": "...", "instruct": "описание голоса", "seed": 7, "out": "x.wav"}, ...]}; готовые out пропускаются."""
import json, os, sys, time
import soundfile as sf
import torch
from qwen_tts import Qwen3TTSModel

job = json.load(open(sys.argv[1], encoding="utf-8"))
torch.set_num_threads(int(job.get("threads", 4)))
t0 = time.time()
m = Qwen3TTSModel.from_pretrained(job.get("model", "Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign"), dtype=getattr(torch, job.get("dtype", "float32")), device_map="cpu")
print("load", round(time.time() - t0, 1), flush=True)
for it in job["items"]:
    if os.path.exists(it["out"]):
        continue
    torch.manual_seed(int(it.get("seed", 7)))
    t1 = time.time()
    wavs, sr = m.generate_voice_design(text=it["text"], instruct=it["instruct"], language=job.get("language", "Russian"),
                                            max_new_tokens=int(it.get("max_new_tokens", job.get("max_new_tokens", 2048))))
    sf.write(it["out"], wavs[0], sr)
    print("gen", os.path.basename(it["out"]), round(time.time() - t1, 1), "s ->", round(len(wavs[0]) / sr, 2), "s", flush=True)
