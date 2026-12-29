"""Маскоты-ведущие для длинных роликов «Что Если Лаб»: живут в кадре весь ролик.

Каждый персонаж рисуется кодом в каждом кадре (векторные фигуры, суперсэмплинг ×3):
рот открывается по громкости голоса (talk 0..1), глаза моргают и смотрят (look -1..1),
эмоции меняют брови/глаза/рот (и цвет — у колбы и робота), позы рук — idle/point/wave/think/shrug/hands_up.

    from shorts_ru.art.mascots import MASCOTS
    img = MASCOTS["kyu"]().draw(t=1.2, emotion="surprised", pose="point", talk=0.6)   # RGBA 600×720
"""

from __future__ import annotations

import math

from PIL import Image, ImageDraw, ImageFilter

MW, MH = 600, 720      # холст персонажа (1x)
S = 3                  # суперсэмплинг
OL = (34, 26, 52)      # цвет контура
OLW = 6                # толщина контура (1x)

EMOTIONS = ("neutral", "happy", "surprised", "thinking", "scared", "excited")
POSES = ("idle", "point", "wave", "think", "shrug", "hands_up")
SLEEPY = ("sleepy", "asleep", "yawn")   # доп. эмоции (у персонажей с EXTRA_EMOTIONS)
DISGUST = ("disgust",)                  # «фу»: прищур, взгляд в сторону, волнистый рот и высунутый язык


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


