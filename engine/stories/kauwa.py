"""02 Pyaasa Kauwa - '312 kankad aur peeche talaab'. A new beat on every caption chunk (~1.4 s).
usage: python stories/kauwa.py [--frames a,b,c]"""
import os, sys, json, math, argparse, time
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import numpy as np, cv2, skia
from core import *
from scenes import sparkle, aura
from cta import cta_phone

VDIR = os.path.join(ROOT, "..", "videos", "02_pyaasa_kauwa")
TL = json.load(open(os.path.join(VDIR, "timeline.json"), encoding="utf-8"))
CAPS = TL["caps"]
def C(line, k):
    cs = [c for c in CAPS if c["line"] == line - 1]; return cs[min(k, len(cs) - 1)]["t0"]

# ---------------------------------------------------------------- assets
FAR = load_layer("gaon_far", edge=3, blur=5)
GROUND = load_layer("gaon_ground", edge=4, shadow=(0, -4, 10, 0.2))
MID = load_layer("gaon_mid", edge=4)
MATKA = load_layer("matka", scale=2.0, edge=5, shadow=(5, 8, 10, 0.3))
OFFICE = load_layer("office_bg", edge=0, shadow=None, blur=3.5)
STREET = load_layer("street", edge=3, shadow=(0, 4, 10, 0.2), blur=1.2)
PHONE = load_layer("phone_big", scale=2.0, edge=6, shadow=(6, 10, 14, 0.35))
SCOOTER = load_layer("scooter", scale=2.0, edge=5, shadow=(5, 8, 10, 0.3))
K = load_rig("kauwa"); BH = load_rig("bhains")
RAJU = load_rig("raju"); HR = load_rig("hr"); DOST = load_rig("dost"); BOSS = load_rig("boss"); LK = load_rig("lakadhara")

def P(rgb, a=255): return skia.Paint(AntiAlias=True, Color=skia.Color(*rgb, int(a)))
def blink(t, ph=0.0): return ((t + ph + 1.3) % 2.9) < 0.11
def flap(t, f=7.0, a=45): return a * math.sin(t * f * 6.2832)
def pant(t): return "open" if math.sin(t * 18) > 0 else "closed"

def pebble(c, x, y, r=16, rot=0, col=(158, 154, 146)):
    c.save(); c.translate(x, y); c.rotate(rot)
    c.drawOval(skia.Rect(-r * 1.18 - 3, -r * 0.9 - 3, r * 1.18 + 3, r * 0.9 + 3), P((250, 248, 242)))
    c.drawOval(skia.Rect(-r * 1.18, -r * 0.9, r * 1.18, r * 0.9), P(col))
    c.drawOval(skia.Rect(-r * 0.6, -r * 0.6, r * 0.2, -r * 0.1), P((205, 200, 190)))
    c.restore()

def sweat(c, x, y, t, n=3, s=1.0):
    for i in range(n):
        u = (t * 1.6 + i / n) % 1.0
        xx, yy = x + (i - 1) * 40 * s + u * 30 * (1 if i % 2 else -1), y + u * 90 * s
        p = skia.Path(); p.moveTo(xx, yy - 18 * s); p.quadTo(xx + 12 * s, yy + 4 * s, xx, yy + 10 * s); p.quadTo(xx - 12 * s, yy + 4 * s, xx, yy - 18 * s)
        c.drawPath(p, P((140, 200, 240), 230 * (1 - u)))

# ---------------------------------------------------------------- village world
def sky(c, tod=0.0):
    top = tuple(int(lerp(a, b, tod)) for a, b in zip((246, 190, 110), (226, 128, 88)))
    bot = tuple(int(lerp(a, b, tod)) for a, b in zip((252, 232, 180), (250, 200, 140)))
    c.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeLinear([(0, 0), (0, 1200)], [skia.Color(*top), skia.Color(*bot)])))

def sun(c, x, y, r=90, heat=1.0):
    c.drawCircle(x, y, r * 3, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeRadial((x, y), r * 3,
                 [skia.Color(255, 240, 170, int(150 * heat)), skia.Color(255, 230, 150, 0)])))
    c.drawCircle(x, y, r, P((255, 236, 150)))

def push(c, cx, cy, z, d=1.0):
    c.save()
    zd = 1 + (z - 1) * d
    c.translate(540, 960); c.scale(zd, zd)
    c.translate(-(540 + (cx - 540) * d), -(960 + (cy - 960) * d))

POND = (1930, 1390, 440, 160)
def pond_water(c, t):
    x, y, rx, ry = POND
    r = skia.Rect(x - rx, y - ry, x + rx, y + ry)
    c.drawOval(r, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear([(0, y - ry), (0, y + ry)], [skia.Color(110, 186, 210), skia.Color(58, 130, 168)])))
    c.save(); c.clipRRect(skia.RRect.MakeOval(r), True)
    rng = np.random.default_rng(3)
    for i in range(22):
        yy = rng.uniform(y - ry + 20, y + ry - 10); L = rng.uniform(40, 110); xx = (rng.uniform(x - rx, x + rx) + t * rng.uniform(10, 25)) % (2 * rx) + x - rx
        ph = math.sin(t * 1.7 + i)
        pa = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=4, StrokeCap=skia.Paint.kRound_Cap, Color=skia.Color(236, 248, 252, int(110 + 70 * ph)))
        pth = skia.Path(); pth.moveTo(xx, yy); pth.quadTo(xx + L / 2, yy - 5 * ph, xx + L, yy); c.drawPath(pth, pa)
    c.restore()

