"""Split ONE full-script narration (e.g. a single ElevenLabs take) into per-line files at the natural pauses.
usage: python split_vo.py VIDEO_DIR FULL_AUDIO
Aligns Whisper words to the script words (difflib on normalised tokens), finds the quietest 30 ms between the last
word of line i and the first word of line i+1, cuts there -> VIDEO_DIR/vo_takes/line_NN_t0.wav (44.1 kHz mono).
Then run vo_timeline.py as usual (it trims each file and re-inserts the gaps from script.json).
"""
import sys, os, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sys, os, re, json, difflib, numpy as np, soundfile as sf, subprocess

vdir, src = sys.argv[1], sys.argv[2]
S = json.load(open(os.path.join(vdir, "script.json"), encoding="utf-8"))
SR = 44100
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", src, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
a = np.frombuffer(raw, np.float32).copy()
norm = lambda s: re.sub(r"[\s,।.!?\-\"'‌‍]", "", s).replace("़", "")

import asr
from types import SimpleNamespace as NS
a16 = np.interp(np.arange(0, len(a), SR / 16000), np.arange(len(a)), a).astype(np.float32)
ww = [NS(word=w["w"], start=w["s"], end=w["e"]) for w in asr.words(a16)]
hyp = [norm(w.word) for w in ww]

sw, line_of = [], []
for i, L in enumerate(S["lines"]):
    for w in L["hi"].split():
        sw.append(norm(w)); line_of.append(i)
# character-level alignment (robust to Whisper's Hindi spelling): script char -> whisper word index
sc, sc_word = [], []
for k, w in enumerate(sw):
    for ch in w: sc.append(ch); sc_word.append(k)
hc, hc_word = [], []
for j, w in enumerate(hyp):
    for ch in w: hc.append(ch); hc_word.append(j)
sm = difflib.SequenceMatcher(None, sc, hc, autojunk=False)
votes = {}
for blk in sm.get_matching_blocks():
    for q in range(blk.size):
        votes.setdefault(sc_word[blk.a + q], []).append(hc_word[blk.b + q])
mp = {k: int(np.median(v)) for k, v in votes.items()}
def first_last(li):
    idx = [mp[k] for k, l in enumerate(line_of) if l == li and k in mp]
    return (min(idx), max(idx)) if idx else None

win = int(0.03 * SR)
env = np.sqrt(np.convolve(a ** 2, np.ones(win) / win, "same"))
cuts = [0]
n = len(S["lines"])
for i in range(n - 1):
    A, B = first_last(i), first_last(i + 1)
    if not A or not B: raise SystemExit(f"cannot align line {i+1}/{i+2} - check the take")
    t_end, t_start = ww[A[1]].end, ww[B[0]].start
    lo, hi = int(min(t_end, t_start) * SR), int(max(t_end, t_start) * SR)
    lo, hi = max(cuts[-1] + 1, lo - int(0.05 * SR)), min(len(a) - 1, hi + int(0.05 * SR))
    c = lo + int(np.argmin(env[lo:hi])) if hi > lo else lo
    cuts.append(c)
    print(f"cut {i+1}|{i+2} at {c/SR:6.2f}s  (gap {t_start - t_end:+.2f}s)")
cuts.append(len(a))
os.makedirs(os.path.join(vdir, "vo_takes"), exist_ok=True)
for i in range(n):
    sf.write(os.path.join(vdir, "vo_takes", f"line_{i+1:02d}_t0.wav"), a[cuts[i]:cuts[i + 1]], SR)
    S["lines"][i]["take"] = 0
json.dump(S, open(os.path.join(vdir, "script.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("matched", len(mp), "of", len(sw), "script words; total", round(len(a) / SR, 2), "s")