class Mascot:
    name = "?"
    key = "?"
    blurb = ""
    seed = 0.0
    S = S                  # суперсэмплинг (для видео можно 2)
    EXTRA_EMOTIONS = ()
    EXTRA_POSES = ()
    tired = 0.0            # 0..1 — усталость: веки опускаются, мешки под глазами

    def __init__(self):
        self.img = None
        self.d = None

    # ---------- базовые примитивы (координаты в 1x) ----------
    def P(self, pts):
        return [(x * self.S, y * self.S) for x, y in pts]

    def ell(self, cx, cy, rx, ry, fill, ol=True, w=OLW):
        box = [(cx - rx) * self.S, (cy - ry) * self.S, (cx + rx) * self.S, (cy + ry) * self.S]
        self.d.ellipse(box, fill=fill, outline=OL if ol else None, width=int(w * self.S) if ol else 0)

    def rrect(self, x0, y0, x1, y1, r, fill, ol=True, w=OLW):
        self.d.rounded_rectangle([x0 * self.S, y0 * self.S, x1 * self.S, y1 * self.S], radius=r * self.S, fill=fill,
                                 outline=OL if ol else None, width=int(w * self.S) if ol else 0)

    def poly(self, pts, fill, ol=True, w=OLW):
        p = self.P(pts)
        self.d.polygon(p, fill=fill)
        if ol:
            self.d.line(p + [p[0]], fill=OL, width=int(w * self.S), joint="curve")

    def line(self, pts, col, w, rounded=True):
        p = self.P(pts)
        r = w * self.S / 2
        if len(p) <= 2:
            self.d.line(p, fill=col, width=int(w * self.S))
        else:
            # по отрезкам + круглые суставы (joint="curve" в PIL иногда даёт длинные «лучи»)
            for a, b in zip(p, p[1:]):
                self.d.line([a, b], fill=col, width=int(w * self.S))
            for x, y in p[1:-1]:
                self.d.ellipse([x - r, y - r, x + r, y + r], fill=col)
        if rounded:
            for x, y in (p[0], p[-1]):
                self.d.ellipse([x - r, y - r, x + r, y + r], fill=col)

    def layer(self):
        """Полупрозрачный слой поверх рисунка (пар, Zzz): рисовать в него, потом self.flatten()."""
        self._lay = Image.new("RGBA", self.img.size, (0, 0, 0, 0))
        return ImageDraw.Draw(self._lay)

    def flatten(self):
        self.img.alpha_composite(self._lay)

    def hose(self, pts, col, w):
        """Рука/хвост «резиновый шланг»: контур + заливка."""
        self.line(pts, OL, w + 2 * OLW)
        self.line(pts, col, w)

    def arc(self, cx, cy, rx, ry, a0, a1, col, w):
        self.d.arc([(cx - rx) * self.S, (cy - ry) * self.S, (cx + rx) * self.S, (cy + ry) * self.S], a0, a1, fill=col, width=int(w * self.S))

    # ---------- мимика ----------
    def blink(self, t):
        ph = (t * 0.29 + self.seed) % 1.0
        return ph < 0.04 or 0.5 < ph < 0.52 and int(t / 3.4 + self.seed * 7) % 3 == 0

    def eyes(self, t, cx, cy, dx, rx, ry, emotion, look, sclera=(255, 255, 255), pupil=OL, lid=None):
        """Пара глаз: белок, зрачок с бликом, моргание, эмоции. lid — цвет века (кожа)."""
        closed = self.blink(t) or emotion in ("asleep", "yawn")
        tired = max(self.tired, 0.62 if emotion == "sleepy" else 0.0)
        lx = look * rx * 0.35
        ly = ry * 0.18 * tired
        pr = 0.52
        if emotion == "surprised":
            rx, ry, pr = rx * 1.12, ry * 1.15, 0.36
        elif emotion == "scared":
            pr, lx = 0.34, lx + math.sin(t * 9) * rx * 0.08
        elif emotion == "thinking":
            lx, ly = rx * 0.32, -ry * 0.35
        elif emotion == "excited":
            pr = 0.6
        elif emotion == "disgust":
            lx, ly, pr = -rx * 0.34, ry * 0.12, 0.46
        lidk = max(tired, 0.6 if emotion == "disgust" else 0.0)   # насколько опущено веко
        for side in (-1, 1):
            ex = cx + side * dx
            if emotion == "yawn":
                # зажмуренный глаз «> <»
                self.line([(ex - side * rx * 0.7, cy - ry * 0.45), (ex + side * rx * 0.45, cy),
                           (ex - side * rx * 0.7, cy + ry * 0.45)], OL, 7)
                continue
            if closed or emotion == "happy":
                if tired > 0.3 and lid:
                    self.bags(ex, cy, rx, ry, tired)
                # закрытый / счастливый глаз — дуга
                up = 1 if emotion == "happy" and not closed else -1
                if up > 0:
                    self.arc(ex, cy + ry * 0.25, rx * 0.85, ry * 0.75, 200, 340, OL, 7)
                else:
                    self.arc(ex, cy - ry * 0.2, rx * 0.85, ry * 0.5, 20, 160, OL, 7)
                continue
            self.ell(ex, cy, rx, ry, sclera)
            px, py = ex + lx, cy + ly + ry * 0.08
            self.ell(px, py, rx * pr, ry * pr * 1.05, pupil, ol=False)
            self.ell(px - rx * pr * 0.35, py - ry * pr * 0.4, rx * pr * 0.32, ry * pr * 0.32, (255, 255, 255), ol=False)
            if lidk > 0.04 and lid:
                # опущенное веко закрывает верх глаза
                k = min(0.64, lidk * 0.64)
                phi = math.degrees(math.asin(2 * k - 1))
                # хорда многоугольником (PIL chord с дробными углами рисует «луч» до края)
                pts = [(ex + (rx + 3) * math.cos(math.radians(a)), cy + (ry + 3) * math.sin(math.radians(a)))
                       for a in [180 - phi + (180 + 2 * phi) * i / 24 for i in range(25)]]
                self.d.polygon(self.P(pts), fill=lid)
                yl = cy - ry + 2 * ry * k
                half = rx * math.cos(math.radians(phi))
                self.line([(ex - half, yl), (ex + half, yl)], OL, OLW)
                if tired > 0.3:
                    self.bags(ex, cy, rx, ry, tired)
            if emotion == "thinking" and side == -1 and lid:
                # прищур одного глаза
                self.d.chord([(ex - rx - 2) * self.S, (cy - ry - 2) * self.S, (ex + rx + 2) * self.S, (cy + ry + 2) * self.S],
                             180, 360, fill=lid)
                self.line([(ex - rx, cy), (ex + rx, cy)], OL, OLW)

    def bags(self, ex, cy, rx, ry, tired):
        """Мешки под глазами: 1–2 дуги, темнее с усталостью."""
        col = (150, 84, 104)
        self.arc(ex, cy + ry * 0.62, rx * 0.78, ry * 0.5, 25, 155, col, 4 + 2 * tired)
        if tired > 0.65:
            self.arc(ex, cy + ry * 0.86, rx * 0.62, ry * 0.42, 35, 145, col, 3)

    def brows(self, cx, cy, dx, w, emotion, col=OL, thick=9):
        tilt, lift = {"neutral": (0, 0), "happy": (-4, 6), "surprised": (-3, 22), "thinking": (0, 0),
                      "scared": (-14, 16), "excited": (-4, 14), "sleepy": (-9, -8), "asleep": (-5, -10),
                      "yawn": (-12, 12), "disgust": (11, 0)}.get(emotion, (0, 0))
        for side in (-1, 1):
            bx = cx + side * dx
            by = cy - lift
            t_in = tilt if not (emotion == "thinking" and side == 1) else -10
            l_in = -10 if emotion == "thinking" and side == 1 else 0
            x_in, x_out = bx - side * w / 2, bx + side * w / 2
            self.line([(x_out, by + 2), (bx, by - 4 + l_in * 0.5), (x_in, by + t_in + l_in)], col, thick)

    def mouth(self, cx, cy, w, emotion, talk, t, inner=(120, 24, 48), tongue=(240, 110, 130), teeth=True):
        talk = max(0.0, min(1.0, talk))
        if emotion == "yawn":
            o = max(0.15, talk)
            ry = w * (0.16 + 0.42 * o)
            self.ell(cx, cy + ry * 0.6, w * 0.34, ry, inner)
            self.ell(cx, cy + ry * 1.25, w * 0.2, ry * 0.28, tongue, ol=False)
            return
        if emotion == "disgust" and talk < 0.3:
            # «фу»: кривая волнистая линия и высунутый набок язык
            pts = [(cx - w * 0.42 + i * w * 0.084, cy + 8 + 5 * math.sin(i * 1.35) + i * 0.6) for i in range(11)]
            self.line(pts, OL, 6)
            self.ell(cx + w * 0.14, cy + 24, w * 0.15, w * 0.19, tongue)
            self.line([(cx + w * 0.14, cy + 14), (cx + w * 0.14, cy + 30)], (200, 70, 95), 3)
            return
        if emotion == "surprised" and talk < 0.25:
            self.ell(cx, cy + 6, w * 0.22, w * 0.27, inner)
            return
        if emotion == "scared" and talk < 0.2:
            pts = [(cx - w * 0.45 + i * w * 0.09, cy + 4 + (6 if i % 2 else -6)) for i in range(11)]
            self.line(pts, OL, 6)
            return
        open_h = talk * w * 0.42
        if emotion == "excited":
            open_h = max(open_h, w * 0.2)
        if open_h < 4:
            if emotion == "thinking":
                self.line([(cx - w * 0.18, cy + 6), (cx + w * 0.28, cy - 2)], OL, 6)
            else:
                smile = 0.55 if emotion in ("happy", "excited") else 0.32
                self.arc(cx, cy - w * smile * 0.35, w * 0.42, w * smile * 0.6, 20, 160, OL, 6)
            return
        top = cy - open_h * 0.25
        bot = cy + open_h * 0.75 + 6
        half = w * (0.4 if emotion in ("happy", "excited") else 0.3) * (0.85 + 0.15 * talk)
        # «улыбчивый» открытый рот: верх прямее, низ круглый
        pts = [(cx - half, top)]
        for i in range(1, 20):
            a = math.pi * i / 20
            pts.append((cx - half * math.cos(a), top + (bot - top) * math.sin(a)))
        pts.append((cx + half, top))
        self.poly(pts, inner)
        if teeth and open_h > 14:
            self.d.rectangle([(cx - half * 0.72) * self.S, (top + 3) * self.S, (cx + half * 0.72) * self.S, (top + 3 + open_h * 0.16) * self.S],
                             fill=(255, 255, 255))
        if open_h > 10:
            self.ell(cx, bot - open_h * 0.2, half * 0.55, open_h * 0.2, tongue, ol=False)

    # ---------- руки ----------
    ARMS = {  # (локоть, кисть) правой руки относительно плеча; левая — зеркально
        "idle": ((34, 70), (40, 140)),
        "point": ((80, -20), (175, -70)),
        "wave": ((70, -40), (80, -150)),
        "think": ((40, 80), (-60, -10)),
        "shrug": ((80, 40), (130, -20)),
        "hands_up": ((60, -60), (90, -170)),
    }
    LEFT = {"idle": "idle", "point": "idle", "wave": "idle", "think": "idle", "shrug": "shrug", "hands_up": "hands_up"}

    def arm_pts(self, sx, sy, side, pose, t, scale=1.0):
        (ex, ey), (hx, hy) = self.ARMS[pose]
        if pose == "wave" and side == 1:
            a = math.sin(t * 7) * 0.35
            hx, hy = ex + (hx - ex) * math.cos(a) - (hy - ey) * math.sin(a), ey + (hx - ex) * math.sin(a) + (hy - ey) * math.cos(a)
        sway = math.sin(t * 1.7 + side) * 4
        return [(sx, sy), (sx + side * ex * scale, sy + ey * scale + sway * 0.5),
                (sx + side * hx * scale, sy + hy * scale + sway)]

    def hand(self, x, y, col=(255, 255, 255), r=22, point=False, side=1):
        self.ell(x, y, r, r * 0.92, col)
        if point:
            self.hose([(x + side * r * 0.4, y - r * 0.4), (x + side * r * 1.5, y - r * 1.05)], col, r * 0.55)

    def arms(self, t, pose, shoulders, col, glove, w=14, scale=1.0, r=22):
        pr = pose if pose in self.ARMS else "idle"
        for side, (sx, sy) in zip((-1, 1), shoulders):
            p = pr if side == 1 else self.LEFT[pr]
            pts = self.arm_pts(sx, sy, side, p, t, scale)
            self.hose(pts, col, w)
            self.hand(*pts[-1], col=glove, r=r, point=(p == "point"), side=side)

    # ---------- общий вызов ----------
    def draw(self, t=0.0, emotion="neutral", pose="idle", talk=0.0, look=0.0, tired=0.0, size=None) -> Image.Image:
        self.img = Image.new("RGBA", (MW * self.S, MH * self.S), (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.img)
        self.tired = max(0.0, min(1.0, tired))
        emotion = emotion if emotion in EMOTIONS + self.EXTRA_EMOTIONS else "neutral"
        pose = pose if pose in POSES + self.EXTRA_POSES else "idle"
        self.body(t, emotion, pose, talk, look)
        return self.img.resize(size or (MW, MH), Image.LANCZOS, reducing_gap=2.0)

    def body(self, t, emotion, pose, talk, look):
        raise NotImplementedError


# ======================================================================= Кью — живая колба
class Kyu(Mascot):
    name = "Кью"
    key = "kyu"
    blurb = "Живая колба — талисман канала. Жидкость внутри меняет цвет от эмоций."
    seed = 0.13
    LIQ = {"neutral": (128, 70, 238), "happy": (40, 196, 120), "surprised": (255, 168, 36),
           "thinking": (52, 138, 255), "scared": (236, 64, 92), "excited": (255, 84, 196)}

    def outline_pts(self, bob):
        pts = [(248, 112 + bob), (352, 112 + bob), (352, 262 + bob), (494, 552 + bob)]
        cx, cy, r = 450, 566 + bob, 46
        for i in range(1, 12):
            a = math.radians(-20 + 110 * i / 11)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
        cx = 150
        for i in range(0, 12):
            a = math.radians(90 + 110 * i / 11)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
        pts += [(106, 552 + bob), (248, 262 + bob)]
        return pts

    def side_x(self, y, bob):
        f = (y - (262 + bob)) / (552 - 262)
        return 248 - 142 * f, 352 + 142 * f

    def body(self, t, emotion, pose, talk, look):
        bob = math.sin(t * 2.3) * 5 - talk * 3
        # ноги
        for side in (-1, 1):
            x0 = 300 + side * 62
            step = math.sin(t * 2.3 + side) * 3
            self.hose([(x0, 600 + bob), (x0 + side * 6, 672 + step)], OL, 12)
            self.ell(x0 + side * 18, 684 + step, 34, 17, (54, 44, 84))
        # руки (за колбой — плечи по бокам)
        yS = 440 + bob
        l, r = self.side_x(yS, bob)
        pts = self.outline_pts(bob)
        # стекло
        self.poly(pts, (234, 244, 255))
        # жидкость с волной — маской по форме колбы
        liq = self.LIQ[emotion]
        lay = Image.new("RGBA", self.img.size, (0, 0, 0, 0))
        ld = ImageDraw.Draw(lay)
        level = 352 + bob
        wave = [(x, level + math.sin(x * 0.035 + t * 3.2) * 7 + math.sin(x * 0.07 - t * 2.1) * 3) for x in range(90, 512, 6)]
        ld.polygon([(x * self.S, y * self.S) for x, y in wave] + [(512 * self.S, 640 * self.S), (90 * self.S, 640 * self.S)], fill=liq + (255,))
        light = tuple(min(255, int(c * 0.55 + 255 * 0.45)) for c in liq)
        ld.line([(x * self.S, (y + 4) * self.S) for x, y in wave], fill=light + (255,), width=7 * self.S)
        dark = tuple(int(c * 0.72) for c in liq)
        ld.ellipse([140 * self.S, 560 * self.S, 460 * self.S, 640 * self.S], fill=dark + (120,))
        for i in range(7):                                   # пузырьки
            ph = (t * (0.25 + i * 0.04) + i * 0.37) % 1.0
            bx = 170 + (i * 53) % 260 + math.sin(t * 2 + i) * 8
            by = 590 - ph * (590 - level - 10)
            br = 5 + (i % 3) * 3
            ld.ellipse([(bx - br) * self.S, (by - br) * self.S, (bx + br) * self.S, (by + br) * self.S], outline=(255, 255, 255, 170),
                       width=2 * self.S)
        mask = Image.new("L", self.img.size, 0)
        ImageDraw.Draw(mask).polygon(self.P(pts), fill=255)
        mask = mask.filter(ImageFilter.MinFilter(3 * self.S * 2 + 1)) if False else mask
        self.img.alpha_composite(Image.composite(lay, Image.new("RGBA", self.img.size, (0, 0, 0, 0)), mask))
        self.d = ImageDraw.Draw(self.img)
        # контур стекла поверх жидкости
        p = self.P(pts)
        self.d.line(p + [p[0]], fill=OL, width=OLW * self.S, joint="curve")
        # горлышко: риски и блик
        for i, yy in enumerate((160, 190, 220)):
            self.line([(334, yy + bob), (348 - (i % 2) * 6, yy + bob)], (170, 190, 220), 3)
        self.line([(172, 520 + bob), (205, 400 + bob), (262, 290 + bob)], (255, 255, 255), 9)
        self.line([(268, 140 + bob), (268, 245 + bob)], (255, 255, 255), 7)
        # пробка
        self.rrect(240, 74 + bob, 360, 124 + bob, 14, (176, 118, 70))
        self.line([(258, 88 + bob), (300, 88 + bob)], (214, 160, 108), 6)
        # «?» на горлышке — как на логотипе
        # лицо на жидкости
        fy = 452 + bob
        self.brows(300, fy - 62, 60, 46, emotion, col=OL, thick=9)
        self.eyes(t, 300, fy, 58, 34, 40, emotion, look, lid=liq)
        self.ell(234, fy + 46, 18, 10, (255, 150, 170), ol=False) if emotion in ("happy", "excited") else None
        self.ell(366, fy + 46, 18, 10, (255, 150, 170), ol=False) if emotion in ("happy", "excited") else None
        self.mouth(300, fy + 62, 96, emotion, talk, t)
        # руки поверх (выходят из боков)
        self.arms(t, pose, [(l + 6, yS), (r - 6, yS)], OL, (255, 255, 255), w=12, scale=1.0, r=24)


# ======================================================================= Бит — робот
class Bit(Mascot):
    name = "Бит"
    key = "bit"
    blurb = "Робот-исследователь. Глаза на экране, антенна светится от эмоций."
    seed = 0.41
    GLOW = {"neutral": (80, 226, 255), "happy": (90, 255, 160), "surprised": (255, 210, 60),
            "thinking": (150, 140, 255), "scared": (255, 90, 110), "excited": (255, 110, 220)}

    def glow_eye(self, cx, cy, rx, ry, col, shape="rect"):
        lay = Image.new("RGBA", self.img.size, (0, 0, 0, 0))
        ld = ImageDraw.Draw(lay)
        box = [(cx - rx - 10) * self.S, (cy - ry - 10) * self.S, (cx + rx + 10) * self.S, (cy + ry + 10) * self.S]
        ld.rounded_rectangle(box, radius=int(min(rx, ry) * self.S), fill=col + (110,))
        lay = lay.filter(ImageFilter.GaussianBlur(9 * self.S))
        self.img.alpha_composite(lay)
        self.d = ImageDraw.Draw(self.img)
        if shape == "round":
            self.d.ellipse([(cx - rx) * self.S, (cy - ry) * self.S, (cx + rx) * self.S, (cy + ry) * self.S], fill=col)
        else:
            self.d.rounded_rectangle([(cx - rx) * self.S, (cy - ry) * self.S, (cx + rx) * self.S, (cy + ry) * self.S],
                                     radius=int(min(rx, ry) * 0.9 * self.S), fill=col)

    def body(self, t, emotion, pose, talk, look):
        bob = math.sin(t * 2.0) * 9
        g = self.GLOW[emotion]
        # реактивное «облачко» снизу
        fl = 0.8 + 0.2 * math.sin(t * 23)
        lay = Image.new("RGBA", self.img.size, (0, 0, 0, 0))
        ld = ImageDraw.Draw(lay)
        ld.polygon(self.P([(268, 612 + bob), (332, 612 + bob), (300, 612 + bob + 90 * fl)]), fill=(255, 170, 60, 220))
        ld.polygon(self.P([(284, 612 + bob), (316, 612 + bob), (300, 612 + bob + 50 * fl)]), fill=(255, 245, 180, 255))
        self.img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(2 * self.S)))
        self.d = ImageDraw.Draw(self.img)
        self.rrect(262, 590 + bob, 338, 622 + bob, 12, (120, 136, 168))
        # корпус
        self.rrect(196, 410 + bob, 404, 604 + bob, 52, (236, 240, 248))
        self.ell(300, 498 + bob, 34, 34, (40, 50, 80))
        pul = 0.7 + 0.3 * math.sin(t * 5)
        self.glow_eye(300, 498 + bob, 22 * pul, 22 * pul, g, "round")
        for x in (222, 378):
            self.ell(x, 440 + bob, 7, 7, (170, 182, 206), ol=False)
        # руки
        self.arms(t, pose, [(206, 446 + bob), (394, 446 + bob)], (150, 166, 196), (210, 220, 240), w=16, r=24)
        # шея
        self.rrect(266, 384 + bob, 334, 416 + bob, 10, (120, 136, 168))
        # антенна
        hb = bob * 1.15
        self.line([(300, 140 + hb), (300 + math.sin(t * 3) * 6, 78 + hb)], OL, 8)
        self.glow_eye(300 + math.sin(t * 3) * 6, 70 + hb, 17, 17, g, "round")
        self.ell(300 + math.sin(t * 3) * 6, 70 + hb, 17, 17, None)
        # уши
        for x in (126, 474):
            self.ell(x, 262 + hb, 30, 40, (120, 140, 176))
            self.ell(x, 262 + hb, 12, 16, g, ol=False)
        # голова и экран
        self.rrect(140, 138 + hb, 460, 392 + hb, 74, (236, 240, 248))
        self.line([(178, 170 + hb), (240, 156 + hb)], (255, 255, 255), 8)
        self.rrect(176, 176 + hb, 424, 356 + hb, 48, (18, 26, 48))
        cx, cy = 300 + look * 16, 248 + hb
        closed = self.blink(t)
        for side in (-1, 1):
            ex = cx + side * 58
            if closed:
                self.glow_eye(ex, cy + 6, 24, 5, g)
            elif emotion == "happy":
                self.arc(ex, cy + 14, 26, 22, 200, 340, g, 10)
            elif emotion == "surprised":
                self.glow_eye(ex, cy, 30, 32, g, "round")
            elif emotion == "scared":
                self.glow_eye(ex + math.sin(t * 11) * 2, cy + 4, 16, 18, g, "round")
            elif emotion == "thinking":
                self.glow_eye(ex + 8, cy - 8 if side == 1 else cy, 22, 30 if side == 1 else 8, g)
            elif emotion == "excited":
                # глаза-звёзды
                pts = []
                for i in range(10):
                    a = -math.pi / 2 + i * math.pi / 5
                    rr = 30 if i % 2 == 0 else 13
                    pts.append((ex + rr * math.cos(a), cy + rr * math.sin(a)))
                self.d.polygon(self.P(pts), fill=g)
            else:
                self.glow_eye(ex, cy, 22, 32, g)
        # рот: эквалайзер при речи
        my = 318 + hb
        if talk > 0.08:
            for i in range(-3, 4):
                hh = 6 + talk * 34 * (0.55 + 0.45 * math.sin(t * 19 + i * 1.3)) * (1 - abs(i) * 0.14)
                self.d.rounded_rectangle([(300 + i * 15 - 5) * self.S, (my - hh / 2) * self.S, (300 + i * 15 + 5) * self.S,
                                          (my + hh / 2) * self.S], radius=4 * self.S, fill=g)
        elif emotion in ("surprised",):
            self.d.ellipse([(286) * self.S, (my - 12) * self.S, 314 * self.S, (my + 12) * self.S], outline=g, width=6 * self.S)
        elif emotion == "scared":
            self.line([(262 + i * 10, my + (5 if i % 2 else -5)) for i in range(9)], g, 5)
        elif emotion == "thinking":
            self.line([(282, my + 4), (322, my - 2)], g, 6)
        else:
            self.arc(300, my - 12, 30, 18, 25, 155, g, 7)


