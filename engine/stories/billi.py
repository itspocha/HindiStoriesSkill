"""03 Do Billiyan aur Bandar - 'jab apne baat nahi karte, tab bandar tarazu uthata hai'. One beat per caption chunk.
usage: python stories/billi.py [--frames a,b,c]"""
import os, sys, json, math, argparse, time
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import numpy as np, cv2, skia
from core import *
from village import *
from cta import cta_phone

VDIR = os.path.join(ROOT, "..", "videos", "03_do_billiyan")
TL = json.load(open(os.path.join(VDIR, "timeline.json"), encoding="utf-8"))
CAPS = TL["caps"]
def C(line, k):
    cs = [c for c in CAPS if c["line"] == line - 1]; return cs[min(k, len(cs) - 1)]["t0"]

ORA = load_rig("billi_orange"); GRY = load_rig("billi_grey"); BAN = load_rig("bandar")
BADA = load_rig("bhai_bada"); CHHOTA = load_rig("bhai_chhota"); LK = load_rig("lakadhara")
HAVELI = load_layer("haveli", scale=1.5, edge=5, shadow=(6, 10, 14, 0.3))
COURT = load_layer("court_bg", edge=0, shadow=None, blur=2.5)
OFFICE = load_layer("office_bg", edge=0, shadow=None, blur=3.5)

def cats(c, t, eo="open", eg="open", mo="neutral", mg="neutral", ho=0, hg=0, xo=420, xg=660, y=1300, s=0.62, flip_o=False, flip_g=True):
    ORA.draw(c, xo, y, s=s, pose={"eyes@": eo, "mouth@": mo, "head": ho + 2 * math.sin(t * 2), "tail": 10 * math.sin(t * 3)}, origin=(200, 450), flip=flip_o)
    GRY.draw(c, xg, y, s=s, pose={"eyes@": eg, "mouth@": mg, "head": hg + 2 * math.sin(t * 2 + 1), "tail": 10 * math.sin(t * 3 + 1)}, origin=(200, 450), flip=flip_g)

def monkey_pose(t, **kw):
    p = {"eyes@": "smug", "mouth@": "grin", "armF_up": -10, "armF_lo": 0, "armB_up": 10, "armB_lo": 0, "head": 3 * math.sin(t * 2), "tail": 10 * math.sin(t * 2)}
    p.update(kw); return p

def village(c, t, u, cx=540, cy=1150, z=2.55, back=(), tod=0.0, tint=None):
    gaon(c, t, cx, cy, z * 1.0, back=back, tod=tod, sun_xy=(860, 280), tint=tint)

# ---------------------------------------------------------------- beats: story
def b_two(c, t, u, D):
    village(c, t, u, z=keys(u, [(0, 2.05), (D, 2.2)]), back=[lambda c: cats(c, t, "happy", "happy")])

def b_roti_falls(c, t, u, D):
    k = ease_out(clamp(u / 0.45))
    village(c, t, u, z=2.15, back=[lambda c: cats(c, t, "wide", "wide", "open", "open", -10, -10),
                                  lambda c: roti(c, 540, lerp(700, 1180, k), 70, rot=u * 200)])
    if k >= 1:
        for i in range(6): sparkle(c, 540 + 150 * math.cos(i + t * 2), 1000 + 120 * math.sin(i * 1.7 + t * 2), 24, 0.9, t * 90)

def b_fight(c, t, u, D):
    shake = 6 * math.sin(t * 50)
    village(c, t, u, cx=540 + shake, z=2.35, back=[lambda c: cats(c, t, "angry", "angry", "hiss", "hiss", 6, 6, xo=430, xg=650),
                                                 lambda c: roti(c, 540, 1180, 70)])
    paper_label(c, "MERI!", 300, 560, 90, (206, 32, 30), rot=-8, seed=1, scale=back_out(clamp(u / 0.2)))
    paper_label(c, "NAHI, MERI!", 780, 680, 80, (30, 30, 34), rot=6, seed=2, scale=back_out(clamp((u - 0.25) / 0.2)))

