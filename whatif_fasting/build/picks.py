LONG = {
    "dundee": ("dundee", 4), "empty_plate": ("empty_plate", 2), "tea_cup": ("tea_cup", 1), "vitamins": ("vitamins", 1),
    "scale": ("scale", 4), "cat_eating": ("cat_eating", 4), "clock": ("clock", 4), "bread": ("bread", 4),
    "fridge": ("fridge", 4), "butter": ("butter", 3), "brain": ("brain", 1), "microscope": ("microscope", 4),
    "yeast": ("yeast", 0), "potatoes": ("potatoes", 2), "soup_bowl": ("soup_bowl", 1), "glass_water": ("glass_water", 5),
    "hospital_drip": ("hospital_drip", 2), "penguin": ("penguin", 0), "bear": ("bear", 2), "cat_sleepy": ("cat_sleepy", 4),
    "salad": ("salad", 3), "eggs": ("eggs", 1), "doctor": ("doctor", 0), "breakfast": ("breakfast", 0),
    "fish_plate": ("fish_plate", 4),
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
