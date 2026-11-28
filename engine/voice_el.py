"""ElevenLabs narration for a whole script in ONE take, with character timestamps -> vo.wav + timeline.json.

Uses POST /v1/text-to-speech/{voice_id}/with-timestamps. The character alignment gives exact line and word times, so
no Whisper pass is needed. Reads ELEVENLABS_API_KEY, ELEVENLABS_VOICE_ID, ELEVENLABS_MODEL from the environment (.env).
"""
import os, json, base64, subprocess, numpy as np, soundfile as sf

API = "https://api.elevenlabs.io/v1/text-to-speech/{voice}/with-timestamps?output_format=mp3_44100_128"
SR = 44100

def tts_with_timestamps(text, voice_id, model, api_key, stability=None, similarity=None, style=None):
    import requests
    body = {"text": text, "model_id": model}
    vs = {k: v for k, v in (("stability", stability), ("similarity_boost", similarity), ("style", style)) if v is not None}
    if vs: body["voice_settings"] = vs
    r = requests.post(API.format(voice=voice_id), headers={"xi-api-key": api_key, "Content-Type": "application/json"},
                      json=body, timeout=300)
    if r.status_code != 200:
        raise RuntimeError(f"ElevenLabs {r.status_code}: {r.text[:400]}")
    return r.json()

def generate(vdir, voice_id=None, model=None, api_key=None):
    """writes vo_full_elevenlabs.mp3 + vo_alignment.json in vdir; returns (mp3 path, alignment dict)"""
    S = json.load(open(os.path.join(vdir, "script.json"), encoding="utf-8"))
    api_key = api_key or os.environ.get("ELEVENLABS_API_KEY")
    if not api_key: raise SystemExit("ELEVENLABS_API_KEY is not set (copy .env.example to .env and fill it in)")
    voice_id = voice_id or S.get("voice_id") or os.environ.get("ELEVENLABS_VOICE_ID", "P1bg08DkjqiVEzOn76yG")
    models = [m for m in [model or os.environ.get("ELEVENLABS_MODEL", "eleven_v4"), "eleven_v3", "eleven_multilingual_v2"] if m]
    text = "\n".join(L["hi"] for L in S["lines"])
    last = None
    for m in dict.fromkeys(models):
        try:
            print(f"  ElevenLabs: voice {voice_id}, model {m}, {len(text)} characters ...", flush=True)
            js = tts_with_timestamps(text, voice_id, m, api_key, S.get("stability"), S.get("similarity"), S.get("style"))
            break
        except RuntimeError as e:
            last = e
            if not any(k in str(e).lower() for k in ("model", " 400", " 404", " 422")): raise
            print("   ", e, "-> trying next model")
    else:
        raise last
    mp3 = os.path.join(vdir, "vo_full_elevenlabs.mp3")
    open(mp3, "wb").write(base64.b64decode(js["audio_base64"]))
    al = js.get("alignment") or js.get("normalized_alignment")
    json.dump({"text": text, "alignment": al}, open(os.path.join(vdir, "vo_alignment.json"), "w", encoding="utf-8"), ensure_ascii=False)
    return mp3, {"text": text, "alignment": al}

def _load(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.float32).copy()

def timeline_from_alignment(vdir, mp3=None, al=None):
    """exact line + caption-chunk times from the character alignment -> vo.wav + timeline.json"""
    S = json.load(open(os.path.join(vdir, "script.json"), encoding="utf-8"))
    if al is None: al = json.load(open(os.path.join(vdir, "vo_alignment.json"), encoding="utf-8"))
    mp3 = mp3 or os.path.join(vdir, "vo_full_elevenlabs.mp3")
    A = al["alignment"]; chars = A["characters"]; cs = A["character_start_times_seconds"]; ce = A["character_end_times_seconds"]
    spoken = "".join(chars)
    text = al["text"]
    # map our text offsets -> alignment index (alignment text normally equals the input text)
    if spoken != text:
        import difflib
        sm = difflib.SequenceMatcher(None, text, spoken, autojunk=False); m = {}
        for blk in sm.get_matching_blocks():
            for q in range(blk.size): m[blk.a + q] = blk.b + q
        def idx(i):
            for d in range(0, 50):
                if i - d in m: return m[i - d]
                if i + d in m: return m[i + d]
            return min(len(chars) - 1, i)
    else:
        idx = lambda i: min(len(chars) - 1, i)
    lead = S.get("lead", 0.12); tail = S.get("tail", 1.2); speed = S.get("speed", 1.0)
    a = _load(mp3)
    if abs(speed - 1.0) > 1e-3:
        tmp = os.path.join(vdir, "_sp.wav"); sf.write(tmp, a, SR)
        out = os.path.join(vdir, "_sp2.wav")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-af", f"atempo={speed}", out], check=True)
        a = sf.read(out)[0].astype(np.float32); os.remove(tmp); os.remove(out)
    k = 1.0 / speed
    vo = np.concatenate([np.zeros(int(lead * SR), np.float32), a / (np.max(np.abs(a)) + 1e-9) * 0.89, np.zeros(int(tail * SR), np.float32)])
    sf.write(os.path.join(vdir, "vo.wav"), vo, SR)
    T = lambda s: round(lead + s * k, 3)
    lines, caps, words = [], [], []
    off = 0
    for li, L in enumerate(S["lines"]):
        line_text = L["hi"]; start = text.index(line_text, off); off = start + len(line_text)
        # word spans inside the line
        hw, pos = [], start
        for w in line_text.split():
            ws = text.index(w, pos); we = ws + len(w); pos = we
            core = [i for i in range(ws, we) if text[i] not in ",।.!?\"' "]
            i0, i1 = (core[0], core[-1]) if core else (ws, we - 1)
            hw.append((T(cs[idx(i0)]), T(ce[idx(i1)]), w))
        words += [{"w": w, "s": s0, "e": e0} for s0, e0, w in hw]
        lines.append({"t0": hw[0][0], "t1": hw[-1][1]})
        n_chunk = [len(ch[0].split()) for ch in L["chunks"]]
        assert sum(n_chunk) == len(hw), f"line {li + 1}: chunk words {sum(n_chunk)} != {len(hw)}"
        q = 0
        for (hi, roman, red) in L["chunks"]:
            n = len(hi.split())
            caps.append({"t0": hw[q][0], "t1": hw[q + n - 1][1], "words": roman.split(), "red": red, "line": li}); q += n
    if caps: caps[0]["t0"] = 0.0
    for c1, c2 in zip(caps, caps[1:]):
        if c2["t0"] - c1["t1"] < 0.6: c1["t1"] = c2["t0"]
    dur = round(len(vo) / SR, 3)
    json.dump({"dur": dur, "lines": lines, "caps": caps, "words": words, "source": "elevenlabs-alignment"},
              open(os.path.join(vdir, "timeline.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return dur, len(caps)
