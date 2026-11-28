"""median F0 (Hz) of voiced speech: python f0.py a.wav b.wav ..."""
import sys, numpy as np, soundfile as sf
def f0(path):
    a, sr = sf.read(path)
    if a.ndim > 1: a = a.mean(1)
    a = np.interp(np.arange(0, len(a), sr / 16000), np.arange(len(a)), a); sr = 16000
    n = 640; hop = 160; out = []
    for i in range(0, len(a) - n, hop):
        x = a[i:i + n] * np.hanning(n)
        if np.sqrt(np.mean(x ** 2)) < 0.02 * np.max(np.abs(a)): continue
        r = np.correlate(x, x, "full")[n - 1:]
        lo, hi = int(sr / 300), int(sr / 60)
        k = lo + np.argmax(r[lo:hi])
        if r[k] > 0.45 * r[0]: out.append(sr / k)
    return np.median(out) if out else 0
for p in sys.argv[1:]: print(f"{f0(p):6.1f} Hz  {p.split('/')[-1]}")
