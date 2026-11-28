"""FREE Hindi narration (no API key): Microsoft Edge neural voices via the `edge-tts` package.

Used automatically when ELEVENLABS_API_KEY is not set (or KAHANI_TTS=free). Quality is good, clear studio Hindi
(hi-IN-MadhurNeural = male, hi-IN-SwaraNeural = female) but less expressive than ElevenLabs.
Word-boundary events give exact word times, so the same timeline code as ElevenLabs is reused - no Whisper needed.

Settings (.env or script.json "free_voice" / "free_rate" / "free_pitch"):
  KAHANI_FREE_VOICE  hi-IN-MadhurNeural
  KAHANI_FREE_RATE   +8%      (speed; "+0%" = normal)
  KAHANI_FREE_PITCH  -6Hz     (lower = deeper)
Needs internet (it calls the free Edge read-aloud service).
"""
import os, json, asyncio

def _synth(text, voice, rate, pitch, mp3):
    import edge_tts
    async def run():
        com = edge_tts.Communicate(text, voice, rate=rate, pitch=pitch, boundary="WordBoundary")
        words = []
        with open(mp3, "wb") as f:
            async for ch in com.stream():
                if ch["type"] == "audio": f.write(ch["data"])
                elif ch["type"] == "WordBoundary":
                    s = ch["offset"] / 1e7; words.append((s, s + ch["duration"] / 1e7, ch["text"]))
        return words
    return asyncio.run(run())

def generate(vdir, voice=None, rate=None, pitch=None):
    """writes vo_full_free.mp3 + vo_alignment.json (ElevenLabs-style character alignment); returns (mp3, alignment)"""
    try:
        import edge_tts  # noqa: F401
    except ImportError:
        raise SystemExit("free voice needs edge-tts:  pip install edge-tts")
    S = json.load(open(os.path.join(vdir, "script.json"), encoding="utf-8"))
    voice = voice or S.get("free_voice") or os.environ.get("KAHANI_FREE_VOICE") or "hi-IN-MadhurNeural"
    rate = rate or S.get("free_rate") or os.environ.get("KAHANI_FREE_RATE") or "+8%"
    pitch = pitch or S.get("free_pitch") or os.environ.get("KAHANI_FREE_PITCH") or "-6Hz"
    text = "\n".join(L["hi"] for L in S["lines"])
    mp3 = os.path.join(vdir, "vo_full_free.mp3")
    print(f"  free voice (edge-tts): {voice}, rate {rate}, pitch {pitch}, {len(text)} characters ...", flush=True)
    try:
        words = _synth(text, voice, rate, pitch, mp3)
    except Exception as e:
        raise SystemExit(f"free TTS failed ({e}).\n  It needs internet. Alternatives: set ELEVENLABS_API_KEY in .env, "
                         "or record/make the narration elsewhere and run:  python kahani.py voice <dir> --audio file.mp3")
    if not words: raise SystemExit("free TTS returned no word timings - try again or use --audio")
    # auto-fit: the free voice reads slower than ElevenLabs; speed it up (max +35%) so the Short stays <= ~54 s
    target = float(S.get("free_max_seconds") or os.environ.get("KAHANI_FREE_MAX_SECONDS") or 53)
    spoken = words[-1][1]
    if spoken > target and not S.get("free_rate"):
        cur = int(rate.strip("%+")) if rate.strip("%+-").isdigit() else 0
        new = min(35, int(round((100 + cur) * spoken / target - 100)) + 1)
        if new > cur:
            rate = f"+{new}%"
            print(f"  {spoken:.1f}s spoken > {target:.0f}s -> re-reading at rate {rate}", flush=True)
            words = _synth(text, voice, rate, pitch, mp3)
    # spread word times over the characters of our own text -> same format as ElevenLabs alignment
    n = len(text); cs = [None] * n; ce = [None] * n; pos = 0
    for s, e, w in words:
        w = w.strip()
        if not w: continue
        i = text.find(w, pos)
        if i < 0 or i - pos > 80: continue
        L = len(w)
        for q in range(L):
            cs[i + q] = s + (e - s) * q / L; ce[i + q] = s + (e - s) * (q + 1) / L
        pos = i + L
    last = 0.0
    for i in range(n):          # fill gaps (spaces, punctuation, unmatched words) with the previous time
        if cs[i] is None: cs[i] = ce[i] = last
        else: last = ce[i]
    nxt = None
    for i in range(n - 1, -1, -1):   # leading unmatched chars take the next known time
        if cs[i] == 0.0 and ce[i] == 0.0 and nxt is not None: cs[i] = ce[i] = nxt
        elif ce[i] > 0: nxt = cs[i]
    al = {"text": text, "alignment": {"characters": list(text), "character_start_times_seconds": cs,
                                      "character_end_times_seconds": ce}, "provider": f"edge-tts:{voice}"}
    json.dump(al, open(os.path.join(vdir, "vo_alignment.json"), "w", encoding="utf-8"), ensure_ascii=False)
    print(f"  {len(words)} word timings", flush=True)
    return mp3, al
