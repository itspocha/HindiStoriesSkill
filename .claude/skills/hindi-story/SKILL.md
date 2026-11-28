---
name: hindi-story
description: Make a 45-56 s vertical Hindi moral-story Short (cut-paper puppets, "par sacchai to ye hai" twist, modern Indian mirror, Hinglish captions with one red word, ElevenLabs Hindi voice or a free edge-tts fallback, follow/share CTA) with this repo's `python kahani.py` pipeline. Use whenever the user says "Make video on hindi story -> X", asks for a kahani / Panchatantra / moral story Short, gives a Hindi script to animate, or wants to fix or re-render one of the videos in videos/.
---

Follow `AGENTS.md` in the repo root (the full step list and house rules) and the specs in `rules/`:
`SCRIPT_RULES.md` (script.json), `STORYBOARD_SPEC.md` (storyboard.json), `RIG_SPEC.md` (new characters), `QA.md`.
Worked examples: `videos/02_pyaasa_kauwa/script.json`, `videos/03_do_billiyan/storyboard.json`.
Always: `python kahani.py check` before spending ElevenLabs credits, `python kahani.py preview` and look at contact.jpg before rendering.
