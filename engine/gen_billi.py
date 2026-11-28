"""Assets for 03_do_billiyan: two cat rigs (billi_orange, billi_grey), monkey rig (bandar, swap coat@lawyer), haveli,
court room. Cats sit in profile facing right, feet at (200,450). Monkey frontal, feet at (250,600)."""
import os
from gen_bg import blob
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")

ORIG = {"billi_orange": "200,450", "billi_grey": "200,450", "bandar": "250,600"}
def write(name, vb, parts):
    o = f' data-origin="{ORIG[name]}"' if name in ORIG else ""
    open(os.path.join(A, name + ".svg"), "w", encoding="utf-8").write(
        f'<svg xmlns="http://www.w3.org/2000/svg"{o} viewBox="{vb}">' + "".join(parts) + "</svg>")

def g(gid, body, parent=None, pivot="0,0", extra=""):
    a = f' data-parent="{parent}"' if parent else ""
    return f'<g id="{gid}" data-pivot="{pivot}"{a}{extra}>{body}</g>'

def cat(name, fur, dark, light, eye="#9bd34a"):
    p = []
    p.append(g("tail", f'<path d="M110,420 Q20,420 30,320 Q40,260 80,250 Q60,300 70,340 Q80,390 130,400 Z" fill="{fur}"/>'
                       f'<path d="M48,300 L74,296 M42,340 L70,344" stroke="{dark}" stroke-width="8"/>', "body", "120,410"))
    p.append(g("body", f'<path d="M110,450 Q90,330 150,250 Q200,200 250,240 Q300,300 290,450 Z" fill="{fur}"/>'
                       f'<path d="M150,300 Q170,296 186,306 M130,350 Q160,344 186,356 M126,400 Q160,394 190,406" stroke="{dark}" stroke-width="9" fill="none" stroke-linecap="round"/>'
                       f'<path d="M230,280 Q262,300 262,370 Q250,420 230,440 Q214,380 230,280 Z" fill="{light}"/>', None, "200,450"))
    p.append(g("legF", f'<path d="M226,330 L258,330 L262,446 L226,446 Z" fill="{fur}"/>'
                       f'<path d="M218,446 Q226,428 248,428 Q272,430 274,448 Z" fill="{light}"/>', "body", "242,336"))
    head = (f'<path d="M180,140 L196,64 L236,118 Z" fill="{fur}"/><path d="M262,118 L300,62 L312,142 Z" fill="{fur}"/>'
            f'<path d="M196,84 L210,120 L226,118 Z M296,84 L286,122 L304,130 Z" fill="#f2a8a0"/>'
            f'<ellipse cx="250" cy="180" rx="86" ry="76" fill="{fur}"/>'
            f'<path d="M210,112 L216,140 M240,104 L242,132 M270,108 L266,136" stroke="{dark}" stroke-width="8" stroke-linecap="round"/>'
            f'<ellipse cx="290" cy="214" rx="46" ry="32" fill="{light}"/>'
            f'<path d="M292,196 L310,196 L301,208 Z" fill="#d9707a"/>'
            '<path d="M300,212 L360,200 M302,218 L364,218 M300,224 L358,236" stroke="#f7f2ea" stroke-width="3"/>')
    p.append(g("head", head, "body", "236,250"))
    eyes = {
        "open": f'<ellipse cx="250" cy="170" rx="18" ry="20" fill="{eye}"/><ellipse cx="256" cy="172" rx="6" ry="15" fill="#141414"/><circle cx="252" cy="164" r="4" fill="#fff"/>',
        "angry": f'<ellipse cx="250" cy="172" rx="18" ry="14" fill="{eye}"/><ellipse cx="256" cy="174" rx="5" ry="11" fill="#141414"/>'
                 f'<path d="M226,150 L278,166 L278,152 L226,140 Z" fill="{fur}"/><path d="M226,148 L278,164" stroke="#141414" stroke-width="6" stroke-linecap="round"/>',
        "wide": f'<circle cx="250" cy="168" r="24" fill="{eye}"/><circle cx="254" cy="168" r="6" fill="#141414"/>',
        "sad": f'<ellipse cx="250" cy="176" rx="17" ry="17" fill="{eye}"/><ellipse cx="252" cy="180" rx="6" ry="12" fill="#141414"/>'
               f'<path d="M228,158 L276,146" stroke="#141414" stroke-width="6" stroke-linecap="round"/>',
        "happy": '<path d="M232,176 Q250,156 270,176" stroke="#141414" stroke-width="7" fill="none" stroke-linecap="round"/>',
        "side": f'<ellipse cx="250" cy="172" rx="18" ry="16" fill="{eye}"/><ellipse cx="240" cy="174" rx="6" ry="12" fill="#141414"/>'
                f'<path d="M230,156 L274,158 L274,150 L230,148 Z" fill="{fur}"/>',
    }
    for k, v in eyes.items():
        ne = ' data-noedge="1"' if k == "happy" else ""
        p.append(g("eyes@" + k, v, "head", "250,170", ne + ' data-noshadow="1"'))
    mouths = {
        "neutral": '<path d="M286,222 Q294,230 302,224" stroke="#3a2a22" stroke-width="4" fill="none" stroke-linecap="round"/>',
        "hiss": '<path d="M272,214 Q300,206 322,218 Q306,252 282,246 Z" fill="#5a1e16"/><path d="M282,218 L286,232 L290,218 Z M306,216 L308,230 L312,216 Z" fill="#fbf7ee"/>',
        "sad": '<path d="M280,232 Q292,222 304,232" stroke="#3a2a22" stroke-width="4" fill="none" stroke-linecap="round"/>',
        "open": '<ellipse cx="294" cy="232" rx="12" ry="10" fill="#5a1e16"/>',
    }
    for k, v in mouths.items():
        p.append(g("mouth@" + k, v, "head", "294,224", ' data-noedge="1" data-noshadow="1"'))
    write(name, "0 0 400 460", p)

