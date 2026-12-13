"""Photo search for the English Short «A 7-year-old survived the tallest wave ever recorded» (PD12M)."""
NOPPL = r"people|\bman\b|woman|person|crowd|tourists?|surfer|surfing|swimmer"
PD_QUERIES = {
    "wave_crash": {"all": [r"waves?", r"crashing|breaking|huge|giant|massive|enormous|towering|storm"],
                   "not": NOPPL + r"|beach umbrella|hair|pool|painting|sand dune|wheat|field|flag"},
    "wave_lighthouse": {"all": [r"waves?", r"lighthouse|pier|seawall|breakwater|jetty|harbou?r wall"], "not": NOPPL},
    "empire_state": {"all": [r"empire state building"], "not": r"model|toy|lego|souvenir|postcard|map|night|black and white"},
    "alaska": {"all": [r"alaska|glacier bay|juneau|kenai|denali|prince william sound|tongass|sitka|valdez|seward"], "not": NOPPL + r"|map|airplane|airport|sign|street|town|ship|bus|car|smoke|oil|black and white|bear|moose|salmon|fish"},
    "boat_anchor": {"all": [r"fishing boats?|trawlers?|fishing vessel|small boat|boat", r"anchored|at anchor|moored|calm|still water|dusk|sunset|evening"],
                    "not": NOPPL + r"|painting|cruise|ferry|harbor full|marina"},
    "father_son": {"all": [r"father and (his )?son|dad and son|man and (a |his )?(young )?(boy|son)|grandfather and"], "not": r"painting|drawing|statue|sculpture"},
    "rockfall": {"all": [r"rockfall|rock ?slide|landslide|rock fall|scree|boulders? (falling|tumbling)|collapsed (cliff|mountain)"], "not": NOPPL + r"|map|sign|road|building|computer|laptop|phone|screen"},
    "mountain_forest": {"all": [r"forest|trees|conifers?|spruce|pines?", r"mountain ?side|mountains|steep|slopes?|hillside", r"fjord|lake|bay|water|inlet"], "not": NOPPL + r"|map|road|house|village|church|town|building"},
    "storm_sea": {"all": [r"stormy|rough sea|storm|choppy|swell", r"sea|ocean|waves"], "not": NOPPL + r"|painting|ship|lightning bolt hits building"},
    "boat_waves": {"all": [r"boat|ship|vessel|trawler", r"big waves|huge waves|rough sea|stormy sea|high seas|heavy seas|crashing waves"], "not": NOPPL + r"|painting|model|toy|cruise|beach"},
    "anchor_chain": {"all": [r"anchor", r"chain|rope|rusty|ship|boat"], "not": NOPPL + r"|tattoo|logo|jewelry|necklace|pendant|monument"},
    "calm_bay": {"all": [r"bay|fjord|inlet|lake", r"sunrise|dawn|morning mist|misty|calm water|still water"], "not": NOPPL + r"|map|town|city"},
}
PD_BAD = (r"painting|drawing|illustration|engraving|lithograph|sketch|diagram|poster|postcard|stamp|cartoon|"
          r"watercolor|etching|woodcut|print of|map of|logo|coin|toy|miniature|lego|figurine")
ASSETS = {k: k for k in PD_QUERIES}
