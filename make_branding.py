"""Brand art for Respawn Rookie: profile picture (800x800) and banner (2560x1440).
Run: python make_branding.py   ->   out\\branding\\profile.png, banner.png
"""
import math
import os
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFont

FONT = "C:/Windows/Fonts/ariblk.ttf"
INK = (22, 20, 40)
TEAL = (0, 230, 200)
PINK = (255, 70, 150)
YELLOW = (255, 214, 0)
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "channel")
SS = 2


def gradient(w, h, top, bot):
    t = np.linspace(0, 1, h)[:, None, None]
    arr = np.array(top)[None, None, :] * (1 - t) + np.array(bot)[None, None, :] * t
    return Image.fromarray(np.repeat(arr, w, axis=1).astype("uint8"), "RGB")


def font(size):
    return ImageFont.truetype(FONT, int(size * SS))


class Pen:
    def __init__(self, im):
        self.im, self.d = im, ImageDraw.Draw(im)

    def line(self, pts, w, fill):
        pp = [(x * SS, y * SS) for x, y in pts]
        self.d.line(pp, fill=fill, width=int(w * SS), joint="curve")
        r = w * SS / 2
        for x, y in (pp[0], pp[-1]):
            self.d.ellipse((x - r, y - r, x + r, y + r), fill=fill)

    def circle(self, c, r, fill=None, outline=None, w=0):
        x, y = c[0] * SS, c[1] * SS
        self.d.ellipse((x - r * SS, y - r * SS, x + r * SS, y + r * SS), fill=fill, outline=outline, width=int(w * SS))

    def rect(self, box, fill=None, r=0, outline=None, w=0):
        self.d.rounded_rectangle([v * SS for v in box], radius=r * SS, fill=fill, outline=outline, width=int(w * SS))

    def arc(self, box, a0, a1, w, fill):
        self.d.arc([v * SS for v in box], a0, a1, fill=fill, width=int(w * SS))

    def poly(self, pts, fill):
        self.d.polygon([(x * SS, y * SS) for x, y in pts], fill=fill)

    def text(self, xy, s, size, fill, anchor="mm", stroke=0):
        self.d.text((xy[0] * SS, xy[1] * SS), s, font=font(size), fill=fill, anchor=anchor,
                    stroke_width=int(stroke * SS), stroke_fill=INK)


def head(p, cx, cy, r):
    """Stickman head with gamer headset."""
    p.arc((cx - r * 1.1, cy - r * 1.1, cx + r * 1.1, cy + r * 1.1), 180, 360, r * 0.16, INK)
    p.arc((cx - r * 1.1, cy - r * 1.1, cx + r * 1.1, cy + r * 1.1), 180, 360, r * 0.1, TEAL)
    p.circle((cx, cy), r, fill="white", outline=INK, w=r * 0.07)
    for sx in (-1, 1):
        p.rect((cx + sx * r * 1.12 - r * 0.16, cy - r * 0.3, cx + sx * r * 1.12 + r * 0.16, cy + r * 0.35),
               fill=TEAL, r=r * 0.1, outline=INK, w=r * 0.05)
        p.circle((cx + sx * r * 0.36, cy - r * 0.05), r * 0.09, fill=INK)
        p.line([(cx + sx * r * 0.6, cy - r * 0.33), (cx + sx * r * 0.18, cy - r * 0.22)], r * 0.06, INK)
    p.line([(cx - r * 1.12, cy + r * 0.3), (cx - r * 0.95, cy + r * 0.72), (cx - r * 0.5, cy + r * 0.78)], r * 0.06, INK)
    p.circle((cx - r * 0.5, cy + r * 0.78), r * 0.1, fill=TEAL, outline=INK, w=r * 0.04)
    p.arc((cx - r * 0.35, cy + r * 0.05, cx + r * 0.35, cy + r * 0.6), 20, 160, r * 0.07, INK)


def controller(p, cx, cy, w):
    h = w * 0.42
    p.rect((cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), fill=(70, 70, 90), r=h * 0.4, outline=INK, w=w * 0.03)
    p.line([(cx - w * 0.3, cy), (cx - w * 0.14, cy)], w * 0.045, "white")
    p.line([(cx - w * 0.22, cy - h * 0.2), (cx - w * 0.22, cy + h * 0.2)], w * 0.045, "white")
    p.circle((cx + w * 0.2, cy - h * 0.08), w * 0.035, fill=PINK)
    p.circle((cx + w * 0.3, cy + h * 0.08), w * 0.035, fill=YELLOW)


