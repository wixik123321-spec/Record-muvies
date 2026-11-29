"""Поиск фото для шортса «Что если все люди исчезнут?» в PD12M (pd_search.py)."""
PD_QUERIES = {
    "crowd": {"all": [r"crowd|crowded|busy street|many people|large group of people", r"street|square|city|crosswalk|sidewalk"],
              "not": r"protest|rally|march|banner|flag|black and white|old photo|sepia|parade|concert|stadium|festival"},
    "city_empty": {"all": [r"empty|deserted|no people", r"street|road|avenue|square|intersection", r"skyscrapers|tall buildings|high-rise|downtown"],
                   "not": r"black and white|old photo|sepia"},
    "subway": {"all": [r"subway|metro", r"station|platform"], "not": r"people|\bman\b|woman|crowd|passengers|person|map|logo|escalator"},
    "subway_tunnel": {"all": [r"tunnel", r"subway|metro|underground|railway|rail tracks|train tracks"],
                      "not": r"people|\bman\b|woman|person|\bcar\b|cars|road|highway"},
    "flood": {"all": [r"flooded|flooding|under water|submerged", r"street|road|tunnel|station|stairs|underpass|basement"],
              "not": r"people|\bman\b|woman|person|boat|\bcar\b|cars"},
    "pripyat": {"all": [r"pripyat|prypiat|chernobyl|chornobyl"],
                "not": r"monument|memorial|sculpture|statue|map|sign|cross|church|reactor|power plant|nuclear power|people"},
    "ferris_wheel": [r"ferris wheel", r"abandoned|rusty|rusted|forest|overgrown"],
    "overgrown": {"all": [r"abandoned|derelict|ruined", r"overgrown|ivy|vines|trees growing|plants growing|covered in plants|covered with plants"],
                  "not": r"people|\bman\b|woman|person"},
    "wolf": {"all": [r"\bwol(f|ves)\b"], "not": r"spider|book|statue|sculpture|fish|eel|sign|logo|costume|mask|toy|museum|stuffed|"
                                                 r"taxidermy|husky|text|wolfsburg|wolfgang|cage|fence|zoo"},
    "elk": {"all": [r"\b(moose|elk)\b"], "not": r"statue|sign|logo|museum|stuffed|taxidermy|toy|mounted|wall|text|cage|fence|zoo"},
    "ruins_roots": {"all": [r"ta prohm|angkor|ruins|temple", r"tree roots|roots|tree growing|trees growing|banyan|strangler|overgrown"],
                    "not": r"carving|statue|buddha|relief|people|\bman\b|woman|person"},
    "rushmore": {"all": [r"rushmore"], "not": r"black and white|map|sign|coin|stamp|logo"},
    "voyager": [r"voyager"],
    "golden_record": [r"golden record|gold(en)? (disc|disk|record)|phonograph record", r"voyager|nasa|space|gold"],
    "earth_space": {"all": [r"\bearth\b", r"from space|in space|from orbit|orbit|outer space"],
                    "not": r"map|globe|painting|rendering|model|earthquake|earthwork|toy|ball"},
    "milky_way": {"all": [r"milky way|night sky filled with stars|starry sky"],
                  "not": r"mountain|tree|lake|telescope|\bman\b|person|building|house|tent|water|road|car|vest|fan|flag"},
}
PD_BAD = (r"painting|drawing|engraving|lithograph|sketch|diagram|poster|postcard|stamp|cartoon|watercolor|etching|"
          r"woodcut|print of|map of|spider|insect|logo|coin|miniature|lego|figurine")
ASSETS = {k: k for k in PD_QUERIES}
