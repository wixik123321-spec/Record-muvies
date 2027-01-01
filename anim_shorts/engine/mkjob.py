"""python3 mkjob.py id=seed,seed … — дописывает дубли в engine/build/job.json. Без id: первый дубль (seed 7) каждой фразы; имена папок (museum2d, tower2d) ограничивают список."""
import json, re, sys
from pathlib import Path
R = Path(__file__).resolve().parent.parent; sys.path.insert(0, str(R.parent / "real_shorts"))
from voice import parse  # noqa: E402
VD = json.loads((R / "voices/voice_designs.json").read_text())
V = {"narr": {"ref": str(R / "double2d/build/ref.wav"), "text": json.loads((R / "double2d/script.json").read_text())["ref_text"]},
     "max": {"ref": str(R / "castle3d/build/ref.wav"), "text": VD["text"]},
     "zina": {"ref": str(R / "tesla3d/build/refs/zina.wav"), "text": json.loads((R / "tesla3d/build/refs/texts.json").read_text())["zina"]},
     "prof": {"ref": str(R / "tesla3d/build/refs/prof.wav"), "text": json.loads((R / "tesla3d/build/refs/texts.json").read_text())["prof"]}}
V["lust"] = {"ref": str(R / "tower2d/build/refs/lust.wav"), "text": "Господа, это государственная тайна. Башню сносят. Семь тысяч тонн железа получит один из вас."}  # образец придуман VoiceDesign (voices/lust_design.py)
for k, d, x in (("col", "santa3d", "Полковник слушает! Что значит, кто говорит? Это военный штаб. Немедленно доложите, что у вас случилось."), ("kid", "santa3d", "Алло! Здравствуйте. А можно мне поговорить с дедушкой? Я очень-очень ждал этого целый год."),
                ("fem", "deer2d", "Привет! Сейчас расскажу одну вещь, которую от нас скрывали с самого детства. Готовы? Тогда слушайте внимательно."), ("komet", "deer2d", "Ну наконец-то! Всю ночь работаю, и хоть бы кто-нибудь спасибо сказал. Ладно, поехали дальше.")):
    V[k] = {"ref": str(R / d / f"build/refs/{k}.wav"), "text": x}  # образцы придуманы VoiceDesign (voices/xmas_design.py)
for k, x in (("vit", "Була в мэнэ машына. Прыйихав я до дида додому. Шчэ тэмно, бля! Выходыть дид. Малый, лысый, шпакивня блыщыть!"), ("did", "Ну шо, пацаны? Йибанэм? Та я на хвылынку, бля! Шчэ по одний, и всэ. Ну шо, хлопци, клюйе?")):
    V[k] = {"ref": str(R / f"rybalka3d/build/refs/{k}.wav"), "text": x}  # українські голоси, придумані VoiceDesign (engine/build/uk_vd*.json); вимова — engine/uk2ru.py
V["bern"] = {"ref": str(R / "bar2d/build/refs/bern.wav"), "text": "Слушай, я только что такое услышал! Бросай всё и беги сюда. Кажется, мы с тобой изменим весь мир!"}  # Бернард Силвер из лонга про штрихкод, придуман VoiceDesign
L = [(i["id"], i.get("who", "narr"), i["text"], d) for d in ("quiet2d",) for i in json.loads((R / d / "script.json").read_text())["items"]]
for d in ("jobs2d", "tower2d", "museum2d", "santa3d", "deer2d", "samoa3d", "medieval2d", "rjukan3d", "stubbs2d", "lift2d", "ducks3d", "mail2d", "year2d", "turk3d", "detective2d", "rybalka3d", "can3d", "bar2d", "salut3d", "whistle3d", "nfc3d"):
    for l in (R / d / "lines.txt").read_text().splitlines():
        r = l.split("|", 2)
        if l and l[0] != "#" and r[0] != "CARD": L.append((r[0], r[1], r[2], d))
DIRS = [a for a in sys.argv[1:] if "=" not in a]  # можно ограничить папками: python3 mkjob.py museum2d [id=seed,…]
if DIRS: L = [l for l in L if l[3] in DIRS]
L = [l for l in L if l[1] in V]
F = R / "engine/build/job.json"; F.parent.mkdir(exist_ok=True); job = json.loads(F.read_text()) if F.exists() else {"items": []}
SNAP = sorted(Path("/root/.cache/huggingface/hub/models--Qwen--Qwen3-TTS-12Hz-1.7B-Base/snapshots").glob("*"))  # локальная копия: с repo-id токенизатор лезет в сеть
if SNAP: job["model"] = str(SNAP[-1])
job.update({"dtype": "bfloat16", "threads": 4, "max_new_tokens": 420, "voices": V}); want = dict(a.split("=") for a in sys.argv[1:] if "=" in a); have = {i["out"]: i for i in job["items"]}; new = []
for id_, who, text, d in L:
    if want and id_ not in want: continue
    (R / d / "build/takes").mkdir(parents=True, exist_ok=True); sp = parse(text)[0].replace("«", "").replace("»", "").replace("…", "...")
    for s in (want.get(id_, "7")).split(","):
        o = str(R / d / f"build/takes/{id_}_{s}.wav")
        if o in have: have[o].update({"who": who, "text": sp})  # ещё не озвученные ждут дальше, но с новым текстом
        else: new.append({"who": who, "text": sp, "out": o, "seed": int(s)})
job["items"] = new + job["items"] if want else job["items"] + new  # пересъёмки — вне очереди
F.write_text(json.dumps(job, ensure_ascii=False, indent=1)); print(len(job["items"]), "дублей")