def respawn_ring(p, cx, cy, r, w):
    p.arc((cx - r, cy - r, cx + r, cy + r), 60, 340, w, TEAL)
    a = math.radians(340)
    pos = (cx + r * math.cos(a), cy + r * math.sin(a))
    tan = (-math.sin(a), math.cos(a))
    nor = (math.cos(a), math.sin(a))
    tip = (pos[0] + tan[0] * w * 1.8, pos[1] + tan[1] * w * 1.8)
    b1 = (pos[0] + nor[0] * w * 1.5, pos[1] + nor[1] * w * 1.5)
    b2 = (pos[0] - nor[0] * w * 1.5, pos[1] - nor[1] * w * 1.5)
    p.poly([tip, b1, b2], TEAL)


def pixel_heart(p, x, y, s, col=PINK):
    shape = ["01100110", "11111111", "11111111", "11111111", "01111110", "00111100", "00011000"]
    for r, row in enumerate(shape):
        for c, v in enumerate(row):
            if v == "1":
                p.rect((x + c * s, y + r * s, x + (c + 1) * s, y + (r + 1) * s), fill=col)


def profile():
    S = 800
    im = gradient(S * SS, S * SS, (60, 30, 120), (20, 12, 50))
    p = Pen(im)
    respawn_ring(p, 400, 400, 340, 34)
    head(p, 400, 410, 175)
    im = im.resize((S, S), Image.LANCZOS)
    im.save(os.path.join(OUT, "profile_picture.png"))
    # preview showing how the circular crop looks
    m = Image.new("L", (S, S), 0)
    ImageDraw.Draw(m).ellipse((0, 0, S - 1, S - 1), fill=255)
    prev = Image.new("RGB", (S, S), (240, 240, 240))
    prev.paste(im, (0, 0), m)
    prev.save(os.path.join(OUT, "profile_circle_preview.png"))


def banner():
    W, H = 2560, 1440
    im = gradient(W * SS, H * SS, (50, 25, 110), (15, 10, 40))
    p = Pen(im)
    rnd = random.Random(7)
    # perspective grid floor + stars (decor outside safe area is fine, it shows on TV/desktop wide)
    horizon = 980
    for i in range(-30, 31):
        p.line([(W / 2 + i * 30, horizon), (W / 2 + i * 220, H)], 3, (120, 70, 200))
    for k in range(1, 9):
        y = horizon + (k / 8) ** 2 * (H - horizon)
        p.line([(0, y), (W, y)], 3, (120, 70, 200))
    for _ in range(90):
        x, y = rnd.randint(0, W), rnd.randint(0, horizon - 40)
        if 560 < x < 2000 and 450 < y < 980:
            continue
        s = rnd.choice([4, 6, 8])
        p.rect((x, y, x + s, y + s), fill=rnd.choice(["white", TEAL, YELLOW, PINK]))
    # side decor
    for sx, sy in ((120, 200), (2300, 220), (200, 1100), (2250, 1120)):
        pixel_heart(p, sx, sy, 14, rnd.choice([PINK, YELLOW]))
    controller(p, 300, 640, 360)
    controller(p, 2260, 640, 360)
    respawn_ring(p, 170, 880, 90, 14)
    respawn_ring(p, 2390, 880, 90, 14)
    # safe area content: 1235 x 338, centred at (1280, 720)
    head(p, 775, 720, 80)
    p.text((1405, 700), "RESPAWN ROOKIE", 90, "white", stroke=9)
    p.text((1405, 800), "FAIL.  RESPAWN.  REPEAT.", 44, TEAL, stroke=6)
    im = im.resize((W, H), Image.LANCZOS)
    im.save(os.path.join(OUT, "banner.png"))
    # preview with safe area box
    pv = im.copy()
    ImageDraw.Draw(pv).rectangle((1280 - 617, 720 - 169, 1280 + 617, 720 + 169), outline=(255, 255, 0), width=5)
    pv.resize((1280, 720)).save(os.path.join(OUT, "banner_safe_area_preview.png"))


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    profile()
    banner()
    print("saved to", OUT)
