"""Generic storyboard renderer: videos/<slug>/storyboard.json + timeline.json -> frames.

A storyboard is a list of BEATS. Each beat starts on a caption chunk ("at": [line, chunk]) or a time ("t": sec) and
lasts until the next beat. A beat = a SET (background, optional camera) + ACTORS (puppet rigs with poses/animations)
+ PROPS (code-drawn or SVG sprites) + LABELS (torn-paper stickers), STAMP, COUNTER. Full schema: rules/STORYBOARD_SPEC.md
"""
import os, sys, json, math, time
import numpy as np, cv2, skia
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from core import *
import scenes as SC

# ---------------------------------------------------------------- lazy asset caches
_R, _L = {}, {}
def rig(name):
    if name not in _R: _R[name] = load_rig(name)
    return _R[name]
def layer(name, **kw):
    key = (name, tuple(sorted(kw.items())))
    if key not in _L: _L[key] = load_layer(name, **kw)
    return _L[key]

ORIGIN = {}  # rig feet/anchor point in svg units
def origin_of(name):
    if name in ORIGIN: return ORIGIN[name]
    import xml.etree.ElementTree as ET
    root = ET.parse(os.path.join(ASSETS, name + ".svg")).getroot()
    o = root.get("data-origin")
    if o: ORIGIN[name] = tuple(float(v) for v in o.split(","))
    else:
        vb = [float(v) for v in root.get("viewBox").split()]
        ORIGIN[name] = (vb[0] + vb[2] / 2, vb[1] + vb[3] - 15)   # bottom centre
    return ORIGIN[name]

COLORS = {"red": (206, 32, 30), "ink": (30, 30, 34), "blue": (40, 110, 170), "green": (30, 120, 60), "white": (255, 255, 255),
          "gold": (190, 130, 20), "brown": (120, 60, 20)}
def col(v, default=(30, 30, 34)):
    if v is None: return default
    if isinstance(v, str): return COLORS.get(v, default)
    return tuple(v[:3])

def P(rgb, a=255): return skia.Paint(AntiAlias=True, Color=skia.Color(*rgb, int(max(0, min(255, a)))))
def STROKE(rgb, w, a=255): return skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=w, Color=skia.Color(*rgb, int(a)), StrokeCap=skia.Paint.kRound_Cap)

def val(v, u, D, fn=ease):
    """value spec -> number at beat time u: 5 | [a, b] (eased over the beat) | [[t,v],[t,v],...] keyframes (seconds)"""
    if isinstance(v, (int, float)): return v
    if isinstance(v, list) and len(v) == 2 and all(isinstance(x, (int, float)) for x in v):
        return lerp(v[0], v[1], fn(clamp(u / max(1e-3, D))))
    if isinstance(v, list) and v and isinstance(v[0], list):
        return keys(u, [(a, b) for a, b in v], fn)
    return v

# ---------------------------------------------------------------- sets
TOD_MUL = {"day": None, "golden": (255, 232, 200), "dusk": (214, 184, 214), "night": (128, 140, 196)}

def cam_apply(c, cam, u, D, depth=1.0):
    cx, cy, z = val(cam.get("cx", 540), u, D), val(cam.get("cy", 960), u, D), val(cam.get("z", 1.0), u, D)
    sh = cam.get("shake", 0)
    if sh: cx += sh * math.sin(u * 50); cy += sh * 0.6 * math.cos(u * 43)
    c.save(); zd = 1 + (z - 1) * depth
    c.translate(540, 960); c.scale(zd, zd); c.translate(-(540 + (cx - 540) * depth), -(960 + (cy - 960) * depth))

def set_village(c, t, u, D, b, draw_world):
    import village as V
    o = b.get("set_opts", {}); cam = b.get("camera", {"cx": 540, "cy": 1150, "z": 2.0})
    tod = val(o.get("tod", 0.0), u, D)
    V.sky(c, tod); V.sun(c, *o.get("sun", (860, 280)), heat=o.get("heat", 1.0))
    cam_apply(c, cam, u, D, 0.4); draw_sprite(c, V.FAR); c.restore()
    cam_apply(c, cam, u, D, 1.0)
    draw_sprite(c, V.GROUND)
    if o.get("pond", True): pond(c, t, draw_world, "pond")
    draw_sprite(c, V.MID)
    if o.get("matka", False): draw_sprite(c, V.MATKA, 380, 960)
    draw_world(c, "world")
    c.restore()
    if tod > 0: c.drawPaint(skia.Paint(Color=skia.Color(255, int(lerp(255, 214, tod)), int(lerp(255, 186, tod))), BlendMode=skia.BlendMode.kMultiply))

