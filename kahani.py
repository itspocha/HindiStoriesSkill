#!/usr/bin/env python
"""kahani - make a 45-56 s Hindi moral-story Short (cut-paper puppets, Hinglish captions, ElevenLabs or free Hindi voice).

  python kahani.py doctor                      check python packages, ffmpeg, GPU, fonts, .env keys
  python kahani.py catalog                     list every puppet rig (parts, expressions), set and prop type
  python kahani.py new "Pyaasa Kauwa"          create videos/NN_slug/ with template script.json + storyboard.json
  python kahani.py write "Pyaasa Kauwa"        (optional) Claude writes research.md + script.json + storyboard.json
  python kahani.py check  videos/NN_slug       validate script + storyboard (word counts, anchors, rigs, props)
  python kahani.py voice  videos/NN_slug       ElevenLabs if ELEVENLABS_API_KEY is set, else FREE edge-tts Hindi voice
  python kahani.py voice  videos/NN_slug --tts free         force the free voice (--tts elevenlabs to force ElevenLabs)
  python kahani.py voice  videos/NN_slug --audio my.mp3   use audio you already have (Whisper aligns it)
  python kahani.py preview videos/NN_slug      contact.jpg = middle frame of every beat (look before rendering)
  python kahani.py render videos/NN_slug       video_noaudio.mp4
  python kahani.py mix    videos/NN_slug       mix.wav + final.mp4 + final_phone.mp4 (<30 MB)
  python kahani.py make   "Pyaasa Kauwa"       new + write + check + voice + preview + render + mix
  python kahani.py make   videos/NN_slug       voice + preview + render + mix for a folder you already wrote
"""
import os, sys, re, json, argparse, shutil, subprocess, time

HERE = os.path.dirname(os.path.abspath(__file__))
ENGINE = os.path.join(HERE, "engine")
VIDEOS = os.path.join(HERE, "videos")
sys.path.insert(0, ENGINE)

def load_env():
    p = os.path.join(HERE, ".env")
    if os.path.exists(p):
        for line in open(p, encoding="utf-8"):
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line: continue
            k, v = line.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))

def slugify(s):
    s = s.lower().strip()
    s = re.sub(r"[^a-z0-9]+", "_", s).strip("_")
    return s or "kahani"

def resolve_dir(arg):
    if os.path.isdir(arg): return os.path.abspath(arg)
    p = os.path.join(VIDEOS, arg)
    if os.path.isdir(p): return p
    raise SystemExit(f"no such video folder: {arg}")

def step(msg): print(f"\n== {msg}", flush=True)

# ------------------------------------------------------------------ doctor / catalog
def cmd_doctor(a):
    ok = True
    def row(name, good, note=""):
        nonlocal ok; ok &= bool(good) or note.startswith("(optional)")
        print(f"  [{'OK' if good else '--'}] {name} {note}")
    print("python", sys.version.split()[0])
    for mod in ["numpy", "cv2", "skia", "soundfile", "requests"]:
        try: __import__(mod); row(mod, True)
        except Exception as e: row(mod, False, f"-> pip install -r requirements.txt ({e})")
    for mod, why in [("glfw", "(optional) GPU rendering, ~40x faster"), ("edge_tts", "(optional) FREE Hindi voice when there is no ElevenLabs key"),
                     ("faster_whisper", "(optional) only for --audio / external audio"),
                     ("anthropic", "(optional) only for `kahani.py write`")]:
        try: __import__(mod); row(mod, True)
        except Exception: row(mod, False, why)
    row("ffmpeg", shutil.which("ffmpeg"), "" if shutil.which("ffmpeg") else "-> install ffmpeg and put it on PATH")
    if shutil.which("ffmpeg"):
        rb = "rubberband" in subprocess.run(["ffmpeg", "-hide_banner", "-filters"], capture_output=True, text=True).stdout
        row("ffmpeg rubberband filter", rb, "" if rb else "(optional) only for voice_fx viraj/deeper")
    row("fonts", os.path.exists(os.path.join(HERE, "assets", "fonts", "Anton-Regular.ttf")))
    try:
        import core
        g = core.gpu() is not None; row("GPU (OpenGL via glfw)", g, "" if g else "(optional) CPU fallback is slow (~1 s/frame)")
    except Exception as e: row("engine import", False, str(e))
    has_el = bool(os.environ.get("ELEVENLABS_API_KEY"))
    row("ELEVENLABS_API_KEY", has_el, "" if has_el else "(optional) not set -> `voice` uses the FREE edge-tts Hindi voice")
    try: __import__("edge_tts"); has_free = True
    except Exception: has_free = False
    row("a voice provider", has_el or has_free, "" if (has_el or has_free) else "-> pip install edge-tts (free) or set ELEVENLABS_API_KEY")
    try: print("  voice that `voice` will use:", "ElevenLabs" if tts_provider() == "elevenlabs" else "FREE edge-tts (hi-IN-MadhurNeural)")
    except SystemExit as e: row("KAHANI_TTS", False, f"-> {e}")
    row("ANTHROPIC_API_KEY", bool(os.environ.get("ANTHROPIC_API_KEY")), "(optional) only for `write`")
    print("\nall required checks passed" if ok else "\nfix the -- rows above")

