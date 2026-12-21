#!/usr/bin/env python
"""Animatique gratuite de Kaze vs Taiga : 12 plans animés, paliers de puissance, sous-titres FR, bruitages de synthèse.
python make_animatic.py <film.json> <out.mp4>   (Pillow, numpy, ffmpeg ; aucun service, aucun crédit)"""
import json, math, random, subprocess, sys, wave
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, FPS = 1280, 720, 24
HERE = Path(__file__).resolve().parent
FONT = str(HERE.parents[2] / "skills/ai-animated-short-film-director-consistent-characters-wan-codex/fonts/Baloo2-ExtraBold.ttf")
TEAL, CYAN, MAGMA, EMBER, OBS = (25, 195, 176), (191, 246, 238), (255, 106, 26), (199, 40, 30), (21, 18, 26)
AMBER, MIST, LANT = (232, 163, 61), (111, 133, 151), (246, 239, 224)
SKIN = (246, 204, 170)
rnd = random.Random(7)

def lerp(a, b, t): return a + (b - a) * t
def mix(c1, c2, t): return tuple(int(lerp(a, b, t)) for a, b in zip(c1, c2))
def ease(t): t = max(0, min(1, t)); return t * t * (3 - 2 * t)

# ---------- decor ----------
def sky(img, dark=0.0):
    a = np.linspace(0, 1, H)[:, None]
    top, mid, bot = np.array([60, 40, 110]), np.array([200, 90, 80]), np.array([245, 165, 70])
    col = np.where(a < 0.55, top + (mid - top) * (a / 0.55)[..., None], mid + (bot - mid) * ((a - 0.55) / 0.45)[..., None])
    col = col[:, 0, :] * (1 - dark)
    arr = np.repeat(col[:, None, :], W, axis=1).astype(np.uint8)
    img.paste(Image.fromarray(arr))

def village(d, t, cam=1.0, ox=0, oy=0, dark=0.0):
    def P(x, y): return (W / 2 + (x - W / 2) * cam + ox, H / 2 + (y - H / 2) * cam + oy)
    d.ellipse([*P(560, 330), *P(720, 490)], fill=mix((255, 190, 90), (40, 30, 60), dark))  # sun
    for k, (c, h) in enumerate([((80, 70, 110), 260), ((60, 55, 90), 330)]):            # mountains
        pts = [P(-200, 720)] + [P(x, 720 - h - 60 * math.sin(x / 140 + k)) for x in range(-200, 1500, 80)] + [P(1500, 720)]
        d.polygon(pts, fill=mix(c, (15, 12, 25), dark))
    d.rectangle([*P(610, 250), *P(670, 560)], fill=mix((225, 235, 245), MIST, 0.3 + dark * 0.5))        # waterfall
    for k in range(6):
        y = 250 + ((t * 260 + k * 55) % 310)
        d.line([P(615 + k * 9, y), P(615 + k * 9, y + 30)], fill=(255, 255, 255), width=2)
    for side in (-1, 1):                                                                    # terraced roofs
        for r in range(4):
            x0 = 640 + side * (260 + r * 110); y0 = 420 + r * 55
            pts = [P(x0 - 150, y0 + 40), P(x0 - 110, y0), P(x0 + 110, y0), P(x0 + 150, y0 + 40)]
            d.polygon(pts, fill=mix((40, 55, 95), (10, 12, 25), dark))
            d.rectangle([*P(x0 - 120, y0 + 40), *P(x0 + 120, y0 + 110)], fill=mix((70, 50, 45), (15, 12, 20), dark))
    d.rectangle([*P(625, 300), *P(655, 600)], fill=mix((90, 55, 35), OBS, dark))           # cedar
    for k in range(5):
        cx, cy, rr = 640 + 50 * math.sin(k * 2.1 + t * 0.8) * 0.3, 300 - k * 35, 120 - k * 18
        d.ellipse([*P(cx - rr, cy - rr * 0.5), *P(cx + rr, cy + rr * 0.5)], fill=mix((30, 90, 70), (8, 20, 18), dark))
    d.rectangle([*P(0, 610), *P(W, 640)], fill=mix((180, 40, 40), (40, 10, 10), dark))        # red bridge
    for k in range(14):                                                                      # lanterns
        x = 80 + k * 90; y = 360 + 25 * math.sin(k * 0.9) + 6 * math.sin(t * 3 + k)
        d.ellipse([*P(x - 9, y - 11), *P(x + 9, y + 11)], fill=mix(LANT, (60, 50, 40), dark * 0.7))