POND = (1930, 1390, 440, 160)
def pond(c, t, draw_world, group):
    x, y, rx, ry = POND; r = skia.Rect(x - rx, y - ry, x + rx, y + ry)
    c.drawOval(r, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear([(0, y - ry), (0, y + ry)], [skia.Color(110, 186, 210), skia.Color(58, 130, 168)])))
    c.save(); c.clipRRect(skia.RRect.MakeOval(r), True)
    rng = np.random.default_rng(3)
    for i in range(22):
        yy = rng.uniform(y - ry + 20, y + ry - 10); L = rng.uniform(40, 110); xx = (rng.uniform(x - rx, x + rx) + t * rng.uniform(10, 25)) % (2 * rx) + x - rx
        ph = math.sin(t * 1.7 + i); pth = skia.Path(); pth.moveTo(xx, yy); pth.quadTo(xx + L / 2, yy - 5 * ph, xx + L, yy)
        c.drawPath(pth, STROKE((236, 248, 252), 4, 110 + 70 * ph))
    c.restore()
    draw_world(c, "water")      # actors with "in_water": true
    y0 = 1420; c.save(); c.clipRRect(skia.RRect.MakeOval(r), True)
    p = skia.Path(); p.moveTo(x - rx, y0)
    for xx in range(int(x - rx), int(x + rx) + 40, 40): p.lineTo(xx, y0 + 5 * math.sin(xx * 0.04 + t * 2.4))
    p.lineTo(x + rx, y + ry); p.lineTo(x - rx, y + ry); p.close()
    c.drawPath(p, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear([(0, y0), (0, y + ry)], [skia.Color(96, 170, 200, 235), skia.Color(58, 130, 168)])))
    c.restore()

def set_river(c, t, u, D, b, draw_world):
    o = b.get("set_opts", {}); cam = b.get("camera", {"cx": 540, "cy": 1080, "z": 1.2})
    tod = o.get("tod", "golden"); pal = SC.tod_blend(tod, o.get("tod_to"), val(o.get("tod_mix", 0), u, D))
    camd = {"x": 0, "y": 0}
    SC.draw_sky(c, pal, camd, t, sun=tuple(o.get("sun", (820, 430))), stars=o.get("stars", False))
    cam_apply(c, cam, u, D, 0.25); draw_sprite(c, layer("river_far", edge=3, blur=5)); c.restore()
    cam_apply(c, cam, u, D, 0.6); draw_sprite(c, layer("river_mid", edge=4, blur=1.6)); c.restore()
    cam_apply(c, cam, u, D, 1.0)
    glow = o.get("glow")
    SC.draw_water(c, pal, t, glow=tuple(glow) if glow else None)
    draw_world(c, "water")
    p = skia.Path(); p.moveTo(-200, 1176)
    for x in range(-200, W + 240, 40): p.lineTo(x, 1176 + 6 * math.sin(x * 0.03 + t * 2.2))
    p.lineTo(W + 200, 1262); p.lineTo(-200, 1262); p.close()
    c.drawPath(p, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear([(0, 1176), (0, 1262)], [skia.Color(*pal[3], 235), skia.Color(*pal[4], 255)])))
    draw_sprite(c, layer("river_bank", edge=4, shadow=(0, -4, 10, 0.25)))
    draw_world(c, "world")
    c.restore()
    cam_apply(c, cam, u, D, 1.25); draw_sprite(c, layer("river_fg", edge=0, shadow=None, blur=4), 0, 40); c.restore()
    m = TOD_MUL.get(tod if isinstance(tod, str) else "day")
    if m: c.drawPaint(skia.Paint(Color=skia.Color(*m), BlendMode=skia.BlendMode.kMultiply))

def screen_set(bg_fn):
    """screen-space set: background drawn in screen coords, camera zooms around (cx,cy); actors are screen coords"""
    def f(c, t, u, D, b, draw_world):
        cam = b.get("camera", {})
        cam_apply(c, {"cx": cam.get("cx", 540), "cy": cam.get("cy", 960), "z": cam.get("z", 1.0), "shake": cam.get("shake", 0)}, u, D, 1.0)
        bg_fn(c, t, u, D, b.get("set_opts", {}))
        draw_world(c, "world")
        c.restore()
        tint = b.get("set_opts", {}).get("tint")
        if tint: c.drawPaint(skia.Paint(Color=skia.Color(*tint), BlendMode=skia.BlendMode.kMultiply))
    return f

