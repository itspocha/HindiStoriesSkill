"""Deep, warm 'storyteller' finish for TTS narration (the trick creators use on ElevenLabs 'Viraj':
pitch down 2-3 semitones + chest EQ + soft top + compression + a small room).
usage: python voicefx.py IN.wav OUT.wav [preset]     presets: viraj (default) | warm | deeper | none
"""
import sys, subprocess

PRESETS = {
    # pitch semitones, formant mode, extra chain
    "none":   (0.0, None),
    "warm":   (0.0, None),
    "viraj":  (-2.0, "shifted"),
    "deeper": (-3.0, "shifted"),
}
CHAIN = ("highpass=f=55,"
         "equalizer=f=120:t=o:w=1.2:g=4,"      # chest
         "equalizer=f=380:t=o:w=1.0:g=-2.5,"   # less boxy/mud
         "equalizer=f=2800:t=o:w=1.0:g=1.5,"   # word clarity
         "equalizer=f=8500:t=o:w=1.5:g=-3,"    # soft, non-hissy top
         "deesser=i=0.4,"
         "acompressor=threshold=-22dB:ratio=3:attack=8:release=140:makeup=2.5,"
         "aecho=0.85:0.6:28|47:0.10|0.06")     # small warm room, very low

def chain(preset="viraj"):
    st, fm = PRESETS[preset]
    parts = []
    if st:
        parts.append(f"rubberband=pitch={2 ** (st / 12):.5f}:formant={fm}:pitchq=quality")
    if preset != "none":
        parts.append(CHAIN)
    return ",".join(parts) if parts else "anull"

def process(src, dst, preset="viraj", sr=44100):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-af", chain(preset), "-ar", str(sr), "-ac", "1", dst], check=True)

if __name__ == "__main__":
    process(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else "viraj")