# ---------- fighter ----------
def fighter(img, who, x, y, s, face, tier=0, t=0.0, pose="stand", mouth=0.0, alpha=255):
    """who: kaze|taiga ; face: +1 looks right, -1 left ; s: scale (head radius in px)."""
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    k = who == "kaze"
    hair = TEAL if k else EMBER
    if not k and tier >= 3: hair = (255, 140, 40)
    cloth = (60, 62, 70) if k else (240, 238, 232)
    trim = TEAL if k else (200, 40, 40)
    aura = TEAL if k else MAGMA
    if tier >= 1:                                                                            # aura
        for r in range(4, 0, -1):
            a = int((30 + 25 * tier) * (r / 4) * (0.85 + 0.15 * math.sin(t * 12 + r)))
            d.ellipse([x - s * (2 + r * 0.7 * tier / 2), y - s * (3 + r * 0.6), x + s * (2 + r * 0.7 * tier / 2), y + s * (6 + r * 0.3)], fill=aura + (a,))
    if k and tier >= 2:                                                                      # wind wings
        n = 2 if tier == 2 else 4
        for i in range(n):
            ang = (-0.5 - 0.35 * i) * face * -1
            flap = 0.15 * math.sin(t * 6 + i)
            for side in (-1,):
                L = s * (6 + 1.5 * i)
                bx, by = x - face * s * 0.6, y + s * 1.6
                tip = (bx - face * L * math.cos(0.6 + i * 0.35 + flap), by - L * math.sin(0.6 + i * 0.35 + flap))
                d.polygon([(bx, by), tip, (bx - face * L * 0.5, by + s * 1.5)], fill=CYAN + (110,), outline=TEAL + (220,))
    if not k and tier >= 3:                                                                  # obsidian shards
        for i in range(7):
            a = t * 1.5 + i * 2 * math.pi / 7
            sx, sy = x + math.cos(a) * s * 3.2, y - s * 0.5 + math.sin(a) * s * 1.2
            d.polygon([(sx, sy - s * 0.6), (sx + s * 0.25, sy), (sx, sy + s * 0.5), (sx - s * 0.25, sy)], fill=OBS + (255,), outline=MAGMA + (255,))
    # legs
    if pose in ("stand", "fly", "punch", "lie"):
        sp = 0.9 if pose != "fly" else 1.4
        for lg in (-1, 1):
            d.line([(x, y + s * 4), (x + lg * s * sp + (face * s * 0.8 if pose == "fly" else 0), y + s * 7)], fill=(30, 30, 36, 255) if k else (70, 70, 76, 255), width=int(s * 0.7))
    elif pose == "crouch":
        d.line([(x, y + s * 4), (x + face * s * 1.5, y + s * 5), (x + face * s * 1.2, y + s * 6.2)], fill=(30, 30, 36, 255), width=int(s * 0.7))
        d.line([(x, y + s * 4), (x - face * s * 1.2, y + s * 6.2)], fill=(30, 30, 36, 255), width=int(s * 0.7))
    # torso
    d.polygon([(x - s * 1.2, y + s * 1.2), (x + s * 1.2, y + s * 1.2), (x + s * 0.9, y + s * 4.2), (x - s * 0.9, y + s * 4.2)], fill=cloth + (255,), outline=(15, 15, 20, 255))
    d.line([(x - s * 0.9, y + s * 3.4), (x + s * 0.9, y + s * 3.4)], fill=trim + (255,), width=int(s * 0.35))
    if not k and tier >= 2:                                                                  # magma cracks
        for i in range(5):
            px = x + rnd.uniform(-1, 1) * s * 0.8; py = y + s * (1.6 + i * 0.5)
            d.line([(px, py), (px + s * 0.3, py + s * 0.3), (px + s * 0.1, py + s * 0.6)], fill=(255, 200, 80, 255), width=2)
    if not k and tier >= 3:
        for sx in (-1, 1):
            d.polygon([(x + sx * s * 1.6, y + s * 1.0), (x + sx * s * 0.8, y + s * 0.9), (x + sx * s * 1.0, y + s * 2.0)], fill=OBS + (255,), outline=MAGMA + (255,))
    # arms
    sh = (x + face * s * 0.9, y + s * 1.6)
    if pose == "punch":
        hand = (x + face * s * 4.2, y + s * 1.4)
    elif pose == "guard":
        hand = (x + face * s * 1.6, y + s * 0.4)
    elif pose == "sign":
        hand = (x + face * s * 0.7, y + s * 0.6)
    else:
        hand = (x + face * s * 1.4, y + s * 3.6)
    armc = SKIN if k else (210, 50, 45)
    d.line([sh, hand], fill=armc + (255,), width=int(s * 0.6))
    d.ellipse([hand[0] - s * 0.45, hand[1] - s * 0.45, hand[0] + s * 0.45, hand[1] + s * 0.45], fill=((150, 155, 160) if k else (210, 50, 45)) + (255,))
    if k and tier >= 1:
        for i in range(3):
            ph = t * 9 + i * 2
            d.arc([hand[0] - s * (0.8 + i * 0.3), hand[1] - s * (0.8 + i * 0.3), hand[0] + s * (0.8 + i * 0.3), hand[1] + s * (0.8 + i * 0.3)], math.degrees(ph), math.degrees(ph) + 200, fill=CYAN + (230,), width=3)
    if not k and tier >= 1:
        for i in range(6):
            px, py = hand[0] + rnd.uniform(-1, 1) * s, hand[1] - rnd.uniform(0, 1.6) * s
            d.ellipse([px, py, px + 4, py + 4], fill=(255, 190, 60, 255))
    # back arm
    d.line([(x - face * s * 0.9, y + s * 1.6), (x - face * s * 1.3, y + s * 3.5)], fill=armc + (255,), width=int(s * 0.55))
    # scarf (kaze)
    if k:
        pts = [(x - face * s * 0.3, y + s * 0.9)] + [(x - face * s * (0.6 + i * 0.9), y + s * (0.9 + 0.35 * math.sin(t * 8 + i))) for i in range(1, 7)]
        d.line(pts, fill=(CYAN if tier >= 3 else (250, 250, 250)) + (255,), width=int(s * 0.45))
    # head
    d.ellipse([x - s, y - s, x + s, y + s], fill=SKIN + (255,), outline=(15, 15, 20, 255), width=2)
    # hair
    if k:
        spikes = [(x - s * 1.1, y - s * 0.1)] + [(x - face * s * (1.0 - i * 0.4) - face * s * (0.6 if tier >= 3 else 0.2) * (i % 2), y - s * (1.0 + 0.5 * (i % 2)) - (s * 0.6 if tier >= 2 else 0)) for i in range(6)] + [(x + s * 1.1, y - s * 0.1)]
        d.polygon(spikes, fill=hair + (255,))
        if tier >= 3:
            d.polygon([(x - s * 0.9, y - s * 0.45), (x + face * s * 1.6, y - s * 0.2), (x - s * 0.9, y + s * 0.05)], fill=CYAN + (220,))
        d.line([(x - face * s * 0.3, y - s * 0.2), (x + face * s * 0.3, y - s * 0.1)], fill=(255, 255, 255, 255), width=2)  # scar
    else:
        d.chord([x - s * 1.05, y - s * 1.2, x + s * 1.05, y + s * 0.4], 180, 360, fill=hair + (255,))
        tail = [(x - face * s * 0.6, y - s * 0.9)] + [(x - face * s * (1.0 + i * 0.5), y - s * (1.2 + i * 0.25) + s * 0.2 * math.sin(t * 7 + i)) for i in range(1, 5)]
        d.line(tail, fill=(hair if tier < 2 else (255, 170, 40)) + (255,), width=int(s * 0.7))
        if tier >= 2:
            for i in range(4):
                fx, fy = tail[-1][0] + rnd.uniform(-1, 1) * s * 0.5, tail[-1][1] - rnd.uniform(0, 1) * s * 0.8
                d.ellipse([fx - 4, fy - 4, fx + 4, fy + 4], fill=(255, 220, 90, 220))
    # eye + mouth
    ex, ey = x + face * s * 0.45, y - s * 0.1
    eye = (255, 255, 255) if tier < 1 else (CYAN if k and tier < 3 else (230, 255, 250) if k else (255, 150, 40))
    d.ellipse([ex - s * 0.22, ey - s * 0.16, ex + s * 0.22, ey + s * 0.16], fill=eye + (255,), outline=(10, 10, 15, 255))
    if tier < 1:
        d.ellipse([ex + face * s * 0.05 - s * 0.08, ey - s * 0.08, ex + face * s * 0.05 + s * 0.08, ey + s * 0.08], fill=(AMBER if k else (40, 30, 20)) + (255,))
    mx, my = x + face * s * 0.55, y + s * 0.5
    mh = s * 0.08 + s * 0.3 * mouth
    d.ellipse([mx - s * 0.22, my - mh / 2, mx + s * 0.22, my + mh / 2], fill=(90, 20, 25, 255))
    if alpha < 255:
        lay.putalpha(lay.getchannel("A").point(lambda v: v * alpha // 255))
    img.alpha_composite(lay)

# ---------- effects ----------
def flash(img, a):
    if a > 0: img.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(255 * min(1, a)))))

