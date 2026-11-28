"""Lunaboo SFX 2.0: no repeated sounds.
Every sound effect is synthesised fresh from a family + a unique random seed. The same family never fires twice in a
row, whooshes are rationed (they were the repetitive 'weeew' the user hated), and risers are gone.
Music changes per section (chords, arpeggio pattern, tempo feel) so the bed never loops identically.
"""
import numpy as np, subprocess, wave

SR = 44100
def _t(d): return np.arange(int(d*SR))/SR
def _env(n, a=.005, r=.1):
    t = np.arange(n)/SR; e = np.minimum(1, t/max(a, 1e-4))*np.exp(-np.maximum(0, t - a)/max(r, 1e-4)); return e
def _bandnoise(rng, d, f0, f1, q=.25):
    """noise whose band centre glides f0 -> f1 (FFT band-pass in short chunks)"""
    n = int(d*SR); out = np.zeros(n); hop = 512; win = np.hanning(hop*2)
    noise = rng.standard_normal(n + hop*2)
    for i in range(0, n, hop):
        k = i/max(1, n - 1); fc = f0*(f1/f0)**k; bw = fc*q
        seg = noise[i:i + hop*2]*win; S = np.fft.rfft(seg); fr = np.fft.rfftfreq(len(seg), 1/SR)
        S *= np.exp(-((fr - fc)/bw)**2); y = np.fft.irfft(S, len(seg))
        out[i:i + hop*2][:max(0, min(hop*2, n - i))] += y[:max(0, min(hop*2, n - i))]
    return out/ (np.max(np.abs(out)) + 1e-9)

NOTES = [523.25, 587.33, 659.25, 783.99, 880.0, 1046.5, 1174.66, 1318.5, 1567.98, 1760.0]   # C major pentatonic-ish

def swish(rng, g=.3):
    d = rng.uniform(.14, .34); up = rng.random() < .5
    f0, f1 = (rng.uniform(700, 1500), rng.uniform(3000, 7000)) if up else (rng.uniform(3000, 7000), rng.uniform(600, 1400))
    x = _bandnoise(rng, d, f0, f1, rng.uniform(.18, .4)); return x*np.sin(np.linspace(0, np.pi, len(x)))**rng.uniform(1, 2.5)*g
def whoomp(rng, g=.45):
    d = rng.uniform(.25, .45); t = _t(d); f = rng.uniform(55, 110)
    x = np.sin(2*np.pi*(f*t - rng.uniform(20, 50)*t*t))*np.exp(-t*rng.uniform(6, 11)) + .25*_bandnoise(rng, d, 300, 120, .5)*np.exp(-t*9)
    return x*g
def pop(rng, g=.35):
    d = rng.uniform(.07, .14); t = _t(d); f = rng.uniform(320, 900); bend = rng.choice([-1, 1])*rng.uniform(.3, .9)
    return np.sin(2*np.pi*f*t*(1 + bend*t/d))*_env(len(t), .002, d/3)*g
def click(rng, g=.25):
    d = .03; t = _t(d); f = rng.uniform(2200, 5200); return (np.sin(2*np.pi*f*t) + .5*rng.standard_normal(len(t)))*np.exp(-t*rng.uniform(160, 260))*g
def bubble(rng, g=.3):
    d = rng.uniform(.18, .3); t = _t(d); f0 = rng.uniform(300, 600)
    return np.sin(2*np.pi*np.cumsum(f0*(1 + 2.2*t/d) + 60*np.sin(2*np.pi*rng.uniform(18, 30)*t))/SR)*_env(len(t), .005, d/2.5)*g
def chime(rng, g=.16, note=None):
    f = note or rng.choice(NOTES); d = rng.uniform(.6, 1.1); t = _t(d)
    x = sum(a*np.sin(2*np.pi*f*m*t + rng.uniform(0, 6)) for m, a in ((1, 1), (2.01, .4), (3.98, .15), (5.43, .06)))
    return x*np.exp(-t*rng.uniform(4, 7))*g
def sparkle(rng, g=.12):
    out = np.zeros(int(.7*SR)); k = rng.integers(3, 7)
    for i in range(k):
        f = rng.choice(NOTES)*2; t = _t(.25); s = np.sin(2*np.pi*f*t)*np.exp(-t*18); o = int(i*rng.uniform(.04, .08)*SR)
        out[o:o + len(s)] += s[:len(out) - o]
    return out*g
