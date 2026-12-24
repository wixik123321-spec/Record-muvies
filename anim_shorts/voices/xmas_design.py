# Голоса рождественских роликов: образцы придумывает VoiceDesign (никаких реальных людей). Запуск: /root/qwen_venv/bin/python voices/xmas_design.py
import torch, time, soundfile as sf, os
from qwen_tts import Qwen3TTSModel
torch.set_num_threads(4); R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
V = {
 "santa3d/build/refs/col": ("Полковник слушает! Что значит, кто говорит? Это военный штаб. Немедленно доложите, что у вас случилось.", "Middle-aged male military officer, about 45, deep gruff baritone, strict, commanding and dry, but warm-hearted underneath. Clear native Russian diction, no accent, medium pace."),
 "santa3d/build/refs/kid": ("Алло! Здравствуйте. А можно мне поговорить с дедушкой? Я очень-очень ждал этого целый год.", "Little child, about six years old, high thin shy sweet voice, speaking on the phone, a bit nervous and hopeful. Clear native Russian diction, no accent, slow pace."),
 "deer2d/build/refs/fem": ("Привет! Сейчас расскажу одну вещь, которую от нас скрывали с самого детства. Готовы? Тогда слушайте внимательно.", "Young woman, about 28, warm bright witty voice, playful storyteller sharing gossip with a friend, slightly smiling. Clear native Russian diction, no accent, lively medium-fast pace."),
 "deer2d/build/refs/komet": ("Ну наконец-то! Всю ночь работаю, и хоть бы кто-нибудь спасибо сказал. Ладно, поехали дальше.", "Adult woman, about 45, low husky ironic voice, tired but funny, deadpan sarcasm, comedic character. Clear native Russian diction, no accent, medium pace."),
}
m = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign", dtype=torch.bfloat16, device_map="cpu")
for s in (7, 21, 33):
    for k, (text, ins) in V.items():
        o = f"{R}/{k}_{s}.wav"
        if os.path.exists(o): continue
        t = time.time(); torch.manual_seed(s); w, sr = m.generate_voice_design(text=text, instruct=ins, language="Russian", max_new_tokens=300)
        sf.write(o, w[0], sr); print(k, s, round(time.time() - t, 1), round(len(w[0]) / sr, 2), flush=True)
print("DONE")
