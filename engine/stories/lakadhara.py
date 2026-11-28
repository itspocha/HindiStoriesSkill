"""Imandar Lakadhara -> 'har nadi mein devta nahi rehte'.  usage: python stories/lakadhara.py [--preview] [--frames a,b,c]"""
import os, sys, json, math, argparse, time
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import numpy as np, cv2, skia
from core import *
from scenes import *

VDIR = os.path.join(ROOT, "..", "videos", "01_lakadhara")
TL = json.load(open(os.path.join(VDIR, "timeline.json"), encoding="utf-8"))
LN = TL["lines"]
def L0(i): return LN[i - 1]["t0"]
def L1(i): return LN[i - 1]["t1"]
def cap_t(line, k):  # start time of k-th caption chunk of a line (1-based line)
    cs = [c for c in TL["caps"] if c["line"] == line - 1]; return cs[min(k, len(cs) - 1)]["t0"]

# ---------------------------------------------------------------- assets
far = load_layer("river_far", edge=3, blur=5)
mid = load_layer("river_mid", edge=4, blur=1.6)
bank = load_layer("river_bank", edge=4, shadow=(0, -4, 10, 0.25))
fg = load_layer("river_fg", edge=0, shadow=None, blur=4)
office = load_layer("office_bg", edge=0, shadow=None, blur=3.5)
desk = load_layer("office_desk", edge=4)
LK = load_rig("lakadhara"); DV = load_rig("jaldevta")
RAJU = load_rig("raju"); HR = load_rig("hr"); DOST = load_rig("dost"); BOSS = load_rig("boss")
P = {n: load_layer(n, scale=2.0, edge=5, shadow=(5, 8, 10, 0.3)) for n in
     ["prop_axe_gold", "prop_axe_silver", "prop_axe_iron", "prop_mango", "prop_bulb", "prop_slip", "prop_offer",
      "prop_stampmark", "prop_hand", "prop_coin"]}
FONT_T = lambda s: skia.Font(typeface(), s)

def blink(t, ph=0.0):
    """eyes shut for 0.12 s every ~3.1 s (never in the first frames)"""
    return ((t + ph + 1.3) % 3.1) < 0.12

def breathe(t, ph=0.0, a=1.2): return math.sin(t * 2.1 + ph) * a

# ---------------------------------------------------------------- shared river world
def river_world(c, t, cam, pal, actors, glow=None, water_front=True, sun=(820, 430), stars=False, mult=None):
    """actors: list of callables(c) drawn on the subject plane; 'devta' callables drawn before the water lip."""
    draw_sky(c, pal, cam.d(), t, sun=sun, stars=stars)
    cam_push(c, cam, 0.25); draw_sprite(c, far); c.restore()
    cam_push(c, cam, 0.6); draw_sprite(c, mid); c.restore()
    cam_push(c, cam, 1.0)
    draw_water(c, pal, t, glow=glow)
    for a in actors.get("river", []): a(c)
    if water_front:  # water lip in front of whoever stands in the river
        p = skia.Path(); p.moveTo(-200, 1176)
        for x in range(-200, W + 240, 40):
            p.lineTo(x, 1176 + 6 * math.sin(x * 0.03 + t * 2.2))
        p.lineTo(W + 200, 1262); p.lineTo(-200, 1262); p.close()
        c.drawPath(p, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear(
            [(0, 1176), (0, 1262)], [skia.Color(*pal[3], 235), skia.Color(*pal[4], 255)])))
        for a in actors.get("ripple", []): a(c)
    draw_sprite(c, bank)
    for a in actors.get("bank", []): a(c)
    c.restore()
    cam_push(c, cam, 1.25); draw_sprite(c, fg, 0, 40); c.restore()
    if mult:
        c.drawPaint(skia.Paint(Color=skia.Color(*mult), BlendMode=skia.BlendMode.kMultiply))

MUL = {"day": None, "golden": (255, 232, 200), "dusk": (214, 184, 214), "night": (128, 140, 196)}

