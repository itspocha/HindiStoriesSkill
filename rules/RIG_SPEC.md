# Puppet rig spec (new characters)

Every character is one SVG in `engine/assets/<name>.svg`. The engine bakes each top-level `<g id>` into a cut-paper
sprite (white wobbly edge + soft shadow, cached in `engine/cache/`) and rotates parts around their pivots.

## Rules
1. Root: `<svg xmlns="http://www.w3.org/2000/svg" data-origin="X,Y" viewBox="0 0 W H">` - `data-origin` = the point
   that storyboards place at `x, y` (feet for standing characters, waist on the water line for swimmers).
2. Every top-level `<g id="...">` is a part, drawn in document order (back to front).
   - `data-pivot="x,y"` rotation point in svg units (rest pose).
   - `data-parent="torso"` -> the part follows its parent (arm_lo follows arm_up follows torso). The root part has no parent.
   - `data-noedge="1"` (no white cut edge - thin line eyes/mouths), `data-noshadow="1"` (facial features).
3. Swap states: ids with `@` -> `eyes@open`, `eyes@shut`, `mouth@smile`, `prop@bulb`... Only one state per base is drawn,
   chosen by the pose (`"eyes@": "shut"`). For `eyes`, `mouth`, `brows` the FIRST state in the file is the default;
   other bases (`prop`, `axe`, `coat`, `beak`...) are hidden unless the pose names a state. Always provide `eyes@shut`
   (or `eyes@calm`) - blinking uses it.
4. Big heads (~1/4 of the body), flat colour fills, 2-3 tones per part, a few detail strokes. Brown/wheat skin tones for
   Indian characters. Add split-pin joints (small `#c9a45c` circles) at shoulders/elbows.
5. skia's SVG renderer: **no gradients on `<ellipse>`** (renders black - use solid fills or paths), never give a group
   the same id as a gradient, no filters/masks/text. `<path>`, `<rect>`, `<circle>`, `<ellipse>` with solid fill,
   linearGradient on paths are fine.
6. Anton has no arrow/emoji glyphs - write words.

## Part names the animations understand
| anim | parts it drives |
|---|---|
| breathe | `torso` / `body` |
| blink | `eyes@shut` (`eyes@calm` for the Devta) |
| talk / chew | `mouth@open` / `mouth@chew` |
| pant | `beak@open` / `beak@closed` |
| flap | `wingF`, `wingB` |
| clap | `armF_up`, `armF_lo`, `armB_up`, `armB_lo` |
| tail | `tail` |
| kick | `legs` |

## People: no SVG needed
`engine/gen_people.py` builds a full rig from parameters:
```python
from gen_people import person
person("teacher", skin="#b47648", skin_d="#935a32", shirt="#f4efe4", shirt_d="#ddd5c6", saree=("#c0392b", "#f2c445", "#f4efe4"),
       hair="#231a14", style="bun", glasses=True, bindi=True)
```
Options: `shirt/shirt_d/pants`, `blazer`, `tie`, `saree=(main, border, blouse)`, `hair`, `style` short|spiky|long|bun|bald,
`lanyard`, `glasses`, `moustache`, `beard`, `bindi`. Run it from `engine/`, then `python kahani.py catalog`.

## Animals
Copy the closest existing rig and edit it: quadruped sitting in profile -> `billi_orange.svg`; bird -> `kauwa.svg`;
upright animal with arms -> `bandar.svg`; animal in water -> `bhains.svg`. Keep the part names so animations work.
Check a new rig with a one-beat storyboard + `python kahani.py preview`.