def pond_lip(c, t, y0=1420):
    x, y, rx, ry = POND
    r = skia.Rect(x - rx, y - ry, x + rx, y + ry)
    c.save(); c.clipRRect(skia.RRect.MakeOval(r), True)
    p = skia.Path(); p.moveTo(x - rx, y0)
    for xx in range(int(x - rx), int(x + rx) + 40, 40): p.lineTo(xx, y0 + 5 * math.sin(xx * 0.04 + t * 2.4))
    p.lineTo(x + rx, y + ry); p.lineTo(x - rx, y + ry); p.close()
    c.drawPath(p, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear([(0, y0), (0, y + ry)], [skia.Color(96, 170, 200, 235), skia.Color(58, 130, 168)])))
    c.restore()

def gaon(c, t, cx, cy, z, back=(), pond=(), front=(), tod=0.0, sun_xy=(820, 330), heat=1.0, matka=True):
    sky(c, tod); sun(c, *sun_xy, heat=heat)
    push(c, cx, cy, z, 0.4); draw_sprite(c, FAR); c.restore()
    push(c, cx, cy, z, 1.0)
    draw_sprite(c, GROUND)
    pond_water(c, t)
    for f in pond: f(c)
    pond_lip(c, t)
    draw_sprite(c, MID)
    if matka: draw_sprite(c, MATKA, 380, 960)
    for f in back: f(c)
    for f in front: f(c)
    c.restore()
    if tod > 0:
        c.drawPaint(skia.Paint(Color=skia.Color(255, int(lerp(255, 214, tod)), int(lerp(255, 186, tod))), BlendMode=skia.BlendMode.kMultiply))

def crow(x, y, s=0.8, flip=False, **pose):
    def f(c):
        p = {"beak@": "closed", "eyes@": "open"}; p.update(pose)
        K.draw(c, x, y, s=s, pose=p, origin=(250, 465), flip=flip)
    return f

def buffalo(t, x=1950, y=1428, s=0.85, eyes="happy"):
    def f(c):
        BH.draw(c, x, y + 4 * math.sin(t * 2), s=s, pose={"eyes@": eyes, "head": 4 * math.sin(t * 1.3)}, origin=(250, 330))
    return f

RIM = (530, 1022)   # matka mouth (world)

# ---------------------------------------------------------------- beats
def b_thirsty(c, t, u, D):
    """0: crow panting on the matka rim, sun blazing (hook frame)"""
    gaon(c, t, 520, 1000, keys(u, [(0, 1.75), (D, 1.9)]), back=[
        crow(420, 1026, 0.85, **{"beak@": pant(t), "eyes@": "tired", "brows@": "sad", "body": 6 + 2 * math.sin(t * 9), "wingF": 8})],
        sun_xy=(860, 260), heat=1.3)
    sweat(c, 560, 600, t)

def b_drop(c, t, u, D):
    """pebble in beak -> drops into the matka"""
    rel = 0.35
    gaon(c, t, 540, 980, keys(u, [(0, 2.1), (D, 2.35)]), back=[
        crow(400, 1026, 0.85, **{"beak@": "pebble" if u < rel else "open", "eyes@": "open", "body": keys(u, [(0, 0), (rel, 22)]),
                                  "head": keys(u, [(0, 0), (rel, 12)])})])
    if u > rel:
        k = clamp((u - rel) / 0.35)
        c.save(); push(c, 540, 980, keys(u, [(0, 2.1), (D, 2.35)]))
        pebble(c, 612, lerp(840, RIM[1], ease_in(k)), 15, u * 300)
        c.restore()
        if u > rel + 0.35:
            q = clamp((u - rel - 0.35) / 0.4)
            for i in range(6):
                a = i / 6 * 6.28
                c.drawCircle(540 + math.cos(a) * 60 * q * 2.2, 1070 - math.sin(a) * 40 * q * 2.2 - 60 * q, 9 * (1 - q), P((150, 210, 240)))

def topdown(c, t, level, pebbles=12, dip=None):
    """looking down into the matka: water disc grows as the level rises"""
    c.drawPaint(P((201, 143, 74)))
    cx, cy = 540, 900
    c.drawCircle(cx, cy + 20, 420, P((0, 0, 0), 60))
    c.drawCircle(cx, cy, 410, P((185, 96, 58))); c.drawCircle(cx, cy, 410, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=8, Color=skia.Color(250, 248, 242)))
    c.drawCircle(cx, cy, 330, P((143, 68, 40)))
    c.drawCircle(cx, cy, 300, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeRadial((cx, cy), 300, [skia.Color(40, 24, 16), skia.Color(90, 46, 26)])))
    rw = lerp(70, 290, level)
    rng = np.random.default_rng(4)
    for i in range(pebbles):
        a = rng.uniform(0, 6.28); r = rng.uniform(0, rw * 0.8)
        pebble(c, cx + math.cos(a) * r, cy + math.sin(a) * r, 13 * (0.6 + level), rng.uniform(0, 180), col=(120, 118, 112))
    c.drawCircle(cx, cy, rw, P((96, 172, 210), 215))
    for k in range(3):
        q = ((t * 0.8 + k / 3) % 1)
        c.drawCircle(cx, cy, rw * q, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=5, Color=skia.Color(230, 246, 252, int(160 * (1 - q)))))
    if dip is not None:   # crow beak dipping in from the top edge
        y = lerp(300, cy - 40, dip)
        c.save(); c.translate(cx, y); c.rotate(90)
        K.draw(c, 0, 0, s=1.6, pose={"beak@": "open", "eyes@": "happy"}, origin=(480, 200))
        c.restore()