def ring(c, x, y, t, a=1.0):
    """expanding ripple rings around something in the water"""
    for k in range(3):
        u = ((t * 0.6 + k / 3) % 1.0)
        rx, ry = 60 + u * 170, 10 + u * 26
        p = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=4,
                       Color=skia.Color(240, 250, 252, int(170 * (1 - u) * a)))
        c.drawOval(skia.Rect(x - rx, y - ry, x + rx, y + ry), p)

def label_text(c, txt, x, y, size, col=(30, 30, 34), rot=0.0, font="Anton-Regular.ttf"):
    f = skia.Font(typeface(font), size)
    w = f.measureText(txt)
    c.save(); c.translate(x, y); c.rotate(rot)
    c.drawString(txt, -w / 2, size * 0.35, f, skia.Paint(AntiAlias=True, Color=skia.Color(*col)))
    c.restore()

# ---------------------------------------------------------------- shots
def shot_hook(c, t, T0, T1):
    """L1: Devta hands gold axe; woodcutter amazed; ends holding all three axes."""
    u = (t - T0)
    cam = Cam(z=keys(u, [(0, 1.18), (T1 - T0, 1.30)]), fx=520, fy=1080, x=keys(u, [(0, 30), (T1 - T0, 10)]))
    pal = tod_blend("golden")
    tg = cap_t(1, 3) - T0       # 'use sone' -> gold handed over
    tt = cap_t(1, 5) - T0       # 'teeno kulhadiyan'
    dv_arm = keys(u, [(0, -20), (tg - 0.3, -20), (tg + 0.3, -70)], back_out)
    dv_lo = keys(u, [(0, -40), (tg - 0.3, -40), (tg + 0.3, -15)])
    def devta(c):
        aura(c, 720, 800, 210, 1.0, t)
        DV.draw(c, 720, 1196 + breathe(t, 0, 3), s=0.95, pose={
            "armF_up": dv_arm, "armF_lo": dv_lo, "axe@gold": -(dv_arm + dv_lo) - 10, "axe@": "gold" if u < tt else None,
            "armB_up": 18, "armB_lo": -10, "eyes@": "calm" if blink(t) else "open", "mouth@": "smile", "head": wob(t, 0.3, 3)},
            origin=(250, 660), flip=True)
    def lk(c):
        surprised = u > tg - 0.1
        happy = u > tt
        pose = {"axe@": "iron", "armF_up": keys(u, [(0, -10), (tg, -10), (tg + 0.3, -40)]), "armF_lo": keys(u, [(0, -20), (tg + 0.3, -55)]),
                "armB_up": keys(u, [(0, 8), (tg + 0.2, 8), (tg + 0.5, 30)]), "armB_lo": keys(u, [(0, 0), (tg + 0.5, -60)]),
                "eyes@": "happy" if happy else ("shut" if blink(t, 1) else ("wide" if surprised else "open")),
                "mouth@": "smile" if happy else ("open" if surprised else "neutral"), "brows@": "up" if surprised else "neutral",
                "head": 6 + wob(t, 0.4, 2), "torso": breathe(t, 1, 1.0)}
        LK.draw(c, 300, 1450, s=0.9, pose=pose, origin=(200, 905))
        if happy:  # gold + silver pop into his arms
            k = back_out(clamp((u - tt) / 0.35))
            for nm, x, y, r in (("prop_axe_silver", 450, 1140, -10), ("prop_axe_gold", 520, 1120, 14)):
                c.save(); c.translate(x, y + (1 - k) * 90); c.rotate(r * k); c.scale(k, k)
                draw_sprite(c, P[nm], -52, -300, s=1.0); c.restore()
            for i in range(6):
                ang = t * 2 + i; sparkle(c, 560 + math.cos(ang) * 130, 960 + math.sin(ang * 1.3) * 120, 16 + 8 * math.sin(t * 6 + i), 0.9, t * 90)
    river_world(c, t, cam, pal, {"river": [devta], "ripple": [lambda c: ring(c, 720, 1196, t)], "bank": [lk]},
                glow=(720, 1190, 300, 170), mult=MUL["golden"])
    # gold glint sparkles on handover
    if tg - 0.1 < u < tg + 1.2:
        k = (u - tg + 0.1) / 1.3
        for i in range(5):
            sparkle(c, 560 + i * 40 + 30 * math.sin(i * 3), 900 + 50 * math.cos(i * 2), 26 * (1 - k), 1 - k, k * 180)

