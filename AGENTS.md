# AGENTS.md - instructions for AI coding agents (Antigravity, Gemini, Claude Code, Codex, Cursor)

This repo makes **45-56 s vertical Hindi moral-story Shorts** in a cut-paper puppet style: a famous school story
retold with a twist ("पर सच्चाई तो ये है...") and tied to modern Indian life, funny, with Hinglish captions and an
ElevenLabs Hindi narrator (or a free edge-tts Hindi voice when there is no key). Everything is driven by `python kahani.py`.

## The command
When the user says any of:
- **"Make video on hindi story -> <STORY>"** (e.g. `Make video on hindi story -> Pyaasa Kauwa`)
- "make a hindi story video about <STORY>", "/make-hindi-story <STORY>", or gives you a ready Hindi script

run this workflow end to end without stopping for confirmation (except where noted):

1. **Setup check** - `python kahani.py doctor`. If a required row fails, install (`pip install -r requirements.txt`)
   or tell the user what is missing (ffmpeg). `ELEVENLABS_API_KEY` in `.env` is optional - without it the free voice
   is used automatically; mention that once to the user. Never print or commit `.env`.
2. **Folder** - `python kahani.py new "<STORY>"` -> `videos/NN_slug/` with templates.
3. **Research** - look up the original story (web search if you have it): characters, plot, the moral taught in Indian
   schools, common Hindi title. Write `videos/NN_slug/research.md`: original story (5-8 lines), accepted moral,
   3 candidate twists, the chosen twist, the modern Indian mirror, the CTA callback gag.
   If the user gave their own script, skip invention: use their lines (fix only spelling/length).
4. **Script** - write `script.json` following `rules/SCRIPT_RULES.md` exactly (formula, 130-160 words, Devanagari, chunks
   with Roman UPPERCASE captions and one red word, CTA last line). Read `videos/02_pyaasa_kauwa/script.json` first.
5. **Storyboard** - run `python kahani.py catalog` and write `storyboard.json` following `rules/STORYBOARD_SPEC.md`:
   one beat per caption chunk, literal funny visuals, labels/stamps/counters for punchlines, `cta` block. Copy patterns from
   `videos/03_do_billiyan/storyboard.json`. Use only assets that exist; a missing human -> `person(...)` in
   `engine/gen_people.py`; a missing animal/object -> a new SVG rig per `rules/RIG_SPEC.md`.
6. **Validate** - `python kahani.py check videos/NN_slug` until it prints `check OK` (fix every ERROR; fix warnings
   unless there is a reason).
7. **Voice** - `python kahani.py voice videos/NN_slug`. With `ELEVENLABS_API_KEY`: ElevenLabs, one take, ~700 credits.
   Without a key: the FREE edge-tts voice `hi-IN-MadhurNeural` (no cost, needs internet; it auto-speeds up to keep the
   read <= 53 s). Force one with `--tts free` / `--tts elevenlabs`. If the user has their own audio file, use
   `--audio path.mp3`. Duration must be 38-60 s; if not, edit the script and re-voice.
8. **Preview** - `python kahani.py preview videos/NN_slug`, then OPEN `contact.jpg` and look at every tile:
   faces visible, nothing covering faces, props in hands, characters on the ground, every beat different. Fix the
   storyboard and preview again (cheap - no credits).
9. **Render + mix** - `python kahani.py render videos/NN_slug` then `python kahani.py mix videos/NN_slug`.
10. **Post kit** - write `videos/NN_slug/post.md` (3 Hinglish titles with emoji, 3-line description, 6-8 hashtags,
    pinned comment) like `videos/02_pyaasa_kauwa/post.md`.
11. **Report** - tell the user the path of `final.mp4` / `final_phone.mp4`, duration, beats, and anything you could not check.

Shortcut when the folder is already written: `python kahani.py make videos/NN_slug` (check -> voice -> preview -> render
-> mix). Fully automatic (needs `ANTHROPIC_API_KEY`): `python kahani.py make "<STORY>"` - Claude writes steps 3-5.

## Rules that matter most (the user's own feedback)
- Something new on screen every ~1.5 s. Funny, specific, literal visuals. Frame 0 = hero face + action.
- **No whoosh / swish / riser / hiss sound effects**, at most ~5-8 action sounds per video.
- Voice: ElevenLabs voice `P1bg08DkjqiVEzOn76yG` whenever `ELEVENLABS_API_KEY` is set (default `KAHANI_TTS=auto`).
  The free edge-tts voice is only the no-key fallback (or when the user asks for `--tts free`).
- Closing CTA like the Shorts: follow + share with a gag contact name.
- Never commit `.env`, API keys, or generated media other than the curated samples.

## Repo map
| path | what |
|---|---|
| `kahani.py` | the CLI (doctor, catalog, new, write, check, voice, preview, render, mix, make) |
| `engine/storyboard.py` | generic renderer for storyboard.json |
| `engine/core.py` | skia GPU canvas, SVG -> cut-paper sprites, puppet rigs, paper texture, captions |
| `engine/scenes.py`, `engine/village.py` | sky/river/water, village panorama, code props (roti, tarazu, money...) |
| `engine/voice_el.py` | ElevenLabs with-timestamps -> vo.wav + timeline.json |
| `engine/voice_free.py` | free edge-tts Hindi voice (no key) -> same alignment format |
| `engine/split_vo.py`, `vo_timeline.py`, `asr.py` | external-audio path (Whisper alignment) |
| `engine/mixer.py`, `audio_in.py`, `voicefx.py` | synthesised Indian music bed + action sounds + loudness |
| `engine/cta.py` | closing follow/share phone |
| `engine/gen_*.py`, `engine/assets/*.svg` | asset generators and the puppet/background library |
| `engine/stories/*.py` | hand-coded versions of the 3 sample videos (advanced reference) |
| `rules/` | style study, script rules, storyboard spec, rig spec, QA |
| `videos/0N_*` | samples: script, storyboard/timeline, post.md, sample.mp4 |