def ring(img, cx, cy, r, col, width=10, a=220):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.ellipse([cx - r, cy - r * 0.45, cx + r, cy + r * 0.45], outline=col + (a,), width=width)
    img.alpha_composite(lay)

def sphere(img, cx, cy, r, c1, c2):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.pieslice([cx - r * 1.3, cy - r * 1.3, cx + r * 1.3, cy + r * 1.3], 90, 270, fill=c1 + (140,))
    d.pieslice([cx - r * 1.3, cy - r * 1.3, cx + r * 1.3, cy + r * 1.3], 270, 450, fill=c2 + (140,))
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 255, 255, 235))
    img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(6)))

def speedlines(img, cx, cy, n=40, a=120):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for i in range(n):
        ang = rnd.uniform(0, 2 * math.pi); r1 = rnd.uniform(260, 420)
        d.line([(cx + math.cos(ang) * r1, cy + math.sin(ang) * r1), (cx + math.cos(ang) * 900, cy + math.sin(ang) * 900)], fill=(255, 255, 255, a), width=rnd.choice([1, 2, 3]))
    img.alpha_composite(lay)

def particles(img, t, col, n=40, rise=True, seed=1):
    r = random.Random(seed); lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for i in range(n):
        x = (r.uniform(0, W) + t * r.uniform(-80, 220)) % W
        y = (r.uniform(0, H) - (t * r.uniform(40, 140) if rise else -t * 60)) % H
        s = r.uniform(2, 6); d.ellipse([x, y, x + s, y + s], fill=col + (int(r.uniform(90, 220)),))
    img.alpha_composite(lay)