def zap(rng, g=.22):
    d = rng.uniform(.18, .3); t = _t(d); f0 = rng.uniform(1500, 2600); f1 = rng.uniform(120, 300)
    f = f0*(f1/f0)**(t/d); return np.sin(2*np.pi*np.cumsum(f)/SR + 3*np.sin(2*np.pi*rng.uniform(40, 90)*t))*np.exp(-t*6)*g
def thud(rng, g=.5):
    d = .35; t = _t(d); f = rng.uniform(48, 85)
    return (np.sin(2*np.pi*(f - 25*t)*t)*np.exp(-t*rng.uniform(8, 13)) + .3*click(rng, 1)[:len(t)].sum()*0)*g
def bonk(rng, g=.3):
    d = .2; t = _t(d); f = rng.uniform(520, 900)
    return (np.sin(2*np.pi*f*t) + .4*np.sin(2*np.pi*f*2.7*t))*np.exp(-t*rng.uniform(22, 32))*g
def crack(rng, g=.5):
    out = np.zeros(int(.35*SR))
    for i in range(rng.integers(4, 8)):
        o = int(rng.uniform(0, .18)*SR); L = int(rng.uniform(.006, .02)*SR)
        out[o:o + L] += rng.standard_normal(L)*np.exp(-np.arange(L)/L*4)*rng.uniform(.4, 1)
    return out*g
def splat(rng, g=.55):
    d = .5; t = _t(d); n = _bandnoise(rng, d, rng.uniform(900, 1400), rng.uniform(150, 260), .6)
    return (n*np.exp(-t*7) + .6*np.sin(2*np.pi*(180 - 120*t)*t)*np.exp(-t*10))*g
def boom(rng, g=.75):
    d = 1.0; t = _t(d); out = np.zeros(len(t))
    for o in (0, int(rng.uniform(.09, .14)*SR)):
        L = int(.012*SR); out[o:o + L] += np.linspace(1, -1, L)
    rum = np.sin(2*np.pi*(45 - 15*t)*t)*np.exp(-t*3.5) + .4*_bandnoise(rng, d, 200, 60, .6)*np.exp(-t*4)
    return (out*1.2 + rum)*g
def crackle(rng, g=.25, d=1.4):
    n = int(d*SR); out = .25*_bandnoise(rng, d, 2500, 1200, .8)*np.hanning(n)
    for i in range(int(d*40)):
        o = rng.integers(0, n - 200); out[o:o + 60] += rng.standard_normal(60)*rng.uniform(.3, 1)
    return out*g
def ice(rng, g=.14):
    out = np.zeros(int(.9*SR))
    for i in range(rng.integers(5, 9)):
        f = rng.uniform(2500, 5200); t = _t(.3); s = np.sin(2*np.pi*f*t)*np.exp(-t*25); o = int(rng.uniform(0, .6)*SR)
        out[o:o + len(s)] += s[:len(out) - o]
    return out*g
def beep(rng, g=.12):
    out = np.zeros(int(.6*SR)); f = rng.uniform(900, 1400)
    for i in range(rng.integers(2, 4)):
        t = _t(.07); s = np.sin(2*np.pi*f*(1 + .25*i)*t); o = int(i*.13*SR); out[o:o + len(s)] += s
    return out*g
def boing(rng, g=.3):
    d = .5; t = _t(d); f = rng.uniform(140, 260)
    return np.sin(2*np.pi*np.cumsum(f + rng.uniform(40, 90)*np.sin(2*np.pi*rng.uniform(7, 12)*t))/SR)*np.exp(-t*6)*g
def brake(rng, g=.16):
    d = .7; t = _t(d); f = rng.uniform(1800, 2600)
    return np.sin(2*np.pi*np.cumsum(f*(1 - .25*t) + 40*np.sin(2*np.pi*14*t))/SR)*np.minimum(1, t*8)*np.exp(-t*2.5)*g
def scratch(rng, g=.25):
    d = .35; t = _t(d); return _bandnoise(rng, d, 3000, 500, .3)*np.sin(np.linspace(0, np.pi*3, len(t)))**2*g
def tick_roll(rng, d, g=.08):
    n = int(d*SR); out = np.zeros(n); k = 0.0
    while k < d:
        o = int(k*SR); s = click(rng, 1); out[o:o + len(s)] += s[:n - o]; k += .045 + .07*(k/d)
    return out*g
def wind(rng, d, g=.18, f0=400, f1=900):
    x = _bandnoise(rng, d, f0, f1, .9); env = np.minimum(1, np.arange(len(x))/SR/.4)*np.minimum(1, (d - np.arange(len(x))/SR)/.4)
    return x*env*(1 + .3*np.sin(2*np.pi*.7*np.arange(len(x))/SR))*g