def bg_plain(c, t, u, D, o):
    c.drawPaint(P(tuple(o.get("color", (240, 214, 160)))))
    if o.get("stripes", True):
        for i in range(10): c.drawRect(skia.Rect(0, i * 200, W, i * 200 + 8), P(tuple(int(x * 0.92) for x in o.get("color", (240, 214, 160)))))
    if "floor" in o: c.drawRect(skia.Rect(0, o["floor"], W, H), P(tuple(o.get("floor_color", (201, 143, 74)))))
def bg_office(c, t, u, D, o):
    draw_sprite(c, layer("office_bg", edge=0, shadow=None, blur=3.5), 0, 0)
    if o.get("floor", True): c.drawRect(skia.Rect(0, 1500, W, H), P((143, 106, 74)))
    if o.get("desk"): draw_sprite(c, layer("office_desk", edge=4), 0, 60)
def bg_street(c, t, u, D, o): draw_sprite(c, layer("street", edge=3, shadow=(0, 4, 10, 0.2), blur=1.2), 0, 0)
def bg_court(c, t, u, D, o):
    draw_sprite(c, layer("court_bg", edge=0, shadow=None, blur=2.5), 0, 0)
    label_text_font(c, o.get("sign", "ADAALAT"), 540, 606, 64, (110, 74, 44))
def bg_rays(c, t, u, D, o):
    c.drawPaint(P(tuple(o.get("color", (240, 214, 160)))))
    for i in range(18):
        a = i / 18 * 6.28 + t * 0.2; p = skia.Path(); p.moveTo(540, 900)
        p.lineTo(540 + math.cos(a) * 1500, 900 + math.sin(a) * 1500); p.lineTo(540 + math.cos(a + 0.12) * 1500, 900 + math.sin(a + 0.12) * 1500); p.close()
        c.drawPath(p, P((255, 236, 190), 160))
def bg_blackboard(c, t, u, D, o):
    import village as V
    V.blackboard(c, t, u, [tuple(x) for x in o.get("lines", [])])
def bg_topdown_pot(c, t, u, D, o):
    lvl = val(o.get("level", 0.5), u, D)
    c.drawPaint(P((201, 143, 74))); cx, cy = 540, 900
    c.drawCircle(cx, cy + 20, 420, P((0, 0, 0), 60)); c.drawCircle(cx, cy, 410, P((185, 96, 58)))
    c.drawCircle(cx, cy, 410, STROKE((250, 248, 242), 8)); c.drawCircle(cx, cy, 330, P((143, 68, 40)))
    c.drawCircle(cx, cy, 300, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeRadial((cx, cy), 300, [skia.Color(40, 24, 16), skia.Color(90, 46, 26)])))
    rw = lerp(70, 290, lvl)
    c.drawCircle(cx, cy, rw, P((96, 172, 210), 215))
    for k in range(3):
        q = ((t * 0.8 + k / 3) % 1); c.drawCircle(cx, cy, rw * q, STROKE((230, 246, 252), 5, 160 * (1 - q)))
def bg_haveli(c, t, u, D, o):
    bg_plain(c, t, u, D, {"color": o.get("color", (240, 214, 160)), "stripes": False})
    draw_sprite(c, layer("haveli", scale=1.5, edge=5, shadow=(6, 10, 14, 0.3)), *o.get("pos", (140, 560)), s=o.get("s", 0.5))
def bg_phone(c, t, u, D, o):
    bg_plain(c, t, u, D, {"color": (214, 196, 162)})
    c.save(); c.translate(540, 960); c.rotate(-6); c.translate(-400, -780)
    draw_sprite(c, layer("phone_big", scale=2.0, edge=6, shadow=(6, 10, 14, 0.35)), 0, 0, s=2.0)
    if o.get("cracks", True):
        for (x0, y0, ang) in [(300, 500, 0.3), (500, 900, 2.4), (420, 700, 4.0)]:
            for k in range(5):
                a = ang + k * 1.25; p = skia.Path(); p.moveTo(x0, y0); x, y = x0, y0
                for j in range(4): x += math.cos(a + j * 0.3) * 60; y += math.sin(a + j * 0.3) * 60; p.lineTo(x, y)
                c.drawPath(p, STROKE((245, 250, 255), 4, 220))
    for i, tp in enumerate(o.get("tapes", [])):
        t0, x, y, rot = tp
        if u < t0: continue
        k = clamp((u - t0) / 0.12); s = lerp(1.5, 1.0, ease_out(k))
        c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s); c.drawRect(skia.Rect(-330, -48, 330, 48), P((236, 222, 178), 225)); c.restore()
    c.restore()

