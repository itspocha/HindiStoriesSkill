# hindi-story - Hindi moral-story Shorts, made by one command

Turn a famous school story (Pyaasa Kauwa, Do Billiyan aur Bandar, Imandar Lakadhara...) into a finished **45-56 s
vertical Short** for an Indian audience:

- cut-paper puppet animation (white cut edges, paper texture, split-pin joints) rendered by code, no AI images
- the story is retold with a twist - *"पर सच्चाई तो ये है..."* - and tied to modern Indian life, funny, a new thing on
  screen every ~1.5 s
- deep Hindi narration from **ElevenLabs** (one API call) - or, with **no API key at all**, a **free** Microsoft neural
  Hindi voice (edge-tts) - with word-synced **Hinglish captions** and one red word
- synthesised Indian music bed (tanpura + bansuri + santoor), only a few action sounds, **-14 LUFS**
- a closing **follow + share** phone animation like the big Shorts channels

In an agent IDE (Google **Antigravity**, Claude Code, Cursor, Codex) you just type:

```
Make video on hindi story -> SAMOSA CHOR BHAI
```

and the agent researches the story, writes the script and storyboard, voices it, previews it, renders and mixes it.

---

## Sample videos (in this repo)

| | video | made with | what it shows |
|---|---|---|---|
| 01 | [Imandar Lakadhara](videos/01_lakadhara/sample.mp4) | hand-coded story (`engine/stories/lakadhara.py`), free Chatterbox voice | the first pilot, river + office |
| 02 | [Pyaasa Kauwa](videos/02_pyaasa_kauwa/sample.mp4) | hand-coded story (`engine/stories/kauwa.py`), ElevenLabs | 38 beats, "312 kankad", tape-phone CTA |
| 03 | [Do Billiyan aur Bandar](videos/03_do_billiyan/sample.mp4) | **`storyboard.json` only** (the generic pipeline) + ElevenLabs | 42 beats, tarazu, court, samosa CTA |
| 03 free | [same video, FREE voice](videos/03_do_billiyan/sample_free_voice.mp4) | same storyboard, **no API key** - edge-tts `hi-IN-MadhurNeural` | compare the free voice with ElevenLabs |

Contact sheet of video 03 (`python kahani.py preview videos/03_do_billiyan` - the middle frame of every beat):

![03 contact sheet](docs/images/contact_03_storyboard.jpg)

<details><summary>Video 02 and 01 contact sheets</summary>

![02](docs/images/contact_02_kauwa.jpg)
![01](docs/images/contact_01_lakadhara.jpg)
</details>

---

## 1. Setup (once)

