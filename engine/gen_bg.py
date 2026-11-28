"""Procedural cut-paper background layers -> assets/*.svg (seeded, re-runnable)."""
import os, math, random
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")
W, H = 1080, 1920

def svg(name, body, w=W, h=H, defs=""):
    open(os.path.join(A, name + ".svg"), "w", encoding="utf-8").write(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}"><defs>{defs}</defs>{body}</svg>')

def blob(cx, cy, r, n, rnd, jitter=0.25):
    pts = []
    for i in range(n):
        a = i / n * 2 * math.pi
        rr = r * (1 + rnd.uniform(-jitter, jitter))
        pts.append((cx + math.cos(a) * rr, cy + math.sin(a) * rr * 0.85))
    d = f"M{(pts[-1][0]+pts[0][0])/2:.1f},{(pts[-1][1]+pts[0][1])/2:.1f} "
    for i in range(n):
        p, q = pts[i], pts[(i + 1) % n]
        d += f"Q{p[0]:.1f},{p[1]:.1f} {(p[0]+q[0])/2:.1f},{(p[1]+q[1])/2:.1f} "
    return d + "Z"

def tree_clump(cx, base, r, rnd, c1, c2):
    out = ""
    for k in range(5):
        x = cx + rnd.uniform(-r * .8, r * .8); y = base - r * .6 - rnd.uniform(0, r * .9)
        out += f'<path d="{blob(x, y, r * rnd.uniform(.55, .8), 9, rnd)}" fill="{c1}"/>'
    for k in range(3):
        x = cx + rnd.uniform(-r * .6, r * .6); y = base - r * .9 - rnd.uniform(0, r * .6)
        out += f'<path d="{blob(x - r*.12, y - r*.12, r * rnd.uniform(.25, .4), 8, rnd)}" fill="{c2}"/>'
    return out

def river_set():
    rnd = random.Random(4)
    # far: soft hills + tree line (gets depth blur)
    b = '<path d="M0,760 Q200,640 420,700 Q640,760 820,660 Q960,600 1080,650 L1080,1000 L0,1000 Z" fill="#9fb886"/>'
    b += '<path d="M0,830 Q260,760 520,800 Q780,840 1080,770 L1080,1000 L0,1000 Z" fill="#86a56f"/>'
    for i in range(11):
        b += tree_clump(i * 105 + rnd.uniform(-20, 20), 930, rnd.uniform(70, 105), rnd, "#5f8a4e", "#79a45f")
    b += '<rect x="0" y="905" width="1080" height="100" fill="#557d45"/>'
    svg("river_far", b)

    # mid: two big trees framing (left trunk tall, right canopy) like refs
    b = ""
    b += '<path d="M60,1180 L90,520 Q96,470 130,470 Q166,470 168,520 L196,1180 Z" fill="#6b4a2f"/>'
    b += '<path d="M110,600 Q120,800 104,1100 M150,560 Q160,760 170,1000" stroke="#5a3d26" stroke-width="6" fill="none"/>'
    b += '<path d="M150,700 Q230,640 300,660" stroke="#6b4a2f" stroke-width="26" fill="none" stroke-linecap="round"/>'
    rnd2 = random.Random(9)
    for k in range(9):
        x = rnd2.uniform(-60, 300); y = rnd2.uniform(380, 560)
        b += f'<path d="{blob(x, y, rnd2.uniform(110, 160), 10, rnd2)}" fill="#4f7d3f"/>'
    for k in range(6):
        x = rnd2.uniform(-40, 280); y = rnd2.uniform(360, 500)
        b += f'<path d="{blob(x, y, rnd2.uniform(60, 90), 9, rnd2)}" fill="#6a9a50"/>'
    # right side tree
    b += '<path d="M930,1160 L952,640 Q958,600 990,600 Q1020,600 1024,640 L1050,1160 Z" fill="#74512f"/>'
    for k in range(8):
        x = rnd2.uniform(850, 1140); y = rnd2.uniform(470, 640)
        b += f'<path d="{blob(x, y, rnd2.uniform(100, 140), 10, rnd2)}" fill="#557f43"/>'
    for k in range(5):
        x = rnd2.uniform(870, 1100); y = rnd2.uniform(450, 580)
        b += f'<path d="{blob(x, y, rnd2.uniform(50, 80), 9, rnd2)}" fill="#73a257"/>'
    svg("river_mid", b)

    # near bank: grassy bank in front of the river, stones, a chopped log
    b = '<path d="M0,1240 Q180,1200 400,1222 Q640,1246 860,1210 Q980,1192 1080,1206 L1080,1920 L0,1920 Z" fill="#6f9a4c"/>'
    b += '<path d="M0,1250 Q200,1214 400,1234 Q640,1258 860,1222 Q980,1206 1080,1218 L1080,1262 Q860,1270 640,1290 Q380,1300 0,1290 Z" fill="#8a6b45"/>'
    b += '<path d="M0,1500 Q300,1460 600,1490 Q860,1516 1080,1480 L1080,1920 L0,1920 Z" fill="#5f8a40"/>'
    for (x, y, r, c) in [(120, 1262, 34, "#9a9488"), (172, 1272, 22, "#b2ab9d"), (880, 1236, 30, "#9a9488"), (930, 1250, 18, "#b5ae9f")]:
        b += f'<path d="{blob(x, y, r, 8, rnd, .15)}" fill="{c}"/>'
    # log + wood chips
    b += '<rect x="700" y="1352" width="230" height="64" rx="30" fill="#8b5d33"/>'
    b += '<ellipse cx="930" cy="1384" rx="22" ry="32" fill="#d9b27a"/><ellipse cx="930" cy="1384" rx="12" ry="18" fill="none" stroke="#a87d47" stroke-width="3"/>'
    for i in range(6):
        x = 640 + rnd.uniform(0, 260); y = 1420 + rnd.uniform(0, 20)
        b += f'<path d="M{x:.0f},{y:.0f} l14,-4 l4,8 l-14,4 Z" fill="#d9b27a"/>'
    # grass strokes
    for i in range(40):
        x = rnd.uniform(0, 1080); y = rnd.uniform(1300, 1880)
        h = rnd.uniform(14, 30)
        b += f'<path d="M{x:.0f},{y:.0f} l-4,-{h:.0f} l6,{h*.6:.0f} l4,-{h*1.1:.0f} l4,{h*1.1:.0f} Z" fill="#4e7a33"/>'
    svg("river_bank", b)

    # foreground grass tufts (blurred, frames bottom corners)
    b = ""
    for (cx, n) in [(60, 14), (1020, 14), (540, 6)]:
        for i in range(n):
            x = cx + rnd.uniform(-90, 90); hh = rnd.uniform(90, 200)
            b += f'<path d="M{x:.0f},1930 Q{x - 10:.0f},{1930 - hh*.6:.0f} {x + rnd.uniform(-30, 30):.0f},{1930 - hh:.0f} Q{x + 6:.0f},{1930 - hh*.5:.0f} {x + 16:.0f},1930 Z" fill="#3f6a2c"/>'
    svg("river_fg", b)

