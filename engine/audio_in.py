"""Indian storytelling sound: tanpura drone + bansuri-style flute (raga phrases) + santoor plucks + story foley.
All synthesised locally (no licences). Two-pass loudnorm to -14 LUFS.
"""
import os, sys, subprocess, numpy as np, soundfile as sf

SR = 44100
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sfx2  # swish, pop, chime, sparkle, thud, click, bonk ...  (SR 44100)

def _t(d): return np.arange(int(d * SR)) / SR

def reverb(x, rt=2.2, wet=0.28, seed=0):
    rng = np.random.default_rng(seed)
    n = int(rt * SR); t = np.arange(n) / SR
    ir = rng.standard_normal(n) * np.exp(-t * 6.9 / rt)
    ir[:int(0.012 * SR)] = 0; ir /= np.sqrt(np.sum(ir ** 2))
    L = len(x) + n - 1; N = 1 << (L - 1).bit_length()
    y = np.fft.irfft(np.fft.rfft(x, N) * np.fft.rfft(ir, N), N)[:len(x)]
    return x * (1 - wet) + y * wet * 0.6

# ---------------------------------------------------------------- instruments
SA = 138.6  # C#3 (male narrator friendly)
# Bhupali (pentatonic: S R G P D) ratios
RAT = {"S": 1, "R": 9 / 8, "G": 5 / 4, "P": 3 / 2, "D": 5 / 3, "S'": 2, "R'": 9 / 4, "G'": 5 / 2, ".D": 5 / 6, ".P": 3 / 4}

def tanpura(dur, seed=1, level=0.12):
    """P S' S' S cycle with jawari-ish bright partial swells"""
    rng = np.random.default_rng(seed)
    n = int(dur * SR); out = np.zeros(n)
    cyc = [SA * 3 / 4, SA * 2, SA * 2, SA]  # Pa(low) Sa Sa Sa(low)
    step = 1.1; ts = 0.0; k = 0
    while ts < dur:
        f = cyc[k % 4]; L = int(min(4.5, dur - ts) * SR); t = np.arange(L) / SR
        s = np.zeros(L)
        for h in range(1, 16):
            # jawari: upper partials bloom then decay
            bloom = (1 - np.exp(-t * (1.5 + h * 0.4))) * np.exp(-t * (0.5 + h * 0.08))
            s += np.sin(2 * np.pi * f * h * t * (1 + rng.uniform(-4e-4, 4e-4)) + rng.uniform(0, 6)) * bloom / (h ** 0.9)
        s *= np.exp(-t * 0.35)
        i0 = int(ts * SR); out[i0:i0 + L] += s[:n - i0]
        ts += step; k += 1
    return out / (np.max(np.abs(out)) + 1e-9) * level

def flute_note(f, d, rng, vib=5.2, breath=0.0):
    t = _t(d)
    vd = np.clip((t - 0.25) / 0.4, 0, 1)
    fm = f * (1 + 0.006 * vd * np.sin(2 * np.pi * vib * t))
    ph = 2 * np.pi * np.cumsum(fm) / SR
    tone = np.sin(ph) + 0.18 * np.sin(2 * ph) + 0.06 * np.sin(3 * ph)
    env = np.minimum(1, t / 0.09) * np.minimum(1, (d - t) / 0.18).clip(0, 1)
    return tone * env

def flute_phrase(notes, beat, rng, glide=0.06):
    """notes: [(swara, beats)] -> audio with small meend glides between notes"""
    out = []
    prev = None
    for sw, b in notes:
        if sw == "-":
            out.append(np.zeros(int(b * beat * SR))); prev = None; continue
        f = SA * 2 * RAT[sw]
        x = flute_note(f, b * beat + 0.12, rng)
        if prev:  # meend: pitch slide in first glide seconds
            g = int(glide * SR)
            x[:g] *= np.linspace(0.6, 1, g)
        out.append(x[:int(b * beat * SR)] if len(out) else x[:int(b * beat * SR)])
        prev = f
    return np.concatenate(out) if out else np.zeros(1)

def santoor(f, rng, d=1.2):
    t = _t(d)
    s = sum(a * np.sin(2 * np.pi * f * m * t + rng.uniform(0, 6)) for m, a in ((1, 1), (2.0, 0.5), (3.01, 0.25), (4.2, 0.1)))
    s2 = sum(a * np.sin(2 * np.pi * f * 1.003 * m * t) for m, a in ((1, 0.6), (2.0, 0.3)))
    return (s + s2) * np.exp(-t * 4.5) * np.minimum(1, t / 0.003)

