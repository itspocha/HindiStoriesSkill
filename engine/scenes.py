"""Reusable scene environments (sky, river, office) drawn per frame with parallax camera."""
import math, numpy as np, skia
from core import *

# time-of-day palettes: (sky top, sky bottom, sun colour, water top, water bottom, tint rgba)
TOD = {
    "day":    ((132, 190, 206), (238, 222, 178), (255, 236, 160), (96, 160, 176), (62, 120, 140), None),
    "golden": ((222, 160, 110), (250, 214, 150), (255, 230, 170), (170, 150, 120), (100, 110, 110), (255, 170, 80, 26)),
    "dusk":   ((86, 82, 130), (226, 150, 120), (255, 205, 150), (90, 96, 130), (52, 60, 92), (90, 60, 140, 40)),
    "night":  ((34, 40, 78), (82, 86, 132), (240, 236, 210), (44, 56, 92), (26, 34, 62), (30, 40, 110, 70)),
}

def mix(a, b, u): return tuple(int(lerp(x, y, u)) for x, y in zip(a, b))

def tod_blend(name_a, name_b=None, u=0.0):
    A = TOD[name_a]
    if not name_b or u <= 0: return A
    B = TOD[name_b]
    out = []
    for x, y in zip(A, B):
        if x is None and y is None: out.append(None)
        else:
            x = x or (0, 0, 0, 0); y = y or (0, 0, 0, 0)
            out.append(mix(x, y, u))
    return tuple(out)

def draw_sky(c, pal, cam, t, sun=(820, 430), sun_r=70, stars=False):
    top, bot = pal[0], pal[1]
    c.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeLinear([(0, 0), (0, 1150)], [skia.Color(*top), skia.Color(*bot)])))
    # sun / moon with soft halo (parallax 0.1)
    sx = sun[0] - cam["x"] * 0.1; sy = sun[1] - cam["y"] * 0.1
    halo = skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeRadial((sx, sy), sun_r * 3.2,
                      [skia.Color(*pal[2], 120), skia.Color(*pal[2], 0)]))
    c.drawCircle(sx, sy, sun_r * 3.2, halo)
    c.drawCircle(sx, sy, sun_r, skia.Paint(AntiAlias=True, Color=skia.Color(*pal[2])))
    if stars:
        rng = np.random.default_rng(2)
        for i in range(60):
            x, y = rng.uniform(0, W), rng.uniform(0, 800)
            a = int(150 + 100 * math.sin(t * 2 + i))
            c.drawCircle(x, y, rng.uniform(1.2, 2.6), skia.Paint(AntiAlias=True, Color=skia.Color(255, 250, 230, max(0, min(255, a)))))
    # paper clouds drifting
    for i, (x0, y0, s) in enumerate([(180, 300, 1.0), (640, 210, 0.8), (980, 380, 0.7)]):
        x = (x0 + t * 8 * s - cam["x"] * 0.15) % (W + 400) - 200
        cloud(c, x, y0 - cam["y"] * 0.15, s, pal)

def cloud(c, x, y, s, pal):
    col = skia.Color(255, 252, 244, 150)
    p = skia.Paint(AntiAlias=True, Color=col)
    for dx, dy, r in [(-60, 10, 38), (-15, -14, 52), (40, 0, 44), (80, 14, 30)]:
        c.drawCircle(x + dx * s, y + dy * s, r * s, p)
    c.drawRect(skia.Rect(x - 90 * s, y + 10 * s, x + 105 * s, y + 44 * s), p)