def monkey():
    fur, dark, face = "#8a5a36", "#6b4428", "#e8c3a0"
    p = []
    p.append(g("tail", f'<path d="M300,540 Q420,560 430,460 Q436,400 390,390 Q410,430 400,470 Q390,520 300,510 Z" fill="{dark}"/>', "body", "300,530"))
    p.append(g("armB_up", f'<path d="M170,300 Q140,300 132,330 L120,420 L156,426 Z" fill="{fur}"/>', "body", "160,312"))
    p.append(g("armB_lo", f'<path d="M120,414 L156,414 L150,510 L124,510 Z" fill="{fur}"/>'
                          f'<ellipse cx="137" cy="522" rx="22" ry="18" fill="{face}"/>', "armB_up", "138,418"))
    p.append(g("legs", f'<path d="M180,500 Q170,560 150,592 L210,600 Q220,560 230,520 Z" fill="{fur}"/>'
                       f'<path d="M320,500 Q330,560 350,592 L290,600 Q280,560 270,520 Z" fill="{fur}"/>'
                       f'<ellipse cx="174" cy="596" rx="34" ry="12" fill="{face}"/><ellipse cx="326" cy="596" rx="34" ry="12" fill="{face}"/>', "body", "250,520"))
    p.append(g("body", f'<path d="M170,290 Q250,260 330,290 Q360,400 330,530 Q250,560 170,530 Q140,400 170,290 Z" fill="{fur}"/>'
                       f'<path d="M206,340 Q250,320 294,340 Q310,430 290,510 Q250,526 210,510 Q190,430 206,340 Z" fill="{face}"/>', None, "250,540"))
    p.append(g("coat@lawyer", '<path d="M166,292 Q200,276 230,282 L250,420 L270,282 Q300,276 334,292 Q362,400 334,532 Q250,560 166,532 Q138,400 166,292 Z" fill="#1d1f24"/>'
                              '<path d="M236,290 L250,420 L264,290 Z" fill="#f7f4ec"/><path d="M240,300 L246,350 L254,350 L260,300 Z" fill="#fbfbf8"/>'
                              '<path d="M240,300 L236,352 M260,300 L264,352" stroke="#d9d4c8" stroke-width="3"/>', "body", "250,400"))
    head = (f'<circle cx="160" cy="200" r="38" fill="{fur}"/><circle cx="340" cy="200" r="38" fill="{fur}"/>'
            f'<circle cx="160" cy="200" r="20" fill="{face}"/><circle cx="340" cy="200" r="20" fill="{face}"/>'
            f'<ellipse cx="250" cy="180" rx="96" ry="92" fill="{fur}"/>'
            f'<path d="M180,190 Q190,130 250,140 Q310,130 320,190 Q330,250 290,272 Q250,286 210,272 Q170,250 180,190 Z" fill="{face}"/>'
            f'<path d="M226,104 Q250,80 276,104 Q262,98 250,110 Q238,98 226,104 Z" fill="{dark}"/>'
            f'<ellipse cx="240" cy="222" rx="5" ry="4" fill="{dark}"/><ellipse cx="260" cy="222" rx="5" ry="4" fill="{dark}"/>')
    p.append(g("head", head, "body", "250,290", ' transform="translate(250,290) scale(1.1) translate(-250,-290)"'))
    HT = ' transform="translate(250,290) scale(1.1) translate(-250,-290)"'
    eyes = {
        "open": '<circle cx="222" cy="186" r="16" fill="#fbf7ee"/><circle cx="278" cy="186" r="16" fill="#fbf7ee"/><circle cx="225" cy="188" r="8" fill="#141414"/><circle cx="281" cy="188" r="8" fill="#141414"/>',
        "smug": '<circle cx="222" cy="188" r="15" fill="#fbf7ee"/><circle cx="278" cy="188" r="15" fill="#fbf7ee"/><circle cx="228" cy="190" r="7" fill="#141414"/><circle cx="284" cy="190" r="7" fill="#141414"/>'
                '<path d="M204,178 L240,180 L240,170 L204,168 Z M260,180 L296,178 L296,168 L260,170 Z" fill="#e8c3a0"/><path d="M204,179 L240,181 M260,181 L296,179" stroke="#6b4428" stroke-width="5"/>',
        "happy": '<path d="M206,192 Q222,174 238,192 M262,192 Q278,174 294,192" stroke="#141414" stroke-width="6" fill="none" stroke-linecap="round"/>',
        "side": '<circle cx="222" cy="186" r="16" fill="#fbf7ee"/><circle cx="278" cy="186" r="16" fill="#fbf7ee"/><circle cx="214" cy="188" r="8" fill="#141414"/><circle cx="270" cy="188" r="8" fill="#141414"/>',
    }
    for k, v in eyes.items():
        ne = ' data-noedge="1"' if k == "happy" else ""
        p.append(g("eyes@" + k, v, "head", "250,186", HT + ne + ' data-noshadow="1"'))
    mouths = {
        "grin": '<path d="M218,244 Q250,276 282,244 Z" fill="#5a1e16"/><path d="M222,246 L278,246 L274,254 L226,254 Z" fill="#fbf7ee"/>',
        "chew": '<ellipse cx="250" cy="252" rx="22" ry="14" fill="#5a1e16"/><path d="M236,246 Q250,240 264,246" stroke="#d8b46a" stroke-width="8"/>',
        "closed": '<path d="M228,250 Q250,262 272,250" stroke="#3a2a22" stroke-width="5" fill="none" stroke-linecap="round"/>',
    }
    for k, v in mouths.items():
        p.append(g("mouth@" + k, v, "head", "250,250", HT + ' data-noedge="1" data-noshadow="1"'))
    p.append(g("armF_up", f'<path d="M330,300 Q360,300 368,330 L380,420 L344,426 Z" fill="{fur}"/>', "body", "340,312"))
    p.append(g("armF_lo", f'<path d="M344,414 L380,414 L376,510 L350,510 Z" fill="{fur}"/>'
                          f'<ellipse cx="363" cy="522" rx="22" ry="18" fill="{face}"/>', "armF_up", "362,418"))
    write("bandar", "0 0 500 620", p)

