"""Flat prop cutouts -> assets/prop_*.svg"""
import os
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")
GR = '''<defs>
<linearGradient id="gold" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#fff0a8"/><stop offset="0.35" stop-color="#f2c445"/><stop offset="1" stop-color="#b9801c"/></linearGradient>
<linearGradient id="silver" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#ffffff"/><stop offset="0.4" stop-color="#d4d9e0"/><stop offset="1" stop-color="#8e97a3"/></linearGradient>
<linearGradient id="iron" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#8b9096"/><stop offset="1" stop-color="#4d5157"/></linearGradient>
<linearGradient id="wood" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#8a5a2e"/><stop offset="0.5" stop-color="#a8723c"/><stop offset="1" stop-color="#7a4d26"/></linearGradient>
<linearGradient id="mango" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#ffd25a"/><stop offset="0.6" stop-color="#f5a623"/><stop offset="1" stop-color="#e2761b"/></linearGradient>
</defs>'''

def w(name, vb, body):
    open(os.path.join(A, name + ".svg"), "w", encoding="utf-8").write(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}">{GR}{body}</svg>')

def axe(metal, handle, jewel=None):
    edge = {"gold": "#fff6c8", "silver": "#ffffff", "iron": "#b9bec4"}[metal]
    b = (f'<path d="M44,40 L58,40 L60,330 L46,330 Z" fill="url(#{handle})"/>'
         f'<path d="M54,40 L112,20 Q128,62 112,104 L54,88 Z" fill="url(#{metal})"/>'
         f'<path d="M108,24 Q122,62 108,100" stroke="{edge}" stroke-width="5" fill="none"/>')
    if jewel: b += f'<circle cx="74" cy="62" r="7" fill="{jewel}"/>'
    return b

if __name__ == "__main__":
    # axes: grip point ~ (52, 270) ; head top-right
    w("prop_axe_gold", "0 0 140 340", axe("gold", "gold", "#c0392b"))
    w("prop_axe_silver", "0 0 140 340", axe("silver", "silver", "#3a7bd5"))
    w("prop_axe_iron", "0 0 140 340", axe("iron", "wood"))
    # mango (imandari ka phal)
    w("prop_mango", "0 0 300 320",
      '<path d="M150,60 Q250,70 262,180 Q270,290 160,300 Q50,300 44,200 Q40,110 150,60 Z" fill="url(#mango)"/>'
      '<path d="M120,110 Q90,150 96,200" stroke="#ffe9a0" stroke-width="10" fill="none" stroke-linecap="round" opacity="0.8"/>'
      '<path d="M150,62 Q156,30 172,14" stroke="#6b4a2f" stroke-width="9" fill="none" stroke-linecap="round"/>'
      '<path d="M166,30 Q220,0 262,36 Q214,62 166,30 Z" fill="#5b9a45"/><path d="M170,30 Q214,24 254,36" stroke="#3f7a32" stroke-width="3" fill="none"/>')
    # light bulb idea
    w("prop_bulb", "0 0 200 260",
      '<circle cx="100" cy="92" r="78" fill="#ffe680"/><path d="M60,150 Q70,176 72,190 L128,190 Q130,176 140,150 Z" fill="#ffe680"/>'
      '<path d="M76,96 Q100,60 124,96 Q110,120 100,150 Q90,120 76,96 Z" fill="none" stroke="#e09a20" stroke-width="6"/>'
      '<rect x="70" y="190" width="60" height="16" rx="5" fill="#9aa0a8"/><rect x="74" y="208" width="52" height="14" rx="5" fill="#7d838c"/>'
      '<rect x="84" y="224" width="32" height="14" rx="6" fill="#5d636b"/>'
      '<path d="M60,50 Q74,34 96,30" stroke="#fffbe0" stroke-width="10" fill="none" stroke-linecap="round"/>')
    # salary slip (old salary) and offer letter (text drawn in code on top)
    w("prop_slip", "0 0 360 240",
      '<path d="M8,10 L352,4 L356,232 L4,236 Z" fill="#fbf7ee"/><rect x="24" y="24" width="312" height="40" fill="#e8dcc4"/>'
      '<path d="M30,196 L180,196 M30,214 L140,214" stroke="#c9bfae" stroke-width="6"/>')
    w("prop_offer", "0 0 380 480",
      '<path d="M10,8 L372,4 L376,474 L4,476 Z" fill="#fbf7ee"/><rect x="28" y="28" width="320" height="54" fill="#3b4d6b"/>'
      '<path d="M40,330 L330,330 M40,360 L300,360 M40,390 L320,390 M40,420 L250,420" stroke="#c9bfae" stroke-width="7"/>')
    # stamp mark (red)
    w("prop_stampmark", "0 0 300 140",
      '<rect x="10" y="10" width="280" height="120" rx="12" fill="none" stroke="#c62828" stroke-width="12"/>')
    # grabbing hand (reaching up from below), wrist at bottom
    w("prop_hand", "0 0 160 360",
      '<path d="M50,360 L56,200 L104,200 L112,360 Z" fill="#6e7a8a"/>'
      '<path d="M44,210 Q36,150 52,128 L50,70 Q50,56 62,56 Q72,56 72,70 L74,120 L76,44 Q76,30 88,30 Q100,30 100,44 L100,118 '
      'L104,52 Q104,40 116,40 Q128,40 126,54 L122,124 L128,82 Q130,70 140,72 Q150,74 148,88 L140,170 Q132,214 110,220 Z" fill="#a8693f"/>')
    # coins sack (greedy world) and rupee coin
    w("prop_coin", "0 0 120 120",
      '<circle cx="60" cy="60" r="54" fill="url(#gold)"/><circle cx="60" cy="60" r="40" fill="none" stroke="#c9922a" stroke-width="5"/>')
    print("ok")
