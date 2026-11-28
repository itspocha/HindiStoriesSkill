"""Assets for 02_pyaasa_kauwa: wide village panorama (matka | neem tree | pond), matka, buffalo rig, scooter, phone."""
import os, math, random
from gen_bg import blob, tree_clump
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")
WW, HH = 2400, 1920

def svg(name, body, w=WW, h=HH, defs="", origin=None):
    o = f' data-origin="{origin}"' if origin else ""
    open(os.path.join(A, name + ".svg"), "w", encoding="utf-8").write(
        f'<svg xmlns="http://www.w3.org/2000/svg"{o} viewBox="0 0 {w} {h}"><defs>{defs}</defs>{body}</svg>')

def gaon():
    rnd = random.Random(21)
    # far: hazy summer hills + distant huts + palms (depth blurred)
    b = '<path d="M0,820 Q300,700 640,760 Q980,820 1300,720 Q1700,640 2000,720 Q2250,780 2400,730 L2400,1100 L0,1100 Z" fill="#d8b98a"/>'
    b += '<path d="M0,900 Q400,820 800,870 Q1300,930 1700,850 Q2100,800 2400,860 L2400,1100 L0,1100 Z" fill="#c9a774"/>'
    for i in range(7):  # huts
        x = 120 + i * 330 + rnd.uniform(-40, 40); y = 900
        b += f'<rect x="{x:.0f}" y="{y-70}" width="120" height="70" fill="#c48a5a"/>'
        b += f'<path d="M{x-14:.0f},{y-66} L{x+60:.0f},{y-120} L{x+134:.0f},{y-66} Z" fill="#a07a3c"/>'
        b += f'<rect x="{x+46:.0f}" y="{y-44}" width="26" height="44" fill="#6e4a2e"/>'
    for i in range(9):
        b += tree_clump(rnd.uniform(0, 2400), 930, rnd.uniform(50, 80), rnd, "#8a9a5a", "#9fb06a")
    b += '<rect x="0" y="920" width="2400" height="200" fill="#bf9a64"/>'
    svg("gaon_far", b)

    # ground: dry cracked earth on the left, green bank + pond basin on the right
    b = '<path d="M0,1080 Q600,1050 1200,1080 Q1800,1110 2400,1070 L2400,1920 L0,1920 Z" fill="#d6a35c"/>'
    b += '<path d="M0,1300 Q500,1270 1000,1300 Q1300,1320 1500,1290 L1500,1920 L0,1920 Z" fill="#c98f4a"/>'
    for i in range(26):   # cracks
        x = rnd.uniform(40, 1350); y = rnd.uniform(1150, 1880)
        d = f"M{x:.0f},{y:.0f}"
        for k in range(4):
            x += rnd.uniform(-40, 40); y += rnd.uniform(8, 30); d += f" L{x:.0f},{y:.0f}"
        b += f'<path d="{d}" stroke="#a86f36" stroke-width="4" fill="none" stroke-linecap="round"/>'
    for i in range(14):   # dry grass
        x = rnd.uniform(0, 1400); y = rnd.uniform(1120, 1880); h = rnd.uniform(18, 34)
        b += f'<path d="M{x:.0f},{y:.0f} l-5,-{h:.0f} l7,{h*.6:.0f} l4,-{h*1.1:.0f} l4,{h*1.1:.0f} Z" fill="#b38a3c"/>'
    # green side by the pond
    b += '<path d="M1380,1090 Q1800,1060 2400,1080 L2400,1920 L1460,1920 Q1400,1500 1380,1090 Z" fill="#7da152"/>'
    b += '<ellipse cx="1930" cy="1390" rx="470" ry="190" fill="#6b5a3a"/>'   # pond basin rim (water drawn in code)
    svg("gaon_ground", b)

    # mid: big neem tree (the 'ek ped'), stone platform for the matka, reeds + lotus around pond
    b = '<path d="M1180,1240 L1210,560 Q1216,500 1260,500 Q1306,500 1310,560 L1350,1240 Z" fill="#6b4a2f"/>'
    b += '<path d="M1240,620 Q1250,900 1230,1200 M1290,600 Q1300,860 1316,1150" stroke="#5a3d26" stroke-width="7" fill="none"/>'
    b += '<path d="M1280,760 Q1120,700 1020,720" stroke="#6b4a2f" stroke-width="30" fill="none" stroke-linecap="round"/>'
    b += '<path d="M1290,700 Q1420,640 1520,660" stroke="#6b4a2f" stroke-width="26" fill="none" stroke-linecap="round"/>'
    r2 = random.Random(5)
    for k in range(12):
        b += f'<path d="{blob(r2.uniform(980, 1560), r2.uniform(330, 600), r2.uniform(110, 170), 10, r2)}" fill="#4f7d3f"/>'
    for k in range(8):
        b += f'<path d="{blob(r2.uniform(1000, 1520), r2.uniform(300, 520), r2.uniform(60, 95), 9, r2)}" fill="#6a9a50"/>'
    b += '<path d="M1140,1250 Q1270,1230 1400,1250 L1400,1268 Q1270,1250 1140,1268 Z" fill="#5a3d26"/>'
    # stone platform (chabutra) for the matka
    b += '<path d="M300,1300 L760,1300 L780,1380 L280,1380 Z" fill="#b7a890"/><path d="M280,1380 L780,1380 L780,1410 L280,1410 Z" fill="#978a74"/>'
    for x in (340, 440, 540, 640): b += f'<path d="M{x},1300 L{x - 6},1380" stroke="#978a74" stroke-width="4"/>'
    # reeds + lotus at pond edges
    for i in range(18):
        x = 1470 + r2.uniform(0, 140) if i < 9 else 2300 + r2.uniform(0, 100); h = r2.uniform(120, 220)
        b += f'<path d="M{x:.0f},1430 Q{x - 8:.0f},{1430 - h*.6:.0f} {x + r2.uniform(-20, 20):.0f},{1430 - h:.0f} Q{x + 6:.0f},{1430 - h*.5:.0f} {x + 12:.0f},1430 Z" fill="#4f7a33"/>'
        if i % 3 == 0:
            b += f'<ellipse cx="{x:.0f}" cy="{1430 - h:.0f}" rx="8" ry="22" fill="#7a4a2a"/>'
    for (x, y) in [(1680, 1440), (2150, 1470), (1900, 1520)]:
        b += f'<ellipse cx="{x}" cy="{y}" rx="46" ry="14" fill="#3f7a3a"/>'
        b += f'<path d="M{x-16},{y-6} Q{x},{y-50} {x+16},{y-6} Z" fill="#f08aa8"/><path d="M{x-30},{y-4} Q{x-20},{y-34} {x-4},{y-8} Z M{x+30},{y-4} Q{x+20},{y-34} {x+4},{y-8} Z" fill="#f7b3c6"/>'
    svg("gaon_mid", b)