# ======================================================================= Шрёди — кот в коробке
class Shredi(Mascot):
    name = "Шрёди"
    key = "shredi"
    blurb = "Кот-учёный в очках живёт в коробке. Хвост и уши реагируют на факты."
    seed = 0.67
    FUR, FUR_D, CREAM, PINK = (246, 156, 64), (214, 112, 36), (255, 238, 214), (255, 150, 170)
    BOX, BOX_D, BOX_IN = (206, 152, 96), (176, 124, 72), (110, 74, 44)

    EXTRA_EMOTIONS = SLEEPY + DISGUST
    EXTRA_POSES = ("mug", "soap", "lick", "fish", "bowl", "helmet")
    helmet_on = False          # шлем поверх любой позы (весь ролик в шлеме)
    helmet_style = "space"     # "space" — прозрачный космический, "diving" — латунный водолазный
    hat_on = False             # новогодняя шапка (красный колпак с белой опушкой и помпоном) весь ролик

    def body(self, t, emotion, pose, talk, look):
        tired = self.tired
        asleep = emotion == "asleep"
        if asleep:
            bob = math.sin(t * 1.3) * 6 + 24                     # дыхание во сне, голова опущена
        else:
            bob = math.sin(t * (2.1 - tired)) * 4 * (1 - 0.5 * tired) - talk * 2 + tired * 10
        # хвост за коробкой
        speed = 3.2 if emotion in ("excited", "scared") else 1.6 * (1 - 0.55 * tired) * (0.4 if asleep else 1)
        sw = math.sin(t * speed) * 30 * (0.5 if asleep else 1)
        tail = [(450, 600), (520, 560), (548 + sw * 0.4, 470), (530 + sw, 390), (500 + sw * 1.2, 360)]
        if asleep:
            tail = [(450, 600), (530, 580), (570 + sw * 0.3, 520), (580 + sw * 0.5, 460), (560 + sw * 0.6, 430)]
        self.hose(tail, self.FUR, 30)
        for i, (x, y) in enumerate(tail[1:4]):
            self.line([(x - 12, y + 4), (x + 12, y - 4)], self.FUR_D, 7)
        # туловище
        self.ell(300, 470 + bob * 0.4, 120, 90, self.FUR)
        self.ell(300, 470 + bob * 0.4, 58, 60, self.CREAM, ol=False)
        # голова
        hy = 300 + bob
        ear = 14 if emotion in ("surprised", "excited") else (-16 if emotion == "scared" else 0)
        ear -= 18 * tired + (12 if asleep else 0)
        for side in (-1, 1):
            ex = 300 + side * 100
            self.poly([(ex - side * 52, hy - 92), (ex + side * 34 + side * ear * 0.4, hy - 196 - ear), (ex + side * 70, hy - 40)], self.FUR)
            self.poly([(ex - side * 24, hy - 100), (ex + side * 30 + side * ear * 0.4, hy - 170 - ear), (ex + side * 50, hy - 76)],
                      self.PINK, ol=False)
        self.ell(300, hy, 160, 132, self.FUR)
        for side in (-1, 1):                                    # щёки-пушок
            self.poly([(300 + side * 150, hy + 18), (300 + side * 182, hy + 46), (300 + side * 140, hy + 62)], self.FUR)
        self.ell(300, hy, 157, 129, self.FUR, ol=False)
        for i, dx in enumerate((-34, 0, 34)):                   # полоски на лбу
            self.poly([(300 + dx - 10, hy - 128), (300 + dx + 10, hy - 128), (300 + dx, hy - 82 + (10 if i == 1 else 0))],
                      self.FUR_D, ol=False)
        self.ell(300, hy + 64, 78, 50, self.CREAM, ol=False)
        # глаза и очки
        self.brows(300, hy - 64, 56, 40, emotion, col=self.FUR_D, thick=8)
        self.eyes(t, 300, hy - 2, 56, 30, 34, emotion, look, sclera=(255, 255, 255), pupil=(40, 34, 30), lid=self.FUR)
        gy = hy - 2 + (10 if asleep else 4 * tired)             # очки сползают от усталости
        for side in (-1, 1):
            self.d.ellipse([(300 + side * 56 - 46) * self.S, (gy - 46) * self.S, (300 + side * 56 + 46) * self.S, (gy + 46) * self.S],
                           outline=(46, 40, 70), width=8 * self.S)
            self.arc(300 + side * 56, gy, 34, 34, 200, 250, (255, 255, 255), 5)
        self.line([(290, gy - 8), (310, gy - 8)], (46, 40, 70), 8)
        # нос, рот, усы
        self.poly([(286, hy + 44), (314, hy + 44), (300, hy + 60)], self.PINK)
        licking = pose == "lick" and talk < 0.1
        if licking:
            pass                                                   # рот занят — лижет лапу (см. self.lick)
        elif talk < 0.08 and emotion not in ("surprised", "scared", "yawn", "disgust"):
            self.arc(286, hy + 62, 14, 12, 0, 160, OL, 5)
            self.arc(314, hy + 62, 14, 12, 20, 180, OL, 5)
        else:
            self.mouth(300, hy + 80, 70, emotion, max(talk, 0.3 if emotion == "surprised" else talk), t, teeth=False)
        for side in (-1, 1):
            for k, dy in enumerate((-8, 6, 20)):
                droop = 10 * tired
                self.line([(300 + side * 70, hy + 56 + dy * 0.4), (300 + side * 170, hy + 40 + dy * 1.6 + droop)], (70, 60, 60), 3)
        if self.hat_on:
            self.santa_hat(t, hy)
        if pose == "helmet" or self.helmet_on:
            self.helmet(t, hy)
        # коробка
        self.poly([(96, 430), (180, 470), (100, 500)], self.BOX_D)            # левый клапан
        self.poly([(504, 430), (420, 470), (500, 500)], self.BOX_D)            # правый клапан
        self.poly([(92, 486), (508, 486), (496, 712), (104, 712)], self.BOX)
        self.d.rectangle([110 * self.S, 500 * self.S, 490 * self.S, 516 * self.S], fill=(222, 200, 150))   # скотч
        self.ell(300, 600, 46, 46, None)
        self.d.ellipse([254 * self.S, 554 * self.S, 346 * self.S, 646 * self.S], outline=(196, 60, 60), width=6 * self.S)
        self.d.text((300 * self.S, 602 * self.S), "?", fill=(196, 60, 60), anchor="mm",
                    font=_font(64 * self.S))
        # лапы
        if pose == "mug":
            self.mug(t, 404, 458)
            self.ell(216, 486, 40, 26, self.CREAM)
        elif pose == "soap":
            self.soap(t, 404, 462)
            self.ell(216, 486, 40, 26, self.CREAM)
        elif pose == "lick":
            self.lick(t, hy, bob, licking)
            self.ell(216, 486, 40, 26, self.CREAM)
        elif pose == "fish":
            self.fish(t, 404, 452)
            self.ell(216, 486, 40, 26, self.CREAM)
        elif pose == "bowl":
            self.bowl(t, 404, 448)
            self.ell(216, 486, 40, 26, self.CREAM)
        elif pose in ("point", "wave", "think", "hands_up", "shrug"):
            self.arms(t, pose, [(208, 440 + bob * 0.4), (392, 440 + bob * 0.4)], self.FUR, self.CREAM, w=34, scale=0.85, r=26)
        else:
            for side in (-1, 1):
                self.ell(300 + side * 84, 486, 40, 26, self.CREAM)
        if asleep:
            self.zzz(t, hy)

    def mug(self, t, mx, my):
        """Кружка кофе в лапе, над ней пар."""
        d = self.layer()
        for k in range(3):
            ph = (t * 0.55 + k / 3) % 1.0
            x = mx - 22 + k * 22 + math.sin(t * 2.6 + k * 2) * 5
            y = my - 48 - ph * 34
            a = int(200 * math.sin(math.pi * ph))
            d.line([(x * self.S, y * self.S), ((x + 7 * math.sin(t * 3 + k)) * self.S, (y - 20) * self.S)],
                   fill=(255, 255, 255, a), width=5 * self.S)
        self.flatten()
        self.arc(mx + 50, my + 6, 22, 26, 270, 90, OL, 18)
        self.arc(mx + 50, my + 6, 22, 26, 272, 88, (70, 160, 225), 7)
        self.rrect(mx - 46, my - 40, mx + 46, my + 48, 14, (70, 160, 225))
        self.d.rectangle([(mx - 42) * self.S, (my - 4) * self.S, (mx + 42) * self.S, (my + 10) * self.S], fill=(255, 255, 255))
        self.ell(mx, my - 36, 40, 8, (92, 58, 36), ol=False)
        self.ell(mx + 18, my + 44, 40, 26, self.CREAM)

    def soap(self, t, mx, my):
        """Брусок мыла в лапе, над ним всплывают пузыри."""
        d = self.layer()
        for k in range(6):
            ph = (t * 0.3 + k / 6) % 1.0
            x = mx - 40 + k * 17 + math.sin(t * 1.6 + k * 1.9) * 12
            y = my - 44 - ph * 210
            r = 9 + (k * 7) % 4 * 3 + ph * 8
            a = int(235 * math.sin(math.pi * ph) ** 0.6)
            S_ = self.S
            d.ellipse([(x - r) * S_, (y - r) * S_, (x + r) * S_, (y + r) * S_], fill=(190, 230, 255, int(a * 0.28)),
                      outline=(255, 255, 255, a), width=3 * S_)
            d.ellipse([(x - r * 0.55) * S_, (y - r * 0.6) * S_, (x - r * 0.15) * S_, (y - r * 0.2) * S_],
                      fill=(255, 255, 255, a))
        self.flatten()
        self.rrect(mx - 54, my - 32, mx + 54, my + 28, 20, (255, 168, 200))
        self.rrect(mx - 40, my - 24, mx + 14, my - 14, 5, (255, 222, 236), ol=False)
        self.ell(mx + 14, my + 30, 40, 26, self.CREAM)

    def fish(self, t, mx, my):
        """Рыбка в лапе: хвост виляет, иногда поблёскивает чешуя."""
        w = math.sin(t * 2 * math.pi * 1.3) * 12
        tx = mx + 62
        self.poly([(tx - 6, my), (tx + 46, my - 30 + w), (tx + 34, my + w * 0.3), (tx + 46, my + 30 + w)], (96, 150, 210))
        self.poly([(mx - 18, my - 30), (mx + 10, my - 56), (mx + 30, my - 32)], (96, 150, 210))      # спинной плавник
        self.ell(mx, my, 72, 34, (150, 196, 235))
        self.ell(mx + 4, my + 12, 52, 14, (226, 240, 252), ol=False)                                  # светлое брюшко
        for k in range(3):                                                                            # чешуя
            self.arc(mx + 6 + k * 16, my - 6, 9, 11, 300, 60, (96, 150, 210), 3)
        self.arc(mx - 34, my, 12, 22, 300, 60, (60, 110, 170), 4)                                     # жабра
        self.ell(mx - 50, my - 8, 8, 8, (255, 255, 255))
        self.ell(mx - 49, my - 8, 4, 4, (30, 30, 40), ol=False)
        g = max(0.0, math.sin(t * 1.7)) ** 8                                                          # блик
        if g > 0.05:
            d = self.layer()
            S_ = self.S
            d.ellipse([(mx - 6) * S_, (my - 26) * S_, (mx + 22) * S_, (my - 16) * S_], fill=(255, 255, 255, int(220 * g)))
            self.flatten()
        self.ell(mx + 10, my + 36, 40, 26, self.CREAM)

    def bowl(self, t, mx, my):
        """Пустая кошачья миска в лапе — лёгкое покачивание, внутри только косточка."""
        sw = math.sin(t * 2.4) * 4
        my = my + sw
        self.poly([(mx - 70, my - 22), (mx + 70, my - 22), (mx + 52, my + 30), (mx - 52, my + 30)], (226, 70, 80))
        self.d.rectangle([(mx - 60) * self.S, (my + 2) * self.S, (mx + 60) * self.S, (my + 10) * self.S], fill=(255, 255, 255))
        self.ell(mx, my - 22, 70, 18, (226, 70, 80))
        self.ell(mx, my - 21, 58, 12, (150, 36, 46), ol=False)                                       # пусто
        self.line([(mx - 22, my - 22), (mx + 22, my - 22)], (250, 246, 236), 4)                       # рыбья косточка
        for k in (-12, 0, 12):
            self.line([(mx + k, my - 28), (mx + k, my - 16)], (250, 246, 236), 3)
        self.poly([(mx + 22, my - 22), (mx + 32, my - 29), (mx + 32, my - 15)], (250, 246, 236), ol=False)
        self.ell(mx + 6, my + 36, 40, 26, self.CREAM)

    def santa_hat(self, t, hy):
        """Новогодний колпак: красный конус с загнутой вправо макушкой, белая пушистая опушка и помпон,
        который покачивается. Уши торчат по бокам из-под опушки."""
        RED, RED_D, FUR_W = (214, 40, 52), (168, 24, 38), (250, 248, 244)
        sw = math.sin(t * 1.7) * 7                                         # покачивание кончика
        tip = (424 + sw, hy - 236 + abs(sw) * 0.4)
        cone = [(186, hy - 118), (196, hy - 176), (222, hy - 222), (262, hy - 260), (312, hy - 280), (362, hy - 282),
                (402, hy - 270), (tip[0] + 6, tip[1] - 10), (tip[0] - 4, tip[1] + 8), (384, hy - 246),
                (350, hy - 242), (338, hy - 222), (372, hy - 190), (402, hy - 150), (414, hy - 118)]
        self.poly(cone, RED)
        self.poly([(232, hy - 190), (262, hy - 236), (300, hy - 258), (286, hy - 224), (262, hy - 194)], RED_D, ol=False)
        self.line([(250, hy - 150), (270, hy - 204), (318, hy - 252)], (236, 90, 96), 6)   # блик на ткани
        # опушка: скруглённая полоса + «пух» кружками по краю
        self.rrect(168, hy - 146, 432, hy - 96, 25, FUR_W)
        for k in range(9):
            x = 182 + k * 30
            self.ell(x, hy - 98 + (4 if k % 2 else 0), 15, 11, FUR_W, ol=False)
            self.ell(x + 8, hy - 143 - (3 if k % 2 else 0), 13, 9, FUR_W, ol=False)
        self.arc(300, hy - 121, 128, 22, 200, 340, (222, 222, 230), 4)
        # помпон
        self.ell(tip[0] + 10, tip[1] + 14, 30, 30, FUR_W)
        self.ell(tip[0] + 2, tip[1] + 6, 10, 9, (255, 255, 255), ol=False)
        self.arc(tip[0] + 10, tip[1] + 14, 22, 22, 20, 120, (214, 214, 224), 4)

    def helmet(self, t, hy):
        """Прозрачный космический шлем-пузырь поверх головы, по стеклу иногда пробегает блик."""
        if self.helmet_style == "diving":
            return self.diving_helmet(t, hy)
        cx, cy, r = 300, hy - 34, 214
        S_ = self.S
        d = self.layer()
        d.ellipse([(cx - r) * S_, (cy - r) * S_, (cx + r) * S_, (cy + r) * S_], fill=(190, 225, 255, 44),
                  outline=(236, 246, 255, 215), width=7 * S_)
        d.arc([(cx - r + 24) * S_, (cy - r + 24) * S_, (cx + r - 24) * S_, (cy + r - 24) * S_], 198, 252,
              fill=(255, 255, 255, 190), width=12 * S_)
        d.ellipse([(cx - 132) * S_, (cy - 150) * S_, (cx - 104) * S_, (cy - 122) * S_], fill=(255, 255, 255, 200))
        g = max(0.0, math.sin(t * 0.9)) ** 10                                 # бегущий блик
        if g > 0.03:
            x = cx - 120 + 240 * ((t * 0.9 / math.pi) % 1.0)
            d.line([((x - 40) * S_, (cy + 120) * S_), ((x + 40) * S_, (cy - 120) * S_)], fill=(255, 255, 255, int(120 * g)),
                   width=26 * S_)
        self.flatten()
        self.rrect(cx - 156, cy + r - 40, cx + 156, cy + r - 2, 18, (196, 204, 222))   # металлическое кольцо шлема
        for k in (-110, -40, 40, 110):
            self.ell(cx + k, cy + r - 21, 7, 7, (120, 130, 156), ol=False)

    def diving_helmet(self, t, hy):
        """Водолазный шлем: стеклянный купол в латунной оправе, боковые иллюминаторы и клапан сверху."""
        cx, cy, r = 300, hy - 34, 214
        S_ = self.S
        BR, BR_D = (214, 158, 64), (150, 100, 36)
        d = self.layer()
        d.ellipse([(cx - r) * S_, (cy - r) * S_, (cx + r) * S_, (cy + r) * S_], fill=(150, 215, 235, 46),
                  outline=(*BR, 255), width=13 * S_)
        d.ellipse([(cx - r + 9) * S_, (cy - r + 9) * S_, (cx + r - 9) * S_, (cy + r - 9) * S_],
                  outline=(255, 214, 120, 150), width=3 * S_)
        d.arc([(cx - r + 30) * S_, (cy - r + 30) * S_, (cx + r - 30) * S_, (cy + r - 30) * S_], 200, 250,
              fill=(255, 255, 255, 180), width=11 * S_)
        d.ellipse([(cx - 128) * S_, (cy - 146) * S_, (cx - 102) * S_, (cy - 120) * S_], fill=(255, 255, 255, 190))
        for sx in (-1, 1):                                                     # боковые иллюминаторы
            px, py, pr = cx + sx * (r - 4), cy + 26, 38
            d.ellipse([(px - pr) * S_, (py - pr) * S_, (px + pr) * S_, (py + pr) * S_], fill=(150, 215, 235, 120),
                      outline=(*BR, 255), width=10 * S_)
            for a in range(0, 360, 90):
                bx, by = px + 30 * math.cos(math.radians(a + 45)), py + 30 * math.sin(math.radians(a + 45))
                d.ellipse([(bx - 4) * S_, (by - 4) * S_, (bx + 4) * S_, (by + 4) * S_], fill=(*BR_D, 255))
        d.rounded_rectangle([(cx - 26) * S_, (cy - r - 22) * S_, (cx + 26) * S_, (cy - r + 8) * S_], 8 * S_,
                            fill=(*BR, 255), outline=(*BR_D, 255), width=3 * S_)          # клапан сверху
        g = max(0.0, math.sin(t * 0.9)) ** 10                                 # бегущий блик
        if g > 0.03:
            x = cx - 120 + 240 * ((t * 0.9 / math.pi) % 1.0)
            d.line([((x - 40) * S_, (cy + 120) * S_), ((x + 40) * S_, (cy - 120) * S_)], fill=(255, 255, 255, int(110 * g)),
                   width=24 * S_)
        self.flatten()
        self.rrect(cx - 176, cy + r - 46, cx + 176, cy + r + 4, 20, BR)          # латунный воротник
        self.rrect(cx - 176, cy + r - 46, cx + 176, cy + r - 34, 6, (240, 196, 110))
        for k in (-140, -70, 0, 70, 140):
            self.ell(cx + k, cy + r - 18, 9, 9, BR_D, ol=False)

    def lick(self, t, hy, bob, licking):
        """Кот умывается: правая лапа у мордочки, в паузах речи — язык лижет лапу."""
        ph = math.sin(t * 2 * math.pi * 1.1)
        px, py = 356 - (8 if licking else 0), hy + 112 - (6 * ph if licking else 0)
        self.hose([(392, 440 + bob * 0.4), (404, hy + 190), (px + 10, py + 14)], self.FUR, 34)
        if licking:
            tl = 0.5 + 0.5 * math.sin(t * 2 * math.pi * 2.2)
            self.ell(px - 34, py - 6 - 5 * tl, 17, 13 + 7 * tl, (240, 110, 130))
        self.ell(px, py, 40, 31, self.CREAM)
        for k in (-1, 0, 1):                                    # «пальчики»
            self.arc(px + k * 16, py + 22, 7, 6, 200, 340, OL, 3)

    def zzz(self, t, hy):
        d = self.layer()
        for k in range(3):
            ph = (t * 0.32 + k / 3) % 1.0
            a = int(255 * min(1.0, ph * 4) * min(1.0, (1 - ph) * 3))
            x = 448 + ph * 100 + k * 6
            y = hy - 110 - ph * 150
            f = _font((30 + ph * 34) * self.S)
            d.text((x * self.S, y * self.S), "Z", font=f, anchor="mm", fill=(205, 222, 255, a),
                   stroke_width=int(4 * self.S), stroke_fill=(*OL, a))
        self.flatten()