PHRASES = {
    "warm": [[("G", 1), ("P", 1), ("D", 2), ("P", 1), ("G", 1), ("R", 2)],
             [("S", 1), ("R", 1), ("G", 2), ("R", 1), ("S", 1), (".D", 2)],
             [("G", 1), ("P", 1), ("S'", 3), ("D", 1), ("P", 2)]],
    "mystery": [[("P", 2), ("G", 2), ("R", 4)], [(".D", 2), ("S", 3), ("-", 3)]],
    "modern": None,
    "resolve": [[("S'", 2), ("D", 1), ("P", 1), ("G", 2), ("R", 2)], [("G", 1), ("R", 1), ("S", 6)]],
}

def music(dur, sections, seed=3):
    """sections: [(t0, t1, mood)] mood in warm | mystery | modern | resolve | silence"""
    rng = np.random.default_rng(seed)
    n = int(dur * SR); out = np.zeros(n)
    drone = tanpura(dur, seed)
    dmask = np.zeros(n)
    for t0, t1, mood in sections:
        i0, i1 = int(t0 * SR), int(min(t1, dur) * SR)
        lvl = {"warm": 1.0, "mystery": 0.75, "modern": 0.45, "resolve": 1.0, "silence": 0.0}[mood]
        dmask[i0:i1] = lvl
        beat = {"warm": 0.42, "mystery": 0.55, "modern": 0.3, "resolve": 0.45, "silence": 1}[mood]
        if mood in ("warm", "mystery", "resolve"):
            ts = t0 + 0.3; k = 0
            while ts < t1 - 1.0:
                ph = PHRASES[mood][k % len(PHRASES[mood])]
                x = flute_phrase(ph, beat, rng) * (0.10 if mood != "mystery" else 0.07)
                j = int(ts * SR); L = min(len(x), i1 - j)
                if L > 0:
                    fade = np.minimum(1, (i1 - j - np.arange(L)) / (0.4 * SR))
                    out[j:j + L] += x[:L] * fade
                ts += len(x) / SR + 0.9 * beat * 2; k += 1
        if mood == "modern":
            # light santoor ostinato + soft pulse (city / office)
            pat = ["S", "G", "P", "G", "D", "P", "G", "R"]
            ts = t0 + 0.05; k = 0
            while ts < t1 - 0.2:
                f = SA * 4 * RAT[pat[k % len(pat)]] / 2
                x = santoor(f, rng, 0.9) * 0.045
                j = int(ts * SR); L = min(len(x), n - j); out[j:j + L] += x[:L]
                if k % 4 == 0:  # soft tabla-ish dha
                    tt = _t(0.25); d = np.sin(2 * np.pi * (110 - 50 * tt) * tt) * np.exp(-tt * 16) * 0.10
                    out[j:j + len(d)][:n - j] += d[:n - j]
                ts += beat; k += 1
    k = int(0.6 * SR)
    dm = sfx2._movavg(dmask, k)
    out += drone * dm
    return reverb(out, 2.6, 0.32, seed)

# ---------------------------------------------------------------- foley
def water(dur, rng, g=0.05):
    n = int(dur * SR)
    x = sfx2._bandnoise(rng, dur, 900, 700, 0.9)
    mod = 0.6 + 0.4 * np.sin(2 * np.pi * 0.35 * _t(dur)[:n]) * np.sin(2 * np.pi * 0.13 * _t(dur)[:n] + 1)
    bl = np.zeros(n)
    for i in range(int(dur * 3)):  # little lapping bubbles
        s = sfx2.bubble(rng, 0.25) * 0.5; j = rng.integers(0, max(1, n - len(s))); bl[j:j + len(s)] += s
    return (x * mod * 0.6 + bl * 0.4) * g

def splash(rng, g=0.4):
    d = 0.9; t = _t(d)
    x = sfx2._bandnoise(rng, d, 1800, 500, 0.5)[:len(t)] * np.exp(-t * 9) * 0.5 * np.minimum(1, t / 0.01)
    th = sfx2.thud(rng, 0.6); L = min(len(th), len(x)); x[:L] += 0.4 * th[:L]
    return x * g

def divine(rng, g=0.22):
    """rising harp-like arpeggio + shimmer for the Devta"""
    out = np.zeros(int(2.2 * SR))
    for i, sw in enumerate(["S", "R", "G", "P", "D", "S'", "R'", "G'"]):
        f = SA * 4 * RAT[sw]; t = _t(1.4)
        s = (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(4 * np.pi * f * t)) * np.exp(-t * 3.2)
        j = int(i * 0.07 * SR); out[j:j + len(s)] += s[:len(out) - j]
    return out * g * 0.5

def stamp(rng, g=0.5):
    d = 0.3; t = _t(d)
    return (np.sin(2 * np.pi * (140 - 60 * t) * t) * np.exp(-t * 20) + 0.15 * rng.standard_normal(len(t)) * np.exp(-t * 120)) * g