def shake(img, amt):
    if amt <= 0: return img
    dx, dy = rnd.uniform(-amt, amt), rnd.uniform(-amt, amt)
    return img.transform(img.size, Image.AFFINE, (1, 0, dx, 0, 1, dy), resample=Image.BILINEAR)

def zoom(img, z, cx=W / 2, cy=H / 2):
    if abs(z - 1) < 1e-3: return img
    return img.transform(img.size, Image.AFFINE, (1 / z, 0, cx - cx / z, 0, 1 / z, cy - cy / z), resample=Image.BILINEAR)

def blur_bg(cols):
    img = Image.new("RGBA", (W, H)); a = np.linspace(0, 1, H)[:, None]
    c = np.array(cols[0]) + (np.array(cols[1]) - np.array(cols[0])) * a[..., None]
    img.paste(Image.fromarray(np.repeat(c[:, 0, :][:, None, :], W, axis=1).astype(np.uint8)))
    return img

# ---------- shots ----------
def shot(sid, t, T):
    u = t / T
    img = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(img)
    if sid == "s01":
        sky(img); village(d, t, cam=1 + 0.12 * u)
        fighter(img, "kaze", 250, 330 - 40 * u, 13 + 2 * u, 1, 0, t, "crouch")
        fighter(img, "taiga", 1030, 330 - 40 * u, 14 + 2 * u, -1, 0, t)
        particles(img, t, (230, 210, 180), 60, False, 3)
    elif sid in ("s02", "s08"):
        k3 = sid == "s08"
        img = blur_bg(((20, 90, 90), (10, 40, 50)) if k3 else ((120, 70, 90), (230, 150, 80)))
        if k3: particles(img, t, CYAN, 90, True, 5); speedlines(img, 640, 360, 25, 60)
        fighter(img, "kaze", 470, 250, 120 if k3 else 95, 1, 3 if k3 else 1, t, "stand" if k3 else "sign", mouth=abs(math.sin(t * 11)) if 0.1 < u < 0.8 else 0)
        img = zoom(img, 1 + 0.06 * u, 470, 260)
    elif sid in ("s03", "s09"):
        t3 = sid == "s09"
        img = blur_bg(((60, 20, 20), (240, 110, 30)) if t3 else ((150, 160, 180), (230, 160, 90)))
        particles(img, t, (255, 170, 60), 90 if t3 else 40, True, 6)
        fighter(img, "taiga", 810, 250, 120 if t3 else 95, -1, 3 if t3 else 1, t, "stand" if t3 else "guard", mouth=(0.9 if t3 else abs(math.sin(t * 10))) if 0.1 < u < 0.8 else 0)
        img = zoom(img, 1 + 0.05 * u, 810, 260)
    elif sid == "s04":
        sky(img); village(d, t, cam=1.25, oy=120)
        hit = 0.35
        if u < hit:
            p = ease(u / hit); kx, tx = lerp(150, 560, p), lerp(1130, 720, p)
        else:
            p = ease((u - hit) / (1 - hit)); kx, tx = lerp(560, 260, p), lerp(720, 1020, p)
        fighter(img, "kaze", kx, 260, 34, 1, 1, t, "guard" if u >= hit * 0.7 else "fly")
        fighter(img, "taiga", tx, 250, 36, -1, 1, t, "punch")
        if u >= hit:
            q = (u - hit) / (1 - hit)
            ring(img, 640, 320, 60 + 700 * q, (255, 240, 200), 12, int(220 * (1 - q)))
            speedlines(img, 640, 320, 30, int(140 * (1 - q)))
            flash(img, 1 - q * 6)
            img = shake(img, 18 * (1 - q))
    elif sid == "s05":
        sky(img); village(d, t, cam=1.6, oy=200, dark=0.15)
        fighter(img, "kaze", 380, 300 - 40 * ease(u), 48, 1, 2 if u > 0.15 else 1, t, "crouch" if u < 0.5 else "stand")
        particles(img, t, CYAN, int(80 * u) + 5, True, 9)
        img = zoom(img, 1 + 0.08 * u, 380, 330)
    elif sid == "s06":
        sky(img, 0.1); village(d, t, cam=1.6, oy=200, dark=0.2)
        fighter(img, "taiga", 900, 280, 50, -1, 2 if u > 0.1 else 1, t, "stand")
        particles(img, t, (255, 140, 50), 90, True, 11); particles(img, t, (220, 220, 220), 40, True, 12)
    elif sid == "s07":
        sky(img, 0.2); village(d, t, cam=1.8, ox=-120, oy=160, dark=0.25)
        hit = 0.45
        p = ease(min(1, u / hit))
        kx, ky = lerp(120, 560, p), lerp(80, 300, p); tx, ty = lerp(1180, 720, p), lerp(560, 330, p)
        if u > hit:
            q = ease((u - hit) / (1 - hit)); kx -= 260 * q; ky -= 80 * q; tx += 260 * q; ty += 60 * q
        fighter(img, "kaze", kx, ky, 34, 1, 2, t, "fly")
        fighter(img, "taiga", tx, ty, 36, -1, 2, t, "punch")
        if u > hit:
            q = (u - hit) / (1 - hit); sphere(img, 640, 320, 40 + 160 * q, TEAL, MAGMA); flash(img, 0.8 - q * 4); img = shake(img, 14 * (1 - q))
        img = img.rotate(-12, resample=Image.BILINEAR, fillcolor=(20, 10, 30))
    elif sid == "s10":
        sky(img, 0.35); village(d, t, cam=1.4, oy=150, dark=0.4)
        hit = 0.35
        p = ease(min(1, u / hit))
        fighter(img, "kaze", lerp(200, 480, p), 260, 40, 1, 3, t, "punch")
        fighter(img, "taiga", lerp(1080, 800, p), 260, 42, -1, 3, t, "punch")
        speedlines(img, 640, 300, 35, 100)
        if u > hit:
            q = (u - hit) / (1 - hit); sphere(img, 640, 300, 30 + 900 * q, TEAL, MAGMA); img = shake(img, 22 * (1 - q * 0.5))
    elif sid == "s11":
        sky(img, 0.5); village(d, t, cam=0.8, oy=-30, dark=0.55)
        r = 60 + 380 * ease(u)
        sphere(img, 640, 560, r, TEAL, MAGMA)
        ring(img, 640, 560, r * 1.6 + 300 * u, (255, 255, 255), 8, int(200 * (1 - u)))
        flash(img, 0.6 * (1 - u))
    elif sid == "s12":
        sky(img, 0.3); village(d, t, cam=1.5, oy=230, dark=0.35)
        d2 = ImageDraw.Draw(img); d2.ellipse([200, 520, 1080, 700], fill=(60, 45, 40))
        bump = ease(min(1, u / 0.35))
        fighter(img, "kaze", 560, 400, 46, -1, 0, t, "stand", mouth=abs(math.sin(t * 9)) if 0.3 < u < 0.7 else 0.3)
        fighter(img, "taiga", 720, 395, 48, 1, 0, t, "stand", mouth=abs(math.sin(t * 7)) if u < 0.3 or u > 0.75 else 0.3)
        d3 = ImageDraw.Draw(img)
        fy = lerp(380, 300, bump)
        d3.line([(605, 450), (640 - 18, fy)], fill=SKIN, width=26); d3.line([(675, 450), (640 + 18, fy)], fill=(210, 50, 45), width=26)
        d3.ellipse([600, fy - 22, 642, fy + 20], fill=(150, 155, 160)); d3.ellipse([638, fy - 22, 680, fy + 20], fill=(210, 50, 45))
        if 0.33 < u < 0.42: ring(img, 640, fy, 40 + 400 * (u - 0.33), (255, 240, 200), 4, 180)
        particles(img, t, (240, 210, 170), 50, False, 14)
        img = zoom(img, 1 + 0.05 * u, 640, 400)
    return img.convert("RGB")

