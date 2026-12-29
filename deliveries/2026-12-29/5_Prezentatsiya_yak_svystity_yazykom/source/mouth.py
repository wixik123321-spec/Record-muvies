"""Схеми рота: розріз збоку (обличчя дивиться ліворуч), губи спереду, язик згори. Без тексту: підписи — окремими <p>."""
INK, TONGUE, AIR, AIR2, SKIN, SKIN2, LIP, TOOTH, CAVE = "#12302E", "#D9484F", "#6CC6FF", "#1860BE", "#F5D3BC", "#E3AE90", "#BF6A61", "#FFFDF4", "#1D4340"
def spl(p, close=True):
    n = len(p); g = (lambda i: p[i % n]) if close else (lambda i: p[max(0, min(n - 1, i))]); d = f"M{p[0][0]:g} {p[0][1]:g}"
    for i in range(n if close else n - 1):
        a, b, c, e = g(i - 1), g(i), g(i + 1), g(i + 2)
        d += f"C{b[0] + (c[0] - a[0]) / 6:.1f} {b[1] + (c[1] - a[1]) / 6:.1f} {c[0] - (e[0] - b[0]) / 6:.1f} {c[1] - (e[1] - b[1]) / 6:.1f} {c[0]:g} {c[1]:g}"
    return d + ("Z" if close else "")
PALATE = [(262, 296), (285, 268), (330, 232), (400, 205), (480, 198), (560, 210), (630, 245), (680, 300), (702, 352)]
ROOT = [(660, 480), (650, 580), (606, 620), (520, 592), (430, 562)]
TONGUES = {
 "rest": [(272, 408), (290, 374), (340, 350), (420, 334), (510, 326), (590, 344), (640, 400)] + ROOT + [(350, 520), (298, 466)],
 "low": [(268, 410), (284, 380), (338, 352), (400, 306), (470, 262), (545, 250), (612, 284), (650, 370)] + ROOT + [(350, 520), (296, 470)],
 "ridge": [(286, 326), (300, 296), (340, 272), (400, 252), (470, 246), (548, 262), (614, 310), (650, 390)] + ROOT + [(376, 500), (328, 420), (300, 362)],
 "back": [(356, 398), (366, 358), (404, 312), (462, 268), (536, 252), (604, 280), (648, 360)] + ROOT + [(392, 508), (366, 446)],
 "t_palate": [(352, 240), (374, 226), (404, 242), (440, 292), (510, 322), (590, 340), (642, 400)] + ROOT + [(372, 520), (346, 440), (352, 350), (346, 282)],
 "t_teeth": [(268, 312), (286, 290), (318, 290), (372, 306), (440, 318), (520, 322), (596, 342), (644, 400)] + ROOT + [(364, 510), (318, 430), (286, 356)],
 "t_low": [(267, 414), (284, 384), (330, 362), (410, 338), (510, 326), (590, 344), (640, 400)] + ROOT + [(350, 524), (290, 474)],
 "t_lip": [(152, 384), (166, 356), (214, 344), (270, 346), (340, 338), (420, 330), (510, 326), (590, 344), (640, 400)] + ROOT + [(360, 520), (304, 440), (268, 372), (214, 369), (178, 392), (160, 400)]}
UP = {"rest": "M170 242C158 262 144 282 146 306C148 332 176 344 200 334C212 328 214 300 214 246Z", "tight": "M172 242C168 262 164 284 168 306C172 330 196 342 224 338C228 332 214 312 214 246Z",
      "smile": "M172 242C172 258 170 274 172 288C176 306 196 312 214 308L214 246Z", "pucker": "M170 242C156 262 118 290 108 314C104 332 122 342 144 337C170 331 196 322 214 326L214 246Z"}
LO = {"rest": "M186 456C164 438 142 412 146 388C150 362 182 354 204 364C214 370 214 400 214 460Z", "tight": "M186 456C176 432 172 404 184 384C196 364 226 351 256 354C274 357 274 374 262 382C250 368 226 366 216 392L214 462Z",
      "smile": "M186 456C174 440 164 424 170 410C178 396 200 394 214 400L214 460Z", "pucker": "M186 456C150 440 112 418 106 392C104 376 122 366 144 371C170 377 196 386 214 382L214 460Z"}
AIRS = {"back": "M716 640C716 500 702 330 622 258C560 204 468 206 408 250C356 288 322 316 288 336", "ridge": "M716 640C716 500 702 330 622 256C550 200 440 204 366 236C312 262 296 290 272 328C256 350 232 354 172 354",
        "low": "M716 640C716 500 702 320 622 252C566 206 484 212 420 252C360 292 320 334 270 350C236 356 170 354 92 354"}