FAMILIES = dict(swish=swish, whoomp=whoomp, pop=pop, click=click, bubble=bubble, chime=chime, sparkle=sparkle, zap=zap, thud=thud,
                bonk=bonk, crack=crack, splat=splat, boom=boom, crackle=crackle, ice=ice, beep=beep, boing=boing, brake=brake, scratch=scratch)
TRANSITION_POOL = {'whip': ['swish', 'zap', 'click', 'swish', 'bubble'], 'zoom': ['whoomp', 'sparkle', 'pop', 'beep'], 'flash': ['pop', 'bonk', 'click', 'chime', 'bubble']}

def plan_transitions(shots, seed=7):
    """pick one sound per transition: never the same family twice in a row, whooshes rationed to ~1 in 4"""
    rng = np.random.default_rng(seed); ev = []; last = None; swish_n = 0
    for k, (st, fn, tr, cam) in enumerate(shots[1:], 1):
        if rng.random() < .22: continue                     # some cuts ride on the music only
        pool = [f for f in TRANSITION_POOL.get(tr, ['pop']) if f != last]
        if swish_n > k/4: pool = [f for f in pool if f != 'swish'] or ['pop']
        fam = pool[rng.integers(len(pool))]; swish_n += fam == 'swish'; last = fam
        ev.append((st - (.06 if fam in ('swish', 'zap') else 0), fam, {}))
    return ev

SECTIONS_DEFAULT = None
def _movavg(x, k):
    """same-length centred moving average (fast cumsum; equals np.convolve(x, ones(k)/k, 'same'))"""
    c = np.concatenate([[0.0], np.cumsum(x, dtype=np.float64)]); h = k // 2
    i = np.arange(len(x)); lo = np.clip(i - h, 0, len(x)); hi = np.clip(i - h + k, 0, len(x))
    return ((c[hi] - c[lo]) / k).astype(np.float32)
def music(dur, sections, words, seed=3):
    """sections: list of (t0, t1, style) with style in space | fall | tense | fun ; each has its own chords and arp"""
    n = int(dur*SR); t = np.arange(n)/SR; out = np.zeros(n)
    styles = {
        'space': dict(ch=[[261.6, 329.6, 392.0, 493.9], [220.0, 261.6, 329.6, 392.0]], step=.5, arp=[1, 3, 2, 4], oct=2, kick=0, bright=.6),
        'fall':  dict(ch=[[293.7, 370.0, 440.0], [329.6, 415.3, 493.9], [349.2, 440.0, 523.3]], step=.25, arp=[1, 2, 3, 2, 3, 1], oct=2, kick=.5, bright=1.0),
        'tense': dict(ch=[[220.0, 261.6, 329.6], [196.0, 246.9, 293.7]], step=.333, arp=[3, 2, 1], oct=1, kick=.25, bright=.5),
        'fun':   dict(ch=[[261.6, 329.6, 392.0], [293.7, 349.2, 440.0], [329.6, 392.0, 493.9]], step=.25, arp=[1, 3, 2, 3, 1, 2, 3, 2], oct=2, kick=.35, bright=.9),
    }
    rng = np.random.default_rng(seed)
    for (t0, t1, st) in sections:
        S = styles[st]; i0, i1 = int(t0*SR), int(min(dur, t1)*SR); tt = t[i0:i1]
        if len(tt) == 0: continue
        fade = np.minimum(1, (tt - t0)/.5)*np.minimum(1, (t1 - tt)/.5)
        bar = 2.0
        for b in range(int((t1 - t0)/bar) + 1):
            ch = S['ch'][b % len(S['ch'])]; bs = t0 + b*bar
            m = (tt >= bs) & (tt < bs + bar + .6); e = np.clip((tt - bs)/.4, 0, 1)*np.clip((bs + bar + .6 - tt)/.6, 0, 1)
            for f in ch: out[i0:i1] += m*e*fade*(np.sin(2*np.pi*f*tt) + .2*np.sin(2*np.pi*f*2*tt + 1))*.022
            out[i0:i1] += m*e*fade*np.sin(2*np.pi*ch[0]/2*tt)*.03            # bass
        k = 0; ts = t0 + .1
        while ts < t1 - .1:
            ch = S['ch'][int((ts - t0)/bar) % len(S['ch'])]; f = ch[(S['arp'][k % len(S['arp'])] - 1) % len(ch)]*S['oct']
            j0 = int(ts*SR); L = int(.28*SR); kk = np.arange(L)/SR
            if j0 + L < n:
                v = .028*(.8 + .4*rng.random()); out[j0:j0 + L] += np.sin(2*np.pi*f*kk)*np.exp(-kk*(10 + 6*S['bright']))*v
            if S['kick'] and k % 2 == 0 and j0 + int(.15*SR) < n:
                kk2 = np.arange(int(.15*SR))/SR; out[j0:j0 + len(kk2)] += np.sin(2*np.pi*(85 - 45*kk2)*kk2)*np.exp(-kk2*24)*.1*S['kick']
            ts += S['step']; k += 1
    speech = np.zeros(n)
    for w in words: speech[int(w['start']*SR):int((w['end'] + .15)*SR)] = 1
    return out*(1 - .5*_movavg(speech, 4410))