def subtitle(img, text):
    if not text: return img
    d = ImageDraw.Draw(img); f = ImageFont.truetype(FONT, 38)
    d.text((W / 2, H - 50), text, font=f, fill=(255, 255, 255), anchor="mm", stroke_width=4, stroke_fill=(0, 0, 0))
    return img

def endcard(last, k, n):
    base = last.filter(ImageFilter.GaussianBlur(14)); dark = Image.blend(base, Image.new("RGB", (W, H), (11, 15, 25)), 0.55)
    d = ImageDraw.Draw(dark)
    d.text((W / 2, H * 0.44), "MATCH NUL.", font=ImageFont.truetype(FONT, 120), fill=(242, 194, 0), anchor="mm", stroke_width=6, stroke_fill=(11, 15, 25))
    d.text((W / 2, H * 0.6), "Kaze vs Taiga - Episode 1  |  à suivre...", font=ImageFont.truetype(FONT, 34), fill=(244, 241, 234), anchor="mm")
    return Image.blend(last, dark, min(1, (k + 1) / 8))

# ---------- sound (synthesised, royalty-free) ----------
SR = 44100
def noise(n): return np.random.default_rng(1).standard_normal(n)
def env(n, a=0.01, r=0.3):
    e = np.ones(n); na, nr = int(a * SR), int(r * SR)
    if na: e[:na] = np.linspace(0, 1, na)
    if nr: e[-nr:] *= np.linspace(1, 0, nr)
    return e