def side(uid, w, h, s, tx, ty, lips="rest", tongue="rest", air=None, waves=False, alt="", extra="", wave_col=AIR2, style="position:absolute; left:0; top:0", eye=True):
    q = [f'<svg aria-label="{alt}" width="{w}" height="{h}" viewBox="0 0 {w} {h}" style="{style}"><defs><marker id="ah{uid}" orient="auto" markerWidth="4" markerHeight="4" refX="1.4" refY="2" overflow="visible"><path d="M0 0L4 2L0 4Z" fill="{AIR}"/></marker></defs><g transform="translate({tx} {ty}) scale({s})">']
    top = "M262 -140C240 -100 226 -52 232 -8C236 14 238 26 230 46C222 72 214 88 204 106C184 142 146 168 108 190C92 200 98 222 122 226C146 229 160 230 170 244"
    bot = "M188 454C176 462 170 470 168 480C156 498 146 520 154 548C164 588 214 606 270 614C350 626 420 652 452 720C470 780 470 840 466 940"
    q.append(f'<path d="{top}L204 300L204 420L188 454{bot[8:]}L900 940L900 -140Z" fill="{SKIN}"/>')
    if eye: q.append(f'<path d="M318 26C336 44 366 46 388 30" fill="none" stroke="{INK}" stroke-width="7" stroke-linecap="round"/><path d="M304 -28C332 -48 372 -46 398 -26" fill="none" stroke="{INK}" stroke-width="9" stroke-linecap="round"/>')
    # рот і горло
    q.append(f'<path d="{spl(PALATE, False)}C712 374 732 374 736 350C744 306 762 268 792 236L792 940L644 940C644 780 632 660 596 602L330 560C286 530 262 480 262 430L204 424L204 316Z" fill="{CAVE}"/>')
    q.append(f'<path d="{spl(PALATE, False)}" fill="none" stroke="{SKIN2}" stroke-width="16" stroke-linecap="round"/>')
    q.append(f'<path d="M214 430L262 430C268 474 292 514 340 542L420 568L600 604L560 640L300 616L200 560Z" fill="{SKIN}"/>')
    t = f'<path d="{spl(TONGUES[tongue])}" fill="{TONGUE}" stroke="{INK}" stroke-width="5" stroke-linejoin="round"/>'
    teeth = f'<path d="M214 246L262 246L262 292C262 318 250 338 236 338C222 338 214 318 214 292Z" fill="{TOOTH}" stroke="{INK}" stroke-width="5" stroke-linejoin="round"/><path d="M214 470L262 470L262 418C262 392 252 374 238 374C224 374 214 392 214 418Z" fill="{TOOTH}" stroke="{INK}" stroke-width="5" stroke-linejoin="round"/>'
    lp = f'<path d="{UP[lips]}" fill="{LIP}" stroke="{INK}" stroke-width="5" stroke-linejoin="round"/><path d="{LO[lips]}" fill="{LIP}" stroke="{INK}" stroke-width="5" stroke-linejoin="round"/>'
    q.append(teeth + lp + t if tongue == "t_lip" else t + teeth + lp)
    q.append(f'<path d="{top}" fill="none" stroke="{INK}" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/><path d="{bot}" fill="none" stroke="{INK}" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/>')
    if air: q.append(f'<path d="{AIRS[air]}" fill="none" stroke="{AIR}" stroke-width="10" stroke-linecap="round" stroke-dasharray="26 18" marker-end="url(#ah{uid})"><animate attributeName="stroke-dashoffset" from="176" to="0" dur="2.4s" repeatCount="4"/></path>')
    if waves: q.append("".join(f'<path d="M{x} {352 - r}A{r * 1.35:g} {r * 1.35:g} 0 0 0 {x} {352 + r}" fill="none" stroke="{wave_col}" stroke-width="9" stroke-linecap="round"/>' for x, r in ((126, 26), (90, 52), (54, 78))))
    return "".join(q) + "</g>" + extra + "</svg>"
def arrow(x1, y1, x2, y2, col=INK, w=8, both=False):
    import math
    a = math.atan2(y2 - y1, x2 - x1); L = 26
    hd = lambda x, y, a: f'<path d="M{x:.0f} {y:.0f}L{x - L * math.cos(a - .5):.0f} {y - L * math.sin(a - .5):.0f}M{x:.0f} {y:.0f}L{x - L * math.cos(a + .5):.0f} {y - L * math.sin(a + .5):.0f}" fill="none" stroke="{col}" stroke-width="{w}" stroke-linecap="round"/>'
    return f'<path d="M{x1} {y1}L{x2} {y2}" stroke="{col}" stroke-width="{w}" stroke-linecap="round"/>' + hd(x2, y2, a) + (hd(x1, y1, a + math.pi) if both else "")