def b_bandar_enters(c, t, u, D):
    k = ease_out(clamp(u / 0.5))
    village(c, t, u, cx=640, z=1.85, back=[lambda c: cats(c, t, "angry", "angry", "hiss", "hiss", 6, 6, xo=430, xg=650),
                                          lambda c: roti(c, 540, 1180, 70),
                                          lambda c: BAN.draw(c, 880, lerp(700, 1330, k), s=0.62, pose=monkey_pose(t, armF_up=-150 + 120 * k, armB_up=150 - 120 * k), origin=(250, 600))])

def b_eats(c, t, u, D):
    chew = math.sin(t * 16) > 0
    village(c, t, u, cx=640, cy=1150, z=2.15, back=[lambda c: cats(c, t, "wide", "wide", "open", "open", xo=380, xg=560, flip_g=False),
                                                     lambda c: BAN.draw(c, 820, 1330, s=0.7, pose=monkey_pose(t, **{"mouth@": "chew" if chew else "grin", "eyes@": "happy",
                                                                                                                       "armF_up": 40, "armF_lo": 120}), origin=(250, 600))])
    paper_label(c, "GULP!", 760, 560, 90, (206, 32, 30), rot=6, seed=3, scale=back_out(clamp((u - 0.4) / 0.2)))

def b_board(c, t, u, D, second=False):
    blackboard(c, t, u + (2 if second else 0), [("MORAL:", 0.0, 80, 560)] + ([("BANDAR", 2.0, 150, 820), ("CHAALAAK THA", 2.35, 120, 1010)] if second else []))

def b_twist(c, t, u, D):
    village(c, t, u, cx=880, cy=1000, z=keys(u, [(0, 2.4), (D, 2.8)]), tod=0.6, tint=(214, 190, 220),
            back=[lambda c: BAN.draw(c, 880, 1330, s=0.7, pose=monkey_pose(t, **{"eyes@": "smug", "mouth@": "closed"}), origin=(250, 600))])

def b_shrug(c, t, u, D):
    village(c, t, u, cx=880, cy=1150, z=2.65, tod=0.6, tint=(214, 190, 220),
            back=[lambda c: BAN.draw(c, 880, 1330, s=0.7, pose=monkey_pose(t, **{"eyes@": "side", "mouth@": "closed", "armF_up": -70, "armF_lo": -40,
                                                                                   "armB_up": 70, "armB_lo": 40, "head": -8}), origin=(250, 600))])

def b_not_stolen(c, t, u, D):
    b_shrug(c, t, u, D)
    k = clamp(u / 0.12); s2 = lerp(1.7, 1.0, ease_out(k))
    c.save(); c.translate(540, 760); c.rotate(-12); c.scale(s2, s2)
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-330, -80, 330, 80), 16, 16), STROKE((198, 40, 40), 14, 255 * k))
    label_text_font(c, "CHORI? NAHI!", 0, 0, 96, (198, 40, 40), alpha=int(255 * k)); c.restore()

def b_gave_it(c, t, u, D):
    k = ease(clamp(u / 0.7))
    village(c, t, u, cx=640, z=2.05, tod=0.6, tint=(214, 190, 220),
            back=[lambda c: cats(c, t, "angry", "angry", "neutral", "neutral", xo=420, xg=540, flip_g=False, ho=-14, hg=-14),
                  lambda c: roti(c, lerp(560, 760, k), 1120 - 40 * math.sin(k * math.pi), 70),
                  lambda c: BAN.draw(c, 880, 1330, s=0.7, pose=monkey_pose(t, **{"eyes@": "happy", "armB_up": 60, "armB_lo": 40}), origin=(250, 600))])
    paper_label(c, "LO JI, AAP HI TOLO", 540, 520, 64, (30, 30, 34), rot=-3, seed=5, scale=back_out(clamp(u / 0.25)))

def b_backs(c, t, u, D):
    village(c, t, u, z=2.35, tod=0.6, tint=(214, 190, 220), back=[lambda c: cats(c, t, "side", "side", "sad", "sad", xo=400, xg=680, flip_o=True, flip_g=False)])
    paper_label(c, "HUMPH", 270, 600, 70, (30, 30, 34), rot=-6, seed=6, scale=back_out(clamp(u / 0.2)))
    paper_label(c, "HUMPH", 810, 640, 70, (30, 30, 34), rot=6, seed=7, scale=back_out(clamp((u - 0.2) / 0.2)))

