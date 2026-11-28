"""Mix a storyboard video: soft Indian music bed (moods switch on story beats) + a FEW action sounds + voice,
loudness -14 LUFS, mux final.mp4 and a <30 MB final_phone.mp4. No whooshes / hiss beds (audio_in.BANNED)."""
import os, json, subprocess
import audio_in, voicefx

MOODS = ("warm", "mystery", "modern", "resolve", "silence")

def _anchor(TL, at):
    line, chunk = at
    cs = [c for c in TL["caps"] if c["line"] == line - 1]
    return cs[min(chunk, len(cs) - 1)]["t0"]

def auto_music(S, TL):
    """warm -> mystery at the twist line -> modern at the 'today' mirror -> resolve for the lesson"""
    L = [x["hi"] for x in S["lines"]]; n = len(L); t = lambda i: TL["lines"][i]["t0"]
    twist = next((i for i, x in enumerate(L) if "सच्चाई" in x or "सच ये" in x or "असल में" in x), min(2, n - 1))
    mirror = next((i for i, x in enumerate(L) if i > twist and any(k in x for k in ("हम भी", "हमारे", "आज", "असली ज़िंदगी", "ऑफ़िस", "घरों"))),
                  max(twist + 1, int(n * 0.6)))
    lesson = max(mirror + 1, n - 3)
    secs = [(0, t(twist), "warm"), (t(twist), t(mirror), "mystery"), (t(mirror), t(lesson), "modern"), (t(lesson), TL["dur"], "resolve")]
    return [s for s in secs if s[1] > s[0]]

def mix(vdir):
    import storyboard
    S = json.load(open(os.path.join(vdir, "script.json"), encoding="utf-8"))
    SB, TL = storyboard.load(vdir)
    D = TL["dur"]
    if SB.get("music"):
        pts = [(_anchor(TL, m["at"]) if "at" in m else m.get("t", 0), m["mood"]) for m in SB["music"]]
        pts.sort(); music = [(a, (pts[i + 1][0] if i + 1 < len(pts) else D), md) for i, (a, md) in enumerate(pts)]
    else:
        music = auto_music(S, TL)
    ev = []
    for t0, i in storyboard.beat_times(SB, TL):
        for s in SB["beats"][i].get("sfx", []):
            fam, at = s[0], s[1]; g = s[2] if len(s) > 2 else None
            ev.append((t0 + at, fam, {"g": g} if g is not None else {}))
    CT = storyboard.cta_time(SB, TL)
    if CT is not None: ev += [(CT + 1.0, "click", {"g": 0.2}), (CT + 3.4, "click", {"g": 0.2})]
    if len(ev) > 10: print(f"  warn: {len(ev)} sound effects - the house rule is ~5-8 (no SFX clutter)")
    vo_fx = os.path.join(vdir, "vo_fx.wav")
    voicefx.process(os.path.join(vdir, "vo.wav"), vo_fx, S.get("voice_fx", "none"))
    m = os.path.join(vdir, "mix.wav")
    audio_in.build(vo_fx, m, D, music, ev, [])
    out = os.path.join(vdir, "final.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(vdir, "video_noaudio.mp4"), "-i", m, "-c:v", "copy",
                    "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], check=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", out, "-c:v", "libx264", "-preset", "slow", "-b:v", "3800k", "-maxrate", "4800k",
                    "-bufsize", "9000k", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", os.path.join(vdir, "final_phone.mp4")], check=True)
    os.remove(vo_fx)
    return out