def b_level(c, t, u, D):
    topdown(c, t, ease(clamp(u / D)) * 0.8 + 0.1)
    paper_label(c, "LEVEL UP!", 540, 300, 70, (30, 90, 150), rot=-3, seed=4, scale=back_out(clamp(u / 0.3)))

def b_crowd(c, t, u, D):
    """'poori duniya ne' - everyone (and last video's cast) claps"""
    sky(c, 0.0); sun(c, 860, 280)
    push(c, 540, 960, 1.0, 0.4); draw_sprite(c, FAR); c.restore()
    c.drawRect(skia.Rect(0, 1240, W, H), P((201, 143, 74)))
    clap = math.sin(t * 22) > 0
    for i, (rig, x) in enumerate([(LK, 140), (HR, 360), (BOSS, 560), (DOST, 760), (RAJU, 960)]):
        rig.draw(c, x, 1560 + 10 * math.sin(t * 6 + i), s=0.72, pose={"eyes@": "happy", "mouth@": "smile" if rig is not LK else "smile",
                 "armF_up": -55, "armF_lo": -70 if clap else -95, "armB_up": 55, "armB_lo": 70 if clap else 95, "axe@": None},
                 origin=(200, 905), flip=(i % 2 == 1))
    c.drawRect(skia.Rect(0, 1380, W, 1480), P((176, 120, 70)))
    for x in range(0, W, 90): c.drawRect(skia.Rect(x, 1380, x + 6, 1480), P((150, 100, 58)))
    K.draw(c, 540, 1000 + 20 * math.sin(t * 5), s=0.55, pose={"eyes@": "happy", "beak@": "open", "wingF": flap(t, 4, 25)}, origin=(250, 465))
    paper_label(c, "WAAH KAUWE!", 540, 520, 80, (206, 32, 30), rot=-4, seed=9, scale=back_out(clamp(u / 0.3)))

def b_bow(c, t, u, D):
    gaon(c, t, 520, 980, 2.0, back=[crow(420, 1026, 0.85, **{"eyes@": "happy", "beak@": "closed", "body": 30 * math.sin(clamp(u / 0.5) * math.pi),
                                                               "wingF": -40 * math.sin(clamp(u / 0.5) * math.pi)})])
    rng = np.random.default_rng(1)
    for i in range(40):
        x0 = rng.uniform(0, W); sp = rng.uniform(300, 600); y = -50 + (u * sp + rng.uniform(0, 400)) % 1500
        col = [(230, 70, 60), (250, 200, 60), (80, 160, 220), (110, 190, 110)][i % 4]
        c.save(); c.translate(x0, y); c.rotate(u * 300 + i * 40); c.drawRect(skia.Rect(-12, -6, 12, 6), P(col)); c.restore()

def blackboard(c, t, u, lines, doodle=False):
    c.drawPaint(P((172, 124, 82)))
    c.drawRect(skia.Rect(40, 360, 1040, 1380), P((110, 74, 44)))
    c.drawRect(skia.Rect(70, 390, 1010, 1350), P((44, 84, 62)))
    rng = np.random.default_rng(2)
    for i in range(40):  # chalk dust smears
        x, y = rng.uniform(80, 1000), rng.uniform(400, 1340)
        c.drawOval(skia.Rect(x, y, x + rng.uniform(60, 200), y + rng.uniform(10, 40)), P((255, 255, 255), 10))
    for i, (txt, t0, sz, y) in enumerate(lines):
        k = clamp((u - t0) / 0.5)
        if k <= 0: continue
        f = skia.Font(typeface(), sz); w = f.measureText(txt)
        c.save(); c.clipRect(skia.Rect(540 - w / 2 - 10, y - sz, 540 - w / 2 + w * k + 10, y + sz))
        c.drawString(txt, 540 - w / 2, y, f, P((240, 240, 232), 235)); c.restore()
    if doodle:
        k = clamp((u - doodle) / 0.4)
        if k > 0:
            st = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=7, Color=skia.Color(240, 240, 232, 220), StrokeCap=skia.Paint.kRound_Cap)
            c.drawCircle(780, 1180, 90 * k, st)
            sparkle(c, 900, 1060, 40 * k, 0.9, t * 40, (240, 240, 232))
            sparkle(c, 640, 1080, 28 * k, 0.9, -t * 40, (240, 240, 232))
    # teacher's pointer stick tapping
    tap = abs(math.sin(t * 7)) * 20
    c.save(); c.translate(1060, 1500); c.rotate(-38 + tap * 0.3)
    c.drawRect(skia.Rect(-8, -700, 8, 0), P((150, 100, 58))); c.restore()