SETS = {"village": set_village, "river": set_river, "plain": screen_set(bg_plain), "office": screen_set(bg_office),
        "room": screen_set(lambda c, t, u, D, o: bg_office(c, t, u, D, {"floor": True})),
        "street": screen_set(bg_street), "court": screen_set(bg_court), "rays": screen_set(bg_rays),
        "blackboard": screen_set(bg_blackboard), "topdown_pot": screen_set(bg_topdown_pot), "haveli": screen_set(bg_haveli),
        "phone": screen_set(bg_phone)}

# ---------------------------------------------------------------- actors
def actor_pose(a, t, u, D):
    p = dict(a.get("pose", {}))
    an = a.get("anim", {})
    ph = a.get("phase", 0.0)
    if an.get("blink", True) and "eyes@" in p and ((t + ph + 1.3) % 2.9) < 0.11:
        parts = rig(a["rig"]).parts
        closed = next((st for st in ("shut", "calm", "happy") if "eyes@" + st in parts), None)
        if closed: p["eyes@"] = closed
    if an.get("breathe", True): p["torso"] = p.get("torso", 0) + math.sin(t * 2.1 + ph) * 1.0; p["body"] = p.get("body", 0) + math.sin(t * 2.1 + ph) * 1.0
    if an.get("head_bob"): p["head"] = p.get("head", 0) + an["head_bob"] * math.sin(t * 2 + ph)
    if an.get("talk"):
        parts = rig(a["rig"]).parts
        talk = next((st for st in ("open", "chew", "hiss") if "mouth@" + st in parts), None)
        if talk and math.sin(t * 14 + ph) > 0: p["mouth@"] = talk
    if an.get("chew"): p["mouth@"] = "chew" if math.sin(t * 16) > 0 else p.get("mouth@", "grin")
    if an.get("pant"): p["beak@"] = "open" if math.sin(t * 18) > 0 else "closed"
    if an.get("flap"):
        a_ = an.get("flap_amp", 50); p["wingF"] = a_ * math.sin(t * 7 * 6.28); p["wingB"] = a_ * 0.9 * math.sin(t * 7 * 6.28 + 0.3)
    if an.get("clap"):
        on = math.sin(t * 22) > 0
        p.update({"armF_up": -55, "armF_lo": -70 if on else -95, "armB_up": 55, "armB_lo": 70 if on else 95})
    if an.get("shake_head"): p["head"] = p.get("head", 0) + 14 * math.sin(t * 16)
    if an.get("tail"): p["tail"] = 10 * math.sin(t * 3 + ph)
    if an.get("kick"):
        k = max(0, math.sin(t * 14)); p["legs"] = -18 * k
    for k, kf in a.get("keys", {}).items():   # per-part keyframes: {"armF_up": [[0,-10],[0.4,-60]]}
        p[k] = keys(u, [(x, y) for x, y in kf], back_out if a.get("keys_back") else ease)
    return p

def actor_xy(a, t, u, D):
    x, y = val(a.get("x", 540), u, D), val(a.get("y", 1500), u, D)
    an = a.get("anim", {}); en = a.get("enter")
    if an.get("bob"): y += an["bob"] * math.sin(t * 5 + a.get("phase", 0))
    if an.get("hop"): y -= abs(math.sin(t * 6)) * an["hop"]
    if an.get("kick"): y -= max(0, math.sin(t * 14)) * 30
    s = a.get("s", 0.8)
    if en == "drop": y = lerp(y - 700, y, ease_out(clamp(u / 0.45)))
    elif en == "rise": y = lerp(y + 900, y, back_out(clamp(u / 0.4)))
    elif en == "slide_left": x = lerp(x + 900, x, ease_out(clamp(u / 0.45)))
    elif en == "slide_right": x = lerp(x - 900, x, ease_out(clamp(u / 0.45)))
    elif en == "pop": s = s * back_out(clamp(u / 0.3))
    return x, y, s