def storybook(c, t, T0, T1):
    """L2: a school storybook opens on the scene; 'imandari ka phal' = a big sweet mango drops on the page."""
    u = t - T0
    c.drawPaint(skia.Paint(Color=skia.Color(206, 160, 112)))
    # wooden desk grain
    for i in range(14):
        y = i * 150 + 30 * math.sin(i)
        c.drawRect(skia.Rect(0, y, W, y + 6), skia.Paint(Color=skia.Color(186, 138, 94)))
    z = keys(u, [(0, 0.92), (T1 - T0, 1.04)])
    c.save(); c.translate(540, 900); c.scale(z, z); c.rotate(-2); c.translate(-540, -900)
    # book: two pages
    bk = skia.Paint(AntiAlias=True, Color=skia.Color(150, 60, 44))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(70, 330, 1010, 1470), 20, 20), bk)
    sh = skia.Paint(AntiAlias=True, Color=skia.Color(0, 0, 0, 60), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 14))
    c.drawRect(skia.Rect(100, 370, 980, 1440), sh)
    pg = skia.Paint(AntiAlias=True, Color=skia.Color(247, 240, 222))
    c.drawRect(skia.Rect(96, 350, 536, 1440), pg); c.drawRect(skia.Rect(544, 350, 984, 1440), pg)
    c.drawRect(skia.Rect(532, 350, 548, 1440), skia.Paint(Color=skia.Color(214, 200, 176)))
    # left page: picture of the story (offscreen mini render) + title
    c.save(); c.clipRect(skia.Rect(126, 380, 506, 900))
    c.translate(126, 380); c.scale(380 / W, 380 / W); c.translate(0, -560)
    mini = Cam(z=1.0, fx=540, fy=1000)
    river_world(c, t, mini, tod_blend("day"), {
        "river": [lambda c: (aura(c, 720, 820, 200, 1, t), DV.draw(c, 720, 1196, s=0.95, pose={"axe@": "gold", "armF_up": -60, "armF_lo": -10, "eyes@": "open", "mouth@": "smile"}, origin=(250, 660)))],
        "bank": [lambda c: LK.draw(c, 300, 1450, s=0.9, pose={"axe@": "iron", "eyes@": "happy", "mouth@": "smile"}, origin=(200, 905))]},
        glow=(720, 1190, 300, 160))
    c.restore()
    c.drawRect(skia.Rect(126, 380, 506, 900), skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=6, Color=skia.Color(120, 90, 60)))
    label_text(c, "IMANDAR", 316, 990, 64, (120, 40, 30), font="Anton-Regular.ttf")
    label_text(c, "LAKADHARA", 316, 1070, 64, (120, 40, 30))
    for i in range(6):
        c.drawRect(skia.Rect(140, 1150 + i * 42, 490 - (i % 3) * 40, 1162 + i * 42), skia.Paint(Color=skia.Color(196, 184, 160)))
    # right page: lines of text, then the moral box
    for i in range(7):
        c.drawRect(skia.Rect(584, 420 + i * 42, 944 - (i % 2) * 60, 432 + i * 42), skia.Paint(Color=skia.Color(196, 184, 160)))
    tm = cap_t(2, 3) - T0  # 'ki imandari ka phal'
    if u > tm - 0.2:
        k = back_out(clamp((u - tm + 0.2) / 0.45))
        y = lerp(300, 980, ease_out(clamp((u - tm + 0.2) / 0.45)))
        draw_sprite(c, P["prop_mango"], 650, y - 160, s=1.1 * (0.7 + 0.3 * k), rot=-8 + 8 * k)
        if u > tm + 0.3:
            for i in range(7):
                a = (u - tm) * 2 + i * 0.9
                sparkle(c, 770 + math.cos(a) * 200, 1000 + math.sin(a) * 170, 20, clamp((u - tm - 0.3) * 3), a * 60)
            label_text(c, "MEETHA!", 770, 1300, 60, (190, 40, 30), rot=-4)
    c.restore()