def b_board1(c, t, u, D): blackboard(c, t, u, [("BACHPAN KI CLASS", 0.0, 64, 520)])
def b_board2(c, t, u, D): blackboard(c, t, u, [("BACHPAN KI CLASS", -1, 64, 520), ("JAHAN CHAAH", 0.0, 120, 800), ("WAHAN RAAH", 0.45, 120, 980)], doodle=0.9)

def b_exhausted(c, t, u, D):
    gaon(c, t, 460, 820, keys(u, [(0, 2.9), (D, 3.2)]), back=[
        crow(420, 1026, 0.85, **{"beak@": pant(t), "eyes@": "tired", "brows@": "sad", "body": 10, "head": 10 + 3 * math.sin(t * 9), "wingF": 20})],
        sun_xy=(860, 220), heat=1.4)
    sweat(c, 650, 520, t, 4, 1.4)
    for i in range(5):  # heat waves
        y = 300 + i * 60; p = skia.Path(); p.moveTo(80, y)
        for x in range(80, 1000, 40): p.lineTo(x, y + 10 * math.sin(x * 0.03 + t * 6 + i))
        c.drawPath(p, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=4, Color=skia.Color(255, 250, 230, 70)))

def b_timelapse(c, t, u, D):
    k = clamp(u / D)
    hop = (math.sin(u * 9) + 1) / 2
    x = lerp(200, 420, hop)
    pile = int(lerp(20, 140, k))
    def pile_f(c):
        rng = np.random.default_rng(6)
        for i in range(pile):
            pebble(c, 150 + rng.uniform(-60, 60) + i * 0.4, 1290 - (i // 12) * 14 - rng.uniform(0, 8), 13, rng.uniform(0, 180))
    gaon(c, t, 540, 1000, 1.25, back=[pile_f, crow(x, 1290 if hop < 0.9 else 1026, 0.7, **{"beak@": "pebble", "eyes@": "tired", "wingF": flap(t, 5, 30)}, flip=math.cos(u * 9) < 0)],
         tod=k * 0.8, sun_xy=(lerp(150, 950, k), 380 - 260 * math.sin(k * math.pi)), heat=1.0)
    hrs = ["12:00", "1:00", "2:00", "3:00", "4:00", "5:00"]
    paper_label(c, hrs[min(5, int(k * 6))] + (" PM" if k > 0.05 else " DOPAHAR"), 540, 300, 72, (30, 30, 34), rot=2, seed=7)

def b_count(c, t, u, D):
    def pile_f(c):
        rng = np.random.default_rng(6)
        for i in range(160):
            pebble(c, 160 + rng.uniform(-90, 90), 1290 - (i // 10) * 16 - rng.uniform(0, 8), 14, rng.uniform(0, 180))
    gaon(c, t, 420, 1050, 1.5, back=[pile_f, crow(420, 1026, 0.8, **{"eyes@": "tired", "beak@": "closed", "brows@": "sad"})], tod=0.8, sun_xy=(950, 520), heat=0.7)
    n = int(lerp(1, 312, ease_out(clamp(u / 0.5))))
    paper_label(c, f"{n}", 540, 520, 220, (206, 32, 30), rot=-3, seed=11, scale=back_out(clamp(u / 0.25)))
    paper_label(c, "KANKAD", 540, 720, 80, (30, 30, 34), rot=2, seed=12, scale=back_out(clamp((u - 0.2) / 0.25)))

def b_what(c, t, u, D):
    gaon(c, t, 520, 960, 2.5, back=[crow(420, 1026, 0.85, **{"eyes@": "wide", "beak@": "closed", "body": 24, "head": 18, "brows@": "up"})], tod=0.8, sun_xy=(950, 520), heat=0.7)
    s = back_out(clamp(u / 0.3))
    paper_label(c, "?", 760, 420, 260, (206, 32, 30), rot=8 * math.sin(t * 4), seed=13, scale=s)

def b_ghoont(c, t, u, D):
    dips = [0.15, 0.65]
    dip = max([math.sin(clamp((u - d) / 0.4) * math.pi) for d in dips])
    topdown(c, t, 0.08, pebbles=40, dip=dip)
    for i, d in enumerate(dips):
        if u > d + 0.2:
            paper_label(c, f"GHOONT {i + 1}", 300 + i * 480, 1500, 70, (30, 30, 34), rot=-4 + i * 8, seed=20 + i, scale=back_out(clamp((u - d - 0.2) / 0.25)))

def b_carry(c, t, u, D):
    wob_ = math.sin(t * 10)
    def big_rock(c):
        c.save(); push(c, 0, 0, 1.0)  # identity (already in world)
        c.restore()
    x = lerp(120, 420, clamp(u / D))
    gaon(c, t, x + 80, 1150, 1.8, back=[crow(x, 1300, 0.85, **{"beak@": "open", "eyes@": "tired", "brows@": "sad", "body": 14 + 6 * wob_,
                                                               "wingF": 30, "legF": 14 * wob_, "legB": -14 * wob_}),
                                         lambda c: pebble(c, x + 205, 1135 + 10 * wob_, 52, 20 * wob_)], tod=0.85, sun_xy=(980, 560), heat=0.6)
    sweat(c, 520, 700, t, 4, 1.3)

def b_thirst(c, t, u, D):
    gaon(c, t, 460, 1150, 1.9, back=[crow(420, 1300, 0.85, **{"beak@": "open", "eyes@": "shut", "body": keys(u, [(0, 10), (0.35, 75)], back_out),
                                                               "legF": keys(u, [(0, 0), (0.35, -50)]), "legB": keys(u, [(0, 0), (0.35, -40)])})], tod=0.85, sun_xy=(980, 560))
    # thirst meter overflowing
    x0, y0, w, h = 190, 420, 700, 90
    fill = lerp(0.6, 2.0, ease_out(clamp(u / 0.8)))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(x0 - 8, y0 - 8, x0 + w + 8, y0 + h + 8), 20, 20), P((250, 248, 242)))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(x0, y0, x0 + w, y0 + h), 14, 14), P((60, 60, 66)))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(x0, y0, x0 + w * min(1, fill), y0 + h), 14, 14), P((206, 32, 30)))
    paper_label(c, f"PYAAS {int(fill * 100)}%", 540, y0 - 90, 70, (206, 32, 30), rot=-2, seed=30, scale=1 + 0.06 * math.sin(t * 20) * (fill > 1))