def cmd_catalog(a):
    import xml.etree.ElementTree as ET
    A = os.path.join(ENGINE, "assets")
    rigs, layers, props = [], [], []
    for f in sorted(os.listdir(A)):
        if not f.endswith(".svg"): continue
        n = f[:-4]; root = ET.parse(os.path.join(A, f)).getroot()
        gids = [g.get("id") for g in root if g.tag.endswith("g") and g.get("id")]
        if root.get("data-origin"):
            parts = [g for g in gids if "@" not in g]
            swaps = {}
            for g in gids:
                if "@" in g: b, st = g.split("@", 1); swaps.setdefault(b, []).append(st)
            rigs.append((n, root.get("data-origin"), parts, swaps))
        elif n.startswith("prop_") or n in ("matka", "scooter", "phone_big", "haveli"): props.append(n)
        else: layers.append(n)
    print("RIGS (actors: \"rig\": name)  origin = feet/anchor point")
    for n, o, parts, swaps in rigs:
        print(f"  {n:14s} origin {o:9s} parts: {', '.join(parts)}")
        for b, st in swaps.items(): print(f"  {'':14s} {b}@: {' | '.join(st)}")
    print("\nSPRITE PROPS (\"type\": \"sprite\", \"name\": ...):\n  " + ", ".join(props))
    print("\nBACKGROUND LAYERS (used by sets): " + ", ".join(layers))
    import storyboard
    print("\nSETS (\"set\": ...): " + ", ".join(storyboard.SETS))
    print("CODE PROPS (\"type\": ...): sprite roti tarazu samosa money money_rain ego sparkles aura confetti hearts sweat pebble pile calendar meter bubble arrow photo_frame sofa rect text")

# ------------------------------------------------------------------ new / write / check
def next_index():
    os.makedirs(VIDEOS, exist_ok=True)
    nums = [int(d[:2]) for d in os.listdir(VIDEOS) if d[:2].isdigit()]
    return max(nums, default=0) + 1

