"""Генерация речи Qwen3-TTS VoiceDesign (Apache-2.0). Запуск из venv с qwen_tts:
    VENV/bin/python qwen_gen.py job.json
job.json: {"text": "...", "instruct": "...", "seed": 7, "out": "voice_raw.wav"}
Весь текст озвучивается одним вызовом — голос и манера одинаковые от начала до конца."""
import json, sys, time
import soundfile as sf
import torch
from qwen_tts import Qwen3TTSModel

job = json.load(open(sys.argv[1], encoding="utf-8"))
torch.set_num_threads(int(job.get("threads", 4)))
torch.manual_seed(int(job.get("seed", 7)))
t0 = time.time()
m = Qwen3TTSModel.from_pretrained(job.get("model", "Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign"),
                                  dtype=torch.float32, device_map="cpu")
print("load", round(time.time() - t0, 1), flush=True)
t1 = time.time()
wavs, sr = m.generate_voice_design(text=job["text"], instruct=job["instruct"], language=job.get("language", "Russian"))
sf.write(job["out"], wavs[0], sr)
print("gen", round(time.time() - t1, 1), "s ->", round(len(wavs[0]) / sr, 2), "s audio, sr", sr, flush=True)
