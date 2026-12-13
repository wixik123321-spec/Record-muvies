LONG = {
 "tobacco_pipe": ("tobacco_pipe", 0), "cat_grooming": ("cat_grooming", 3), "soap_bar": ("soap_bar", 1),
 "bacteria_dish": ("bacteria_dish", 1), "cat_paw": ("cat_paw", 3), "hairbrush": ("hairbrush", 4),
 "sneakers": ("sneakers", 1), "cheese": ("cheese", 0), "cat_sink": ("cat_sink", 0), "bathroom": ("bathroom", 3),
 "skin_closeup": ("skin_closeup", 2), "loofah": ("loofah", 5), "iss": ("iss", 4), "towel": ("towel", 4),
 "glass_water": ("sink_tap", 5), "desert_house": ("desert_house", 4), "adobe_ruin": ("adobe_ruin", 1),
 "bathtub": ("bathtub", 3), "vienna": ("vienna", 4), "old_hospital": ("old_hospital", 5),
 "hand_washing": ("hand_washing", 2), "shower_head": ("shower_head", 0), "sink_tap": ("sink_tap", 1),
 "towel_white": ("towel_white", 1), "laundry": ("laundry", 5), "doctor_skin": ("doctor_skin", 4),
}

if __name__ == "__main__":
    import json, shutil
    from pathlib import Path
    B = Path(__file__).resolve().parent
    cands = json.loads((B / "pd_candidates.json").read_text(encoding="utf-8"))
    out = {}
    for key, (ck, i) in LONG.items():
        shutil.copy(B / "pd_cands" / f"{ck}_{i}.jpg", B.parent / "assets" / "images" / f"{key}_0.jpg")
        out[key] = [cands[ck][i]]
    (B / "images.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(len(out), "фото")
