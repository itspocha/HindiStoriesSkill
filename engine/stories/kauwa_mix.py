"""02 Pyaasa Kauwa mix: ElevenLabs VO as-is, soft Indian bed, only a handful of action sounds (user: no SFX clutter)."""
import os, sys, json, subprocess
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import audio_in, voicefx

VDIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "videos", "02_pyaasa_kauwa")
TL = json.load(open(os.path.join(VDIR, "timeline.json"), encoding="utf-8"))
def C(line, k):
    cs = [c for c in TL["caps"] if c["line"] == line - 1]; return cs[min(k, len(cs) - 1)]["t0"]
L0 = lambda i: TL["lines"][i - 1]["t0"]
D = TL["dur"]
CTA_T = C(13, 1) + 0.75
music = [(0, L0(3), "warm"), (L0(3), L0(6), "mystery"), (L0(6), L0(9), "warm"), (L0(9), L0(12), "modern"), (L0(12), D, "resolve")]
ev = [
    (C(1, 1) + 0.35 + 0.35, "pop", {"g": 0.25}),        # pebble plops into the matka
    (C(11, 2), "stamp", {"g": 0.35}),                    # HAR BAAR NAHI stamp
    (C(12, 3) + 0.35, "splash", {"g": 0.35}),            # crow dives into the pond
    (CTA_T + 1.0, "click", {"g": 0.2}), (CTA_T + 3.4, "click", {"g": 0.2}),   # phone taps
]
if __name__ == "__main__":
    vo_fx = os.path.join(VDIR, "vo_fx.wav")
    voicefx.process(os.path.join(VDIR, "vo.wav"), vo_fx, json.load(open(os.path.join(VDIR, "script.json"), encoding="utf-8")).get("voice_fx", "none"))
    mix = os.path.join(VDIR, "mix.wav")
    audio_in.build(vo_fx, mix, D, music, ev, [])
    out = os.path.join(VDIR, "final.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(VDIR, "video_noaudio.mp4"), "-i", mix, "-c:v", "copy",
                    "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], check=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", out, "-c:v", "libx264", "-preset", "slow", "-b:v", "4400k", "-maxrate", "5500k",
                    "-bufsize", "9000k", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", os.path.join(VDIR, "final_phone.mp4")], check=True)
    print("wrote", out)