def haveli():
    b = ('<rect x="40" y="260" width="720" height="560" fill="#e9c27a"/>'
         '<path d="M10,270 L400,60 L790,270 Z" fill="#b0563a"/><path d="M10,270 L790,270 L790,300 L10,300 Z" fill="#8a3f2a"/>'
         '<rect x="320" y="560" width="160" height="260" fill="#7a4a2e"/><circle cx="460" cy="690" r="8" fill="#e0b050"/>'
         '<path d="M320,560 Q400,500 480,560 Z" fill="#c97a3a"/>'
         '<rect x="100" y="360" width="140" height="150" fill="#5f7b8a"/><rect x="560" y="360" width="140" height="150" fill="#5f7b8a"/>'
         '<path d="M100,360 Q170,320 240,360 Z M560,360 Q630,320 700,360 Z" fill="#c97a3a"/>'
         '<path d="M170,360 L170,510 M630,360 L630,510" stroke="#e9c27a" stroke-width="8"/>'
         '<rect x="80" y="520" width="180" height="16" fill="#8a3f2a"/><rect x="540" y="520" width="180" height="16" fill="#8a3f2a"/>'
         '<rect x="40" y="800" width="720" height="30" fill="#a8743e"/>'
         '<circle cx="400" cy="190" r="34" fill="#f4efe4"/><path d="M400,170 L400,190 L414,198" stroke="#7a4a2e" stroke-width="5" fill="none"/>')
    open(os.path.join(A, "haveli.svg"), "w", encoding="utf-8").write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 840">{b}</svg>')