def draw_actor(c, a, t, u, D):
    name = a["rig"]; R = rig(name); pose = actor_pose(a, t, u, D); x, y, s = actor_xy(a, t, u, D)
    org = tuple(a.get("origin", origin_of(name))); flip = a.get("flip", False); rot = val(a.get("rot", 0), u, D)
    clip = a.get("clip_y")
    if clip is not None: c.save(); c.clipRect(skia.Rect(-5000, -5000, 5000, clip))
    R.draw(c, x, y, s=s, pose=pose, origin=org, flip=flip, rot=rot, alpha=a.get("alpha", 1.0))
    h = a.get("hold")
    if h:   # code prop in a hand: rig_attach to the part, level it, optional rod up from the fist
        rig_attach(c, R, h.get("part", "armF_lo"), x, y, s, pose, org, flip, rot)
        c.translate(*h.get("at", (282, 600)))
        lv = 0.0
        p = h.get("part", "armF_lo"); chain = []
        while p: chain.append(p); p = R.parts[p]["parent"]
        lv = -sum(pose.get(q, 0) for q in chain)
        c.rotate(lv * (-1 if flip else 1) if h.get("level", True) else 0)
        if h.get("rod"):
            c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-9, -h["rod"], 9, 0), 6, 6), P((185, 128, 28))); c.translate(0, -h["rod"])
        draw_prop(c, dict(h, x=0, y=0), t, u, D)
        c.restore()
    if clip is not None: c.restore()