def lowpass(x, k):
    return np.convolve(x, np.ones(k) / k, mode="same")
def whoosh(d=0.6):
    n = int(d * SR); x = lowpass(noise(n), 30) * np.sin(np.linspace(0, np.pi, n)) ** 2; return x * 0.6
def impact(d=1.0, big=1.0):
    n = int(d * SR); tt = np.arange(n) / SR
    body = np.sin(2 * np.pi * (70 - 30 * tt) * tt) * np.exp(-tt * 4) * big
    crack = noise(n) * np.exp(-tt * 25) * 0.7
    return (body + crack) * 0.9
def rumble(d, lvl=0.4):
    n = int(d * SR); return lowpass(noise(n), 400) * 8 * lvl * env(n, 0.3, 0.6)
def wind(d, lvl=0.25):
    n = int(d * SR); tt = np.arange(n) / SR
    return lowpass(noise(n), 60) * lvl * (0.6 + 0.4 * np.sin(2 * np.pi * 0.3 * tt)) * env(n, 0.5, 0.5)
def drone(d, f=55, lvl=0.12):
    n = int(d * SR); tt = np.arange(n) / SR
    return (np.sin(2 * np.pi * f * tt) + 0.5 * np.sin(2 * np.pi * f * 1.5 * tt) + 0.3 * np.sin(2 * np.pi * f * 2 * tt)) * lvl * env(n, 1.0, 1.0)
