"""Shared village / props kit for hindi-kahani stories (from 02_pyaasa_kauwa): summer sky, 2400 px gaon panorama with
parallax camera, pond, blackboard, paper confetti, roti, tarazu, money, calendar, sofa, photo frame, samosa."""
import math, numpy as np, skia
from core import *
from scenes import sparkle, aura

FAR = load_layer("gaon_far", edge=3, blur=5)
GROUND = load_layer("gaon_ground", edge=4, shadow=(0, -4, 10, 0.2))
MID = load_layer("gaon_mid", edge=4)
MATKA = load_layer("matka", scale=2.0, edge=5, shadow=(5, 8, 10, 0.3))

def P(rgb, a=255): return skia.Paint(AntiAlias=True, Color=skia.Color(*rgb, int(max(0, min(255, a)))))
def STROKE(rgb, w, a=255): return skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=w, Color=skia.Color(*rgb, int(a)), StrokeCap=skia.Paint.kRound_Cap)
def blink(t, ph=0.0): return ((t + ph + 1.3) % 2.9) < 0.11

def sky(c, tod=0.0):
    top = tuple(int(lerp(a, b, tod)) for a, b in zip((246, 190, 110), (226, 128, 88)))
    bot = tuple(int(lerp(a, b, tod)) for a, b in zip((252, 232, 180), (250, 200, 140)))
    c.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeLinear([(0, 0), (0, 1200)], [skia.Color(*top), skia.Color(*bot)])))

def sun(c, x, y, r=90, heat=1.0):
    c.drawCircle(x, y, r * 3, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeRadial((x, y), r * 3,
                 [skia.Color(255, 240, 170, int(150 * heat)), skia.Color(255, 230, 150, 0)])))
    c.drawCircle(x, y, r, P((255, 236, 150)))

def push(c, cx, cy, z, d=1.0):
    c.save(); zd = 1 + (z - 1) * d
    c.translate(540, 960); c.scale(zd, zd); c.translate(-(540 + (cx - 540) * d), -(960 + (cy - 960) * d))

POND = (1930, 1390, 440, 160)
def pond_water(c, t):
    x, y, rx, ry = POND; r = skia.Rect(x - rx, y - ry, x + rx, y + ry)
    c.drawOval(r, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear([(0, y - ry), (0, y + ry)], [skia.Color(110, 186, 210), skia.Color(58, 130, 168)])))

def gaon(c, t, cx, cy, z, back=(), front=(), tod=0.0, sun_xy=(820, 330), heat=1.0, matka=False, tint=None):
    sky(c, tod); sun(c, *sun_xy, heat=heat)
    push(c, cx, cy, z, 0.4); draw_sprite(c, FAR); c.restore()
    push(c, cx, cy, z, 1.0)
    draw_sprite(c, GROUND); pond_water(c, t); draw_sprite(c, MID)
    if matka: draw_sprite(c, MATKA, 380, 960)
    for f in back: f(c)
    for f in front: f(c)
    c.restore()
    if tod > 0:
        c.drawPaint(skia.Paint(Color=skia.Color(255, int(lerp(255, 214, tod)), int(lerp(255, 186, tod))), BlendMode=skia.BlendMode.kMultiply))
    if tint:
        c.drawPaint(skia.Paint(Color=skia.Color(*tint), BlendMode=skia.BlendMode.kMultiply))

def blackboard(c, t, u, lines):
    c.drawPaint(P((172, 124, 82)))
    c.drawRect(skia.Rect(40, 360, 1040, 1380), P((110, 74, 44))); c.drawRect(skia.Rect(70, 390, 1010, 1350), P((44, 84, 62)))
    rng = np.random.default_rng(2)
    for i in range(40):
        x, y = rng.uniform(80, 1000), rng.uniform(400, 1340)
        c.drawOval(skia.Rect(x, y, x + rng.uniform(60, 200), y + rng.uniform(10, 40)), P((255, 255, 255), 10))
    for (txt, t0, sz, y) in lines:
        k = clamp((u - t0) / 0.45)
        if k <= 0: continue
        f = skia.Font(typeface(), sz); w = f.measureText(txt)
        c.save(); c.clipRect(skia.Rect(540 - w / 2 - 10, y - sz, 540 - w / 2 + w * k + 10, y + sz))
        c.drawString(txt, 540 - w / 2, y, f, P((240, 240, 232), 235)); c.restore()
    tap = abs(math.sin(t * 7)) * 20
    c.save(); c.translate(1060, 1500); c.rotate(-38 + tap * 0.3); c.drawRect(skia.Rect(-8, -700, 8, 0), P((150, 100, 58))); c.restore()

def confetti(c, u, n=40, seed=1):
    rng = np.random.default_rng(seed)
    for i in range(n):
        x0 = rng.uniform(0, W); sp = rng.uniform(300, 600); y = -50 + (u * sp + rng.uniform(0, 400)) % 1500
        col = [(230, 70, 60), (250, 200, 60), (80, 160, 220), (110, 190, 110)][i % 4]
        c.save(); c.translate(x0, y); c.rotate(u * 300 + i * 40); c.drawRect(skia.Rect(-12, -6, 12, 6), P(col)); c.restore()

