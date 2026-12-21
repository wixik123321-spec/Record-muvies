import json, sys, time, torch, soundfile as sf
from qwen_tts import Qwen3TTSModel
torch.set_num_threads(6)
out = sys.argv[1]
V = json.load(open(sys.argv[2]))
m = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign", dtype=torch.float32, device_map="cpu")
for v in V["voices"]:
    t1 = time.time(); torch.manual_seed(v.get("seed", 7))
    wavs, sr = m.generate_voice_design(text=V["text"], instruct=v["ins"], language="Russian")
    sf.write(f"{out}/{v['id']}.wav", wavs[0], sr)
    print(v["id"], round(time.time() - t1, 1), "s ->", round(len(wavs[0]) / sr, 2), "s", flush=True)