# ---------------------------------------------------------------- props
def draw_prop(c, p, t, u, D):
    import village as V
    if u < p.get("from", 0): return
    uu = u - p.get("from", 0)
    ty = p.get("type", p.get("prop"))
    x, y = val(p.get("x", 540), uu, D), val(p.get("y", 960), uu, D)
    s = val(p.get("s", 1.0), uu, D) * (back_out(clamp(uu / 0.3)) if p.get("pop") else 1.0)
    rot = val(p.get("rot", 0), uu, D)
    if "fall" in p: y = lerp(p["fall"][0], p["fall"][1], ease_in(clamp(uu / p.get("fall_dur", 0.45))))
    if ty == "sprite":
        sp = layer(p["name"], scale=2.0, edge=5, shadow=(5, 8, 10, 0.3))
        c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s); draw_sprite(c, sp, 0, 0, alpha=p.get("alpha", 1.0)); c.restore()
    elif ty == "roti": V.roti(c, x, y, p.get("r", 60) * s, frac=val(p.get("frac", 1.0), uu, D), start=p.get("start", 0), rot=rot)
    elif ty == "tarazu":
        L, Rr = p.get("left"), p.get("right")
        mk = lambda spec, side: (lambda c, px, py: V.roti(c, px, py - 10, 60 * math.sqrt(val(spec, uu, D)) * 1.3, frac=0.5, start=180 if side < 0 else 0, rot=0 if side < 0 else 180)) if spec is not None else None
        V.tarazu(c, x, y, s, val(p.get("tilt", 0), uu, D) + p.get("wobble", 0) * math.sin(t * 3), mk(L, -1), mk(Rr, 1))
    elif ty == "samosa": V.samosa(c, x, y, s, rot)
    elif ty == "money": V.money(c, x, y, rot, s)
    elif ty == "money_rain":
        fx, fy = p.get("src", [540, 200]); tx, ty2 = p.get("dst", [540, 1100])
        for i in range(p.get("n", 12)):
            q = (uu * 1.3 + i / p.get("n", 12)) % 1
            V.money(c, lerp(fx + (i % 5 - 2) * 80, tx, q), lerp(fy, ty2, q) - 160 * math.sin(q * math.pi), rot=q * 360 * (1 if i % 2 else -1), s=0.85)
    elif ty == "ego": V.ego_balloon(c, x, y, val(p.get("r", [60, 160]), uu, D, ease_out), t)
    elif ty == "sparkles":
        for i in range(p.get("n", 6)):
            a = t * 2 + i; SC.sparkle(c, x + math.cos(a) * p.get("spread", 140), y + math.sin(a * 1.3) * p.get("spread", 140), 20 + 6 * math.sin(t * 6 + i), 0.9, t * 90)
    elif ty == "aura": SC.aura(c, x, y, p.get("r", 200), clamp(uu / 0.4) * p.get("a", 1.0), t)
    elif ty == "confetti": V.confetti(c, uu, p.get("n", 40))
    elif ty == "hearts":
        for i in range(p.get("n", 5)):
            yy = y - ((uu * 120 + i * 90) % 400); xx = x + 80 * math.sin(i * 2 + t * 2)
            pth = skia.Path(); pth.moveTo(xx, yy + 20); pth.cubicTo(xx - 40, yy - 10, xx - 20, yy - 40, xx, yy - 18); pth.cubicTo(xx + 20, yy - 40, xx + 40, yy - 10, xx, yy + 20)
            c.drawPath(pth, P((226, 80, 100), 230))
    elif ty == "sweat":
        for i in range(3):
            q = (t * 1.6 + i / 3) % 1.0; xx, yy = x + (i - 1) * 40 + q * 30 * (1 if i % 2 else -1), y + q * 90
            pth = skia.Path(); pth.moveTo(xx, yy - 18); pth.quadTo(xx + 12, yy + 4, xx, yy + 10); pth.quadTo(xx - 12, yy + 4, xx, yy - 18)
            c.drawPath(pth, P((140, 200, 240), 230 * (1 - q)))
    elif ty == "pebble":
        c.save(); c.translate(x, y); c.rotate(rot); r = p.get("r", 16) * s
        c.drawOval(skia.Rect(-r * 1.18 - 3, -r * 0.9 - 3, r * 1.18 + 3, r * 0.9 + 3), P((250, 248, 242))); c.drawOval(skia.Rect(-r * 1.18, -r * 0.9, r * 1.18, r * 0.9), P((158, 154, 146)))
        c.restore()
    elif ty == "pile":
        rng = np.random.default_rng(6)
        for i in range(int(val(p.get("n", 60), uu, D))):
            draw_prop(c, {"type": "pebble", "x": x + rng.uniform(-90, 90), "y": y - (i // 10) * 16 - rng.uniform(0, 8), "r": 14, "rot": rng.uniform(0, 180)}, t, u, D)
    elif ty == "calendar":
        items = p.get("items", ["2024", "2025"]); step = p.get("step", 0.25)
        i = min(len(items) - 1, int(uu / step))
        for k in range(max(0, i - 2), i + 1):
            V.calendar_page(c, x + (k - i) * 30, y + (k - i) * 20, p.get("top", "NEXT DATE"), items[k], rot=(k % 3 - 1) * 4, s=s)
    elif ty == "meter":
        fill = val([p.get("from", 0.5), p.get("to", 1.0)], uu, min(D, 0.8), ease_out); w = p.get("w", 700); h = 90; x0 = x - w / 2
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(x0 - 8, y - 8, x0 + w + 8, y + h + 8), 20, 20), P((250, 248, 242)))
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(x0, y, x0 + w, y + h), 14, 14), P((60, 60, 66)))
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(x0, y, x0 + w * min(1, fill), y + h), 14, 14), P(col(p.get("color", "red"))))
        paper_label(c, f"{p.get('label', '')} {int(fill * 100)}%", x, y - 90, 70, col(p.get("color", "red")), rot=-2, seed=30)
    elif ty == "bubble":
        k = back_out(clamp(uu / 0.3)); c.save(); c.translate(x, y); c.scale(k * s, k * s)
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-260, -120, 260, 120), 60, 60), P((250, 248, 242)))
        pth = skia.Path(); pth.moveTo(-60, 110); pth.lineTo(-120, 200); pth.lineTo(20, 115); c.drawPath(pth, P((250, 248, 242)))
        label_text_font(c, p.get("text", "..."), 0, 0, p.get("size", 72), col(p.get("color", "ink")))
        if p.get("cross") is not None and uu > p["cross"]:
            c.drawLine(-230, 90, 230, -90, STROKE((198, 40, 40), 16)); c.drawLine(-230, -90, 230, 90, STROKE((198, 40, 40), 16))
        c.restore()
    elif ty == "arrow":
        pts = [p["src"]] + p.get("via", []) + [p["dst"]]; k = ease_out(clamp(uu / 0.5))
        pth = skia.Path(); pth.moveTo(*pts[0])
        if len(pts) == 4: pth.cubicTo(*pts[1], *pts[2], lerp(pts[0][0], pts[3][0], k), lerp(pts[0][1], pts[3][1], k))
        else: pth.lineTo(lerp(pts[0][0], pts[-1][0], k), lerp(pts[0][1], pts[-1][1], k))
        c.drawPath(pth, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=10, Color=skia.Color(255, 255, 255, 230), PathEffect=skia.DashPathEffect.Make([24, 18], -t * 80)))
    elif ty == "photo_frame":
        V.photo_frame(c, x, y, rig(p["rig"]), p.get("pose", {}), tuple(p.get("origin", origin_of(p["rig"]))), s=p.get("rig_s", 0.4))
    elif ty == "sofa": V.sofa(c, x, y, p.get("w", 820))
    elif ty == "rect":
        c.drawRect(skia.Rect(x, y, x + p.get("w", 100), y + p.get("h", 100)), P(col(p.get("color"), (150, 110, 80))))
    elif ty == "text": label_text_font(c, p.get("text", ""), x, y, p.get("size", 60), col(p.get("color", "ink")), rot=rot)
    else: raise ValueError(f"unknown prop type '{ty}'")