def b_pan(c, t, u, D, x0, x1):
    k = ease(clamp(u / D))
    cx = lerp(x0, x1, k)
    gaon(c, t, cx, 1050, 1.35, back=[crow(420, 1026, 0.7, **{"eyes@": "tired", "beak@": "closed", "body": 20})],
         pond=[buffalo(t)], tod=0.6, sun_xy=(900, 420))
    if x1 > 1500 and k > 0.6:
        for i in range(6):
            sparkle(c, 300 + i * 110, 1000 + 40 * math.sin(i * 2 + t * 3), 22 * (k - 0.6) * 2.5, 0.9, t * 90 + i * 30)

def b_bhains(c, t, u, D, splash=False):
    gaon(c, t, 1960, 1300, 2.4 if not splash else 2.1, pond=[buffalo(t, eyes="wink" if splash and u > 0.5 else "happy")], tod=0.5, sun_xy=(900, 300))
    if splash:
        for i in range(14):
            a = -math.pi / 2 + (i - 7) * 0.16; q = (u * 1.3 + i * 0.07) % 1
            x = 560 + math.cos(a) * 520 * q; y = 760 + math.sin(a) * 600 * q + 900 * q * q
            c.drawCircle(x, y, 16 * (1 - q * 0.5), P((150, 210, 240), 230))
        paper_label(c, "AAHHH...", 540, 380, 74, (40, 110, 170), rot=-3, seed=40, scale=back_out(clamp(u / 0.3)))

def b_head_down(c, t, u, D):
    gaon(c, t, 500, 960, 2.4, back=[crow(420, 1026, 0.85, **{"eyes@": "tired", "beak@": "closed", "body": 30, "head": 22})], tod=0.6, sun_xy=(900, 420))

def b_ignore(c, t, u, D, second=False):
    cx, cy, z = 1000, 1060, 0.8
    gaon(c, t, cx, cy, z, back=[crow(420, 1026, 0.75, **{"eyes@": "tired", "beak@": "pebble" if second and u < 0.3 else "closed",
                                                         "body": 28, "head": 20 + (10 * math.sin(t * 8) if second else 0)})],
         pond=[buffalo(t)], tod=0.6, sun_xy=(900, 300))
    k = ease_out(clamp(u / 0.5))
    sx = lambda x: 540 + z * (x - cx); sy = lambda y: 960 + z * (y - cy)
    # dotted arrow from the crow, up over the neem tree, down into the pond
    x0, y0, x1, y1 = sx(560), sy(820), sx(1800), sy(1330)
    p = skia.Path(); p.moveTo(x0, y0); p.cubicTo(sx(700), sy(150), sx(1600), sy(150), lerp(x0, x1, k), lerp(y0, y1, k))
    c.drawPath(p, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=10, Color=skia.Color(255, 255, 255, 230),
                              PathEffect=skia.DashPathEffect.Make([24, 18], -t * 80)))
    if k > 0.95:
        c.drawCircle(x1, y1, 22, P((255, 255, 255)))
    paper_label(c, "UPAR DEKH BHAI!", 540, 330, 66, (206, 32, 30), rot=-3, seed=50, scale=back_out(clamp(u / 0.3)))
    if second:
        paper_label(c, "NAHI.", sx(420) + 60, sy(700), 70, (30, 30, 34), rot=6, seed=51, scale=back_out(clamp((u - 0.3) / 0.3)))

def room(c, t):
    draw_sprite(c, OFFICE, 0, 0)
    c.drawRect(skia.Rect(0, 1500, W, H), P((143, 106, 74)))

