"""Озвучка клонированным голосом Qwen3-TTS Base (Apache-2.0). Запуск из venv с qwen_tts:
    VENV/bin/python qwen_clone.py job.json
job.json: {"ref_audio": "ref.wav", "ref_text": "...", "seed": 7,
           "items": [{"text": "...", "out": "p00.wav"}, ...]}
Голос берётся из короткого образца (ref_audio + его точный текст), поэтому во всех кусках он один и тот же —
в отличие от VoiceDesign, который каждый раз создаёт голос заново. Готовые файлы (out уже есть) пропускаются.
Необязательно: "dtype" (float32 | bfloat16 — втрое быстрее), "max_new_tokens" (12,5 на секунду речи; защита от зацикливания)."""
import json, os, sys, time
import soundfile as sf
import torch
from qwen_tts import Qwen3TTSModel

job = json.load(open(sys.argv[1], encoding="utf-8"))
torch.set_num_threads(int(job.get("threads", 4)))
t0 = time.time()
m = Qwen3TTSModel.from_pretrained(job.get("model", "Qwen/Qwen3-TTS-12Hz-1.7B-Base"), dtype=getattr(torch, job.get("dtype", "float32")), device_map="cpu")
prompt = m.create_voice_clone_prompt(ref_audio=job["ref_audio"], ref_text=job["ref_text"])
print("load", round(time.time() - t0, 1), flush=True)
for it in job["items"]:
    if os.path.exists(it["out"]):
        continue
    torch.manual_seed(int(it.get("seed", job.get("seed", 7))))
    t1 = time.time()
    wavs, sr = m.generate_voice_clone(text=it["text"], language=job.get("language", "Russian"), voice_clone_prompt=prompt,
                                      **({"max_new_tokens": int(it.get("max_new_tokens", job["max_new_tokens"]))} if "max_new_tokens" in job else {}))
    sf.write(it["out"] + ".tmp.wav", wavs[0], sr); os.replace(it["out"] + ".tmp.wav", it["out"])
    print("gen", os.path.basename(it["out"]), round(time.time() - t1, 1), "s ->", round(len(wavs[0]) / sr, 2), "s", flush=True)