# ---------------------------------------------------------------- overlays
def draw_overlays(c, b, t, u, D):
    for i, L in enumerate(b.get("labels", [])):
        at = L.get("at", 0.0)
        if u < at: continue
        paper_label(c, L["text"], L.get("x", 540), L.get("y", 330), L.get("size", 76), col(L.get("color", "red")), rot=L.get("rot", -3),
                    seed=L.get("seed", sum(map(ord, L["text"])) % 997), scale=back_out(clamp((u - at) / 0.25)) * (1 + (0.05 * math.sin(t * 25) if L.get("pulse") else 0)))
    st = b.get("stamp")
    if st and u >= st.get("at", 0):
        k = clamp((u - st.get("at", 0)) / 0.12); s2 = lerp(1.7, 1.0, ease_out(k)); cc = col(st.get("color", "red"))
        f = skia.Font(typeface(), st.get("size", 96)); w = f.measureText(st["text"]) + 80
        c.save(); c.translate(st.get("x", 540), st.get("y", 820)); c.rotate(st.get("rot", -12)); c.scale(s2, s2)
        r = skia.RRect.MakeRectXY(skia.Rect(-w / 2, -st.get("size", 96) * 0.85, w / 2, st.get("size", 96) * 0.85), 16, 16)
        if st.get("fill"):
            c.drawRRect(r, P(cc, 240 * k)); label_text_font(c, st["text"], 0, 0, st.get("size", 96), (255, 255, 255), alpha=int(255 * k))
        else:
            c.drawRRect(r, STROKE(cc, 14, 255 * k)); label_text_font(c, st["text"], 0, 0, st.get("size", 96), cc, alpha=int(255 * k))
        c.restore()
    ct = b.get("counter")
    if ct:
        n = int(lerp(ct.get("from", 1), ct.get("to", 100), ease_out(clamp(u / ct.get("dur", 0.6)))))
        paper_label(c, f"{ct.get('prefix', '')}{n}{ct.get('suffix', '')}", ct.get("x", 540), ct.get("y", 520), ct.get("size", 180), col(ct.get("color", "red")),
                    rot=ct.get("rot", -3), seed=11, scale=back_out(clamp(u / 0.25)))

# ---------------------------------------------------------------- driver
def load(vdir):
    SB = json.load(open(os.path.join(vdir, "storyboard.json"), encoding="utf-8"))
    TL = json.load(open(os.path.join(vdir, "timeline.json"), encoding="utf-8"))
    return SB, TL

def anchor(TL, at):
    line, chunk = at
    cs = [c for c in TL["caps"] if c["line"] == line - 1]
    if not cs: raise ValueError(f"beat anchor {at}: line {line} has no captions")
    return cs[min(chunk, len(cs) - 1)]["t0"]

def beat_times(SB, TL):
    out = []
    for i, b in enumerate(SB["beats"]):
        t0 = b["t"] if "t" in b else anchor(TL, b["at"])
        out.append((t0, i))
    out.sort()
    if out and out[0][0] > 0: out[0] = (0.0, out[0][1])
    return out

def cta_time(SB, TL):
    cta = SB.get("cta")
    if not cta: return None
    if "t" in cta: return cta["t"]
    return anchor(TL, cta.get("at", [len(TL["lines"]), 1])) + cta.get("delay", 0.75)

