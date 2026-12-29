# English Short in reels style: «A 7-year-old survived the tallest wave ever recorded» (Lituya Bay, Alaska, 1958).
# Facts: on 9 July 1958 (~10:15 pm) a M7.8 quake on the Fairweather Fault dropped ~30 million m³ of rock into
# Lituya Bay; the splash stripped forest up to 524 m (1,720 ft) — higher than the Empire State Building (443 m
# with antenna). Howard Ulrich and his 7-year-old son Howard Jr. ("Sonny") were anchored on the Edrie; he steered
# into the wave, the anchor chain snapped, both survived (University of Alaska Fairbanks; Live Science).
from pathlib import Path

C = Path("/home/user/Record-muvies/reels_megawave_en/build/pd_cands")

LINES = [
    ("This wave splashed higher than the Empire State Building, and a seven-year-old boy survived it.",
     [(C / "empire_state_1.jpg", 0.5, 0.5, 1.0), (C / "wave_crash_5.jpg", 0.5, 0.5, 1.0)]),
    ("July ninth, nineteen fifty-eight. Lituya Bay, Alaska. Howard Ulrich and his son anchor their fishing boat for the night.",
     [(C / "mountain_forest_3.jpg", 0.55, 0.5, 1.0), (C / "boat_anchor_3.jpg", 0.4, 0.5, 1.0)]),
    ("At ten fifteen p.m., an earthquake drops thirty million cubic meters of rock into the bay.",
     [(C / "rockfall_1.jpg", 0.5, 0.5, 1.0)]),
    ("The splash strips the forest off the slope, five hundred twenty-four meters up.",
     [(C / "mountain_forest_2.jpg", 0.6, 0.5, 1.0)]),
    ("Then the wave heads for the boat.", [(C / "wave_lighthouse_1.jpg", 0.5, 0.5, 1.0)]),
    ("Howard steers straight into it. The boat rides up the wave, and the anchor chain snaps.",
     [(C / "wave_lighthouse_2.jpg", 0.55, 0.5, 1.0), (C / "anchor_chain_2.jpg", 0.5, 0.5, 1.0)]),
    ("Father and son make it out alive.", [(C / "calm_bay_5.jpg", 0.5, 0.5, 1.0)]),
    ("Would you have turned into the wave? Tell me in the comments.", [(C / "wave_lighthouse_3.jpg", 0.4, 0.5, 1.0)]),
]
TOP_BADGE = "THE TALLEST WAVE EVER RECORDED"
STAMPS = {1: "JULY 9, 1958", 2: "10:15 PM", 3: "524 M · 1,720 FT"}
LANG = "en"
VOICE = "af_heart"
MOOD = "tense"
SPEED = 1.0