def twist_devta(c, t, T0, T1, line4=False):
    """L3/L4: dusk; push in on the Devta. On L4 he 'already knows' - the iron axe glows in a thought ring."""
    u = t - T0
    pal = tod_blend("golden", "dusk", clamp(u / 1.2) if not line4 else 1)
    zA = 1.25 if not line4 else 1.9
    zB = 1.9 if not line4 else 2.15
    cam = Cam(z=keys(u, [(0, zA), (T1 - T0, zB)], ease), fx=720, fy=860, x=0, y=keys(u, [(0, 40), (T1 - T0, -20)]))
    def devta(c):
        aura(c, 720, 800, 210, 0.9, t)
        DV.draw(c, 720, 1196 + breathe(t, 0, 3), s=0.95, pose={
            "armF_up": 18, "armF_lo": -8, "armB_up": -18, "armB_lo": 8, "eyes@": "knowing" if (line4 or u > 1.0) else "open",
            "mouth@": "smile", "head": -4 + wob(t, 0.25, 2)}, origin=(250, 660), flip=True)
    def lk_small(c):
        LK.draw(c, 300, 1450, s=0.9, pose={"axe@": "iron", "eyes@": "open", "mouth@": "neutral", "head": 6}, origin=(200, 905))
    river_world(c, t, cam, pal, {"river": [devta], "ripple": [lambda c: ring(c, 720, 1196, t)], "bank": [lk_small]},
                glow=(720, 1190, 300, 150), mult=MUL["dusk"] if (line4 or u > 0.6) else MUL["golden"])
    if line4:
        tk = cap_t(4, 2) - T0  # 'ki sach kya hai'
        if u > 0.2:
            k = ease_out(clamp((u - 0.2) / 0.5))
            # thought ring: three axes, the iron one glows (he knew)
            cx, cy = 300, 470
            c.drawCircle(cx, cy, 250 * k, skia.Paint(AntiAlias=True, Color=skia.Color(255, 250, 236, int(225 * k))))
            c.drawCircle(cx, cy, 250 * k, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=8, Color=skia.Color(240, 214, 140, int(255 * k))))
            for i, r in enumerate([(cx + 250, cy + 250, 26), (cx + 310, cy + 300, 16)]):
                c.drawCircle(r[0], r[1], r[2] * k, skia.Paint(AntiAlias=True, Color=skia.Color(255, 250, 236, int(225 * k))))
            for i, (nm, dx) in enumerate([("prop_axe_gold", -150), ("prop_axe_silver", 0), ("prop_axe_iron", 150)]):
                hl = (nm == "prop_axe_iron") and u > tk
                s = 0.95 * k * (1.18 if hl else 1.0)
                if hl:
                    aura(c, cx + dx, cy, 120, 0.8, t)
                al = 1.0 if (u < tk or hl) else 0.35
                draw_sprite(c, P[nm], cx + dx - 52 * s, cy - 170 * s, s=s, alpha=al)

