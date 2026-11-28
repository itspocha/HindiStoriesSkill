"""Parametric modern-Indian cut-paper puppet -> assets/<name>.svg (same part names as lakadhara)."""
import os
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")
HT = ' transform="translate(200,318) scale(1.24) translate(-200,-318)"'

def person(name, skin="#b0703f", skin_d="#94572f", shirt="#7fb0d6", shirt_d="#5f90b6", pants="#3d4656",
           hair="#1d1612", style="short", tie=None, lanyard=False, glasses=False, moustache=False,
           saree=None, beard=False, blazer=None, bindi=False):
    parts = []
    def g(gid, body, parent=None, pivot="0,0", extra=""):
        a = f' data-parent="{parent}"' if parent else ""
        parts.append(f'<g id="{gid}" data-pivot="{pivot}"{a}{extra}>{body}</g>')
    sleeve = blazer or shirt
    # back arm
    g("armB_up", f'<path d="M148,346 Q120,338 108,360 L102,470 L136,474 Z" fill="{sleeve}"/>', "torso", "134,362")
    g("armB_lo", f'<path d="M104,462 L134,462 L128,588 L108,588 Z" fill="{sleeve if blazer else skin}"/>'
                 f'<path d="M100,585 Q104,572 118,572 Q134,574 136,590 Q136,612 118,616 Q100,612 100,585 Z" fill="{skin_d}"/>'
                 '<circle cx="119" cy="469" r="4.5" fill="#c9a45c" stroke="#8a6a2c" stroke-width="1.2"/>', "armB_up", "119,468")
    # legs
    if saree:
        legs = (f'<path d="M126,600 L274,600 L292,880 L108,880 Z" fill="{saree[0]}"/>'
                f'<path d="M108,862 L292,862 L292,880 L108,880 Z" fill="{saree[1]}"/>')
    else:
        legs = (f'<path d="M126,590 L198,590 L194,880 L140,880 Z" fill="{pants}"/>'
                f'<path d="M202,590 L274,590 L260,880 L206,880 Z" fill="{pants}"/>'
                '<path d="M200,600 L200,700" stroke="#00000033" stroke-width="3"/>')
    legs += ('<path d="M128,898 Q130,876 156,874 Q184,874 186,896 Q186,908 164,908 L134,908 Q126,908 128,898 Z" fill="#2b2420"/>'
             '<path d="M214,896 Q216,874 244,874 Q270,876 272,898 Q274,908 266,908 L236,908 Q214,908 214,896 Z" fill="#2b2420"/>')
    g("legs", legs, "torso", "200,600")
    # torso
    t = f'<path d="M180,280 L220,280 L222,345 L178,345 Z" fill="{skin_d}"/>'
    if saree:
        t += (f'<path d="M150,334 Q200,322 250,334 L280,362 L284,610 L116,610 L120,362 Z" fill="{saree[2]}"/>'
              f'<path d="M150,334 L260,340 L286,600 L230,612 Q200,450 150,334 Z" fill="{saree[0]}"/>'
              f'<path d="M156,338 Q210,460 236,610" stroke="{saree[1]}" stroke-width="12" fill="none"/>')
    else:
        t += f'<path d="M150,334 Q200,322 250,334 L280,362 L286,606 Q200,618 114,606 L120,362 Z" fill="{shirt}"/>'
        t += f'<path d="M182,333 L200,362 L218,333 Z" fill="{skin_d}"/>'
        t += f'<path d="M176,334 L200,368 L190,380 L166,342 Z M224,334 L200,368 L210,380 L234,342 Z" fill="{shirt_d}"/>'
        t += '<path d="M200,368 L200,600" stroke="#00000022" stroke-width="3"/>'
        for y in (410, 460, 510, 560): t += f'<circle cx="200" cy="{y}" r="4" fill="#f4efe4"/>'
        if blazer:
            t += (f'<path d="M150,334 L192,372 L196,610 L116,606 L120,362 Z" fill="{blazer}"/>'
                  f'<path d="M250,334 L208,372 L204,610 L284,606 L280,362 Z" fill="{blazer}"/>')
        if tie:
            t += f'<path d="M194,368 L206,368 L212,520 L200,540 L188,520 Z" fill="{tie}"/>'
        t += f'<path d="M114,590 Q200,604 286,590 L286,606 Q200,620 114,606 Z" fill="#2b2420"/>'
    if lanyard:
        t += ('<path d="M172,338 L196,470 M228,338 L204,470" stroke="#d23b2b" stroke-width="6" fill="none"/>'
              '<rect x="180" y="466" width="40" height="54" rx="4" fill="#f7f4ec"/><rect x="186" y="474" width="28" height="18" fill="#7fa6c9"/>')
    g("torso", t, None, "200,600")
    # head
    h = f'<circle cx="136" cy="248" r="15" fill="{skin_d}"/><circle cx="264" cy="248" r="15" fill="{skin_d}"/>'
    if style == "long":
        h = f'<path d="M126,230 Q110,330 140,380 L260,380 Q290,330 274,230 Z" fill="{hair}"/>' + h
    h += f'<ellipse cx="200" cy="246" rx="64" ry="74" fill="{skin}"/>'
    h += f'<path d="M150,290 Q200,330 250,290 Q240,318 200,322 Q160,318 150,290 Z" fill="{skin_d}" opacity="0.7"/>'
    h += f'<path d="M198,236 Q188,262 196,268 Q204,272 212,264" stroke="{skin_d}" stroke-width="3.5" fill="none" stroke-linecap="round"/>'
    h += '<circle cx="160" cy="268" r="9" fill="#d07a5a" opacity="0.45"/><circle cx="240" cy="268" r="9" fill="#d07a5a" opacity="0.45"/>'
    if style in ("short", "spiky"):
        h += f'<path d="M134,236 Q124,160 200,158 Q278,160 266,236 Q262,204 244,196 Q206,214 160,196 Q140,206 134,236 Z" fill="{hair}"/>'
        if style == "spiky":
            h += f'<path d="M150,180 L160,150 L176,172 L190,144 L204,170 L220,146 L232,172 L250,156 L254,186 Z" fill="{hair}"/>'
    elif style in ("long", "bun"):
        h += f'<path d="M134,240 Q124,160 200,160 Q276,160 266,240 Q250,196 200,196 Q150,196 134,240 Z" fill="{hair}"/>'
        h += f'<path d="M200,168 L200,200" stroke="#00000055" stroke-width="3"/>'
        if style == "bun": h += f'<circle cx="200" cy="150" r="28" fill="{hair}"/>'
    elif style == "bald":
        h += f'<path d="M134,250 Q130,214 146,208 L150,250 Z M266,250 Q270,214 254,208 L250,250 Z" fill="{hair}"/>'
    if moustache:
        h += f'<path d="M166,286 Q184,274 200,282 Q216,274 234,286 Q226,292 200,288 Q174,292 166,286 Z" fill="{hair}"/>'
    if beard:
        h += f'<path d="M140,262 Q150,330 200,334 Q250,330 260,262 Q250,300 200,306 Q150,300 140,262 Z" fill="{hair}"/>'
    if bindi:
        h += '<circle cx="200" cy="214" r="5" fill="#c62828"/>'
    g("head", h, "torso", "200,318", HT)
    BR = {"neutral": ("M162,222 Q176,214 190,220", "M210,220 Q224,214 238,222"),
          "sad": ("M162,218 Q176,220 190,212", "M210,212 Q224,220 238,218"),
          "angry": ("M162,214 Q176,218 190,226", "M210,226 Q224,218 238,214"),
          "up": ("M162,210 Q176,200 190,206", "M210,206 Q224,200 238,210")}
    for k, (l, r) in BR.items():
        g("brows@" + k, f'<path d="{l}" stroke="{hair}" stroke-width="6" fill="none" stroke-linecap="round"/>'
                        f'<path d="{r}" stroke="{hair}" stroke-width="6" fill="none" stroke-linecap="round"/>',
          "head", "200,220", HT + ' data-noshadow="1"')
    eyes = {
        "open": '<ellipse cx="176" cy="242" rx="12" ry="10" fill="#fbf7ee"/><ellipse cx="224" cy="242" rx="12" ry="10" fill="#fbf7ee"/>'
                '<circle cx="178" cy="243" r="6.5" fill="#1a1410"/><circle cx="226" cy="243" r="6.5" fill="#1a1410"/>'
                '<circle cx="180" cy="240" r="2" fill="#fff"/><circle cx="228" cy="240" r="2" fill="#fff"/>',
        "shut": '<path d="M164,244 Q176,250 188,244 M212,244 Q224,250 236,244" stroke="#2a1a10" stroke-width="4.5" fill="none" stroke-linecap="round"/>',
        "happy": '<path d="M164,246 Q176,232 188,246 M212,246 Q224,232 236,246" stroke="#2a1a10" stroke-width="5" fill="none" stroke-linecap="round"/>',
        "wide": '<ellipse cx="176" cy="240" rx="14" ry="14" fill="#fbf7ee"/><ellipse cx="224" cy="240" rx="14" ry="14" fill="#fbf7ee"/>'
                '<circle cx="176" cy="241" r="5" fill="#1a1410"/><circle cx="224" cy="241" r="5" fill="#1a1410"/>',
        "side": '<ellipse cx="176" cy="242" rx="12" ry="9" fill="#fbf7ee"/><ellipse cx="224" cy="242" rx="12" ry="9" fill="#fbf7ee"/>'
                '<circle cx="183" cy="243" r="6" fill="#1a1410"/><circle cx="231" cy="243" r="6" fill="#1a1410"/>'
                f'<path d="M163,236 L189,234 M211,234 L237,236" stroke="{skin}" stroke-width="5"/>',
        "sad": '<ellipse cx="176" cy="244" rx="11" ry="9" fill="#fbf7ee"/><ellipse cx="224" cy="244" rx="11" ry="9" fill="#fbf7ee"/>'
               '<circle cx="176" cy="247" r="6" fill="#1a1410"/><circle cx="224" cy="247" r="6" fill="#1a1410"/>',
        "angry": '<ellipse cx="176" cy="244" rx="12" ry="9" fill="#fbf7ee"/><ellipse cx="224" cy="244" rx="12" ry="9" fill="#fbf7ee"/>'
                 '<circle cx="178" cy="245" r="6" fill="#1a1410"/><circle cx="222" cy="245" r="6" fill="#1a1410"/>'
                 f'<path d="M162,236 L190,244 L190,232 L162,228 Z M210,244 L238,236 L238,228 L210,232 Z" fill="{skin}"/>',
        "smug": '<ellipse cx="176" cy="244" rx="12" ry="7" fill="#fbf7ee"/><ellipse cx="224" cy="244" rx="12" ry="7" fill="#fbf7ee"/>'
                '<circle cx="181" cy="245" r="5.5" fill="#1a1410"/><circle cx="229" cy="245" r="5.5" fill="#1a1410"/>'
                f'<path d="M163,238 L189,239 M211,239 L237,238" stroke="{skin}" stroke-width="6"/>',
    }
    for k, v in eyes.items():
        noedge = ' data-noedge="1"' if k in ("shut", "happy") else ""
        g("eyes@" + k, v, "head", "200,240", HT + noedge + ' data-noshadow="1"')
    if glasses:
        g("glasses", '<circle cx="176" cy="242" r="20" fill="none" stroke="#2b2420" stroke-width="5"/>'
                     '<circle cx="224" cy="242" r="20" fill="none" stroke="#2b2420" stroke-width="5"/>'
                     '<path d="M196,240 L204,240" stroke="#2b2420" stroke-width="5"/>', "head", "200,240", HT + ' data-noshadow="1"')
    mouths = {
        "neutral": '<path d="M190,300 Q200,303 210,300" stroke="#3a1a10" stroke-width="3.5" fill="none" stroke-linecap="round"/>',
        "smile": '<path d="M182,296 Q200,316 218,296 Q200,304 182,296 Z" fill="#5a1e16"/><path d="M186,298 Q200,303 214,298 L212,301 Q200,305 188,301 Z" fill="#fbf7ee"/>',
        "open": '<ellipse cx="200" cy="302" rx="11" ry="10" fill="#5a1e16"/>',
        "sad": '<path d="M188,306 Q200,297 212,306" stroke="#3a1a10" stroke-width="3.5" fill="none" stroke-linecap="round"/>',
        "smirk": '<path d="M188,302 Q204,306 216,294" stroke="#3a1a10" stroke-width="4" fill="none" stroke-linecap="round"/>',
        "grin": '<path d="M178,294 Q200,322 222,294 Z" fill="#5a1e16"/><path d="M182,296 L218,296 L214,302 L186,302 Z" fill="#fbf7ee"/>',
    }
    for k, v in mouths.items():
        g("mouth@" + k, v, "head", "200,300", HT + ' data-noedge="1" data-noshadow="1"')
    # front arm + props
    g("armF_up", f'<path d="M252,346 Q280,338 292,360 L298,470 L264,474 Z" fill="{sleeve}"/>'
                 '<circle cx="267" cy="364" r="4.5" fill="#c9a45c" stroke="#8a6a2c" stroke-width="1.2"/>', "torso", "266,362")
    g("armF_lo", f'<path d="M266,462 L296,462 L292,588 L272,588 Z" fill="{sleeve if blazer else skin}"/>'
                 '<circle cx="281" cy="469" r="4.5" fill="#c9a45c" stroke="#8a6a2c" stroke-width="1.2"/>', "armF_up", "281,468")
    props = {
        "bulb": '<circle cx="282" cy="540" r="34" fill="#ffe680"/><path d="M270,572 L294,572 L292,596 L272,596 Z" fill="#9aa0a8"/>'
                '<path d="M272,540 Q282,524 292,540" stroke="#e0a020" stroke-width="4" fill="none"/>',
        "paper": '<path d="M262,500 L330,494 L336,590 L268,596 Z" fill="#fbf7ee"/>'
                 '<path d="M276,516 L320,512 M276,532 L322,528 M276,548 L310,546" stroke="#9aa0a8" stroke-width="4"/>',
        "phone": '<rect x="266" y="540" width="34" height="60" rx="6" fill="#2b2b33"/><rect x="270" y="546" width="26" height="46" fill="#7fb0d6"/>',
        "stamp": '<rect x="262" y="520" width="40" height="30" rx="4" fill="#8a2a2a"/><rect x="276" y="550" width="12" height="30" fill="#6b4a2f"/>',
    }
    for k, v in props.items():
        g("prop@" + k, v, "armF_lo", "282,600")
    g("handF", f'<path d="M264,585 Q268,570 282,570 Q298,572 300,590 Q300,614 282,618 Q264,614 264,585 Z" fill="{skin_d}"/>',
      "armF_lo", "282,600")
    open(os.path.join(A, name + ".svg"), "w", encoding="utf-8").write(
        '<svg xmlns="http://www.w3.org/2000/svg" data-origin="200,905" viewBox="0 0 400 920">' + "".join(parts) + "</svg>")

if __name__ == "__main__":
    # Raju: the modern lakadhara (same face language, office clothes, ID card)
    person("raju", shirt="#f2efe6", shirt_d="#d9d3c4", pants="#4a5060", hair="#1d1612", style="short",
           lanyard=True, moustache=True)
    person("hr", skin="#c98a5c", skin_d="#a86d44", shirt="#f4efe4", shirt_d="#ddd5c6", blazer="#3b4d6b",
           pants="#2e3648", hair="#231a14", style="bun", glasses=True, bindi=True)
    person("dost", skin="#c08050", skin_d="#9c6338", shirt="#e8b23a", shirt_d="#c99525", pants="#3e3a36",
           hair="#2a1d14", style="spiky")
    person("boss", skin="#a86a3c", skin_d="#87522c", shirt="#f4efe4", shirt_d="#ddd5c6", blazer="#2f3440",
           tie="#b8342a", pants="#2a2e38", hair="#8c8c8c", style="bald", glasses=True, moustache=True)
    person("neighbor", skin="#9c5e34", skin_d="#7e4a28", shirt="#7a8a4a", shirt_d="#5f6e38", pants="#e9dfc8",
           hair="#1d1612", style="short", beard=True)
    print("ok")