def draw_water(c, pal, t, y0=990, y1=1260, cam=None, glow=None):
    """river band with animated paper ripples. glow=(x,y,r,alpha) divine light on water"""
    c.drawRect(skia.Rect(-200, y0, W + 200, y1),
               skia.Paint(Shader=skia.GradientShader.MakeLinear([(0, y0), (0, y1)], [skia.Color(*pal[3]), skia.Color(*pal[4])])))
    rng = np.random.default_rng(11)
    lp = skia.Paint(AntiAlias=True, Color=skia.Color(235, 248, 250, 150), StrokeWidth=4, Style=skia.Paint.kStroke_Style,
                    StrokeCap=skia.Paint.kRound_Cap)
    for i in range(26):
        yy = rng.uniform(y0 + 15, y1 - 10)
        L = rng.uniform(40, 120) * (0.6 + (yy - y0) / (y1 - y0))
        sp = rng.uniform(12, 26)
        x = (rng.uniform(0, W + 300) + t * sp) % (W + 300) - 150
        ph = math.sin(t * 1.6 + i)
        lp.setAlpha(int(90 + 70 * ph))
        path = skia.Path(); path.moveTo(x, yy); path.quadTo(x + L / 2, yy - 5 * ph, x + L, yy)
        c.drawPath(path, lp)
    if glow:
        gx, gy, gr, ga = glow
        c.drawCircle(gx, gy, gr, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeRadial((gx, gy), gr,
                     [skia.Color(255, 244, 200, int(ga)), skia.Color(255, 244, 200, 0)])))

def sparkle(c, x, y, r, a=1.0, rot=0.0, col=(255, 248, 210)):
    """4-point paper star"""
    if a <= 0: return
    p = skia.Path()
    for k in range(8):
        ang = math.radians(rot + k * 45)
        rr = r if k % 2 == 0 else r * 0.28
        px, py = x + math.cos(ang) * rr, y + math.sin(ang) * rr
        (p.moveTo if k == 0 else p.lineTo)(px, py)
    p.close()
    c.drawPath(p, skia.Paint(AntiAlias=True, Color=skia.Color(*col, int(255 * clamp(a)))))

def aura(c, x, y, r, a=1.0, t=0.0):
    """divine halo: soft radial + rotating rays"""
    if a <= 0: return
    c.drawCircle(x, y, r * 1.6, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeRadial((x, y), r * 1.6,
                 [skia.Color(255, 240, 190, int(170 * a)), skia.Color(255, 220, 150, int(60 * a)), skia.Color(255, 220, 150, 0)], [0, .5, 1])))
    rp = skia.Paint(AntiAlias=True, Color=skia.Color(255, 246, 214, int(60 * a)))
    for k in range(14):
        ang = math.radians(t * 8 + k * (360 / 14))
        p = skia.Path(); p.moveTo(x, y)
        p.lineTo(x + math.cos(ang - 0.06) * r * 1.5, y + math.sin(ang - 0.06) * r * 1.5)
        p.lineTo(x + math.cos(ang + 0.06) * r * 1.5, y + math.sin(ang + 0.06) * r * 1.5); p.close()
        c.drawPath(p, rp)

def tint(c, rgba):
    if rgba and rgba[3] > 0:
        c.drawPaint(skia.Paint(Color=skia.Color(*rgba), BlendMode=skia.BlendMode.kMultiply if False else skia.BlendMode.kSrcOver))

class Cam:
    """camera: zoom about a focus point + pan. apply(c, depth) where depth 0 = sky (no move), 1 = subject plane."""
    def __init__(self, x=0, y=0, z=1.0, fx=W / 2, fy=H / 2):
        self.x, self.y, self.z, self.fx, self.fy = x, y, z, fx, fy
    def d(self): return {"x": self.x, "y": self.y}
    def push(self, c, depth=1.0):
        c.save()
        z = 1 + (self.z - 1) * depth
        c.translate(W / 2, H / 2); c.scale(z, z); c.translate(-self.fx - self.x * depth, -self.fy - self.y * depth)
        c.translate(self.fx - W / 2, self.fy - H / 2) if False else None
    def pop(self, c): c.restore()

def cam_push(c, cam, depth):
    """zoom around (fx,fy) which stays fixed on screen; pan by (x,y)*depth"""
    c.save()
    z = 1 + (cam.z - 1) * depth
    c.translate(cam.fx, cam.fy); c.scale(z, z); c.translate(-cam.fx - cam.x * depth, -cam.fy - cam.y * depth)