def fingerprint(x):
    import numpy.fft as F
    x = x[:int(.5*SR)]; x = np.pad(x, (0, max(0, int(.5*SR) - len(x))))
    S = np.abs(F.rfft(x.reshape(25, -1)*np.hanning(len(x)//25), axis=1))[:, :200]
    v = np.log1p(S).ravel(); return v/ (np.linalg.norm(v) + 1e-9)

def build(vo_path, out_wav, dur, words, events, sections, seed=11, report=True):
    """events: list of (time, family, kwargs). Every event gets its own seed -> no two identical sounds."""
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', vo_path, '-ac', '1', '-ar', str(SR), '/tmp/vo_sfx2.wav'], check=True)
    with wave.open('/tmp/vo_sfx2.wav') as w: vo = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32)/32768
    n = int(dur*SR); vo = np.pad(vo, (0, max(0, n - len(vo))))[:n]
    mix = music(dur, sections, words)
    fx = np.zeros(n); prints = []
    chime_k = 0
    for k, (ts, fam, kw) in enumerate(sorted(events, key=lambda e: e[0])):
        kw = dict(kw)
        if fam == 'chime':   # every chime its own pitch
            kw['note'] = NOTES[chime_k % len(NOTES)]*(1 + .045*(chime_k//len(NOTES)) + .013*chime_k); chime_k += 1
        def make(sd):
            rng = np.random.default_rng(sd)
            if fam == 'wind': return wind(rng, **kw)
            if fam == 'tick_roll': return tick_roll(rng, **kw)
            return FAMILIES[fam](rng, **kw)
        s = make(seed*1000 + k)
        # uniqueness guard: re-roll until it differs from every earlier sound, then pitch-shift as a last resort
        for tries in range(8):
            fp = fingerprint(s)
            if not prints or max(float(fp @ p[2]) for p in prints) < .88: break
            s = make(seed*1000 + k + 7919*(tries + 1))
        else:   # last resort: pitch/tempo shift, verified, up and down until it's unique
            s0 = s
            for r in (1.12, .88, 1.25, .78, 1.4, .7, 1.6, .62):
                idx = np.arange(0, len(s0) - 1, r); s = np.interp(idx, np.arange(len(s0)), s0); fp = fingerprint(s)
                if max(float(fp @ p[2]) for p in prints) < .88: break
            else:   # still too close: swap to a contrasting family instead of repeating a sound
                for alt in ('click', 'pop', 'sparkle', 'bonk', 'swish', 'zap', 'bubble'):
                    if alt == fam or alt not in FAMILIES: continue
                    s = FAMILIES[alt](np.random.default_rng(seed*1000 + k + 31337)); fp = fingerprint(s)
                    if max(float(fp @ p[2]) for p in prints) < .88: fam = alt; break
        i0 = int(max(0, ts)*SR); L = min(len(s), n - i0)
        if L > 0: fx[i0:i0 + L] += s[:L]; prints.append((ts, fam, fingerprint(s)))
    if report and len(prints) > 1:
        M = np.array([p[2] for p in prints]); C = M @ M.T; np.fill_diagonal(C, 0)
        print(f'SFX: {len(prints)} events, families used: {len(set(p[1] for p in prints))}, max similarity between any two: {C.max():.3f}')
        i, j = np.unravel_index(np.argmax(C), C.shape); print('   most similar pair:', prints[i][:2], prints[j][:2])
    out = vo*1.15 + mix*.62 + fx*.62
    out = np.int16(np.clip(out/np.max(np.abs(out))*.92, -1, 1)*32767)
    with wave.open(out_wav, 'w') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(out.tobytes())