_FONTS = {}


def _font(size):
    from PIL import ImageFont
    if size not in _FONTS:
        _FONTS[size] = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Black.otf", int(size))
    return _FONTS[size]


# ======================================================================= Зорк — инопланетянин
class Zork(Mascot):
    name = "Зорк"
    key = "zork"
    blurb = "Инопланетянин-турист: изучает землян и всему удивляется."
    seed = 0.88
    SKIN, SKIN_D, SUIT, ACC = (128, 222, 168), (86, 178, 128), (214, 220, 236), (150, 92, 255)

    def body(self, t, emotion, pose, talk, look):
        bob = math.sin(t * 1.8) * 8
        # ноги
        for side in (-1, 1):
            x0 = 300 + side * 44
            self.hose([(x0, 600 + bob), (x0, 666 + bob * 0.4)], self.SUIT, 26)
            self.ell(x0 + side * 10, 680 + bob * 0.4, 36, 18, (90, 80, 140))
        # костюм
        self.poly([(220, 420 + bob), (380, 420 + bob), (404, 612 + bob), (196, 612 + bob)], self.SUIT)
        self.ell(300, 520 + bob, 36, 36, self.ACC)
        self.d.text((300 * self.S, 522 * self.S + bob * self.S), "?", fill=(255, 255, 255), anchor="mm", font=_font(44 * self.S))
        self.arms(t, pose, [(228, 450 + bob), (372, 450 + bob)], self.SUIT, self.SKIN, w=22, r=24)
        self.rrect(236, 404 + bob, 364, 436 + bob, 16, (170, 178, 204))
        # антенны
        hb = bob * 1.1
        for side in (-1, 1):
            sw = math.sin(t * 2.6 + side) * 10
            self.hose([(300 + side * 60, 150 + hb), (300 + side * 96 + sw, 82 + hb), (300 + side * 118 + sw, 52 + hb)], self.SKIN, 10)
            self.ell(300 + side * 120 + sw, 46 + hb, 20, 20, (255, 120, 190))
        # голова
        self.ell(300, 268 + hb, 178, 150, self.SKIN)
        self.ell(244, 168 + hb, 44, 18, (190, 245, 214), ol=False)
        for k in range(3):                                         # пятнышки
            self.ell(392 + k * 18, 196 + hb + k * 22, 9 - k * 2, 9 - k * 2, self.SKIN_D, ol=False)
        self.brows(300, 196 + hb, 70, 44, emotion, col=(50, 110, 80), thick=9)
        self.eyes(t, 300, 262 + hb, 70, 48, 56, emotion, look, sclera=(255, 255, 255), pupil=(28, 22, 50), lid=self.SKIN)
        if emotion in ("happy", "excited"):
            for side in (-1, 1):
                self.ell(300 + side * 118, 330 + hb, 22, 12, (255, 150, 180), ol=False)
        self.mouth(300, 352 + hb, 92, emotion, talk, t)


