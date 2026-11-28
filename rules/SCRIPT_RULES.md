# Script rules (script.json)

The channel: famous school stories (Panchatantra, Jataka, Akbar-Birbal, Aesop as taught in India) retold with a
twist and tied to modern Indian life. Funny, specific, never preachy. 45-56 s.

## The formula (every video)
| # | Beat | Example (Pyaasa Kauwa) |
|---|---|---|
| 1 | **Famous ending in one line**, spoken from 0 s | प्यासे कौवे ने मटके में कंकड़ डाले, पानी ऊपर आया, और पूरी दुनिया ने ताली बजाई। |
| 2 | **The accepted moral** ("hume sikhaya gaya", "sabne bola") | हमें सिखाया गया, जहाँ चाह, वहाँ राह। |
| 3 | **Twist line at 7-13 s**: "पर सच्चाई तो ये है, ..." | पर सच्चाई तो ये है, कि बेचारे ने पूरी दोपहर लगा दी। |
| 4 | **Hidden reading** with comic specifics (numbers, absurd details) | तीन सौ बारह कंकड़, और मिला क्या? दो घूँट पानी। |
| 5 | **Modern Indian mirror** (1-2 concrete everyday examples) | टूटी स्क्रीन पे टेप, टेप पे टेप, तीन साल से। |
| 6 | **Lesson**: "X अच्छी चीज़ है, पर हर बार X ज़रूरी नहीं" + a punchline that calls back to the story image | कभी कभी, बस एक बार ऊपर उड़ के देखो, तालाब पास में ही होता है। |
| 7 | **CTA**: "ऐसी और उल्टी कहानियों के लिए फ़ॉलो करो, और ये उस <दोस्त/भाई/...> को भेजो, जो <callback gag>।" | ...जो आज भी टेप वाला फ़ोन चला रहा है। |

- Twists reframe the moral (honesty vs naivety, effort vs timing, cleverness vs kindness, unity vs ego). Never endorse
  lying, cheating, violence or hurting anyone. No politics, religion jokes, caste, real people or brands.
- Comedy: specific numbers ("312 kankad", "bees kick", "das saal ka case"), one sight gag per line, a callback in the CTA.
- 10-13 lines, **130-160 words** (ElevenLabs reads ~2.8 words/s -> 48-56 s). Short sentences; commas where the
  narrator should breathe.

## Writing the Hindi line (`hi`)
- Devanagari only. English words in Devanagari (इंटरव्यू, ऑफ़िस, फ़ॉलो). Numbers as words (तीन सौ बारह, not 312).
- Use nuktas where natural (ज़िंदगी, ग़लत, फ़ीस) - the voice pronounces them.
- End sentences with "।" or "?". One line = one or two short sentences.

## Captions (`chunks`)
Each line is split into caption chunks: `[devanagari words, "ROMAN CAPTION", [red word index]]`.
- Chunk word counts must add up exactly to the line's word count (`python kahani.py check` verifies).
- Roman Hinglish, UPPERCASE, the way an Indian types on WhatsApp: KYUNKI, SACCHAI, NAHI, ZAROORI, HAI.
- 2-4 words per chunk (max 5-6 only for the CTA), exactly **one red word** = the stressed word. Digits are allowed in
  captions ("312 KANKAD").

## Other fields
```json
{"title": "...", "voice_id": "P1bg08DkjqiVEzOn76yG", "voice_fx": "none", "speed": 1.0, "lead": 0.12, "tail": 1.2,
 "lines": [{"hi": "...", "chunks": [["...", "...", [0]]]}]}
```
- `speed` 1.0-1.08 tempo (no pitch change) if the take runs long; `voice_fx`: `none` (default) | `warm` | `viraj` (deeper,
  -2 semitones, needs ffmpeg rubberband) | `deeper`.
- `stability` / `similarity` / `style` (optional) are passed to ElevenLabs voice settings.
- `free_voice` / `free_rate` / `free_pitch` / `free_max_seconds` (optional) tune the free edge-tts voice (setting
  `free_rate` turns off its automatic speed-up).

## Story ideas that fit the cast
Pyaasa Kauwa (done), Do Billiyan aur Bandar (done), Imandar Lakadhara (done), Chiti aur Tidda, Bandar aur Magarmach,
Sher aur Chuha, Kachhua aur do Hans, Lalchi Kutta, Lakdiyon ka Gattha, Birbal ki Khichdi, Shekhchilli ka Matka,
Khargosh aur Kachhua, Lomdi aur Angoor, Sone ka Anda. New animals need a new rig (rules/RIG_SPEC.md).