def court():
    b = ('<rect x="0" y="0" width="1080" height="1920" fill="#d9b98a"/>'
         '<rect x="0" y="0" width="1080" height="420" fill="#c9a676"/>'
         + "".join(f'<rect x="{x}" y="0" width="40" height="1180" fill="#bf9a68"/>' for x in range(60, 1080, 200)) +
         '<rect x="0" y="1180" width="1080" height="740" fill="#8a5a36"/>'
         '<rect x="140" y="760" width="800" height="420" fill="#6b4428"/><rect x="120" y="740" width="840" height="40" fill="#8a5a36"/>'
         '<rect x="440" y="300" width="200" height="200" rx="100" fill="#f4efe4"/><circle cx="540" cy="400" r="70" fill="none" stroke="#b9801c" stroke-width="10"/>'
         + "".join(f'<path d="M540,400 L{540 + 66 * __import__("math").cos(k * 0.2618):.0f},{400 + 66 * __import__("math").sin(k * 0.2618):.0f}" stroke="#b9801c" stroke-width="4"/>' for k in range(24)) +
         '<rect x="300" y="560" width="480" height="90" fill="#f4efe4"/>')
    open(os.path.join(A, "court_bg.svg"), "w", encoding="utf-8").write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 1920">{b}</svg>')

if __name__ == "__main__":
    cat("billi_orange", "#e2903f", "#b8621d", "#f6dcb8")
    cat("billi_grey", "#8d939c", "#62676f", "#e4e6ea", eye="#f2c94c")
    monkey(); haveli(); court()
    import gen_people
    gen_people.person("bhai_bada", skin="#a86a3c", skin_d="#87522c", shirt="#c0392b", shirt_d="#962d22", pants="#3a3a42",
                      hair="#1d1612", style="short", moustache=True)
    gen_people.person("bhai_chhota", skin="#b47648", skin_d="#935a32", shirt="#2e86c1", shirt_d="#236a99", pants="#3a3a42",
                      hair="#1d1612", style="spiky", moustache=True)
    print("ok")