def office_set():
    # interview / office room, warm wall, window with city, desk
    b = '<rect x="0" y="0" width="1080" height="1920" fill="#d8c4a2"/>'
    b += '<rect x="0" y="1180" width="1080" height="740" fill="#8f6a4a"/>'
    b += '<rect x="0" y="1168" width="1080" height="18" fill="#6e4f35"/>'
    # window
    b += '<rect x="560" y="320" width="440" height="560" fill="#9cc3d6"/>'
    for i, (x, w, h) in enumerate([(580, 80, 300), (670, 60, 380), (740, 90, 260), (840, 70, 420), (920, 70, 330)]):
        b += f'<rect x="{x}" y="{880-h}" width="{w}" height="{h}" fill="#7d9fb4"/>'
        for r in range(int(h / 50)):
            b += f'<rect x="{x+12}" y="{880-h+16+r*50}" width="{w-24}" height="14" fill="#a9c6d6"/>'
    b += '<rect x="560" y="320" width="440" height="560" fill="none" stroke="#f1e8d8" stroke-width="22"/>'
    b += '<rect x="772" y="320" width="16" height="560" fill="#f1e8d8"/>'
    # framed certificate + clock + plant
    b += '<rect x="120" y="420" width="250" height="180" fill="#f4ecdc" stroke="#6e4f35" stroke-width="14"/>'
    b += '<path d="M160,480 L330,480 M160,520 L300,520 M160,555 L280,555" stroke="#b8a78a" stroke-width="8"/>'
    b += '<circle cx="245" cy="250" r="60" fill="#f4ecdc" stroke="#3c3a38" stroke-width="10"/><path d="M245,250 L245,212 M245,250 L272,262" stroke="#3c3a38" stroke-width="7" stroke-linecap="round"/>'
    b += '<rect x="80" y="1030" width="90" height="140" fill="#b2673d"/>'
    rnd = random.Random(3)
    for k in range(7):
        b += f'<path d="{blob(125 + rnd.uniform(-50, 50), 990 + rnd.uniform(-90, 30), 45, 7, rnd)}" fill="#5b8c45"/>'
    svg("office_bg", b)
    # desk (foreground)
    b = '<path d="M60,1330 L1020,1330 L1060,1400 L20,1400 Z" fill="#7a5235"/>'
    b += '<rect x="20" y="1400" width="1040" height="40" fill="#5f3f28"/>'
    b += '<rect x="60" y="1440" width="60" height="420" fill="#5f3f28"/><rect x="960" y="1440" width="60" height="420" fill="#5f3f28"/>'
    svg("office_desk", b)

if __name__ == "__main__":
    os.makedirs(A, exist_ok=True)
    river_set(); office_set(); print("ok")