def bell():
    n = int(2.5 * SR); tt = np.arange(n) / SR
    return (np.sin(2 * np.pi * 220 * tt) + 0.4 * np.sin(2 * np.pi * 551 * tt)) * np.exp(-tt * 1.5) * 0.3

def main():
    film = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8")); out = Path(sys.argv[2]); out.parent.mkdir(parents=True, exist_ok=True)
    shots = film["shots"]; ec = film["endcard"]["dur"]
    total = sum(s["dur"] for s in shots) + ec
    vid = out.with_suffix(".video.mp4")
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-c:v", "libx264", "-crf", "18", "-preset", "veryfast", "-pix_fmt", "yuv420p", str(vid)], stdin=subprocess.PIPE)
    audio = np.zeros(int((total + 1) * SR)); t0 = 0.0; last = None
    def put(x, at, g=1.0):
        i = int(at * SR); x = x[: len(audio) - i]; audio[i:i + len(x)] += x * g
    for s in shots:
        T = s["dur"]; n = int(round(T * FPS)); lines = s.get("dialogue", [])
        for f in range(n):
            t = f / FPS
            img = shot(s["id"], t, T)
            if lines:
                k = min(len(lines) - 1, int(t / T * len(lines))); img = subtitle(img, f"{lines[k]['who']} : {lines[k]['line']}")
            ff.stdin.write(img.tobytes()); last = img
        sid = s["id"]
        if sid == "s01": put(wind(T + 0.5, 0.35), t0); put(bell(), t0 + 0.4)
        if sid in ("s02", "s05", "s08"): put(whoosh(1.2), t0 + 0.2, 0.8); put(wind(T, 0.25), t0)
        if sid in ("s03", "s06", "s09"): put(rumble(T, 0.35), t0); put(impact(0.4, 0.3), t0 + 0.4, 0.6)
        if sid == "s04": put(whoosh(0.5), t0); put(impact(1.2), t0 + 0.35 * T)
        if sid == "s07": put(whoosh(0.6), t0 + 0.6); put(impact(1.2, 1.2), t0 + 0.45 * T)
        if sid == "s10": put(whoosh(0.8), t0); put(impact(2.0, 1.6), t0 + 0.35 * T + 0.1); put(rumble(2.5, 0.6), t0 + 0.35 * T)
        if sid == "s11": put(rumble(T + 1, 0.7), t0)
        if sid == "s12": put(wind(T + ec, 0.12), t0)
        t0 += T
    for k in range(int(round(ec * FPS))):
        ff.stdin.write(endcard(last, k, int(ec * FPS)).tobytes())
    ff.stdin.close(); ff.wait()
    put(drone(27.6, 55, 0.10), 0.0)                                # music bed: stops just before the final blow
    put(drone(total - 33.8, 82.5, 0.08), 33.8)                     # returns on the draw
    audio = audio[: int(total * SR)]; audio /= max(1e-6, np.abs(audio).max()) / 0.85
    wav = out.with_suffix(".wav")
    with wave.open(str(wav), "w") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((audio * 32767).astype(np.int16).tobytes())
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(vid), "-i", str(wav), "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", str(out)], check=True)
    vid.unlink(); wav.unlink()
    print(f"OK {out} ({total:.1f} s)")

if __name__ == "__main__":
    main()
