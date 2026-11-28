# QA before delivering

Run `python kahani.py preview <dir>` and open `contact.jpg` (one tile per beat). After the render, scrub `final.mp4`.

## Story
- [ ] Line 1 is the famous ending, spoken from 0 s; frame 0 shows the hero's face + action + caption.
- [ ] "पर सच्चाई तो ये है" lands between 7 and 13 s with a colour/music change.
- [ ] The modern mirror is concrete and Indian; the lesson never endorses lying/cheating.
- [ ] 45-56 s total (`kahani.py voice` warns outside 38-60 s).
- [ ] Last line = follow + share with a callback gag; the CTA phone starts ~0.75 s after "फ़ॉलो करो".

## Picture
- [ ] One beat per caption chunk; no beat holds longer than ~3 s (checker warns).
- [ ] No black blobs (gradient on `<ellipse>`), no missing eyes/mouths (checker validates swap states).
- [ ] Nothing covers a face: labels at y 250-600, caption at y 1600.
- [ ] Held props sit in the hand; characters stand on the ground/platform, not floating.
- [ ] One red word per caption; Roman spellings read naturally (KYUNKI, SACCHAI, NAHI).

## Sound
- [ ] Voice clear over music, -14 LUFS (the mixer normalises), true peak <= -1.5 dB.
- [ ] Only a handful of action sounds (pop, stamp, splash, clap, chime...). **No whoosh/swish/riser/hiss** - banned in
      `engine/audio_in.py` (`BANNED`).
- [ ] Listen once for mispronounced words; fix the Devanagari (nukta, spelling) and re-run `python kahani.py voice <dir>` (costs credits again).

## Deliver
- [ ] `final.mp4` (full quality) + `final_phone.mp4` (<30 MB) + `post.md` (title with emoji, 3-line description,
      hashtags, pinned comment). Template: `videos/02_pyaasa_kauwa/post.md`.
