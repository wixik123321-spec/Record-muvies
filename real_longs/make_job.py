"""script.json → job.json для qwen_clone.py (текст озвучки без разметки кадров и кавычек)."""
import json, re, sys
d = json.load(open(sys.argv[1], encoding="utf-8"))
build = sys.argv[2]
def tts_text(t):
    t = t.replace("|", " ").replace("«", "").replace("»", "").replace("…", "...")
    return re.sub(r"\s+", " ", t).strip()
items = [{"text": tts_text(it.get("tts", it["text"])), "out": f"{build}/voice/{it['id']}.wav", **({"seed": it["seed"]} if "seed" in it else {})}
         for it in d["items"] if it["kind"] == "narr"]
job = {"ref_audio": f"{build}/ref.wav",
       "ref_text": "Внизу — узкий пляж, куда просто так не спуститься. Пожарные уже готовились лезть вниз на верёвках, но начинало темнеть. И тогда прилетел вертолёт береговой охраны.",
       "seed": 7, "threads": 4, "items": items}
json.dump(job, open(f"{build}/job.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(items), "items")