MASCOTS = {m.key: m for m in (Kyu, Bit, Shredi, Zork)}


def sheet(path, size=(1920, 1080)):
    """Лист выбора персонажа: 4 колонки, главная поза + 2 эмоции."""
    from PIL import ImageFont
    Wd, Hd = size
    bg = Image.new("RGB", size, (20, 16, 40))
    g = ImageDraw.Draw(bg)
    for y in range(Hd):
        k = y / Hd
        g.line([(0, y), (Wd, y)], fill=(int(24 + 30 * k), int(18 + 10 * k), int(52 + 40 * k)))
    fT = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Black.otf", 54)
    fN = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Black.otf", 64)
    fB = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Medium.otf", 25)
    fS = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-SemiBold.otf", 22)
    g.text((Wd / 2, 52), "ВЫБЕРИ ВЕДУЩЕГО ДЛЯ ЛОНГА", font=fT, fill=(255, 255, 255), anchor="mm")
    cw = Wd // 4
    for i, (key, M) in enumerate(MASCOTS.items()):
        m = M()
        x0 = i * cw
        card = Image.new("RGBA", (cw - 30, Hd - 120), (255, 255, 255, 16))
        cd = ImageDraw.Draw(card)
        cd.rounded_rectangle([0, 0, cw - 31, Hd - 121], radius=30, outline=(255, 255, 255, 60), width=3, fill=(255, 255, 255, 14))
        bg.paste(card, (x0 + 15, 100), card)
        g.text((x0 + cw / 2, 150), f"{i + 1}. {m.name}", font=fN, fill=(255, 214, 60), anchor="mm")
        big = m.draw(t=0.9, emotion="happy", pose="wave", talk=0.45).resize((410, 492), Image.LANCZOS)
        bg.paste(big, (x0 + (cw - 410) // 2, 190), big)
        for j, (emo, pose, lab) in enumerate((("surprised", "point", "удивление"), ("thinking", "think", "размышление"))):
            sm = m.draw(t=2.3 + j, emotion=emo, pose=pose, talk=0.0).resize((190, 228), Image.LANCZOS)
            sx = x0 + cw / 2 - 200 + j * 210
            bg.paste(sm, (int(sx), 690), sm)
            g.text((sx + 95, 926), lab, font=fS, fill=(200, 196, 230), anchor="mm")
        # описание
        words, lines, cur = m.blurb.split(), [], ""
        for w_ in words:
            tt = (cur + " " + w_).strip()
            if fB.getlength(tt) > cw - 70:
                lines.append(cur)
                cur = w_
            else:
                cur = tt
        lines.append(cur)
        for k, ln in enumerate(lines[:3]):
            g.text((x0 + cw / 2, 972 + k * 32), ln, font=fB, fill=(235, 232, 250), anchor="mm")
    bg.save(path)
    return path
