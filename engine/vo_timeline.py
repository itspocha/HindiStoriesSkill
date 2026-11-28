"""Join picked TTS takes into one VO and build the caption timeline.
usage: python vo_timeline.py VIDEO_DIR
needs VIDEO_DIR/script.json:
  {"gaps": {"3": 0.45, ...}, "speed": 1.0,
   "lines": [{"hi": "...", "take": 0, "chunks": [["लकड़हारे ने", "LAKADHARE NE", [0]], ...]}, ...]}
writes VIDEO_DIR/vo.wav (44.1k mono) and VIDEO_DIR/timeline.json
  {"dur": .., "lines": [{"t0","t1"}], "caps": [{"t0","t1","words":[..],"red":[..],"line":i}], "words": [...]}
"""
import sys, os, json, subprocess, numpy as np, soundfile as sf

vdir = sys.argv[1]
S = json.load(open(os.path.join(vdir, "script.json"), encoding="utf-8"))
SR = 44100
LEAD = S.get("lead", 0.12)
TAIL = S.get("tail", 1.2)

def load(p):
    a, sr = sf.read(p)
    if a.ndim > 1: a = a.mean(1)
    if sr != SR: a = np.interp(np.arange(0, len(a), sr / SR), np.arange(len(a)), a)
    return a

def trim(a, thr_db=-38):
    win = int(0.02 * SR)
    e = np.sqrt(np.convolve(a ** 2, np.ones(win) / win, "same"))
    thr = np.max(e) * 10 ** (thr_db / 20)
    idx = np.nonzero(e > thr)[0]
    if len(idx) == 0: return a
    i0 = max(0, idx[0] - int(0.03 * SR)); i1 = min(len(a), idx[-1] + int(0.06 * SR))
    return a[i0:i1]

parts, lines = [], []
t = LEAD
parts.append(np.zeros(int(LEAD * SR)))
for i, L in enumerate(S["lines"], 1):
    p = os.path.join(vdir, "vo_takes", f"line_{i:02d}_t{L.get('take', 0)}.wav")
    a = trim(load(p))
    sp = S.get("speed", 1.0) * L.get("speed", 1.0)
    if abs(sp - 1) > 1e-3:   # tempo change without pitch change
        tmp_i, tmp_o = os.path.join(vdir, "_ti.wav"), os.path.join(vdir, "_to.wav")
        sf.write(tmp_i, a, SR)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp_i, "-af", f"atempo={sp}", tmp_o], check=True)
        a = load(tmp_o); os.remove(tmp_i); os.remove(tmp_o)
    a = a / (np.max(np.abs(a)) + 1e-9) * 0.89
    lines.append({"t0": t, "t1": t + len(a) / SR})
    parts.append(a); t += len(a) / SR
    gap = S.get("gaps", {}).get(str(i + 1), S.get("gap", 0.16))
    if i < len(S["lines"]):
        parts.append(np.zeros(int(gap * SR))); t += gap
parts.append(np.zeros(int(TAIL * SR))); t += TAIL
vo = np.concatenate(parts)
sf.write(os.path.join(vdir, "vo.wav"), vo, SR)

# ---- word timing: faster-whisper on the joined VO, fall back to char-proportional
words = []
try:
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import asr
    a16 = np.interp(np.arange(0, len(vo), SR / 16000), np.arange(len(vo)), vo).astype(np.float32)
    words = asr.words(a16, name=S.get("asr_model", "large-v3"))
except Exception as e:
    print("whisper failed:", e)

caps = []
for i, (L, LT) in enumerate(zip(S["lines"], lines)):
    hw = L["hi"].split()
    lw = [w for w in words if LT["t0"] - 0.15 <= (w["s"] + w["e"]) / 2 <= LT["t1"] + 0.15]
    n_chunk_words = [len(c[0].split()) for c in L["chunks"]]
    assert sum(n_chunk_words) == len(hw), f"line {i+1}: chunk words {sum(n_chunk_words)} != {len(hw)}"
    if len(lw) == len(hw):
        starts = [w["s"] for w in lw]; ends = [w["e"] for w in lw]; mode = "asr"
    elif lw:
        # character-level alignment: each script word gets the time span of the whisper words its letters matched
        import difflib, re
        nz = lambda x: re.sub(r"[\s,।.!?\-]", "", x).replace("़", "")
        sc, sw_i, hc, hw_i = [], [], [], []
        for k2, x in enumerate(hw):
            for ch in nz(x): sc.append(ch); sw_i.append(k2)
        for j2, w in enumerate(lw):
            for ch in nz(w["w"]): hc.append(ch); hw_i.append(j2)
        span = {}
        for blk in difflib.SequenceMatcher(None, sc, hc, autojunk=False).get_matching_blocks():
            for q in range(blk.size):
                span.setdefault(sw_i[blk.a + q], set()).add(hw_i[blk.b + q])
        starts, ends = [None] * len(hw), [None] * len(hw)
        for k2, js in span.items():
            starts[k2] = min(lw[j]["s"] for j in js); ends[k2] = max(lw[j]["e"] for j in js)
        # fill unmatched words by interpolation between neighbours / line edges
        known = [k2 for k2 in range(len(hw)) if starts[k2] is not None]
        for k2 in range(len(hw)):
            if starts[k2] is None:
                prev = max([x for x in known if x < k2], default=None); nxt = min([x for x in known if x > k2], default=None)
                t_a = ends[prev] if prev is not None else LT["t0"]; t_b = starts[nxt] if nxt is not None else LT["t1"]
                starts[k2] = ends[k2] = (t_a + t_b) / 2
        for k2 in range(1, len(hw)):  # keep monotonic
            starts[k2] = max(starts[k2], starts[k2 - 1])
        mode = f"char({len(lw)}/{len(hw)})"
    else:
        # proportional to characters inside the line interval
        ln = np.array([len(x) for x in hw], float) + 1.5
        cum = np.concatenate([[0], np.cumsum(ln)]) / ln.sum()
        dur = LT["t1"] - LT["t0"]
        starts = list(LT["t0"] + cum[:-1] * dur); ends = list(LT["t0"] + cum[1:] * dur); mode = f"prop({len(lw)}/{len(hw)})"
    k = 0
    for (hi, roman, red) in L["chunks"]:
        n = len(hi.split())
        caps.append({"t0": round(starts[k], 3), "t1": round(ends[k + n - 1], 3), "words": roman.split(), "red": red, "line": i})
        k += n
    print(f"line {i+1:2d} {LT['t0']:6.2f}-{LT['t1']:6.2f} {mode}")
if caps: caps[0]["t0"] = 0.0
# each caption holds until the next one starts (no blank flashes inside a line)
for a, b in zip(caps, caps[1:]):
    if b["t0"] - a["t1"] < 0.6: a["t1"] = b["t0"]
json.dump({"dur": round(t, 3), "lines": lines, "caps": caps, "words": words},
          open(os.path.join(vdir, "timeline.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("dur", round(t, 2))
