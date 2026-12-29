"""Оформление канала: логотип 800×800, шапка 2560×1440, водяной знак 150×150 и макет просмотра.

python make_branding.py ПАПКА_ВЫВОДА [НАЗВАНИЕ_БЕЛОЕ] [НАЗВАНИЕ_ЦВЕТНОЕ]
Фото для шапки — только CC0 (PD12M) из папок проектов.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops

ROOT = Path(__file__).resolve().parent.parent
OUT = Path(sys.argv[1] if len(sys.argv) > 1 else "out")
OUT.mkdir(parents=True, exist_ok=True)
NAME_W = sys.argv[2] if len(sys.argv) > 2 else "ЧТО ЕСЛИ"
NAME_C = sys.argv[3] if len(sys.argv) > 3 else "ЛАБ"
FONT = "/usr/share/fonts/opentype/inter/"
CYAN, PINK, YEL = (46, 230, 255), (255, 61, 139), (255, 214, 40)


def F(name, size):
    return ImageFont.truetype(FONT + name + ".otf", int(size))


MID = (140, 70, 255)


def lin_grad(w, h, c1, c2, diag=True, mid=MID):
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    t = (x / max(w - 1, 1) * 0.65 + y / max(h - 1, 1) * 0.35) if diag else x / max(w - 1, 1)
    t = np.clip(t, 0, 1)[..., None]
    c1, c2 = np.array(c1, np.float32), np.array(c2, np.float32)
    if mid is None:
        a = c1 * (1 - t) + c2 * t
    else:
        m = np.array(mid, np.float32)
        a = np.where(t < 0.5, c1 * (1 - t * 2) + m * (t * 2), m * (2 - t * 2) + c2 * (t * 2 - 1))
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGB")


def flask_icon(S, stroke=0.045, glow=True):
    """Неоновая колба с «?» на прозрачном фоне, размер S×S."""
    w = S * stroke

    def shape(d):
        m = Image.new("L", (S, S), 0)
        dr = ImageDraw.Draw(m)
        cx, cy, r = S * 0.5, S * 0.6, S * 0.27
        dr.ellipse((cx - r - d, cy - r - d, cx + r + d, cy + r + d), fill=255)
        dr.rectangle((cx - S * 0.075 - d, S * 0.19 - d, cx + S * 0.075 + d, cy - r * 0.6), fill=255)
        dr.rounded_rectangle((cx - S * 0.115 - d, S * 0.135 - d, cx + S * 0.115 + d, S * 0.2 + d), radius=S * 0.025 + max(d, 0), fill=255)
        return m

    outer, inner = shape(w / 2), shape(-w / 2)
    ring = ImageChops.subtract(outer, inner)
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    # жидкость
    y, x = np.mgrid[0:S, 0:S].astype(np.float32)
    level = S * 0.64 + S * 0.012 * np.sin(x / S * 14)
    liq = (y > level).astype(np.float32) * (np.asarray(inner, np.float32) / 255)
    lg = np.asarray(lin_grad(S, S, CYAN, (150, 60, 255), mid=None), np.float32)
    la = np.dstack([lg, liq * 150]).astype(np.uint8)
    img.alpha_composite(Image.fromarray(la, "RGBA"))
    # пузырьки
    d = ImageDraw.Draw(img)
    for bx, by, br in ((0.40, 0.76, 0.022), (0.60, 0.72, 0.016), (0.55, 0.80, 0.03), (0.45, 0.69, 0.012), (0.66, 0.78, 0.011)):
        d.ellipse((S * (bx - br), S * (by - br), S * (bx + br), S * (by + br)), outline=(255, 255, 255, 170), width=max(2, int(S * 0.006)))
    # блик стекла
    d.arc((S * 0.27, S * 0.37, S * 0.73, S * 0.83), 200, 245, fill=(255, 255, 255, 110), width=int(S * 0.018))
    # неоновый контур
    grad = lin_grad(S, S, CYAN, PINK).convert("RGBA")
    neon = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    neon.paste(grad, (0, 0), ring)
    if glow:
        g = neon.filter(ImageFilter.GaussianBlur(S * 0.03))
        img.alpha_composite(g)
        img.alpha_composite(g)
    img.alpha_composite(neon)
    # знак вопроса
    f = F("Inter-Black", S * 0.36)
    q = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    dq = ImageDraw.Draw(q)
    dq.text((S * 0.5, S * 0.6), "?", font=f, anchor="mm", fill=(255, 255, 255, 255))
    sh = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    ImageDraw.Draw(sh).text((S * 0.51, S * 0.615), "?", font=f, anchor="mm", fill=(20, 0, 50, 200))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(S * 0.01)))
    if glow:
        img.alpha_composite(q.filter(ImageFilter.GaussianBlur(S * 0.02)))
    img.alpha_composite(q)
    return img


def sparkle(d, x, y, r, col):
    d.polygon([(x, y - r), (x + r * 0.22, y - r * 0.22), (x + r, y), (x + r * 0.22, y + r * 0.22),
               (x, y + r), (x - r * 0.22, y + r * 0.22), (x - r, y), (x - r * 0.22, y - r * 0.22)], fill=col)


def logo():
    S = 2400
    y, x = np.mgrid[0:S, 0:S].astype(np.float32) / S
    r = np.sqrt((x - 0.5) ** 2 + (y - 0.45) ** 2)
    t = np.clip(r / 0.72, 0, 1)[..., None]
    bg = np.array([70, 26, 130], np.float32) * (1 - t) + np.array([8, 10, 34], np.float32) * t
    img = Image.fromarray(bg.astype(np.uint8)).convert("RGBA")
    ov = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    for k in range(0, S, S // 16):
        d.line((k, 0, k, S), fill=(120, 140, 255, 30), width=4)
        d.line((0, k, S, k), fill=(120, 140, 255, 30), width=4)
    img.alpha_composite(ov)
    img.alpha_composite(flask_icon(S))
    ov = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    for sx, sy, sr, c in ((0.24, 0.3, 0.035, CYAN), (0.78, 0.36, 0.028, PINK), (0.8, 0.7, 0.02, CYAN), (0.2, 0.68, 0.018, PINK)):
        sparkle(d, S * sx, S * sy, S * sr, c + (235,))
    img.alpha_composite(ov.filter(ImageFilter.GaussianBlur(S * 0.006)))
    img.alpha_composite(ov)
    out = img.convert("RGB").resize((800, 800), Image.LANCZOS)
    out.save(OUT / "logo_800x800.png", optimize=True)
    wm = flask_icon(1200, stroke=0.06, glow=False).resize((150, 150), Image.LANCZOS)
    wm.save(OUT / "watermark_150x150.png")
    return out


def circle_photo(path, d, fx=0.5, fy=0.5, ring=10):
    im = Image.open(path).convert("RGB")
    s = min(im.width, im.height)
    cx = min(max(fx * im.width, s / 2), im.width - s / 2)
    cy = min(max(fy * im.height, s / 2), im.height - s / 2)
    im = im.crop((int(cx - s / 2), int(cy - s / 2), int(cx + s / 2), int(cy + s / 2))).resize((d, d), Image.LANCZOS)
    pad = ring * 6
    out = Image.new("RGBA", (d + pad * 2, d + pad * 2), (0, 0, 0, 0))
    m = Image.new("L", (d * 4, d * 4), 0)
    ImageDraw.Draw(m).ellipse((0, 0, d * 4 - 1, d * 4 - 1), fill=255)
    m = m.resize((d, d), Image.LANCZOS)
    out.paste(im, (pad, pad), m)
    rm = Image.new("L", out.size, 0)
    ImageDraw.Draw(rm).ellipse((pad - ring, pad - ring, pad + d + ring, pad + d + ring), outline=255, width=ring)
    neon = Image.new("RGBA", out.size, (0, 0, 0, 0))
    neon.paste(lin_grad(*out.size, CYAN, PINK).convert("RGBA"), (0, 0), rm)
    res = Image.new("RGBA", out.size, (0, 0, 0, 0))
    res.alpha_composite(neon.filter(ImageFilter.GaussianBlur(ring * 1.6)))
    res.alpha_composite(out)
    res.alpha_composite(neon)
    return res


def banner():
    W, H = 2560, 1440
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    t = np.clip(x / W * 0.7 + y / H * 0.3, 0, 1)[..., None]
    bg = np.array([10, 14, 44], np.float32) * (1 - t) + np.array([44, 14, 78], np.float32) * t
    for gx, gy, gr, col in ((0.3, 0.5, 700, (40, 120, 255)), (0.75, 0.5, 650, (200, 40, 160))):
        g = np.exp(-(((x - W * gx) ** 2 + (y - H * gy) ** 2) / (2 * gr ** 2)))[..., None]
        bg += g * np.array(col, np.float32) * 0.22
    img = Image.fromarray(np.clip(bg, 0, 255).astype(np.uint8)).convert("RGBA")
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    for k in range(0, W, 80):
        d.line((k, 0, k, H), fill=(120, 140, 255, 22), width=2)
    for k in range(0, H, 80):
        d.line((0, k, W, k), fill=(120, 140, 255, 22), width=2)
    rng = np.random.default_rng(3)
    fq = [F("Inter-Black", s) for s in (60, 90, 130)]
    for _ in range(46):          # россыпь «?» вне текстового блока
        px, py = rng.uniform(0, W), rng.uniform(0, H)
        if 480 < px < 2080 and 470 < py < 970:
            continue
        d.text((px, py), "?", font=fq[rng.integers(0, 3)], anchor="mm",
               fill=(150, 120, 255, int(rng.uniform(22, 60))))
    img.alpha_composite(ov)
    # фото-кружки по бокам (видны на компьютере и ТВ)
    P = ROOT
    for path, dd, cx, cy, fx, fy in (
        (P / "whatif_internet/assets/images/earth_night_0.jpg", 320, 250, 705, 0.5, 0.5),
        (P / "whatif_internet/assets/images/sun_flare_0.jpg", 150, 420, 838, 0.5, 0.5),
        (P / "whatif_bees/assets/images/bee_flower_0.jpg", 320, 2310, 705, 0.45, 0.45),
        (P / "whatif_mosquitoes/assets/images/mosquito_skin_0.jpg", 150, 2135, 598, 0.45, 0.45),
    ):
        c = circle_photo(path, dd, fx, fy)
        img.alpha_composite(c, (int(cx - c.width / 2), int(cy - c.height / 2)))
    # безопасная зона 1546×423: x 507–2053, y 508–931
    ico = flask_icon(1200).resize((330, 330), Image.LANCZOS)
    title_f = F("InterDisplay-Black", 150)
    full = NAME_W + " " + NAME_C
    while title_f.getlength(full) > 1080:
        title_f = F("InterDisplay-Black", title_f.size - 4)
    wW = title_f.getlength(NAME_W + " ")
    wC = title_f.getlength(NAME_C)
    block = 330 + 40 + max(wW + wC, 0)
    x0 = int(W / 2 - block / 2)
    img.alpha_composite(ico, (x0, 555))
    tx, ty = x0 + 370, 640
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).text((tx + 6, ty + 8), full, font=title_f, anchor="lm", fill=(0, 0, 0, 170))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(6)))
    d = ImageDraw.Draw(img)
    d.text((tx, ty), NAME_W, font=title_f, anchor="lm", fill=(255, 255, 255))
    cm = Image.new("L", (W, H), 0)
    ImageDraw.Draw(cm).text((tx + wW, ty), NAME_C, font=title_f, anchor="lm", fill=255)
    cg = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    cg.paste(lin_grad(W, H, CYAN, PINK, diag=False).convert("RGBA"), (0, 0), cm)
    img.alpha_composite(cg.filter(ImageFilter.GaussianBlur(14)))
    img.alpha_composite(cg)
    d = ImageDraw.Draw(img)
    sub_f = F("Inter-SemiBold", 46)
    d.text((tx + 4, ty + 112), "мысленные эксперименты · наука · факты", font=sub_f, anchor="lm", fill=(190, 225, 255))
    pf = F("Inter-Black", 38)
    pill = "НОВЫЕ ВИДЕО КАЖДУЮ НЕДЕЛЮ"
    pw = d.textlength(pill, font=pf) + 64
    d.rounded_rectangle((tx, ty + 175, tx + pw, ty + 255), 20, fill=YEL + (255,), outline=(0, 0, 0, 255), width=4)
    d.text((tx + pw / 2, ty + 216), pill, font=pf, anchor="mm", fill=(12, 8, 24))
    out = img.convert("RGB")
    out.save(OUT / "banner_2560x1440.png", optimize=True)
    return out


def mockup(lg, bn):
    """Как это будет выглядеть: компьютер (2560×423) и телефон (1546×423)."""
    M = Image.new("RGB", (1900, 980), (15, 15, 15))
    d = ImageDraw.Draw(M)
    hf, sf, tf = F("Inter-Bold", 30), F("Inter-Regular", 20), F("Inter-Black", 44)
    d.text((40, 30), "Компьютер", font=hf, fill=(170, 170, 170))
    desk = bn.crop((0, 508, 2560, 931)).resize((1300, 215), Image.LANCZOS)
    m = Image.new("L", desk.size, 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, desk.width - 1, desk.height - 1), 18, fill=255)
    M.paste(desk, (40, 80), m)
    av = lg.resize((160, 160), Image.LANCZOS)
    am = Image.new("L", (160, 160), 0)
    ImageDraw.Draw(am).ellipse((0, 0, 159, 159), fill=255)
    M.paste(av, (40, 320), am)
    d.text((225, 330), (NAME_W + " " + NAME_C).title().replace("Лаб", "Лаб"), font=tf, fill=(241, 241, 241))
    d.text((225, 395), "@Faneer21 · 59 подписчиков · 82 видео", font=sf, fill=(170, 170, 170))
    d.text((225, 428), "Что будет, если исчезнут пчёлы, комары или интернет? …ещё", font=sf, fill=(170, 170, 170))
    d.rounded_rectangle((225, 465, 375, 505), 20, fill=(241, 241, 241))
    d.text((300, 485), "Подписаться", font=F("Inter-SemiBold", 18), anchor="mm", fill=(15, 15, 15))
    # телефон
    px0 = 1430
    d.rounded_rectangle((px0, 20, px0 + 430, 960), 44, fill=(0, 0, 0), outline=(60, 60, 60), width=4)
    d.text((px0 + 30, 50), "Телефон", font=F("Inter-Bold", 22), fill=(170, 170, 170))
    ph = bn.crop((507, 508, 2053, 931)).resize((390, 107), Image.LANCZOS)
    m2 = Image.new("L", ph.size, 0)
    ImageDraw.Draw(m2).rounded_rectangle((0, 0, ph.width - 1, ph.height - 1), 12, fill=255)
    M.paste(ph, (px0 + 20, 95), m2)
    av2 = lg.resize((84, 84), Image.LANCZOS)
    am2 = Image.new("L", (84, 84), 0)
    ImageDraw.Draw(am2).ellipse((0, 0, 83, 83), fill=255)
    M.paste(av2, (px0 + 20, 220), am2)
    d.text((px0 + 120, 228), (NAME_W + " " + NAME_C).title(), font=F("Inter-Black", 28), fill=(241, 241, 241))
    d.text((px0 + 120, 268), "@Faneer21 · 59 подписчиков", font=F("Inter-Regular", 16), fill=(170, 170, 170))
    # сетка превью (как плитки видео)
    for k, p in enumerate(["whatif_bees/thumbnail.png", "whatif_mosquitoes/thumbnail.png"]):
        try:
            th = Image.open(ROOT / p).convert("RGB").resize((390, 219), Image.LANCZOS)
            M.paste(th, (px0 + 20, 330 + k * 240))
        except FileNotFoundError:
            pass
    M.save(OUT / "preview_mockup.png", optimize=True)


lg = logo()
bn = banner()
mockup(lg, bn)
print("готово:", sorted(p.name for p in OUT.iterdir()))