def b_raju_bent(c, t, u, D):
    room(c, t)
    RAJU.draw(c, 540, 1700, s=1.3, pose={"eyes@": "tired" if False else "sad", "mouth@": "neutral", "brows@": "sad", "torso": 10, "head": 18,
                                          "armF_up": 20, "armF_lo": -100, "prop@": "phone", "armB_up": -20, "armB_lo": 100}, origin=(200, 905))
    paper_label(c, "SAME KAUWA", 540, 360, 80, (206, 32, 30), rot=-3, seed=60, scale=back_out(clamp(u / 0.3)))

def phone_close(c, t, u, tapes, years=None):
    c.drawPaint(P((214, 196, 162)))
    for i in range(10): c.drawRect(skia.Rect(0, i * 200, W, i * 200 + 8), P((196, 176, 140)))
    c.save(); c.translate(540, 960); c.rotate(-6); c.translate(-400, -780)
    draw_sprite(c, PHONE, 0, 0, s=2.0)
    # cracks
    st = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=4, Color=skia.Color(245, 250, 255, 220))
    for (x0, y0, ang) in [(300, 500, 0.3), (500, 900, 2.4), (420, 700, 4.0)]:
        for k in range(5):
            a = ang + k * 1.25; p = skia.Path(); p.moveTo(x0, y0); x, y = x0, y0
            for j in range(4):
                x += math.cos(a + j * 0.3) * 60; y += math.sin(a + j * 0.3) * 60; p.lineTo(x, y)
            c.drawPath(p, st)
    for i, (t0, x, y, rot) in enumerate(tapes):
        if u < t0: continue
        k = clamp((u - t0) / 0.12); s = lerp(1.5, 1.0, ease_out(k))
        c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s)
        c.drawRect(skia.Rect(-330, -48, 330, 48), P((236, 222, 178), 225))
        for j in range(-330, 330, 60): c.drawLine(j, -48, j + 8, 48, P((210, 194, 150), 120))
        c.restore()
    c.restore()
    if years:
        yu, ys = years
        idx = min(len(ys) - 1, int(max(0, yu) / 0.32))
        paper_label(c, ys[idx], 540, 330, 120, (206, 32, 30) if idx == len(ys) - 1 else (30, 30, 34), rot=-3 + idx * 3, seed=70 + idx,
                    scale=back_out(clamp((yu - idx * 0.32) / 0.2)))

TAPES1 = [(0.25, 400, 700, -20)]
TAPES2 = TAPES1 + [(0.0, 400, 900, 24), (0.25, 400, 560, 8), (0.5, 400, 1100, -10)]
def b_phone1(c, t, u, D): phone_close(c, t, u, TAPES1)
def b_phone2(c, t, u, D): phone_close(c, t, u + 0.3, [(a - 0.3, x, y, r) for a, x, y, r in TAPES2])
def b_years(c, t, u, D): phone_close(c, t, 9, [(0, x, y, r) for a, x, y, r in TAPES2], years=(u, ["2023", "2024", "2025"]))

def street(c, t, kicks, sign=0.0, shake_no=False, u=0.0):
    draw_sprite(c, STREET, 0, 0)
    # service centre across the road
    if sign > 0:
        k = back_out(clamp(sign))
        c.save(); c.translate(820, 640); c.scale(k, k); c.rotate(3)
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-230, -90, 230, 90), 16, 16), P((250, 248, 242)))
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-220, -80, 220, 80), 12, 12), P((206, 32, 30)))
        label_text_font(c, "SERVICE CENTER", 0, -18, 52, (255, 255, 255))
        label_text_font(c, "SIRF 50 M AAGE", 0, 44, 36, (255, 230, 150))
        c.restore()
    kick = math.sin(t * 14)
    jitter = 6 * math.sin(t * 60) if kicks else 0
    draw_sprite(c, SCOOTER, 380 + jitter, 1180, s=1.0)
    RAJU.draw(c, 300, 1640 - max(0, kick) * 30, s=0.9, pose={"eyes@": "shut" if kick > 0 else "sad", "mouth@": "open" if kick > 0 else "sad", "brows@": "angry",
              "legs": -18 * max(0, kick), "torso": 6, "armF_up": -60, "armF_lo": -30, "head": (14 * math.sin(t * 16) if shake_no else 0)}, origin=(200, 905))
    if kicks:
        for i in range(3):
            q = (t * 1.2 + i / 3) % 1
            c.drawCircle(300 - q * 200, 1520 - q * 120, 30 + q * 60, P((200, 200, 200), 120 * (1 - q)))

def b_scooter(c, t, u, D): street(c, t, True)
def b_kicks(c, t, u, D):
    street(c, t, True)
    n = int(lerp(3, 20, ease_out(clamp(u / max(0.3, D - 0.1)))))
    paper_label(c, f"KICK x{n}", 540, 420, 110, (206, 32, 30), rot=-3, seed=80, scale=1 + 0.05 * math.sin(t * 30))
def b_service(c, t, u, D): street(c, t, False, sign=u / 0.3)
def b_never(c, t, u, D):
    street(c, t, True, sign=1.0, shake_no=True)
    paper_label(c, "KABHI NAHI", 540, 420, 100, (30, 30, 34), rot=4, seed=81, scale=back_out(clamp(u / 0.25)))