def b_no_talk(c, t, u, D):
    b_backs(c, t, 1.0, D)
    k = back_out(clamp(u / 0.3))
    c.save(); c.translate(540, 800); c.scale(k, k)
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-250, -120, 250, 120), 60, 60), P((250, 248, 242)))
    p = skia.Path(); p.moveTo(-60, 110); p.lineTo(-120, 200); p.lineTo(20, 115); c.drawPath(p, P((250, 248, 242)))
    label_text_font(c, "BAAT KARE?", 0, 0, 72, (30, 30, 34))
    if u > 0.45: c.drawLine(-230, 90, 230, -90, STROKE((198, 40, 40), 16)); c.drawLine(-230, -90, 230, 90, STROKE((198, 40, 40), 16))
    c.restore()

def b_wanted(c, t, u, D):
    village(c, t, u, cx=1150, cy=900, z=2.05, tod=0.6, tint=(214, 190, 220))
    k = back_out(clamp(u / 0.3))
    c.save(); c.translate(540, 760); c.rotate(-3); c.scale(k, k)
    c.drawRect(skia.Rect(-250, -320, 250, 320), P((250, 248, 242))); c.drawRect(skia.Rect(-236, -306, 236, 306), P((240, 222, 180)))
    label_text_font(c, "WANTED", 0, -230, 96, (120, 60, 20))
    tarazu(c, 0, -110, 0.42, 8 * math.sin(t * 2))
    label_text_font(c, "TARAZU WALA", 0, 160, 64, (30, 30, 34)); label_text_font(c, "JALDI!", 0, 240, 54, (206, 32, 30))
    c.restore()

def b_found(c, t, u, D):
    pose = monkey_pose(t, **{"eyes@": "smug", "mouth@": "grin", "armF_up": -150, "armF_lo": -10, "coat@": None})
    village(c, t, u, cx=700, cy=1150, z=1.90, tod=0.6, tint=(214, 190, 220),
            back=[lambda c: cats(c, t, "wide", "wide", "open", "open", xo=400, xg=560, flip_g=False),
                  lambda c: BAN.draw(c, 880, 1330, s=0.7, pose=pose, origin=(250, 600)),
                  lambda c: (rig_attach(c, BAN, "armF_lo", 880, 1330, 0.7, pose, (250, 600)), tarazu(c, 363, 500, 0.5, 6 * math.sin(t * 3)), c.restore())])
    aura(c, 760, 560, 200, 0.6, t)

# --- the weighing: close on the tarazu, monkey eats the heavier side
def weigh(c, t, u, D, tilt, eat_side=None, left=0.5, right=0.5, label=None, chomp=False, cats_watch=False):
    sky(c, 0.6); c.drawPaint(skia.Paint(Color=skia.Color(214, 190, 220), BlendMode=skia.BlendMode.kMultiply))
    c.drawRect(skia.Rect(0, 1380, W, H), P((201, 143, 74)))
    chew = chomp and math.sin(t * 16) > 0
    pose = monkey_pose(t, **{"eyes@": "happy" if chomp else "smug", "mouth@": "chew" if chew else "grin",
                             "armF_up": -168, "armF_lo": -4, "armB_up": 40 if chomp else 10, "armB_lo": 110 if chomp else 0,
                             "head": 3 * math.sin(t * 2)})
    MX, MY, MS = 500, 1870, 1.45
    BAN.draw(c, MX, MY, s=MS, pose=pose, origin=(250, 600))
    tl = lambda c, px, py: roti(c, px, py - 10, 60 * math.sqrt(left) * 1.3, frac=0.5, start=180, rot=0)
    tr = lambda c, px, py: roti(c, px, py - 10, 60 * math.sqrt(right) * 1.3, frac=0.5, start=0, rot=180)
    rig_attach(c, BAN, "armF_lo", MX, MY, MS, pose, (250, 600))
    c.translate(363, 520); c.rotate(-(pose["armF_up"] + pose["armF_lo"]))   # level frame at the fist
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-9, -300, 9, 0), 6, 6), P((185, 128, 28)))   # rod up from the fist
    tarazu(c, 0, -300, 0.78, tilt, tl, tr); c.restore()
    if cats_watch:
        ORA.draw(c, 130, 1560, s=0.7, pose={"eyes@": "sad", "mouth@": "sad", "head": 10 * math.sin(t * 3)}, origin=(200, 450))
        GRY.draw(c, 950, 1560, s=0.7, pose={"eyes@": "sad", "mouth@": "sad", "head": 10 * math.sin(t * 3)}, origin=(200, 450), flip=True)
    if label: paper_label(c, label, 540, 250, 84, (206, 32, 30), rot=-3, seed=sum(map(ord, label)) % 99, scale=back_out(clamp(u / 0.2)))

