# Storyboard spec (storyboard.json)

The renderer (`engine/storyboard.py`) turns a list of **beats** into a 1080x1920, 30 fps video. A beat starts on a
caption chunk and lasts until the next beat. **House rule: one beat per caption chunk (something new every ~1.5 s).**
Worked example with every feature: `videos/03_do_billiyan/storyboard.json`. List of rigs/props: `python kahani.py catalog`.

## Top level
```json
{"paper_seed": 7,
 "caption": {"y": 1600, "size": 78},
 "cta": {"at": [13, 1], "delay": 0.75, "contact": "SAMOSA CHOR BHAI", "gag": "samosa"},
 "music": [{"t": 0, "mood": "warm"}, {"at": [3, 0], "mood": "mystery"}, {"at": [8, 0], "mood": "modern"}, {"at": [12, 0], "mood": "resolve"}],
 "beats": [ ... ]}
```
- `cta.at` = the "FOLLOW KARO" chunk of the last line; the phone rises `delay` s later. `gag`: `tape` | `samosa` | null.
  `contact` = funny name shown on the share sheet (callback to the story).
- `music` optional (auto if missing): moods `warm` (story), `mystery` (twist), `modern` (today's mirror), `resolve` (lesson), `silence`.

## Beat
```json
{"at": [line, chunk],        // 1-based line, 0-based chunk  (or "t": seconds)
 "note": "what happens",
 "set": "village",           // background, see Sets
 "set_opts": {...},
 "camera": {"cx": 540, "cy": 1150, "z": [2.0, 2.2], "shake": 0},
 "actors": [ ... ],          // puppets, drawn inside the set (camera applies)
 "props": [ ... ],           // code/SVG props inside the set, sorted with actors by "z"
 "screen_props": [ ... ],    // props drawn on top in screen coordinates (no camera)
 "labels": [{"text": "MERI!", "x": 300, "y": 560, "size": 90, "color": "red", "rot": -8, "at": 0.0, "pulse": false}],
 "stamp": {"text": "BIK GAYA", "x": 540, "y": 820, "rot": -10, "fill": true, "size": 100, "at": 0.0},
 "counter": {"from": 1, "to": 312, "prefix": "", "suffix": " KANKAD", "x": 540, "y": 520, "size": 180, "dur": 0.6},
 "sfx": [["pop", 0.3, 0.22]]}   // [family, seconds after beat start, gain] - max ~5-8 per video
```
**Animated values** (any number field marked *anim*): `5` constant, `[a, b]` eased from a to b over the beat,
`[[t, v], [t, v], ...]` keyframes in seconds from the beat start.

Colors: `red` `ink` `blue` `green` `white` `gold` `brown` or `[r, g, b]`. Labels sit at y 250-600 (top) - never over a
face; captions own y ~1600.

## Sets
| set | coordinates | set_opts | notes |
|---|---|---|---|
| `village` | **world 2400x1920**: chabutra (stone platform) x 280-780 top y 1300; neem tree trunk x 1180-1350; pond centre (1930, 1390) water line y 1420 | `tod` 0..1 (noon->dusk, anim), `matka` true (pot on platform at 380,960; rim 530,1022), `pond` true, `sun` [x,y], `heat` | camera `cx,cy,z` = world point at screen centre + zoom (default 540,1150,2.0). Actors with `"in_water": true` sit in the pond behind the water lip |
| `river` | world 1080x1920: water y 990-1260 (lip 1176), bank y > 1240 | `tod` day/golden/dusk/night, `tod_to`, `tod_mix`, `glow` [x,y,r,a], `stars`, `sun` | `in_water` actors stand in the river (Jal Devta waist at y 1196) |
| `plain` | screen | `color` [r,g,b], `stripes`, `floor` y, `floor_color` | for close-ups / graphics |
| `office` | screen | `floor`, `desk` | window city view, framed certificate, clock |
| `room` | screen | - | office wall + wooden floor at y 1500 (homes) |
| `street` | screen | - | city street, road y 1340+ |
| `court` | screen | `sign` | judge bench, emblem |
| `haveli` | screen | `pos` [x,y], `s`, `color` | ancestral house |
| `blackboard` | screen | `lines` [[text, start_s, size, y], ...] chalk text written on | school moral |
| `topdown_pot` | screen | `level` 0..1 (anim) | looking down into a matka, water disc |
| `phone` | screen | `tapes` [[start_s, x, y, rot], ...], `cracks` | big cracked phone (tape gags) |
| `rays` | screen | `color` | sunburst for "champion"/reveal moments |

Screen sets also accept `camera` (zoom around cx,cy) and `set_opts.tint` [r,g,b] (multiply).

## Actors
```json
{"rig": "bandar", "x": 880, "y": 1330, "s": 0.7, "flip": false, "rot": 0, "z": 0, "phase": 0,
 "pose": {"eyes@": "smug", "mouth@": "grin", "coat@": "lawyer", "armF_up": -150, "armF_lo": -10},
 "keys": {"armF_up": [[0, -10], [0.4, -60]]},
 "anim": {"blink": true, "breathe": true, "tail": true, "head_bob": 3, "talk": false, "chew": false, "pant": false,
          "flap": false, "clap": false, "shake_head": false, "kick": false, "bob": 0, "hop": 0},
 "enter": "drop | rise | pop | slide_left | slide_right",
 "in_water": false, "clip_y": null, "alpha": 1.0,
 "hold": {"type": "tarazu", "part": "armF_lo", "at": [363, 520], "rod": 300, "s": 0.78, "tilt": [[0, 0], [0.4, 14]], "left": 0.55, "right": 0.45}}
```
- `x, y` = where the rig's **origin** (feet / waist anchor, see catalog) lands. `x`/`y` are *anim* (walks, rises).
- `pose`: part angles in degrees (positive = clockwise; arms hang down at 0, -90 = straight out to the puppet's side,
  -170 = raised) and swap states `eyes@`, `brows@`, `mouth@`, `beak@`, `axe@`, `prop@`, `coat@` (null = hidden).
  Counter-rotate a held swap prop with `"axe@gold": -(arm angles)`.
- People (`raju` `hr` `dost` `boss` `neighbor` `bhai_bada` `bhai_chhota` `lakadhara`): parts torso, head, legs,
  armB_up/armB_lo, armF_up/armF_lo, handF; eyes open|shut|happy|wide|side|sad|angry|smug; brows neutral|sad|angry|up;
  mouth neutral|smile|open|sad|smirk|grin; prop@ bulb|paper|phone|stamp.
- `hold`: draws a code prop in a hand (`part` + local point `at`), kept level; `rod` lifts it on a stick.
- Typical scales: people 0.6-0.95 (screen sets), cats 0.55-0.7 on the chabutra, crow 0.7-0.85, monkey 0.62-1.45.

## Props (`props` / `screen_props`)
`type` + `x, y, s, rot` (anim) + `from` (start delay) + `pop` (scale-in) + `fall` [y0, y1] + `z`:
`sprite` (`name` = SVG in engine/assets: prop_axe_gold, prop_mango, prop_bulb, matka, scooter...), `roti` (`r`, `frac`,
`start`), `tarazu` (`tilt`, `wobble`, `left`, `right` 0..1 roti size), `samosa`, `money`, `money_rain` (`src`, `dst`, `n`),
`ego` (`r` anim), `sparkles` (`n`, `spread`), `aura` (`r`, `a`), `confetti`, `hearts`, `sweat`, `pebble` (`r`), `pile`
(`n` anim), `calendar` (`items`, `step`, `top`), `meter` (`label`, `from`, `to`, `color`), `bubble` (`text`, `cross` s),
`arrow` (`src`, `via` [[x,y],[x,y]], `dst`), `photo_frame` (`rig`, `pose`, `rig_s`), `sofa` (`w`), `rect` (`w`, `h`,
`color`), `text` (`text`, `size`, `color`).

## Beat checklist
- Frame 0 shows the hero's face + the action + a caption (first beat).
- Every beat changes something visible: cut, new framing, new sticker, counter, prop slap, expression swap.
- Literal visuals: if the line says "312 kankad", show a pile and a 312 counter.
- Same character keeps the same rig, colours and side of frame across beats (screen direction).
- Run `python kahani.py preview <dir>` and look at contact.jpg before rendering.