def people_rise(c, t, T0, T1):
    """L5: night river - out of the water rise people, not a devta."""
    u = t - T0
    pal = tod_blend("night")
    cam = Cam(z=keys(u, [(0, 1.35), (T1 - T0, 1.22)]), fx=540, fy=1050)
    tr = cap_t(5, 2) - T0  # 'log nikalte hain'
    def rise(rig, x, delay, pose, s=0.82):
        k = ease_out(clamp((u - tr - delay) / 0.7))
        y = lerp(2150, 1450, k)
        def f(c):
            c.save(); c.clipRect(skia.Rect(-400, -400, W + 400, 1200 + 6 * math.sin(t * 2)))
            rig.draw(c, x, y, s=s, pose=pose, origin=(200, 905)); c.restore()
        return f
    river = []
    # devta silhouette sinks during 'nadi se devta nahi'
    tn = cap_t(5, 1) - T0
    if u < tn + 1.4:
        kk = ease_in(clamp((u - tn - 0.4) / 0.9))
        def ghost(c):
            DV.draw(c, 540, 1196 + kk * 520, s=0.9, pose={"eyes@": "calm", "mouth@": "smile"}, origin=(250, 660), alpha=1 - kk * 0.6)
        river.append(ghost)
    river += [rise(HR, 300, 0.0, {"eyes@": "smug", "mouth@": "smirk", "brows@": "angry", "prop@": "stamp"}),
              rise(BOSS, 560, 0.15, {"eyes@": "smug", "mouth@": "smirk", "brows@": "angry"}),
              rise(DOST, 800, 0.3, {"eyes@": "side", "mouth@": "smirk", "brows@": "angry"})]
    ripples = [lambda c: ring(c, 540, 1196, t, 1.0)]
    if u > tr: ripples += [lambda c: ring(c, 300, 1196, t + 0.3), lambda c: ring(c, 800, 1196, t + 0.6)]
    river_world(c, t, cam, pal, {"river": river, "ripple": ripples}, glow=None, sun=(820, 330), stars=True, mult=MUL["night"])

def interview(c, t, T0, T1, part):
    """L6 (part 0): Raju honestly tells old salary.  L7 (part 1): HR stamps the same number. Raju deflates."""
    u = t - T0
    cam = Cam(z=keys(u, [(0, 1.12), (T1 - T0, 1.2)]), fx=540, fy=1150)
    cam_push(c, cam, 0.5); draw_sprite(c, office, 0, 0); c.restore()
    cam_push(c, cam, 1.0)
    if part == 0:
        ts = cap_t(6, 3) - T0  # 'apni purani salary'
        rp = {"eyes@": "shut" if blink(t) else "open", "mouth@": "open" if (int(t * 7) % 2 and u < T1 - T0 - 0.3) else "smile", "brows@": "up",
              "armF_up": keys(u, [(0, 0), (ts - 0.2, 0), (ts + 0.2, -55)], back_out), "armF_lo": keys(u, [(0, 0), (ts + 0.2, -60)]),
              "prop@": "paper" if u > ts else None, "head": 4 + wob(t, 0.5, 2)}
        hp = {"eyes@": "side", "mouth@": "neutral", "brows@": "up" if u > ts + 0.3 else "neutral", "head": -4}
        if u > ts + 0.6: hp["mouth@"] = "smirk"
    else:
        tk = cap_t(7, 2) - T0  # 'rakh liya' -> stamp
        rp = {"eyes@": "sad" if u > tk + 0.2 else "wide", "mouth@": "sad" if u > tk + 0.2 else "open",
              "brows@": "sad" if u > tk + 0.2 else "up", "head": keys(u, [(0, 4), (tk + 0.2, 4), (tk + 0.6, 12)])}
        sm = keys(u, [(0, 0), (tk - 0.35, -70), (tk, 10), (tk + 0.3, -40)])
        hp = {"eyes@": "smug", "mouth@": "grin" if u > tk else "smirk", "brows@": "angry", "prop@": "stamp",
              "armF_up": sm, "armF_lo": keys(u, [(0, -20), (tk - 0.35, -60), (tk, -10)]), "head": -4}
    RAJU.draw(c, 250, 1500, s=0.95, pose=rp, origin=(200, 905))
    HR.draw(c, 820, 1500, s=0.95, pose=hp, origin=(200, 905), flip=True)
    draw_sprite(c, desk, 0, 60)
    if part == 0:
        ts = cap_t(6, 3) - T0
        if u > ts:
            k = back_out(clamp((u - ts) / 0.35))
            c.save(); c.translate(540, 930); c.rotate(-4); c.scale(k * 1.25, k * 1.25)
            draw_sprite(c, P["prop_slip"], -180, -120)
            label_text(c, "PURANI SALARY", 0, -76, 30, (90, 80, 64))
            label_text(c, "₹ 25,000", 0, 10, 92, (30, 90, 60), font="Poppins-ExtraBold.ttf")
            c.restore()
    else:
        tk = cap_t(7, 2) - T0
        c.save(); c.translate(540, 1130); c.rotate(3); c.scale(0.95, 0.95)
        draw_sprite(c, P["prop_offer"], -190, -240)
        label_text(c, "OFFER LETTER", 0, -186, 36, (247, 240, 222))
        label_text(c, "CTC", 0, -110, 40, (90, 80, 64))
        label_text(c, "₹ 25,000", 0, -30, 80, (30, 30, 34), font="Poppins-ExtraBold.ttf")
        if u > tk:
            k = clamp((u - tk) / 0.12)
            s2 = lerp(1.6, 1.0, ease_out(k))
            c.save(); c.translate(0, 40); c.rotate(-12); c.scale(s2, s2)
            draw_sprite(c, P["prop_stampmark"], -150, -70, alpha=k)
            label_text(c, "SAME HI!", 0, 0, 72, (198, 40, 40))
            c.restore()
        c.restore()
    c.restore()