def b_tola(c, t, u, D): weigh(c, t, u, D, keys(u, [(0, 0), (0.4, 14)], back_out), left=0.55, right=0.45)
def b_zyaada1(c, t, u, D): weigh(c, t, u, D, 14 + 2 * math.sin(t * 6), left=0.55, right=0.45, label="ISME ZYAADA!")
def b_kaur1(c, t, u, D): weigh(c, t, u, D, keys(u, [(0, 14), (0.5, -12)]), left=lerp(0.55, 0.38, clamp(u / 0.4)), right=0.45, label="CHOMP", chomp=True)
def b_zyaada2(c, t, u, D): weigh(c, t, u, D, -12 + 2 * math.sin(t * 6), left=0.38, right=0.45, label="AB ISME!")
def b_kaur2(c, t, u, D): weigh(c, t, u, D, keys(u, [(0, -12), (0.5, 6)]), left=0.38, right=lerp(0.45, 0.3, clamp(u / 0.4)), label="CHOMP CHOMP", chomp=True)
def b_watch(c, t, u, D): weigh(c, t, u, D, 10 * math.sin(t * 4), left=0.3, right=0.28, cats_watch=True)
def b_watch2(c, t, u, D):
    weigh(c, t, u, D, 10 * math.sin(t * 4), left=lerp(0.3, 0.12, clamp(u / D)), right=lerp(0.28, 0.1, clamp(u / D)), chomp=True, cats_watch=True)
    paper_label(c, "1 GHANTA BAAD...", 540, 250, 64, (30, 30, 34), rot=3, seed=12)

def b_ego(c, t, u, D, big=False):
    village(c, t, u, z=2.15, tod=0.7, tint=(214, 190, 220), back=[lambda c: cats(c, t, "angry", "angry", "neutral", "neutral", xo=400, xg=680, flip_o=True, flip_g=False)])
    r = lerp(60, 160, ease_out(clamp(u / 0.6))) if not big else lerp(160, 300, ease_out(clamp(u / 0.6)))
    ego_balloon(c, 540, 560, r, t)
    if big:
        roti(c, 820, 1160, 14)
        paper_label(c, "ROTI", 820, 1240, 44, (30, 30, 34), rot=4, seed=14, scale=back_out(clamp((u - 0.3) / 0.2)))

# ---------------------------------------------------------------- beats: ghar ki kahani
def room(c):
    draw_sprite(c, OFFICE, 0, 0); c.drawRect(skia.Rect(0, 1500, W, H), P((143, 106, 74)))

def brothers(c, t, eb="side", ec="side", mb="sad", mc="sad", flip_b=True, flip_c=False, xb=330, xc=750, y=1720, s=0.85, **extra):
    BADA.draw(c, xb, y, s=s, pose={"eyes@": eb, "mouth@": mb, "brows@": "angry", "armF_up": 30, "armF_lo": -110, "armB_up": -30, "armB_lo": 110, **extra.get("pb", {})}, origin=(200, 905), flip=flip_b)
    CHHOTA.draw(c, xc, y, s=s, pose={"eyes@": ec, "mouth@": mc, "brows@": "angry", "armF_up": 30, "armF_lo": -110, "armB_up": -30, "armB_lo": 110, **extra.get("pc", {})}, origin=(200, 905), flip=flip_c)