Requirements: **Python 3.10+**, **ffmpeg** on PATH, internet for the voice. An **ElevenLabs API key** is optional: without
it the free Hindi voice is used (see [Voice: ElevenLabs or free](#voice-elevenlabs-or-free)). A GPU with OpenGL makes rendering
~40x faster (any NVIDIA/AMD/Intel GPU from the last 8 years); without it the engine falls back to CPU.

```bash
git clone <this repo> hindi-story
cd hindi-story
python -m venv .venv
# Windows: .venv\Scripts\activate      macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env        # Windows: copy .env.example .env
# optional: open .env and paste your ELEVENLABS_API_KEY (leave it empty = free voice). ANTHROPIC_API_KEY is optional too
python kahani.py doctor
```

ffmpeg: Windows `winget install Gyan.FFmpeg`, macOS `brew install ffmpeg`, Ubuntu `sudo apt install ffmpeg`.

`doctor` output on the dev machine (GTX 1650, Windows 11):
```
python 3.14.7
  [OK] numpy
  [OK] cv2
  [OK] skia
  [OK] soundfile
  [OK] requests
  [OK] glfw
  [OK] edge_tts
  [OK] faster_whisper
  [--] anthropic (optional) only for `kahani.py write`
  [OK] ffmpeg
  [OK] ffmpeg rubberband filter
  [OK] fonts
  [OK] GPU (OpenGL via glfw)
  [--] ELEVENLABS_API_KEY (optional) not set -> `voice` uses the FREE edge-tts Hindi voice
  [OK] a voice provider
  voice that `voice` will use: FREE edge-tts (hi-IN-MadhurNeural)
  [--] ANTHROPIC_API_KEY (optional) only for `write`
```
(the key rows turn `[OK]` once `.env` is filled in; with an ElevenLabs key the last line says `ElevenLabs`)

### .env
| key | needed for | notes |
|---|---|---|
| `KAHANI_TTS` | `voice` | `auto` (default: ElevenLabs if a key is set, else free), `elevenlabs`, or `free` |
| `ELEVENLABS_API_KEY` | `voice` | optional - elevenlabs.io -> Settings -> API keys. Empty = free voice |
| `ELEVENLABS_VOICE_ID` | `voice` | default `P1bg08DkjqiVEzOn76yG` (deep, calm Hindi storyteller - the channel voice) |
| `ELEVENLABS_MODEL` | `voice` | default `eleven_v4`, falls back to `eleven_v3` then `eleven_multilingual_v2` |
| `KAHANI_FREE_VOICE` | free voice | `hi-IN-MadhurNeural` (male) or `hi-IN-SwaraNeural` (female) |
| `KAHANI_FREE_RATE` / `KAHANI_FREE_PITCH` | free voice | `+8%` / `-6Hz` (faster / deeper). The speed is raised automatically (max +35%) if the read is over 53 s |
| `ANTHROPIC_API_KEY` | `write` / `make "<story>"` | optional - only for fully automatic script writing outside an agent IDE |
| `KAHANI_LLM_MODEL` | `write` | default `claude-opus-5-5` |
| `KAHANI_CPU` | render | `1` forces CPU rendering |

`.env` is git-ignored. Never commit it.

### Voice: ElevenLabs or free
| | ElevenLabs (premium) | Free (edge-tts) |
|---|---|---|
| key | `ELEVENLABS_API_KEY` | none |
| cost | ~700 credits per video | free (uses Microsoft Edge's online read-aloud voices) |
| voice | `P1bg08DkjqiVEzOn76yG` - deep, emotional storyteller (the channel voice) | `hi-IN-MadhurNeural` - clear, natural, but flatter |
| timing | character timestamps | word timestamps (same exact caption sync) |
| use | `KAHANI_TTS=auto` + key, or `--tts elevenlabs` | no key, or `--tts free` |

Hear both: [ElevenLabs](videos/03_do_billiyan/sample.mp4) vs [free](videos/03_do_billiyan/sample_free_voice.mp4) - same storyboard.
Real output of the free path (video 03 script, no key):
```
== FREE Hindi narration (edge-tts, word timestamps) - set ELEVENLABS_API_KEY for the premium voice
  free voice (edge-tts): hi-IN-MadhurNeural, rate +8%, pitch -6Hz, 714 characters ...
  63.9s spoken > 53s -> re-reading at rate +31%
  153 word timings
  vo.wav 52.0s, 48 caption chunks -> timeline.json
```
Any other voice (your own recording, another TTS): `python kahani.py voice <dir> --audio file.mp3` (Whisper aligns it).

---

## 2. Make a video

### A) In Antigravity / Claude Code / Cursor (recommended)

Open the folder and type one of:
```
Make video on hindi story -> Lalchi Kutta
/make-hindi-story Sher aur Chuha
Make video on hindi story -> <paste your own Hindi script here>
```
The agent follows [`AGENTS.md`](AGENTS.md): doctor -> new folder -> research.md -> script.json -> storyboard.json ->
check -> voice (ElevenLabs or free) -> preview (it looks at the contact sheet and fixes beats) -> render -> mix -> post.md.
Antigravity picks up `.agent/workflows/make-hindi-story.md` (slash command) and `.agent/rules/hindi-story.md`;
Claude Code picks up `CLAUDE.md`, `.claude/commands/` and `.claude/skills/hindi-story`.

### B) Fully automatic from the terminal (needs `ANTHROPIC_API_KEY`; `ELEVENLABS_API_KEY` optional)
```bash
pip install anthropic
python kahani.py make "Lalchi Kutta"
```
Claude writes `research.md`, `script.json` and `storyboard.json` (it is given the rules, the asset catalog and video 03 as
an example; `kahani.py check` errors are fed back for up to 3 attempts), then the rest runs as below.

### C) Step by step (what the agent runs)
```bash
python kahani.py new "Lalchi Kutta"            # -> videos/04_lalchi_kutta/ (template script.json + storyboard.json)
#   write research.md, script.json, storyboard.json  (rules/SCRIPT_RULES.md, rules/STORYBOARD_SPEC.md)
python kahani.py check   videos/04_lalchi_kutta
python kahani.py voice   videos/04_lalchi_kutta    # ElevenLabs or free voice -> vo.wav + timeline.json  (--tts free|elevenlabs)
python kahani.py preview videos/04_lalchi_kutta    # contact.jpg - look at it!
python kahani.py render  videos/04_lalchi_kutta    # video_noaudio.mp4
python kahani.py mix     videos/04_lalchi_kutta    # final.mp4 + final_phone.mp4
# or, once the folder is written:
python kahani.py make videos/04_lalchi_kutta
```

Real output of `python kahani.py make` on the storyboard version of video 03 (timeline already voiced):
```
  13 lines, 153 words (~56s), 48 captions, 41 beats, 5 sfx
  check OK

== voice: timeline.json exists, reusing it (pass --force-voice to regenerate)

== contact sheet (middle frame of every beat)
  42 beats -> videos\_test03\contact.jpg  (open it and check every beat before rendering)

== render frames -> video_noaudio.mp4
  done in 107s

== music + action sounds + voice -> final.mp4 (-14 LUFS) + final_phone.mp4
  videos\_test03\final.mp4

DONE -> videos\_test03\final.mp4  (phone copy: final_phone.mp4)
```
Measured loudness of that file: **-14.2 LUFS integrated, LRA 2.4 LU**.

### What each step produces
| step | files in `videos/NN_slug/` | time (GTX 1650) | cost |
|---|---|---|---|
| `new` | `script.json`, `storyboard.json` (templates) | instant | - |
| write (agent or `write`) | `research.md`, `script.json`, `storyboard.json` | 1-3 min | LLM tokens if `write` |
| `check` | - (prints errors/warnings) | 1 s | - |
| `voice` | `vo_full_elevenlabs.mp3` (or `vo_full_free.mp3`), `vo_alignment.json`, `vo.wav`, `timeline.json` | ElevenLabs ~20-40 s (estimate); free ~15 s (measured) | ~700 ElevenLabs credits (153 words, measured on 02/03), or free |
| `preview` | `contact.jpg` | ~40 s (first run also bakes sprites ~1 min) | - |
| `render` | `video_noaudio.mp4` (1080x1920, 30 fps) | ~110 s for 55 s | - |
| `mix` | `mix.wav`, `final.mp4`, `final_phone.mp4` (<30 MB) | ~20 s | - |

`check` catches problems before you spend credits, for example:
```
  ERROR: beat 26 (MERA! MERA!): bhai_bada has no eyes@angry (has: happy, open, sad, shut, side, smug, wide)
  warn: beat 12 holds 4.1s - split it (rule: something new every ~1.5 s)
  13 lines, 153 words (~56s), 48 captions, 41 beats, 5 sfx
```

---

## 3. How it works

```
story name / script
   |  research.md  (agent or Claude)
   v
script.json  ---- 10-13 Devanagari lines + Hinglish caption chunks (one red word)
   |  kahani.py voice  -> ElevenLabs /with-timestamps (one take)  or  free edge-tts with word boundaries
   v
vo.wav + timeline.json  ---- exact line & caption times from the character / word alignment
   |
storyboard.json  ---- one beat per caption chunk: set + camera + puppets (pose/anim) + props + stickers
   |  kahani.py preview / render  -> engine/storyboard.py (skia on the GPU, cut-paper sprites, paper texture, captions, CTA phone)
   v
video_noaudio.mp4
   |  kahani.py mix  -> music moods (warm / mystery / modern / resolve) + few action sounds + voice, -14 LUFS
   v
final.mp4 + final_phone.mp4
```

A beat, from `videos/03_do_billiyan/storyboard.json`:
```json
{"at": [5, 2], "set": "plain", "set_opts": {"color": [226, 150, 120], "floor": 1380},
 "actors": [{"rig": "bandar", "x": 500, "y": 1870, "s": 1.45,
   "pose": {"eyes@": "happy", "mouth@": "grin", "armF_up": -168, "armF_lo": -4}, "anim": {"chew": true},
   "hold": {"type": "tarazu", "part": "armF_lo", "at": [363, 520], "rod": 300, "s": 0.78,
            "tilt": [[0, 14], [0.5, -12]], "left": [0.55, 0.38], "right": 0.45}}],
 "labels": [{"text": "CHOMP", "x": 540, "y": 250, "size": 84}], "sfx": [["pop", 0.15, 0.22]]}
```
= on the 3rd caption of line 5 the monkey chews, the tarazu swings from +14 deg to -12 deg while the left roti shrinks,
and a "CHOMP" sticker pops in with a soft pop sound.

### Asset library (`python kahani.py catalog`)
- **Puppets:** lakadhara (woodcutter), jaldevta (river god), kauwa (crow), billi_orange / billi_grey (cats), bandar
  (monkey, optional lawyer coat), bhains (buffalo), people: raju, hr, dost, boss, neighbor, bhai_bada, bhai_chhota -
  plus `person(...)` to generate any Indian man/woman (saree, blazer, bun, glasses, bindi...).
- **Sets:** village panorama (matka, neem tree, pond), river, office, room, street, court, haveli, blackboard,
  top-down pot, cracked phone, plain, sunburst.
- **Props:** axes (gold/silver/iron), mango, bulb, offer letter, matka, scooter, roti, tarazu, samosa, money rain,
  EGO balloon, sparkles, aura, confetti, hearts, sweat, pebbles, calendar flip, meter, speech bubble, dotted arrow, photo frame, sofa.
- New characters: [`rules/RIG_SPEC.md`](rules/RIG_SPEC.md) (copy the closest rig; keep part names).

### Rules the pipeline enforces
[`rules/STYLE_STUDY.md`](rules/STYLE_STUDY.md) (measured from 6 reference videos), [`rules/SCRIPT_RULES.md`](rules/SCRIPT_RULES.md),
[`rules/STORYBOARD_SPEC.md`](rules/STORYBOARD_SPEC.md), [`rules/QA.md`](rules/QA.md). The short version: famous ending at 0 s
-> accepted moral -> "par sacchai to ye hai" at 7-13 s -> funny hidden reading -> modern Indian mirror -> "har baar X
zaroori nahi" lesson -> follow/share CTA with a callback gag. New visual every ~1.5 s. No whoosh/hiss sounds.

### Using audio you already have
```bash
python kahani.py voice videos/04_lalchi_kutta --audio my_take.mp3   # Whisper aligns it (pip install faster-whisper)
```

---

## 4. Repo layout
```
kahani.py                 CLI
AGENTS.md                 agent workflow for "Make video on hindi story -> X" (+ GEMINI.md, CLAUDE.md)
.agent/                   Antigravity workflow + rule
.claude/                  Claude Code command + skill
rules/                    style study, script rules, storyboard spec, rig spec, QA
templates/                starting script.json / storyboard.json
engine/
  storyboard.py           generic renderer        core.py      skia GPU canvas, rigs, sprites, captions, paper
  scenes.py village.py    sets + code props       cta.py       follow/share phone
  voice_el.py             ElevenLabs + timestamps mixer.py     music + sfx + loudness + mux
  voice_free.py           FREE edge-tts Hindi voice (no key, word timestamps)
  audio_in.py sfx2.py     synthesised music/foley voicefx.py   optional deeper-voice chain
  split_vo.py vo_timeline.py asr.py               external audio -> timeline (Whisper)
  checker.py writer.py    validation, optional Claude writer
  gen_*.py assets/*.svg   asset generators + the puppet/background library
  stories/*.py            hand-coded versions of the samples (advanced reference)
assets/fonts/             Anton + Poppins (SIL OFL)
videos/0N_*/              samples: script.json, timeline.json, storyboard.json (03), post.md, sample.mp4, contact.jpg
                          (03 also has sample_free_voice.mp4 = the same video with the free voice)
```

## 5. Troubleshooting
| problem | fix |
|---|---|
| `ElevenLabs 401` | wrong/missing `ELEVENLABS_API_KEY` in `.env` |
| `ElevenLabs 400/422 ... model` | set `ELEVENLABS_MODEL=eleven_v3` (or `eleven_multilingual_v2`) |
| render is very slow, log says "rendering on CPU" | install `glfw` and GPU drivers; on headless Linux use a desktop session or `xvfb-run` |
| black blobs on a new rig | gradient on an `<ellipse>` - use a solid fill (rules/RIG_SPEC.md) |
| caption timing off on external audio | use a cleaner take, or `ELEVENLABS` voice (exact timestamps) |
| video longer than 56 s | trim the script (130-160 words) or set `"speed": 1.06` in script.json and re-run `voice` |

## Credits & licences
- Fonts: Anton, Poppins - SIL Open Font License (`assets/fonts/OFL.txt`).
- All puppets, sets and props are original SVGs drawn for this project; music and sound effects are synthesised by code.
- Sample 01 narration: Chatterbox (MIT) cloning an IndicTTS (IIT Madras, CC BY 4.0) reference. Samples 02-03: ElevenLabs.
- Reference videos used only for the style study (numbers in `rules/STYLE_STUDY.md`); none of their media is included.