def clap(rng, g=0.22):
    d = 0.06; t = _t(d)
    body = np.sin(2 * np.pi * rng.uniform(900, 1300) * t) * np.exp(-t * 90)
    snap = rng.standard_normal(len(t)) * np.exp(-t * 160) * 0.5
    return (body + snap) * g

def applause(rng, d=2.2, g=0.18):
    n = int(d * SR); out = np.zeros(n)
    for i in range(int(d * 90)):
        j = rng.integers(0, n - 2000); L = rng.integers(300, 900)
        c = rng.standard_normal(L) * np.exp(-np.arange(L) / (L / 5))
        out[j:j + L] += c * rng.uniform(0.3, 1)
    env = np.minimum(1, _t(d)[:n] / 0.2) * np.minimum(1, (d - _t(d)[:n]) / 0.6)
    hp = out - sfx2._movavg(out, 12)
    return hp * env * g

def sad_pluck(rng, g=0.25):
    out = np.zeros(int(1.6 * SR))
    for i, sw in enumerate(["P", "G", "R", ".D"]):
        x = santoor(SA * 2 * RAT[sw], rng, 1.0); j = int(i * 0.22 * SR); out[j:j + len(x)] += x[:len(out) - j]
    return out * g * 0.35

def paper_slide(rng, g=0.22):
    d = rng.uniform(0.25, 0.4); t = _t(d)
    x = sfx2._bandnoise(rng, d, 1800, 3500, 0.9) * np.sin(np.linspace(0, np.pi, len(t))) ** 1.5
    return x * g

FAM = {"splash": splash, "divine": divine, "stamp": stamp, "clap": clap, "sad": sad_pluck,
       "pop": sfx2.pop, "chime": sfx2.chime, "sparkle": sfx2.sparkle, "thud": sfx2.thud,
       "click": sfx2.click, "bonk": sfx2.bonk}
# Banned (user, Nov 2026 - same rule as the Shorts skill): whoosh / swish / 'weeew' glides, paper slides, risers,
# hissy ambience beds. They read as cheap background noise under a calm Hindi narrator.
BANNED = {"swish", "whoomp", "paper", "wind", "riser", "applause", "water"}

def build(vo_wav, out_wav, dur, music_sections, events, ambience=(), seed=21):
    """events: [(t, family, kw)] ; ambience: [(t0, t1, 'water')]"""
    vo, sr = sf.read(vo_wav)
    if vo.ndim > 1: vo = vo.mean(1)
    if sr != SR:
        idx = np.arange(0, len(vo), sr / SR); vo = np.interp(idx, np.arange(len(vo)), vo)
    n = int(dur * SR); vo = np.pad(vo, (0, max(0, n - len(vo))))[:n]
    mus = music(dur, music_sections, seed)
    # duck music under voice
    env = sfx2._movavg(np.abs(vo), 4410); env = env / (env.max() + 1e-9)
    mus *= 1 - 0.45 * np.clip(env * 3, 0, 1)
    fx = np.zeros(n)
    for fam in [e[1] for e in events] + [a[2] for a in ambience]:
        if fam in BANNED: raise ValueError(f"sound family '{fam}' is banned (whoosh/hiss) - see BANNED in audio_in.py")
    for k, (ts, fam, kw) in enumerate(events):
        rng = np.random.default_rng(seed * 100 + k)
        s = FAM[fam](rng, **kw); j = int(ts * SR); L = min(len(s), n - j)
        if L > 0: fx[j:j + L] += s[:L]
    for t0, t1, kind in ambience:
        rng = np.random.default_rng(seed + int(t0 * 10))
        a = water(t1 - t0, rng); a *= np.minimum(1, np.minimum(np.arange(len(a)), len(a) - np.arange(len(a))) / (0.5 * SR))
        j = int(t0 * SR); L = min(len(a), n - j); fx[j:j + L] += a[:L]
    mix = vo * 1.0 + mus * 0.55 + fx * 0.7
    mix = mix / (np.max(np.abs(mix)) + 1e-9) * 0.9
    tmp = out_wav + ".pre.wav"
    sf.write(tmp, np.stack([mix, mix], 1), SR)
    loudnorm(tmp, out_wav)
    os.remove(tmp)

def loudnorm(src, dst, I=-14, LRA=7, TP=-1.5):
    import json
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", src, "-af", f"loudnorm=I={I}:LRA={LRA}:TP={TP}:print_format=json",
                        "-f", "null", "-"], capture_output=True, text=True)
    j = json.loads(r.stderr[r.stderr.rindex("{"):r.stderr.rindex("}") + 1])
    af = (f"loudnorm=I={I}:LRA={LRA}:TP={TP}:measured_I={j['input_i']}:measured_LRA={j['input_lra']}:"
          f"measured_TP={j['input_tp']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-af", af, "-ar", str(SR), dst], check=True)