def b_ghar_match(c, t, u, D):
    room(c); sofa(c, 540, 1560)
    brothers(c, t, y=1640)
    paper_label(c, "SAME BILLIYAN", 540, 380, 84, (206, 32, 30), rot=-3, seed=20, scale=back_out(clamp(u / 0.3)))

def b_dadaji(c, t, u, D):
    c.drawPaint(P((240, 214, 160)))
    draw_sprite(c, HAVELI, 40, 600, s=0.62 * 1.0)
    photo_frame(c, 540, 470 + 20 * (1 - ease_out(clamp(u / 0.3))), LK, {"eyes@": "happy", "mouth@": "smile"}, (200, 905), s=0.42)
    paper_label(c, "DADAJI KA GHAR", 540, 1180, 70, (30, 30, 34), rot=2, seed=21, scale=back_out(clamp((u - 0.2) / 0.25)))

def b_do_bhai(c, t, u, D):
    c.drawPaint(P((240, 214, 160)))
    draw_sprite(c, HAVELI, 140, 500, s=0.5)
    point = {"armF_up": -100, "armF_lo": -10}
    brothers(c, t, "angry", "angry", "open", "open", flip_b=False, flip_c=True, xb=200, xc=880, y=1660, s=0.8, pb=point, pc=point)
    paper_label(c, "MERA!", 220, 760, 80, (206, 32, 30), rot=-6, seed=22, scale=back_out(clamp(u / 0.2)))
    paper_label(c, "MERA!", 860, 760, 80, (206, 32, 30), rot=6, seed=23, scale=back_out(clamp((u - 0.2) / 0.2)))

def court_scene(c, t, u, monkey_kw=None, brothers_kw=None):
    draw_sprite(c, COURT, 0, 0)
    label_text_font(c, "ADAALAT", 540, 606, 64, (110, 74, 44))
    pose = monkey_pose(t, **{"coat@": "lawyer", "armF_up": -150, "armF_lo": -10, **(monkey_kw or {})})
    BAN.draw(c, 540, 1460, s=0.9, pose=pose, origin=(250, 600))
    rig_attach(c, BAN, "armF_lo", 540, 1460, 0.9, pose, (250, 600)); tarazu(c, 363, 500, 0.45, 8 * math.sin(t * 2)); c.restore()
    brothers(c, t, "angry", "angry", "sad", "sad", flip_b=False, flip_c=True, xb=140, xc=940, y=1900, s=0.8, **(brothers_kw or {}))

def b_case(c, t, u, D):
    court_scene(c, t, u)
    n = int(lerp(1, 10, ease_out(clamp(u / 0.8))))
    paper_label(c, f"CASE: {n} SAAL", 540, 260, 84, (206, 32, 30), rot=-3, seed=24, scale=back_out(clamp(u / 0.2)))

def b_fees(c, t, u, D):
    court_scene(c, t, u, monkey_kw={"eyes@": "happy", "armB_up": 60, "armB_lo": 60})
    for i in range(10):
        q = (u * 1.4 + i / 10) % 1
        side = -1 if i % 2 else 1
        money(c, lerp(540 + side * 420, 560, q), lerp(1500, 1100, q) - 200 * math.sin(q * math.pi), rot=q * 300 * side, s=0.9)
    paper_label(c, "FEES ₹₹₹", 540, 260, 84, (30, 90, 60), rot=-3, seed=25, scale=back_out(clamp(u / 0.2)))

def b_dates(c, t, u, D):
    c.drawPaint(P((214, 196, 162)))
    dates = ["2016", "2017", "2018", "2019", "2020", "2021", "2022", "2023", "2024", "2025"]
    i = min(len(dates) - 1, int(u / 0.11))
    for k in range(max(0, i - 2), i + 1):
        calendar_page(c, 540 + (k - i) * 30, 860 + (k - i) * 20, "NEXT DATE", dates[k], rot=(k % 3 - 1) * 4, s=1.3)
    paper_label(c, "TAAREEKH PE TAAREEKH", 540, 1380, 70, (206, 32, 30), rot=2, seed=26)