def cmd_new(a, quiet=False):
    d = os.path.join(VIDEOS, f"{next_index():02d}_{slugify(a.story)}")
    os.makedirs(d, exist_ok=True)
    for f in ("script.json", "storyboard.json"):
        src = os.path.join(HERE, "templates", f)
        if not os.path.exists(os.path.join(d, f)): shutil.copy(src, os.path.join(d, f))
    S = json.load(open(os.path.join(d, "script.json"), encoding="utf-8")); S["title"] = a.story
    json.dump(S, open(os.path.join(d, "script.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    if not quiet:
        print(f"created {os.path.relpath(d, HERE)}\n  next: write research.md, script.json and storyboard.json (rules/), then\n  python kahani.py make {os.path.relpath(d, HERE)}")
    return d

def cmd_write(a, d=None):
    import writer
    d = d or cmd_new(a, quiet=True)
    step(f"Claude writes the script + storyboard for '{a.story}' -> {os.path.relpath(d, HERE)}")
    writer.write(a.story, d, notes=getattr(a, "notes", None))
    return d

def cmd_check(a, d=None):
    import checker
    d = d or resolve_dir(a.dir)
    errs, warns, info = checker.check(d)
    for w in warns: print("  warn:", w)
    for e in errs: print("  ERROR:", e)
    print("  " + info)
    if errs: raise SystemExit(f"check failed ({len(errs)} errors)")
    print("  check OK")

# ------------------------------------------------------------------ voice / preview / render / mix
def tts_provider(flag=None):
    """elevenlabs | free.  --tts flag > KAHANI_TTS env > auto (ElevenLabs when a key exists, else free)"""
    v = (flag or os.environ.get("KAHANI_TTS") or "auto").lower()
    if v in ("free", "edge", "edge-tts"): return "free"
    if v in ("elevenlabs", "el", "11labs"):
        if not os.environ.get("ELEVENLABS_API_KEY"): raise SystemExit("--tts elevenlabs needs ELEVENLABS_API_KEY in .env")
        return "elevenlabs"
    return "elevenlabs" if os.environ.get("ELEVENLABS_API_KEY") else "free"

def cmd_voice(a, d=None):
    d = d or resolve_dir(a.dir)
    if getattr(a, "audio", None):
        step("aligning your audio with Whisper (split per line + caption times)")
        r = subprocess.run([sys.executable, os.path.join(ENGINE, "split_vo.py"), d, os.path.abspath(a.audio)]); r.check_returncode()
        r = subprocess.run([sys.executable, os.path.join(ENGINE, "vo_timeline.py"), d]); r.check_returncode()
    else:
        import voice_el
        tts = tts_provider(getattr(a, "tts", None))
        if tts == "elevenlabs":
            step("ElevenLabs narration (one take, character timestamps)")
            mp3, al = voice_el.generate(d)
        else:
            import voice_free
            step("FREE Hindi narration (edge-tts, word timestamps) - set ELEVENLABS_API_KEY for the premium voice")
            mp3, al = voice_free.generate(d)
        dur, n = voice_el.timeline_from_alignment(d, mp3, al)
        print(f"  vo.wav {dur:.1f}s, {n} caption chunks -> timeline.json")
    tl = json.load(open(os.path.join(d, "timeline.json"), encoding="utf-8"))
    if not 38 <= tl["dur"] <= 60: print(f"  warn: duration {tl['dur']:.1f}s is outside 38-60 s - trim or extend the script")

def cmd_preview(a, d=None):
    import storyboard
    d = d or resolve_dir(a.dir)
    step("contact sheet (middle frame of every beat)")
    out, n = storyboard.contact_sheet(d)
    print(f"  {n} beats -> {os.path.relpath(out, HERE)}  (open it and check every beat before rendering)")

def cmd_render(a, d=None):
    d = d or resolve_dir(a.dir)
    step("render frames -> video_noaudio.mp4")
    t0 = time.time()
    custom = os.path.join(d, "story.py")
    if os.path.exists(custom):   # hand-written story module (advanced)
        subprocess.run([sys.executable, custom], check=True)
    else:
        import storyboard
        storyboard.render(d)
    print(f"  done in {time.time() - t0:.0f}s")

def cmd_mix(a, d=None):
    import mixer
    d = d or resolve_dir(a.dir)
    step("music + action sounds + voice -> final.mp4 (-14 LUFS) + final_phone.mp4")
    out = mixer.mix(d)
    print(f"  {os.path.relpath(out, HERE)}")

def cmd_make(a):
    if os.path.isdir(a.story) or os.path.isdir(os.path.join(VIDEOS, a.story)):
        d = resolve_dir(a.story)
    else:
        d = cmd_write(a)
    cmd_check(None, d)
    tl = os.path.join(d, "timeline.json")
    if a.force_voice or not os.path.exists(tl):
        cmd_voice(argparse.Namespace(audio=a.audio, tts=a.tts), d)
    else:
        print("\n== voice: timeline.json exists, reusing it (pass --force-voice to regenerate)")
    cmd_preview(None, d)
    cmd_render(None, d)
    cmd_mix(None, d)
    print(f"\nDONE -> {os.path.relpath(os.path.join(d, 'final.mp4'), HERE)}  (phone copy: final_phone.mp4)")

def main():
    load_env()
    ap = argparse.ArgumentParser(prog="kahani", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    sp.add_parser("doctor"); sp.add_parser("catalog")
    p = sp.add_parser("new"); p.add_argument("story")
    p = sp.add_parser("write"); p.add_argument("story"); p.add_argument("--notes", help="extra instructions for the writer")
    for n in ("check", "preview", "render", "mix"):
        p = sp.add_parser(n); p.add_argument("dir")
    p = sp.add_parser("voice"); p.add_argument("dir"); p.add_argument("--audio", help="use this audio file instead of TTS")
    p.add_argument("--tts", choices=["auto", "elevenlabs", "free"], help="voice provider (default auto: ElevenLabs if key, else free)")
    p = sp.add_parser("make"); p.add_argument("story", help="story name (writes everything) or an existing videos/ folder")
    p.add_argument("--audio"); p.add_argument("--notes"); p.add_argument("--force-voice", action="store_true")
    p.add_argument("--tts", choices=["auto", "elevenlabs", "free"])
    a = ap.parse_args()
    {"doctor": cmd_doctor, "catalog": cmd_catalog, "new": cmd_new, "write": cmd_write, "check": cmd_check, "voice": cmd_voice,
     "preview": cmd_preview, "render": cmd_render, "mix": cmd_mix, "make": cmd_make}[a.cmd](a)

if __name__ == "__main__":
    main()