def front(alt):
    st = f'stroke="{INK}" stroke-width="6" stroke-linejoin="round"'
    q = [f'<svg aria-label="{alt}" width="960" height="1080" viewBox="0 0 960 1080" style="position:absolute; left:0; top:0">']
    for dy in (0, 490): q.append(f'<path d="M424 {150 + dy}C410 {186 + dy} 446 {198 + dy} 462 {184 + dy}C474 {196 + dy} 486 {196 + dy} 498 {184 + dy}C514 {198 + dy} 550 {186 + dy} 536 {150 + dy}" fill="none" stroke="{SKIN2}" stroke-width="8" stroke-linecap="round"/>')
    q.append(f'<g transform="translate(480 330) scale(1.3) translate(-480 -330)"><path d="M346 321C420 312 540 312 614 321C540 332 420 332 346 321Z" fill="{CAVE}"/><path d="M340 320C390 280 446 274 480 290C514 274 570 280 620 320C570 316 520 314 480 319C440 314 390 316 340 320Z" fill="{LIP}" {st}/><path d="M340 320C390 324 440 326 480 324C520 326 570 324 620 320C590 376 536 392 480 392C424 392 370 376 340 320Z" fill="{LIP}" {st}/></g>')
    q.append(f'<path d="M262 800C350 776 420 770 480 770C540 770 610 776 698 800C610 814 540 818 480 818C420 818 350 814 262 800Z" fill="{CAVE}" {st}/><path d="M352 783C400 774 440 772 480 772C520 772 560 774 608 783C570 794 530 797 480 797C430 797 390 794 352 783Z" fill="{TOOTH}"/>')
    q.append(f'<path d="M236 800C340 752 420 734 480 744C540 734 620 752 724 800C610 778 540 772 480 772C420 772 350 778 236 800Z" fill="{LIP}" {st}/><path d="M236 800C350 814 420 816 480 816C540 816 610 814 724 800C620 838 550 846 480 846C410 846 340 838 236 800Z" fill="{LIP}" {st}/>')
    q.append(f'<path d="M196 746C176 780 176 822 196 856M764 746C784 780 784 822 764 856" fill="none" stroke="{SKIN2}" stroke-width="8" stroke-linecap="round"/>' + arrow(160, 800, 76, 794, AIR2, 11) + arrow(800, 800, 884, 794, AIR2, 11))
    return "".join(q) + "</svg>"
def topv(alt):
    arch = "M212 1130L212 900C204 560 262 306 480 300C698 306 756 560 748 900L748 1130"
    q = [f'<svg aria-label="{alt}" width="960" height="1080" viewBox="0 0 960 1080" style="position:absolute; left:0; top:0"><path d="{arch}Z" fill="{CAVE}"/><path d="{arch}" fill="none" stroke="{INK}" stroke-width="100"/><path d="{arch}" fill="none" stroke="{TOOTH}" stroke-width="88"/><path d="{arch}" fill="none" stroke="{INK}" stroke-width="88" stroke-dasharray="5 74" stroke-dashoffset="-20"/>']
    q.append(f'<path d="M262 1090C246 900 246 760 268 660C292 556 380 492 480 490C580 492 668 556 692 660C714 760 714 900 698 1090Z" fill="{TONGUE}" stroke="{INK}" stroke-width="6"/><path d="M480 1080C470 900 470 700 480 560" fill="none" stroke="#A8323A" stroke-width="34" stroke-linecap="round"/>')
    q.append(f'<path d="M246 420C290 280 390 226 480 226C570 226 670 280 714 420C680 412 640 372 590 362C550 354 410 354 370 362C320 372 280 412 246 420Z" fill="{LIP}" stroke="{INK}" stroke-width="6" stroke-linejoin="round"/>')
    q.append(f'<path d="M480 1060L480 408" stroke="{AIR}" stroke-width="12" stroke-linecap="round" stroke-dasharray="28 20"><animate attributeName="stroke-dashoffset" from="192" to="0" dur="2.4s" repeatCount="4"/></path><path d="M480 384L456 424L504 424Z" fill="{AIR}"/>' + arrow(592, 392, 592, 506, TOOTH, 7, True))
    q.append(arrow(330, 760, 272, 760, TOOTH, 9) + arrow(630, 760, 688, 760, TOOTH, 9))
    return "".join(q) + "</svg>"

def leader(x1, y1, x2, y2):
    """Вказівник зі світлою облямівкою: видно і на шкірі, і на темному тлі. x1,y1 — куди вказує."""
    return f'<path d="M{x1} {y1}L{x2} {y2}" stroke="{TOOTH}" stroke-width="10" stroke-linecap="round"/><path d="M{x1} {y1}L{x2} {y2}" stroke="{INK}" stroke-width="4" stroke-linecap="round"/><circle cx="{x1}" cy="{y1}" r="10" fill="{TOOTH}" stroke="{INK}" stroke-width="4"/>'