def b_ghar_q(c, t, u, D):
    c.drawPaint(P((240, 214, 160)))
    draw_sprite(c, HAVELI, 140, 560, s=0.5)
    paper_label(c, "?", 540, 380, 220, (206, 32, 30), rot=6 * math.sin(t * 4), seed=27, scale=back_out(clamp(u / 0.25)))

def b_sold(c, t, u, D):
    c.drawPaint(P((240, 214, 160)))
    draw_sprite(c, HAVELI, 140, 560, s=0.5)
    k = clamp(u / 0.12); s2 = lerp(1.7, 1.0, ease_out(k))
    c.save(); c.translate(540, 820); c.rotate(-10); c.scale(s2, s2)
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-260, -90, 260, 90), 16, 16), P((198, 40, 40), 240 * k))
    label_text_font(c, "BIK GAYA", 0, 0, 100, (255, 255, 255), alpha=int(255 * k)); c.restore()

def b_fees_paid(c, t, u, D):
    c.drawPaint(P((240, 214, 160)))
    BAN.draw(c, 540, 1700, s=1.1, pose=monkey_pose(t, **{"coat@": "lawyer", "eyes@": "happy", "mouth@": "grin", "armF_up": -60, "armF_lo": -60,
                                                          "armB_up": 60, "armB_lo": 60}), origin=(250, 600))
    for i in range(14):
        q = (u * 1.2 + i / 14) % 1
        money(c, lerp(100 + i * 60, 540, q), lerp(200, 1100, q), rot=q * 400, s=0.8)
    draw_sprite(c, HAVELI, 760, 220, s=0.3)

def b_look(c, t, u, D, away=False):
    room(c)
    if not away:
        brothers(c, t, "sad", "sad", "sad", "sad", flip_b=False, flip_c=True, xb=320, xc=760, y=1720)
    else:
        brothers(c, t, "side", "side", "sad", "sad", xb=320, xc=760, y=1720)
        k = ease_out(clamp(u / 0.4))
        c.drawRect(skia.Rect(530, 1700 - 1300 * k, 550, 1700), P((150, 110, 80)))
        c.drawRect(skia.Rect(520, 1700 - 1300 * k, 560, 1700 - 1300 * k + 20), P((250, 248, 242)))

def b_monkey_pops(c, t, u, D, lift=False):
    b_look(c, t, 2, D, away=True)
    k = back_out(clamp(u / 0.35))
    pose = monkey_pose(t, **{"coat@": "lawyer", "armF_up": -150 if lift else -40, "armF_lo": -10 if lift else -40})
    BAN.draw(c, 540, lerp(2300, 1640, k), s=0.95, pose=pose, origin=(250, 600))
    if lift:
        rig_attach(c, BAN, "armF_lo", 540, lerp(2300, 1640, k), 0.95, pose, (250, 600)); tarazu(c, 363, 500, 0.5, 8 * math.sin(t * 3)); c.restore()
        aura(c, 640, 760, 260, 0.8, t)

def b_share(c, t, u, D):
    village(c, t, u, z=2.25, back=[lambda c: cats(c, t, "happy", "happy", "neutral", "neutral", xo=440, xg=640),
                                   lambda c: roti(c, 470, 1160, 50, frac=0.5, start=180), lambda c: roti(c, 610, 1160, 50, frac=0.5, start=0)])
    for i in range(5):
        y = 700 - ((u * 120 + i * 90) % 400); x = 540 + 80 * math.sin(i * 2 + t * 2)
        p = skia.Path(); p.moveTo(x, y + 20); p.cubicTo(x - 40, y - 10, x - 20, y - 40, x, y - 18); p.cubicTo(x + 20, y - 40, x + 40, y - 10, x, y + 20)
        c.drawPath(p, P((226, 80, 100), 230))

def b_warna(c, t, u, D, grab=False):
    village(c, t, u, cx=900, z=2.35, back=[lambda c: cats(c, t, "happy", "happy", xo=560, xg=740, s=0.55),
                                           lambda c: BAN.draw(c, 1150 if not grab else 1000, 1320, s=0.75, pose=monkey_pose(t, **{"eyes@": "side" if not grab else "smug",
                                                    "mouth@": "grin", "armF_up": -40, "armF_lo": -60}), origin=(250, 600))])
    if grab: paper_label(c, "NAPKIN READY", 540, 520, 70, (30, 30, 34), rot=-4, seed=30, scale=back_out(clamp(u / 0.25)))