def idea_theft(c, t, T0, T1, part):
    """L8: Raju shares his idea (bulb) with dost.  L9: meeting - boss claps for dost holding the bulb; Raju sad."""
    u = t - T0
    cam = Cam(z=keys(u, [(0, 1.1), (T1 - T0, 1.18)]), fx=540, fy=1150)
    cam_push(c, cam, 0.5); draw_sprite(c, office, 0, 0); c.restore()
    cam_push(c, cam, 1.0)
    if part == 0:
        ti = cap_t(8, 2) - T0  # 'apna idea bataya'
        RAJU.draw(c, 330, 1560, s=1.0, pose={"eyes@": "happy" if u > ti else "open", "mouth@": "open" if int(t * 7) % 2 else "smile",
                                             "brows@": "up", "head": 8, "armF_up": -60 + wob(t, 1.2, 8), "armF_lo": -40}, origin=(200, 905))
        DOST.draw(c, 760, 1560, s=1.0, pose={"eyes@": "side" if u < ti + 0.4 else "smug", "mouth@": "smirk" if u > ti + 0.4 else "neutral",
                                              "brows@": "neutral" if u < ti + 0.4 else "angry", "head": -6}, origin=(200, 905), flip=True)
        # bulb above Raju, then drifts to dost
        k0 = back_out(clamp((u - 0.15) / 0.4))
        drift = ease(clamp((u - ti - 0.2) / 0.9))
        bx = lerp(330, 760, drift); by = 640 - 60 * math.sin(drift * math.pi)
        c.drawCircle(bx, by + 80, 150 * k0, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeRadial((bx, by + 80), 150 * k0 + 1,
                     [skia.Color(255, 240, 150, 150), skia.Color(255, 240, 150, 0)])))
        draw_sprite(c, P["prop_bulb"], bx - 100 * 0.8 * k0, by - 20, s=0.8 * k0)
    else:
        tc = cap_t(9, 0) - T0
        clap = math.sin(t * 22) > 0
        BOSS.draw(c, 560, 1500, s=0.85, pose={"eyes@": "happy", "mouth@": "smile", "armF_up": -55, "armF_lo": -70 if clap else -95,
                                              "armB_up": 55, "armB_lo": 70 if clap else 95, "head": wob(t, 0.8, 3)}, origin=(200, 905))
        DOST.draw(c, 830, 1540, s=0.95, pose={"eyes@": "happy", "mouth@": "grin", "armF_up": -160, "armF_lo": 10, "prop@": "bulb",
                                              "head": -4 + wob(t, 1.0, 3)}, origin=(200, 905), flip=True)
        RAJU.draw(c, 190, 1600, s=0.9, pose={"eyes@": "sad", "mouth@": "sad", "brows@": "sad", "head": 10, "torso": 3}, origin=(200, 905))
        # confetti
        rng = np.random.default_rng(5)
        for i in range(36):
            x0 = rng.uniform(300, 1080); sp = rng.uniform(120, 260)
            y = -80 + ((u * sp + rng.uniform(0, 900)) % 1300)
            col = [(230, 70, 60), (250, 200, 60), (80, 160, 220), (110, 190, 110)][i % 4]
            c.save(); c.translate(x0 + 30 * math.sin(u * 3 + i), y); c.rotate(u * 200 + i * 40)
            c.drawRect(skia.Rect(-10, -5, 10, 5), skia.Paint(AntiAlias=True, Color=skia.Color(*col)))
            c.restore()
        # clap marks
        if clap:
            for a in (-40, 0, 40):
                c.save(); c.translate(560, 990); c.rotate(a)
                c.drawRect(skia.Rect(-4, -120, 4, -86), skia.Paint(AntiAlias=True, Color=skia.Color(60, 50, 40)))
                c.restore()
    c.restore()

