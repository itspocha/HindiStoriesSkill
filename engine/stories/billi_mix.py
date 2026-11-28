"""03 Do Billiyan mix: ElevenLabs VO as-is, soft bed, a handful of action sounds."""
import os, sys, json, subprocess
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import audio_in, voicefx

VDIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "videos", "03_do_billiyan")
TL = json.load(open(os.path.join(VDIR, "timeline.json"), encoding="utf-8"))
def C(line, k):
    cs = [c for c in TL["caps"] if c["line"] == line - 1]; return cs[min(k, len(cs) - 1)]["t0"]
L0 = lambda i: TL["lines"][i - 1]["t0"]
D = TL["dur"]
CTA_T = C(13, 1) + 0.75
music = [(0, L0(3), "warm"), (L0(3), L0(8), "mystery"), (L0(8), L0(12), "modern"), (L0(12), D, "resolve")]
ev = [
    (C(5, 2) + 0.15, "pop", {"g": 0.22}), (C(6, 1) + 0.15, "pop", {"g": 0.22}),   # the two chomps
    (C(3, 3), "stamp", {"g": 0.3}),                                                # CHORI? NAHI!
    (C(10, 3), "stamp", {"g": 0.35}),                                              # BIK GAYA
    (CTA_T + 1.0, "click", {"g": 0.2}), (CTA_T + 3.4, "click", {"g": 0.2}),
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