def draw_beat(c, b, t, u, D):
    groups = {"world": [], "water": []}
    for a in b.get("actors", []): groups["water" if a.get("in_water") else "world"].append(("a", a))
    for p in b.get("props", []): groups["water" if p.get("in_water") else "world"].append(("p", p))
    def draw_world(c, g):
        for kind, item in sorted(groups[g], key=lambda k: k[1].get("z", 0)):
            if kind == "a": draw_actor(c, item, t, u, D)
            else: draw_prop(c, item, t, u, D)
    SETS[b.get("set", "plain")](c, t, u, D, b, draw_world)
    for p in b.get("screen_props", []): draw_prop(c, p, t, u, D)
    draw_overlays(c, b, t, u, D)

def render(vdir, out=None, frames=None, progress=True):
    from cta import cta_phone
    SB, TL = load(vdir)
    paper = Paper(seed=SB.get("paper_seed", 7))
    surf = new_surface(); c = surf.getCanvas()
    bt = beat_times(SB, TL); N = int(TL["dur"] * FPS)
    CT = cta_time(SB, TL); cta = SB.get("cta", {})
    capcfg = SB.get("caption", {})
    wr = None if frames else Writer(out or os.path.join(vdir, "video_noaudio.mp4"))
    t0w = time.time()
    for fi in (frames or range(N)):
        t = fi / FPS
        c.clear(skia.ColorBLACK)
        k = max(i for i, (bt0, _) in enumerate(bt) if bt0 <= t + 1e-6)
        st = bt[k][0]; en = bt[k + 1][0] if k + 1 < len(bt) else TL["dur"]
        draw_beat(c, SB["beats"][bt[k][1]], t, t - st, en - st)
        if CT is not None and t >= CT:
            img = surf.makeImageSnapshot()
            c.drawPaint(skia.Paint(Color=skia.Color(0, 0, 0, int(110 * clamp((t - CT) / 0.5)))))
            gag = cta.get("gag")
            def screen_gag(cv, scr, uu, gag=gag):
                import village as V
                if gag == "tape":
                    for yy, r in ((0.3, -14), (0.55, 10)):
                        cv.save(); cv.translate(scr.centerX(), scr.top() + scr.height() * yy); cv.rotate(r); cv.drawRect(skia.Rect(-260, -30, 260, 30), P((236, 222, 178), 200)); cv.restore()
                elif gag == "samosa": V.samosa(cv, scr.centerX() + 120, scr.top() + 200, 0.8, 12)
            cta_phone(c, t, CT, img, contact=cta.get("contact", "WO DOST"), screen_gag=screen_gag if gag else None)
        for cp in TL["caps"]:
            if cp["t0"] - 0.02 <= t < cp["t1"] and (CT is None or t < CT + 0.2):
                draw_caption(c, cp["words"], set(cp["red"]), cp["t0"] - 0.02, t, y=capcfg.get("y", 1600), size=capcfg.get("size", 78), seed=int(cp["t0"] * 100) % 997)
        paper.apply_gpu(c, fi)
        img = snapshot_bgr(surf)
        if frames: cv2.imwrite(os.path.join(vdir, f"frame_{fi:04d}.png"), img)
        else:
            wr.write(img)
            if progress and fi % 150 == 0: print(f"  frame {fi}/{N}  {time.time() - t0w:.0f}s", flush=True)
    if wr: wr.close()

def contact_sheet(vdir, out=None, cols=8):
    SB, TL = load(vdir)
    bt = beat_times(SB, TL); D = TL["dur"]
    mids = [int(((a + (bt[i + 1][0] if i + 1 < len(bt) else D)) / 2) * FPS) for i, (a, _) in enumerate(bt)]
    CT = cta_time(SB, TL)
    if CT is not None: mids.append(int(min(D - 0.1, CT + 2.9) * FPS))
    render(vdir, frames=mids)
    ims = []
    for f in mids:
        pth = os.path.join(vdir, f"frame_{f:04d}.png")
        im = cv2.resize(cv2.imread(pth), (216, 384)); os.remove(pth)
        cv2.putText(im, f"{f / FPS:.1f}s", (5, 22), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2); ims.append(im)
    while len(ims) % cols: ims.append(np.zeros_like(ims[0]))
    out = out or os.path.join(vdir, "contact.jpg")
    cv2.imwrite(out, np.vstack([np.hstack(ims[i:i + cols]) for i in range(0, len(ims), cols)]), [cv2.IMWRITE_JPEG_QUALITY, 85])
    return out, len(mids)