def matka():
    b = ('<path d="M96,60 Q150,46 204,60 L214,92 Q290,140 286,226 Q280,320 150,336 Q20,320 14,226 Q10,140 86,92 Z" fill="#b9603a"/>'
         '<path d="M40,200 Q150,232 262,200 L264,226 Q150,258 36,226 Z" fill="#8f4428"/>'
         '<path d="M60,236 Q150,262 240,236" stroke="#f1d9b5" stroke-width="5" fill="none" stroke-dasharray="14 10"/>'
         '<path d="M70,130 Q100,110 120,130" stroke="#e08a5e" stroke-width="10" fill="none" stroke-linecap="round"/>'
         '<ellipse cx="150" cy="60" rx="62" ry="16" fill="#9a4a2c"/>')
    svg("matka", b, 300, 340)

def buffalo():
    """rig: body (in water) + head (swap eyes) + tail flick. waterline ~ y 330"""
    p = []
    p.append('<g id="body" data-pivot="250,330"><path d="M40,330 Q40,200 180,190 Q330,180 420,230 Q470,270 460,330 Z" fill="#3a3533"/>'
             '<path d="M120,250 Q200,232 300,240" stroke="#55504c" stroke-width="6" fill="none"/></g>')
    p.append('<g id="head" data-pivot="400,250" data-parent="body">'
             '<path d="M380,200 Q330,110 380,70 Q360,120 410,150 Z" fill="#d9cfbf"/><path d="M500,200 Q560,120 520,70 Q530,120 480,150 Z" fill="#d9cfbf"/>'
             '<ellipse cx="440" cy="220" rx="80" ry="70" fill="#423c39"/>'
             '<ellipse cx="456" cy="268" rx="56" ry="36" fill="#6a605a"/><circle cx="440" cy="268" r="7" fill="#2a2523"/><circle cx="474" cy="268" r="7" fill="#2a2523"/>'
             '<ellipse cx="368" cy="188" rx="30" ry="14" fill="#423c39"/><ellipse cx="514" cy="188" rx="30" ry="14" fill="#423c39"/></g>')
    p.append('<g id="eyes@happy" data-pivot="440,210" data-parent="head" data-noedge="1" data-noshadow="1">'
             '<path d="M402,212 Q414,198 428,212 M452,212 Q464,198 478,212" stroke="#f4efe4" stroke-width="6" fill="none" stroke-linecap="round"/></g>')
    p.append('<g id="eyes@open" data-pivot="440,210" data-parent="head" data-noshadow="1">'
             '<circle cx="414" cy="208" r="13" fill="#fbf7ee"/><circle cx="466" cy="208" r="13" fill="#fbf7ee"/>'
             '<circle cx="418" cy="210" r="6" fill="#141414"/><circle cx="470" cy="210" r="6" fill="#141414"/></g>')
    p.append('<g id="eyes@wink" data-pivot="440,210" data-parent="head" data-noshadow="1">'
             '<circle cx="466" cy="208" r="13" fill="#fbf7ee"/><circle cx="470" cy="210" r="6" fill="#141414"/>'
             '<path d="M402,212 Q414,200 428,212" stroke="#f4efe4" stroke-width="6" fill="none" stroke-linecap="round"/></g>')
    svg("bhains", "".join(p), 600, 360, origin="250,330")

