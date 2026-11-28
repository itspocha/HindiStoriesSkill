---
description: Make a 45-56 s Hindi moral-story Short end to end (research -> script -> storyboard -> voice (ElevenLabs or free) -> render -> mix). Usage - /make-hindi-story Pyaasa Kauwa
---

Make video on hindi story -> {{input}}

1. Read `AGENTS.md` (the full workflow) and the files it points to in `rules/`.
2. Run `python kahani.py doctor`; fix or report missing requirements.
3. Run `python kahani.py new "{{input}}"` and note the folder it prints.
4. Research the story (use web search / the browser if available) and write `research.md` in that folder.
5. Write `script.json` per `rules/SCRIPT_RULES.md` (model it on `videos/02_pyaasa_kauwa/script.json`).
6. Run `python kahani.py catalog`, then write `storyboard.json` per `rules/STORYBOARD_SPEC.md` (model it on `videos/03_do_billiyan/storyboard.json`), one beat per caption chunk.
7. Run `python kahani.py check <folder>` until it prints `check OK`.
8. Run `python kahani.py voice <folder>` (ElevenLabs if ELEVENLABS_API_KEY is in .env, otherwise the free edge-tts Hindi voice).
9. Run `python kahani.py preview <folder>`, open `contact.jpg`, fix any beat that looks wrong, preview again.
10. Run `python kahani.py render <folder>` and `python kahani.py mix <folder>`.
11. Write `post.md`, then report the paths of `final.mp4` and `final_phone.mp4`.