def axe_down(c, t, T0, T1):
    """L10: dusk bank. He lays his axe in front of everyone; hands reach out of the edges for it."""
    u = t - T0
    pal = tod_blend("dusk")
    cam = Cam(z=keys(u, [(0, 1.45), (T1 - T0, 1.62)]), fx=470, fy=1300)
    tr = cap_t(10, 2) - T0  # 'par har kisi ke saamne'
    tk = cap_t(10, 3) - T0  # 'apni kulhadi'
    tb = cap_t(10, 5) - T0  # 'wo bholapan hai'
    lay = ease(clamp((u - tk) / 0.5))
    def lk(c):
        pose = {"axe@": "iron" if lay < 0.5 else None, "armF_up": lerp(0, -30, lay), "armF_lo": lerp(0, -60, lay),
                "torso": lerp(0, 8, lay), "head": lerp(4, 12, lay),
                "eyes@": "wide" if u > tb else ("shut" if blink(t) else "open"), "mouth@": "open" if u > tb else "neutral",
                "brows@": "up" if u > tb else "neutral"}
        LK.draw(c, 360, 1450, s=0.9, pose=pose, origin=(200, 905))
        if lay >= 0.5:
            c.save(); c.translate(520, 1430); c.rotate(-80)
            draw_sprite(c, P["prop_axe_iron"], -52, -280, s=0.9); c.restore()
        # hands creep in from the sides once it's on the ground
        if u > tr:
            for i, (x0, ang, dl) in enumerate([(-80, 62, 0.0), (1100, -64, 0.25), (-60, 40, 0.5), (1120, -40, 0.7)]):
                k = ease_out(clamp((u - tr - dl) / 0.9))
                tx = lerp(x0, 560 + (i % 2) * 60 - 30, k * 0.55)
                c.save(); c.translate(tx, 1500 + i * 40); c.rotate(ang + 6 * math.sin(t * 3 + i))
                draw_sprite(c, P["prop_hand"], -80, -360, s=1.0); c.restore()
    river_world(c, t, cam, pal, {"bank": [lk]}, glow=None, mult=MUL["dusk"], sun=(700, 640))

def soch_ke(c, t, T0, T1):
    """L11: close on the lakadhara; he picks the axe back up, hugs it, wise look."""
    u = t - T0
    pal = tod_blend("dusk")
    cam = Cam(z=keys(u, [(0, 2.25), (T1 - T0, 2.4)]), fx=350, fy=1040)
    tp = cap_t(11, 1) - T0  # 'par soch ke bolo'
    def lk(c):
        pose = {"axe@": "iron", "armF_up": keys(u, [(0, -10), (0.4, 25)], back_out), "armF_lo": keys(u, [(0, -10), (0.4, 95)]),
                "axe@iron": keys(u, [(0, 0), (0.4, -150)]),
                "armB_up": 20, "armB_lo": -60,
                "eyes@": "happy" if u > tp + 0.2 else ("side" if u > tp - 0.3 else "open"), "mouth@": "smile" if u > tp else "neutral",
                "brows@": "up" if tp - 0.3 < u < tp + 0.2 else "neutral", "head": keys(u, [(0, 0), (tp, -8), (tp + 0.4, 6)])}
        LK.draw(c, 350, 1450, s=0.9, pose=pose, origin=(200, 905))
    river_world(c, t, cam, pal, {"bank": [lk]}, glow=None, mult=MUL["dusk"], sun=(700, 640))