def scooter():
    b = ('<circle cx="110" cy="330" r="56" fill="#2b2b2b"/><circle cx="110" cy="330" r="26" fill="#9aa0a8"/>'
         '<circle cx="470" cy="330" r="56" fill="#2b2b2b"/><circle cx="470" cy="330" r="26" fill="#9aa0a8"/>'
         '<path d="M60,300 Q60,200 180,190 L330,190 Q380,190 400,240 L430,300 Z" fill="#3f8fb0"/>'
         '<path d="M400,240 L470,60 L500,64 L440,250 Z" fill="#3f8fb0"/>'
         '<rect x="430" y="40" width="110" height="22" rx="10" fill="#2b2b2b"/>'
         '<circle cx="500" cy="96" r="22" fill="#f6e7a0"/>'
         '<path d="M150,180 Q230,160 320,180 L320,196 L150,196 Z" fill="#5a3a2a"/>'
         '<path d="M420,300 Q470,250 530,300 Z" fill="#3f8fb0"/>'
         '<path d="M90,250 Q150,236 220,250" stroke="#7fc0d8" stroke-width="8" fill="none" stroke-linecap="round"/>'
         '<rect x="200" y="300" width="160" height="16" fill="#2b2b2b"/>'
         '<path d="M70,276 Q40,270 30,290" stroke="#2b2b2b" stroke-width="10" fill="none"/>')
    svg("scooter", b, 580, 400)

def phone():
    b = ('<rect x="10" y="10" width="380" height="760" rx="48" fill="#1c1d22"/>'
         '<rect x="30" y="60" width="340" height="660" rx="14" fill="#7fb0d6"/>'
         '<rect x="150" y="26" width="100" height="14" rx="7" fill="#33353d"/>')
    svg("phone_big", b, 400, 780)

if __name__ == "__main__":
    gaon(); matka(); buffalo(); scooter(); phone(); print("ok")