def b_samosa(c, t, u, D):
    room(c); sofa(c, 540, 1560)
    BADA.draw(c, 330, 1640, s=0.85, pose={"eyes@": "happy", "mouth@": "grin", "armF_up": -40, "armF_lo": -90}, origin=(200, 905), flip=True)
    CHHOTA.draw(c, 760, 1640, s=0.85, pose={"eyes@": "angry", "mouth@": "open", "brows@": "angry"}, origin=(200, 905))
    c.drawOval(skia.Rect(300, 1180, 560, 1240), P((250, 248, 242)))
    samosa(c, 430, 1150 - 10 * abs(math.sin(t * 4)), 0.9)
    paper_label(c, "AAKHRI SAMOSA", 540, 420, 76, (206, 32, 30), rot=-3, seed=31, scale=back_out(clamp(u / 0.3)))

def beats():
    B = []; add = lambda t0, fn: B.append((t0, fn))
    add(0.0, b_two); add(C(1, 1), b_roti_falls); add(C(1, 2), b_fight); add(C(1, 3), b_bandar_enters); add(C(1, 4), b_eats)
    add(C(2, 0), b_board); add(C(2, 1), lambda c, t, u, D: b_board(c, t, u, D, True))
    add(C(3, 0), b_twist); add(C(3, 2), b_shrug); add(C(3, 3), b_not_stolen); add(C(3, 4), b_gave_it)
    add(C(4, 0), b_backs); add(C(4, 1), b_no_talk); add(C(4, 2), b_wanted); add(C(4, 3), b_found)
    add(C(5, 0), b_tola); add(C(5, 1), b_zyaada1); add(C(5, 2), b_kaur1)
    add(C(6, 0), b_zyaada2); add(C(6, 1), b_kaur2)
    add(C(7, 0), b_watch); add(C(7, 1), b_watch2); add(C(7, 2), b_ego); add(C(7, 3), lambda c, t, u, D: b_ego(c, t, u, D, True))
    add(C(8, 0), b_ghar_match)
    add(C(9, 0), b_dadaji); add(C(9, 1), b_do_bhai); add(C(9, 2), b_case)
    add(C(10, 0), b_fees); add(C(10, 1), b_dates); add(C(10, 2), b_ghar_q); add(C(10, 3), b_sold); add(C(10, 4), b_fees_paid)
    add(C(11, 0), b_look); add(C(11, 1), lambda c, t, u, D: b_look(c, t, u, D, True)); add(C(11, 2), b_monkey_pops)
    add(C(11, 3), lambda c, t, u, D: b_monkey_pops(c, t, u, D, True))
    add(C(12, 0), b_share); add(C(12, 1), b_warna); add(C(12, 2), lambda c, t, u, D: b_warna(c, t, u, D, True))
    add(C(13, 0), b_samosa)
    B.sort(key=lambda b: b[0]); return B

CTA_T = C(13, 1) + 0.75

def samosa_gag(c, scr, u):
    samosa(c, scr.centerX() + 120, scr.top() + 200, 0.8, 12)

def render(out, frames=None):
    paper = Paper(seed=9)
    surf = new_surface(); c = surf.getCanvas()
    B = beats(); N = int(TL["dur"] * FPS)
    wr = None if frames else Writer(out); t0w = time.time()
    for fi in (frames or range(N)):
        t = fi / FPS
        c.clear(skia.ColorBLACK)
        k = max(i for i, b in enumerate(B) if b[0] <= t + 1e-6)
        st = B[k][0]; en = B[k + 1][0] if k + 1 < len(B) else TL["dur"]
        B[k][1](c, t, t - st, en - st)
        if t >= CTA_T:
            img = surf.makeImageSnapshot()
            c.drawPaint(skia.Paint(Color=skia.Color(0, 0, 0, int(110 * clamp((t - CTA_T) / 0.5)))))
            cta_phone(c, t, CTA_T, img, contact="SAMOSA CHOR BHAI", screen_gag=samosa_gag)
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
