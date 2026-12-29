import torch, time, soundfile as sf
from qwen_tts import Qwen3TTSModel
torch.set_num_threads(4); O='/home/user/Record-muvies/anim_shorts/tower2d/build/takes/'; import os; os.makedirs(O,exist_ok=True)
m=Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign",dtype=torch.bfloat16,device_map="cpu")
for s in (7,21,33):
    t=time.time(); torch.manual_seed(s); w,sr=m.generate_voice_design(text="Господа, это государственная тайна. Башню сносят. Семь тысяч тонн железа получит один из вас.",instruct="Suave, velvety male voice, about 35 years old, charming and elegant, speaking in a low confidential tone as if sharing a secret. Confident, slightly smiling. Clear native Russian diction, no accent, medium pace.",language="Russian",max_new_tokens=420)
    sf.write(O+f"s05_{s}.wav",w[0],sr); print(s,round(time.time()-t,1),round(len(w[0])/sr,2),flush=True)