def jugaad(c, t, u, D, crack=False, stamp=False):
    c.drawPaint(P((240, 214, 160)))
    rng = np.random.default_rng(9)
    for i in range(18):
        a = i / 18 * 6.28 + t * 0.2
        p = skia.Path(); p.moveTo(540, 900); p.lineTo(540 + math.cos(a) * 1500, 900 + math.sin(a) * 1500); p.lineTo(540 + math.cos(a + 0.12) * 1500, 900 + math.sin(a + 0.12) * 1500); p.close()
        c.drawPath(p, P((255, 236, 190), 160))
    RAJU.draw(c, 300, 1620, s=0.95, pose={"eyes@": "happy" if not stamp else "wide", "mouth@": "grin" if not stamp else "open", "armF_up": -150, "armF_lo": 0,
              "prop@": "phone"}, origin=(200, 905))
    K.draw(c, 780, 1560, s=0.85, pose={"eyes@": "happy" if not stamp else "wide", "beak@": "pebble" if not stamp else "open", "wingF": -60}, origin=(250, 465), flip=True)
    # medal / seal
    s = back_out(clamp(u / 0.3)) if not (crack or stamp) else 1.0
    c.save(); c.translate(540, 560); c.scale(s, s); c.rotate(-6)
    for k in range(16):
        a = k / 16 * 6.28; c.drawCircle(math.cos(a) * 190, math.sin(a) * 190, 50, P((233, 170, 40)))
    c.drawCircle(0, 0, 200, P((250, 248, 242))); c.drawCircle(0, 0, 186, P((242, 190, 60)))
    label_text_font(c, "JUGAAD", 0, -10, 96, (120, 60, 20))
    label_text_font(c, "CHAMPION", 0, 80, 40, (120, 60, 20))
    if crack or stamp:
        p = skia.Path(); p.moveTo(-30, -200); p.lineTo(10, -90); p.lineTo(-24, -20); p.lineTo(20, 60); p.lineTo(-10, 200)
        c.drawPath(p, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=10, Color=skia.Color(60, 40, 20)))
    c.restore()
    if stamp:
        k = clamp(u / 0.12); s2 = lerp(1.7, 1.0, ease_out(k))
        c.save(); c.translate(540, 900); c.rotate(-14); c.scale(s2, s2)
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-400, -90, 400, 90), 18, 18), skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=14, Color=skia.Color(198, 40, 40, int(255 * k))))
        label_text_font(c, "HAR BAAR NAHI", 0, 0, 104, (198, 40, 40), alpha=int(255 * k))
        c.restore()

def b_look_up(c, t, u, D):
    gaon(c, t, 520, 900, 2.2, back=[crow(420, 1026, 0.85, **{"eyes@": "wide", "beak@": "closed", "body": -18, "head": -30, "brows@": "up"})], tod=0.5, sun_xy=(860, 260))
    aura(c, 760, 300, 240, clamp(u / 0.4), t)

def b_takeoff(c, t, u, D):
    y = lerp(1026, 640, ease_in(clamp(u / D)))
    gaon(c, t, 520, lerp(980, 760, clamp(u / D)), 1.8, back=[crow(420, y, 0.85, **{"eyes@": "wide", "beak@": "closed", "body": -10,
                                                                                       "wingF": flap(t, 7, 55), "wingB": flap(t + 0.05, 7, 50), "legF": 30, "legB": 30})],
         tod=0.5, sun_xy=(860, 260))

def b_aerial(c, t, u, D):
    k = ease(clamp(u / D))
    cx = lerp(700, 1800, k)
    x = cx + 60; y = 720 + 30 * math.sin(t * 4)
    gaon(c, t, cx, 820, 1.25, back=[crow(x, y, 0.8, **{"eyes@": "happy", "beak@": "open", "body": -8, "wingF": flap(t, 6, 55), "wingB": flap(t + 0.05, 6, 50), "legF": 30, "legB": 30})],
         pond=[buffalo(t)], tod=0.45, sun_xy=(860, 260))
    paper_label(c, "ARRE! TAALAAB!", 540, 360, 80, (40, 110, 170), rot=-3, seed=90, scale=back_out(clamp((u - D * 0.5) / 0.3)))

def b_splash(c, t, u, D):
    dive = ease_in(clamp(u / 0.4))
    def cr(c):
        c.save(); c.clipRect(skia.Rect(1400, 0, 2500, 1395 + 6 * math.sin(t * 2.4)))
        K.draw(c, 1700, lerp(1100, 1500, dive) if u < 0.4 else 1470, s=0.75, pose={"eyes@": "happy", "beak@": "open", "body": -10 if u > 0.4 else 30,
                                                                                 "wingF": flap(t, 3, 20)}, origin=(250, 465))
        c.restore()
    gaon(c, t, 1820, 1320, 2.0, pond=[buffalo(t, eyes="wink" if u > 0.8 else "happy"), cr], tod=0.45, sun_xy=(860, 260))
    if u > 0.35:
        q = clamp((u - 0.35) / 0.7)
        for i in range(14):
            a = -math.pi / 2 + (i - 7) * 0.2
            c.drawCircle(300 + math.cos(a) * 380 * q, 1020 + math.sin(a) * 420 * q + 600 * q * q, 15 * (1 - 0.5 * q), P((160, 214, 240), 230 * (1 - q * 0.6)))