def roti(c, x, y, r, frac=1.0, start=0.0, rot=0.0):
    """chapati (or a piece of it): frac of a full circle, cut edge jagged"""
    c.save(); c.translate(x, y); c.rotate(rot)
    if frac >= 0.999:
        c.drawCircle(0, 0, r + 4, P((250, 248, 242))); c.drawCircle(0, 0, r, P((226, 182, 112)))
    else:
        p = skia.Path(); p.moveTo(0, 0)
        p.arcTo(skia.Rect(-r - 4, -r - 4, r + 4, r + 4), start, 360 * frac, False); p.close()
        c.drawPath(p, P((250, 248, 242)))
        p = skia.Path(); p.moveTo(0, 0); p.arcTo(skia.Rect(-r, -r, r, r), start, 360 * frac, False); p.close()
        c.drawPath(p, P((226, 182, 112)))
    rng = np.random.default_rng(int(r))
    for i in range(int(9 * frac) + 1):
        a = math.radians(start + rng.uniform(0, 360 * frac)); d = rng.uniform(0.2, 0.8) * r
        c.drawOval(skia.Rect(math.cos(a) * d - r * 0.1, math.sin(a) * d - r * 0.07, math.cos(a) * d + r * 0.1, math.sin(a) * d + r * 0.07), P((160, 104, 50), 200))
    c.restore()

def tarazu(c, x, y, s=1.0, tilt=0.0, left=None, right=None):
    """balance scale hanging from (x,y). left/right: callables(c, px, py) drawing what sits in each pan"""
    c.save(); c.translate(x, y); c.scale(s, s)
    c.drawRect(skia.Rect(-10, -40, 10, 0), P((185, 128, 28)))
    c.drawCircle(0, 0, 14, P((242, 196, 69)))
    c.save(); c.rotate(tilt)
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-260, -10, 260, 10), 8, 8), P((242, 196, 69)))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-264, -14, 264, 14), 10, 10), STROKE((250, 248, 242), 4))
    ends = [(-250, 0), (250, 0)]
    c.restore()
    for side, (ex, ey), item in ((-1, ends[0], left), (1, ends[1], right)):
        a = math.radians(tilt); px = ex * math.cos(a); py = ex * math.sin(a)
        c.drawLine(px, py, px - 70, py + 180, STROKE((120, 90, 40), 4)); c.drawLine(px, py, px + 70, py + 180, STROKE((120, 90, 40), 4))
        pan = skia.Path(); pan.moveTo(px - 100, py + 180); pan.quadTo(px, py + 250, px + 100, py + 180); pan.close()
        c.drawPath(pan, P((250, 248, 242))); pan2 = skia.Path(); pan2.moveTo(px - 92, py + 184); pan2.quadTo(px, py + 244, px + 92, py + 184); pan2.close()
        c.drawPath(pan2, P((214, 164, 50)))
        if item: item(c, px, py + 170)
    c.restore()

def money(c, x, y, rot=0, s=1.0, a=255):
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s)
    c.drawRect(skia.Rect(-74, -38, 74, 38), P((250, 248, 242), a)); c.drawRect(skia.Rect(-68, -32, 68, 32), P((140, 180, 120), a))
    c.drawCircle(0, 0, 18, P((110, 150, 95), a)); label_text_font(c, "500", -40, -14, 20, (60, 90, 50), alpha=a)
    c.restore()

def calendar_page(c, x, y, top, big, rot=0, s=1.0):
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s)
    c.drawRect(skia.Rect(-164, -204, 164, 204), P((250, 248, 242))); c.drawRect(skia.Rect(-156, -196, 156, 196), P((247, 240, 222)))
    c.drawRect(skia.Rect(-156, -196, 156, -110), P((206, 32, 30)))
    label_text_font(c, top, 0, -152, 50, (255, 255, 255)); label_text_font(c, big, 0, 40, 150, (30, 30, 34))
    c.restore()

def sofa(c, x, y, w=820):
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(x - w / 2 - 6, y - 286, x + w / 2 + 6, y + 6), 50, 50), P((250, 248, 242)))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(x - w / 2, y - 280, x + w / 2, y), 46, 46), P((122, 74, 140)))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(x - w / 2 + 60, y - 120, x + w / 2 - 60, y - 20), 20, 20), P((146, 96, 166)))

def photo_frame(c, x, y, rig, pose, origin, s=0.35, garland=True):
    c.drawRect(skia.Rect(x - 130, y - 170, x + 130, y + 170), P((110, 74, 44)))
    c.drawRect(skia.Rect(x - 110, y - 150, x + 110, y + 150), P((236, 226, 206)))
    c.save(); c.clipRect(skia.Rect(x - 110, y - 150, x + 110, y + 150))
    rig.draw(c, x, y + 330, s=s, pose=pose, origin=origin); c.restore()
    if garland:
        for k in range(15):
            a = math.pi * k / 14
            c.drawCircle(x - 120 * math.cos(a), y + 150 + 60 * math.sin(a) - 40, 16, P((242, 140, 30) if k % 2 else (250, 200, 40)))

def samosa(c, x, y, s=1.0, rot=0):
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s)
    p = skia.Path(); p.moveTo(0, -70); p.lineTo(74, 50); p.lineTo(-74, 50); p.close()
    c.drawPath(p, STROKE((250, 248, 242), 12)); c.drawPath(p, P((222, 160, 70)))
    c.drawLine(0, -60, 0, 44, STROKE((190, 120, 50), 4))
    c.restore()

def ego_balloon(c, x, y, r, t):
    c.drawLine(x, y + r, x - 10 + 6 * math.sin(t * 3), y + r + 260, STROKE((80, 80, 80), 4))
    c.drawCircle(x, y, r + 6, P((250, 248, 242))); c.drawCircle(x, y, r, P((206, 52, 46)))
    c.drawOval(skia.Rect(x - r * 0.6, y - r * 0.7, x - r * 0.2, y - r * 0.3), P((255, 160, 150), 150))
    label_text_font(c, "EGO", x, y, r * 0.55, (255, 255, 255))