def ending(c, t, T0, T1):
    """L12: wide empty river at sunset/night, ripple where the Devta was; he walks off."""
    u = t - T0
    D = T1 - T0
    pal = tod_blend("dusk", "night", clamp(u / D))
    cam = Cam(z=keys(u, [(0, 1.2), (D, 1.0)]), fx=540, fy=1000)
    walk = clamp(u / D)
    def lk(c):
        step = math.sin(t * 8)
        LK.draw(c, lerp(380, 120, walk), 1452 - abs(step) * 6, s=0.62, pose={"axe@": "iron", "armF_up": -60, "armF_lo": -90,
                "legs": step * 2, "eyes@": "open", "mouth@": "neutral", "head": -4}, origin=(200, 905), flip=True)
    river_world(c, t, cam, pal, {"ripple": [lambda c: ring(c, 720, 1196, t, 0.8)], "bank": [lk]}, glow=(720, 1190, 200, 40 * (1 - walk)),
                stars=u > D * 0.4, sun=(780, 520 + 120 * walk), mult=MUL["night"] if u > D * 0.5 else MUL["dusk"])

# ---------------------------------------------------------------- edit
def cut_list():
    """(t_start, t_end, fn) ; each shot starts at its line start (hard cuts), last one runs to the end"""
    s = []
    s.append((0.0, L0(2), lambda c, t: shot_hook(c, t, 0.0, L0(2))))
    s.append((L0(2), L0(3), lambda c, t: storybook(c, t, L0(2), L0(3))))
    s.append((L0(3), L0(4), lambda c, t: twist_devta(c, t, L0(3), L0(4))))
    s.append((L0(4), L0(5), lambda c, t: twist_devta(c, t, L0(4), L0(5), line4=True)))
    s.append((L0(5), L0(6), lambda c, t: people_rise(c, t, L0(5), L0(6))))
    s.append((L0(6), L0(7), lambda c, t: interview(c, t, L0(6), L0(7), 0)))
    s.append((L0(7), L0(8), lambda c, t: interview(c, t, L0(7), L0(8), 1)))
    s.append((L0(8), L0(9), lambda c, t: idea_theft(c, t, L0(8), L0(9), 0)))
    s.append((L0(9), L0(10), lambda c, t: idea_theft(c, t, L0(9), L0(10), 1)))
    s.append((L0(10), L0(11), lambda c, t: axe_down(c, t, L0(10), L0(11))))
    s.append((L0(11), L0(12), lambda c, t: soch_ke(c, t, L0(11), L0(12))))
    s.append((L0(12), TL["dur"], lambda c, t: ending(c, t, L0(12), TL["dur"])))
    return s

def render(out, frames=None, preview=False):
    paper = Paper(seed=5)
    surf = new_surface(); c = surf.getCanvas()
    shots = cut_list()
    N = int(TL["dur"] * FPS)
    wr = None if frames else Writer(out)
    t0 = time.time()
    idx = frames if frames else range(N)
    for fi in idx:
        t = fi / FPS
        c.clear(skia.ColorBLACK)
        for (a, b, fn) in shots:
            if a <= t < b or (fn is shots[-1][2] and t >= a):
                fn(c, t); break
        for cp in TL["caps"]:
            if cp["t0"] - 0.02 <= t < cp["t1"]:
                draw_caption(c, cp["words"], set(cp["red"]), cp["t0"] - 0.02, t, y=1560, size=76, seed=hash(cp["t0"]) % 1000)
        paper.apply_gpu(c, fi)
        img = snapshot_bgr(surf)
        if frames:
            cv2.imwrite(os.path.join(VDIR, f"frame_{fi:04d}.png"), img)
        else:
            wr.write(img)
            if fi % 150 == 0: print(f"{fi}/{N} {time.time() - t0:.0f}s", flush=True)
    if wr: wr.close()

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--frames", default=""); ap.add_argument("--out", default=os.path.join(VDIR, "video_noaudio.mp4"))
    a = ap.parse_args()
    fr = [int(x) for x in a.frames.split(",") if x] or None
    render(a.out, fr)