def b_float(c, t, u, D):
    def cr(c):
        c.save(); c.clipRect(skia.Rect(1400, 0, 2500, 1395 + 6 * math.sin(t * 2.4)))
        K.draw(c, 1700, 1470 + 6 * math.sin(t * 3), s=0.75, pose={"eyes@": "happy", "beak@": "open" if math.sin(t * 5) > 0.3 else "closed",
                                                                   "body": 12 + 8 * math.sin(t * 5), "head": 12 + 8 * math.sin(t * 5)}, origin=(250, 465))
        c.restore()
    gaon(c, t, 1820, 1300, keys(u, [(0, 1.9), (D, 2.1)]), pond=[buffalo(t), cr], tod=0.45, sun_xy=(860, 260))

# ---------------------------------------------------------------- edit
def beats():
    B = []
    add = lambda t0, fn: B.append((t0, fn))
    add(0.0, b_thirsty); add(C(1, 1), b_drop); add(C(1, 2), b_level); add(C(1, 3), b_crowd); add(C(1, 4), b_bow)
    add(C(2, 0), b_board1); add(C(2, 1), b_board2)
    add(C(3, 0), b_exhausted); add(C(3, 2), b_timelapse)
    add(C(4, 0), b_count); add(C(4, 1), b_what); add(C(4, 2), b_ghoont)
    add(C(5, 0), b_carry); add(C(5, 2), b_thirst)
    add(C(6, 0), lambda c, t, u, D: b_pan(c, t, u, D, 520, 1150)); add(C(6, 2), lambda c, t, u, D: b_pan(c, t, u, D, 1150, 1930))
    add(C(7, 0), b_bhains); add(C(7, 1), lambda c, t, u, D: b_bhains(c, t, u, D, splash=True))
    add(C(8, 0), b_head_down); add(C(8, 1), b_ignore); add(C(8, 2), lambda c, t, u, D: b_ignore(c, t, u, D, second=True))
    add(C(9, 0), b_raju_bent); add(C(9, 1), b_phone1); add(C(9, 2), b_phone2); add(C(9, 3), b_years)
    add(C(10, 0), b_scooter); add(C(10, 1), b_kicks); add(C(10, 2), b_service); add(C(10, 3), b_never)
    add(C(11, 0), lambda c, t, u, D: jugaad(c, t, u, D)); add(C(11, 1), lambda c, t, u, D: jugaad(c, t, u, D, crack=True))
    add(C(11, 2), lambda c, t, u, D: jugaad(c, t, u, D, stamp=True))
    add(C(12, 0), b_look_up); add(C(12, 1), b_takeoff); add(C(12, 2), b_aerial); add(C(12, 3), b_splash)
    add(C(13, 0), b_float)
    B.sort(key=lambda b: b[0])
    return B

CTA_T = C(13, 1) + 0.75   # phone rises 0.75 s after "follow karo"

def tape_gag(c, scr, u):
    for i, (yy, rot) in enumerate([(0.3, -14), (0.55, 10)]):
        c.save(); c.translate(scr.centerX(), scr.top() + scr.height() * yy); c.rotate(rot)
        c.drawRect(skia.Rect(-260, -30, 260, 30), P((236, 222, 178), 200)); c.restore()

def render(out, frames=None):
    paper = Paper(seed=7)
    surf = new_surface(); c = surf.getCanvas()
    B = beats(); N = int(TL["dur"] * FPS)
    wr = None if frames else Writer(out)
    t0w = time.time()
    for fi in (frames or range(N)):
        t = fi / FPS
        c.clear(skia.ColorBLACK)
        k = max(i for i, b in enumerate(B) if b[0] <= t + 1e-6)
        st = B[k][0]; en = B[k + 1][0] if k + 1 < len(B) else TL["dur"]
        B[k][1](c, t, t - st, en - st)
        if t >= CTA_T:
            img = surf.makeImageSnapshot()
            c.drawPaint(skia.Paint(Color=skia.Color(0, 0, 0, int(110 * clamp((t - CTA_T) / 0.5)))))
            cta_phone(c, t, CTA_T, img, contact="TAPE WALA DOST", screen_gag=tape_gag)
        for cp in CAPS:
            if cp["t0"] - 0.02 <= t < cp["t1"] and t < CTA_T + 0.2:
                draw_caption(c, cp["words"], set(cp["red"]), cp["t0"] - 0.02, t, y=1600, size=78, seed=int(cp["t0"] * 100) % 997)
        paper.apply_gpu(c, fi)
        img = snapshot_bgr(surf)
        if frames: cv2.imwrite(os.path.join(VDIR, f"frame_{fi:04d}.png"), img)
        else:
            wr.write(img)
            if fi % 300 == 0: print(f"{fi}/{N} {time.time() - t0w:.0f}s", flush=True)
    if wr: wr.close()

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--frames", default=""); ap.add_argument("--out", default=os.path.join(VDIR, "video_noaudio.mp4"))
    a = ap.parse_args()
    render(a.out, [int(x) for x in a.frames.split(",") if x] or None)
