"""Music + foley + VO mix and final mux for 01_lakadhara.  usage: python stories/lakadhara_mix.py"""
import os, sys, json, subprocess
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import audio_in

VDIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "videos", "01_lakadhara")
TL = json.load(open(os.path.join(VDIR, "timeline.json"), encoding="utf-8"))
L0 = lambda i: TL["lines"][i - 1]["t0"]
def cap(line, k):
    cs = [c for c in TL["caps"] if c["line"] == line - 1]; return cs[min(k, len(cs) - 1)]["t0"]
D = TL["dur"]

music = [(0, L0(3), "warm"), (L0(3), L0(6), "mystery"), (L0(6), L0(10), "modern"), (L0(10), D, "resolve")]
import math
ev = [
    (0.0, "divine", {}),
    (cap(1, 3) - 0.1, "sparkle", {}), (cap(1, 3), "chime", {}),
    (cap(1, 5), "pop", {}), (cap(1, 5) + 0.05, "sparkle", {}),
    (cap(2, 3) + 0.25, "bonk", {}), (cap(2, 3) + 0.35, "sparkle", {}),
    (L0(3) - 0.02, "thud", {"g": 0.35}),                       # soft low boom on the twist (tonal, no whoosh)
    (L0(4) + 0.2, "chime", {}), (cap(4, 2), "sparkle", {}),
    (cap(5, 2), "splash", {}), (cap(5, 2) + 0.3, "splash", {}),
    (cap(6, 3), "pop", {}),
    (cap(7, 2), "stamp", {}), (cap(7, 2) + 0.35, "sad", {}),
    (L0(8) + 0.15, "pop", {}), (cap(8, 2) + 0.2, "click", {}),
    (cap(10, 3) + 0.3, "thud", {}),
    (L0(11) + 0.1, "chime", {}),
]
# claps exactly on the boss's hand hits (story: clap = sin(t*22) > 0 -> hits at 2*pi*k/22)
k = math.ceil(L0(9) * 22 / (2 * math.pi))
while 2 * math.pi * k / 22 < L0(10) - 0.15:
    ev.append((2 * math.pi * k / 22, "clap", {})); k += 1
amb = []
VOICE_FX = json.load(open(os.path.join(VDIR, "script.json"), encoding="utf-8")).get("voice_fx", "viraj")

if __name__ == "__main__":
    import voicefx
    vo_fx = os.path.join(VDIR, "vo_fx.wav")
    voicefx.process(os.path.join(VDIR, "vo.wav"), vo_fx, VOICE_FX)
    mix = os.path.join(VDIR, "mix.wav")
    audio_in.build(vo_fx, mix, D, music, ev, amb)
    out = os.path.join(VDIR, "final.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(VDIR, "video_noaudio.mp4"), "-i", mix, "-c:v", "copy",
                    "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], check=True)
    print("wrote", out)
