# The art

`raw/` has four paintings by an image model, `juggernautXL_v9` through `limn`. [`tools/art.py`](../tools/art.py) finishes them, because the model cannot draw three waves that are right, or keep three colours apart. It puts the chart in the machine's mouth and gives each part of the sea its colour. The chart on the paper is the console's own, from 11 September 1977, with the cartridge's sums.

- **`box.png`**, on the box and the labels: 896 by 1152, seed 8, picked from about 20. The early ones were hi-fi equipment, or had made-up lettering, or came with oranges. One had the right cheerful face, so it became the reference picture for the rest.
  - **Words:** Cartoon character: a happy boxy orange 1970s computer with a big round smiling face, two round tape reels for eyes, chrome trim, and one very long wide strip of white computer paper rolls out of its open mouth like a tongue, down to the floor and along it toward us in curls. Dark smoky amusement arcade behind, warm orange glow. Painted 1980s video game box art, airbrush illustration, dramatic light, rich colour, tall view, no text, no letters, no logos.
  - It painted a yellow tongue and no paper, which left a good place for the real one.
- **`machine.png`**, for the trailer: 1344 by 768, seed 2, picked from four. The same words about the face, "stands all alone in the middle of a vast dark empty amusement arcade at night, one spotlight on it", and the same reference.
- **`pram.png`**, for the trailer: 1344 by 768, seed 2, picked from two. Seen from far away on a vast beach at dusk, one tiny old fashioned baby pram stands alone on wet sand in front of three colossal ocean waves rising behind it, the left wave glowing red, the middle wave glowing green, the right wave glowing blue, deep dark sky. (It painted one green wave.)
- **`waves.png`**, for the trailer: 1344 by 768, seed 3, picked from four. A colossal curling green ocean wave, tall as a mountain, about to break over a tiny lighthouse, seen from the shore, spray and foam, black stormy sky, awe.

[`tools/compose_print.py`](../tools/compose_print.py) sets all the lettering on the box and draws the cartridge's chart down the side. [`tools/poster.py`](../tools/poster.py) draws the poster. No image model had a part in those, or in the title picture.
