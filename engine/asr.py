"""Whisper word timestamps for Hindi narration, transcribed in pause-bounded chunks (<= 12 s).
Whole-file decoding silently drops sentences inside long 30 s windows; chunking fixes it."""
import numpy as np

_M = {}
def model(name="large-v3"):
    if name not in _M:
        from faster_whisper import WhisperModel
        _M[name] = WhisperModel(name, device="cpu", compute_type="int8", cpu_threads=12)
    return _M[name]

def chunks(a16, sr=16000, max_len=12.0, min_sil=0.18):
    win = int(0.02 * sr)
    e = np.sqrt(np.convolve(a16 ** 2, np.ones(win) / win, "same"))
    quiet = e < np.max(e) * 10 ** (-35 / 20)
    # candidate cut points = centres of quiet runs >= min_sil
    cuts, i, n = [], 0, len(a16)
    while i < n:
        if quiet[i]:
            j = i
            while j < n and quiet[j]: j += 1
            if (j - i) / sr >= min_sil: cuts.append((i + j) // 2)
            i = j
        else: i += 1
    start, last = 0, 0
    for c in cuts + [n]:
        if (c - start) / sr > max_len and last > start:
            yield start, last
            start = last
        last = c
    yield start, n

def words(a16, sr=16000, name="large-v3"):
    m = model(name); out = []
    for s0, s1 in chunks(a16, sr):
        seg = a16[s0:s1]
        if len(seg) < sr * 0.3: continue
        segs, _ = m.transcribe(seg, language="hi", word_timestamps=True, beam_size=5, condition_on_previous_text=False)
        for s in segs:
            for w in s.words:
                out.append({"w": w.word.strip(), "s": round(s0 / sr + w.start, 3), "e": round(s0 / sr + w.end, 3)})
    return out
