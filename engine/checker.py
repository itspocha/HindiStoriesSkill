"""Validate script.json + storyboard.json before spending ElevenLabs credits or render time."""
import os, json, re
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
A = os.path.join(HERE, "assets")
PROP_TYPES = {"sprite", "roti", "tarazu", "samosa", "money", "money_rain", "ego", "sparkles", "aura", "confetti", "hearts", "sweat",
              "pebble", "pile", "calendar", "meter", "bubble", "arrow", "photo_frame", "sofa", "rect", "text"}
SFX = {"splash", "divine", "stamp", "clap", "sad", "pop", "chime", "sparkle", "thud", "click", "bonk"}

def rig_info(name):
    p = os.path.join(A, name + ".svg")
    if not os.path.exists(p): return None
    root = ET.parse(p).getroot()
    gids = [g.get("id") for g in root if g.tag.endswith("g") and g.get("id")]
    swaps = {}
    for g in gids:
        if "@" in g: b, st = g.split("@", 1); swaps.setdefault(b, set()).add(st)
    return {"parts": {g for g in gids if "@" not in g} | set(gids), "swaps": swaps, "origin": root.get("data-origin")}

def check(vdir):
    errs, warns = [], []
    S = json.load(open(os.path.join(vdir, "script.json"), encoding="utf-8"))
    nwords = 0; ncaps = 0
    for i, L in enumerate(S.get("lines", []), 1):
        hw = L["hi"].split(); nwords += len(hw)
        n = sum(len(c[0].split()) for c in L.get("chunks", []))
        if n != len(hw): errs.append(f"script line {i}: chunk words {n} != line words {len(hw)}")
        if re.search(r"[A-Za-z]", L["hi"]): warns.append(f"script line {i}: Latin letters in the Hindi line - write English words in Devanagari")
        if re.search(r"\d", L["hi"]): warns.append(f"script line {i}: digits in the Hindi line - write numbers as words (the caption can show digits)")
        for c in L.get("chunks", []):
            ncaps += 1
            rw = c[1].split()
            if not 1 <= len(rw) <= 6: warns.append(f"line {i} caption '{c[1]}': {len(rw)} words (keep 1-5)")
            if c[1] != c[1].upper(): warns.append(f"line {i} caption '{c[1]}' is not UPPERCASE")
            if len(c[2]) != 1 or not 0 <= c[2][0] < len(rw): errs.append(f"line {i} caption '{c[1]}': red index {c[2]} must be one valid word index")
    est = nwords / 2.75
    if not S.get("lines"): errs.append("script has no lines")
    if not 120 <= nwords <= 175: warns.append(f"{nwords} words (~{est:.0f}s) - aim for 130-160 words (48-55 s)")
    last = S["lines"][-1]["hi"] if S.get("lines") else ""
    if "फ़ॉलो" not in last and "फॉलो" not in last: warns.append("last line has no 'फ़ॉलो करो' CTA")
    sbp = os.path.join(vdir, "storyboard.json")
    if not os.path.exists(sbp): errs.append("storyboard.json missing"); return errs, warns, f"{nwords} words, {ncaps} captions"
    SB = json.load(open(sbp, encoding="utf-8"))
    import storyboard as SBM
    nlines = len(S["lines"])
    caps_per_line = [len(L["chunks"]) for L in S["lines"]]
    beats = SB.get("beats", [])
    if not beats: errs.append("storyboard has no beats")
    nsfx = 0
    for bi, b in enumerate(beats):
        tag = f"beat {bi} ({b.get('note', b.get('set', ''))})"
        if "at" in b:
            ln, ch = b["at"]
            if not 1 <= ln <= nlines: errs.append(f"{tag}: at line {ln} out of range 1..{nlines}")
            elif not 0 <= ch < caps_per_line[ln - 1]: errs.append(f"{tag}: at chunk {ch} - line {ln} has {caps_per_line[ln - 1]} chunks (0-based)")
        elif "t" not in b: errs.append(f"{tag}: needs 'at': [line, chunk] or 't'")
        if b.get("set", "plain") not in SBM.SETS: errs.append(f"{tag}: unknown set '{b.get('set')}' (have {', '.join(SBM.SETS)})")
        for a in b.get("actors", []):
            info = rig_info(a.get("rig", ""))
            if not info: errs.append(f"{tag}: rig '{a.get('rig')}' not found in engine/assets"); continue
            if not info["origin"] and "origin" not in a: warns.append(f"{tag}: rig '{a['rig']}' has no data-origin - pass 'origin'")
            for k, v in a.get("pose", {}).items():
                if k.endswith("@"):
                    base = k[:-1]
                    if v is not None and v not in info["swaps"].get(base, set()):
                        errs.append(f"{tag}: {a['rig']} has no {k}{v} (has: {', '.join(sorted(info['swaps'].get(base, [])))})")
                elif "." not in k and k not in info["parts"]:
                    errs.append(f"{tag}: {a['rig']} has no part '{k}'")
            h = a.get("hold")
            if h and h.get("type") not in PROP_TYPES: errs.append(f"{tag}: hold type '{h.get('type')}' unknown")
        for p in b.get("props", []) + b.get("screen_props", []):
            if p.get("type") not in PROP_TYPES: errs.append(f"{tag}: prop type '{p.get('type')}' unknown")
            if p.get("type") == "sprite" and not os.path.exists(os.path.join(A, p.get("name", "") + ".svg")):
                errs.append(f"{tag}: sprite '{p.get('name')}' not in engine/assets")
        for s in b.get("sfx", []):
            nsfx += 1
            if s[0] not in SFX: errs.append(f"{tag}: sfx '{s[0]}' unknown (have {', '.join(sorted(SFX))}; whooshes are banned)")
    if nsfx > 8: warns.append(f"{nsfx} sfx - keep it to ~5-8")
    if ncaps and len(beats) < ncaps * 0.6: warns.append(f"{len(beats)} beats for {ncaps} captions - aim for a new beat every ~1.5 s (one per caption chunk)")
    if not SB.get("cta"): warns.append("no 'cta' block - the closing follow/share phone will be missing")
    tlp = os.path.join(vdir, "timeline.json")
    if os.path.exists(tlp):
        TL = json.load(open(tlp, encoding="utf-8"))
        try:
            bt = SBM.beat_times(SB, TL)
            CT = SBM.cta_time(SB, TL)
            for k, (t0, i) in enumerate(bt):
                if CT is not None and k + 1 == len(bt): continue   # the CTA phone covers the last beat
                t1 = bt[k + 1][0] if k + 1 < len(bt) else TL["dur"]
                if t1 - t0 > 3.2: warns.append(f"beat {i} holds {t1 - t0:.1f}s - split it (rule: something new every ~1.5 s)")
        except Exception as e:
            errs.append(f"timeline/storyboard mismatch: {e}")
    return errs, warns, f"{nlines} lines, {nwords} words (~{est:.0f}s), {ncaps} captions, {len(beats)} beats, {nsfx} sfx"
