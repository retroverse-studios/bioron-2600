"""Finishes the paintings: the chart coming out of the machine's mouth, and a colour for each wave.

    python3 tools/art.py        art/raw/*.png to art/*.png

An image model painted art/raw. It cannot draw three waves that are right, or keep three colours apart, so this does. The chart is
the console's own, from the day it went on sale, with the sums from tools/model.py. Needs Pillow and numpy.
"""
import datetime, math, os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import model

ART = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "art")
RED, GREEN, BLUE = (196, 44, 40), (32, 140, 62), (34, 98, 196)
PAPER, BAND = (252, 244, 224), (222, 234, 206)
BORN = datetime.date(1977, 9, 11)
UP = 4                              # drawn this much larger, and made small again


def paper(im, path, day, lip):
    """A strip of the chart laid over the painting. path: (y, middle, width, how bright) from the mouth down; day: how many pixels of
    its length a day takes at full width. lip: the row where it comes over the edge of the mouth."""
    big = Image.new("RGBA", (im.width * UP, im.height * UP), (0, 0, 0, 0))
    d = ImageDraw.Draw(big)
    ys = np.array([p[0] for p in path], float)
    at = lambda y, k: float(np.interp(y, ys, [p[k] for p in path]))         # noqa: E731
    wide = path[0][2]
    gone, rows = 0.0, []                                    # paper gone by, for every row: a wide row is nearer, and shows less of it
    for q in range(int(ys[0] * UP), int(ys[-1] * UP)):
        y = q / UP
        rows.append((q, at(y, 1), at(y, 2), at(y, 3), gone / day))
        gone += 1 / UP * wide / at(y, 2)
    for q, mid, w, bright, t in rows:                       # the paper, with a pale green band every other week
        band = int(t // 7) % 2
        col = tuple(int(min(255, v * bright)) for v in (BAND if band else PAPER))
        d.line([(mid - 0.5 * w) * UP, q, (mid + 0.5 * w) * UP, q], fill=col + (255,))
    for n in range(int(rows[-1][4] * 2)):                   # the holes that the printer pulls it by, two a day
        q, mid, w, bright, t = min(rows, key=lambda r: abs(r[4] - n / 2))
        r = w * 0.017 * UP
        for side in (-0.455, 0.455):
            x = (mid + side * w) * UP
            d.ellipse([x - r, q - r * 0.9, x + r, q + r * 0.9], fill=(52, 34, 26, 255))
    d_mid = [((r[1]) * UP, r[0]) for r in rows]
    d.line(d_mid, fill=(150, 138, 120, 255), width=round(wide * 0.008 * UP))
    for (name, period), col in zip(model.WAVES, (RED, GREEN, BLUE)):
        pts = [((mid + 0.36 * w * math.sin(2 * math.pi * t / period)) * UP, q, w, bright) for q, mid, w, bright, t in rows]
        for a, b in zip(pts[::3], pts[3::3]):
            r = a[2] * 0.021 * UP
            c = tuple(int(min(255, v * a[3])) for v in col)
            d.ellipse([a[0] - r, a[1] - r, a[0] + r, a[1] + r], fill=c + (255,))
    top = big.resize(im.size, Image.LANCZOS)
    shade = Image.new("L", im.size, 0)                      # its shadow, to the right, as the nose's is
    alpha = np.array(top)[:, :, 3]
    s = np.zeros_like(alpha)
    off = max(6, round(wide * 0.07))
    s[off // 2:, off:] = alpha[:-(off // 2), :-off]
    s[:lip] = 0
    shade = Image.fromarray(s).filter(ImageFilter.GaussianBlur(off * 0.5)).point(lambda v: int(v * 0.62))
    out = Image.composite(Image.new("RGB", im.size, (30, 8, 2)), im, shade)
    out.paste(top, (0, 0), top)
    return out


def three(im, bounds, rows, soft, spare=(0, 0, 0, 0)):
    """What is green in these rows goes red at the left, stays green in the middle and goes blue at the right."""
    a = np.array(im, float)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    how = np.clip((g - np.maximum(r, b) + 2) / 22, 0, 1)                # how green each dot is
    y = np.arange(im.height)[:, None] / im.height
    how = how * np.clip((y - rows[0]) / 0.03, 0, 1) * np.clip((rows[1] - y) / 0.05, 0, 1)
    how[round(spare[1] * im.height):round(spare[3] * im.height), round(spare[0] * im.width):round(spare[2] * im.width)] = 0       # the lighthouse's lamp
    x = np.arange(im.width)[None, :] / im.width + 0.03 * np.sin(y * 9)
    left, right = np.clip((bounds[0] - x) / soft + 0.5, 0, 1), np.clip((x - bounds[1]) / soft + 0.5, 0, 1)
    red = np.stack([np.minimum(255, g * 1.25), r * 0.75, b * 0.7], -1)
    blue = np.stack([r * 0.7, (g + b) / 2 * 0.8, np.minimum(255, g * 1.45)], -1)
    green = a
    want = red * left[..., None] + blue * right[..., None] + green * np.clip(1 - left - right, 0, 1)[..., None]
    return Image.fromarray((a * (1 - how[..., None]) + want * how[..., None]).clip(0, 255).astype("uint8"))


def main():
    raw = lambda n: Image.open(os.path.join(ART, "raw", n + ".png")).convert("RGB")     # noqa: E731
    paper(raw("box"), [(588, 392, 190, 0.5), (640, 386, 200, 0.86), (676, 382, 206, 1.03), (740, 381, 210, 0.97), (1040, 379, 224, 0.9), (1072, 376, 232, 0.72), (1090, 366, 250, 1.0), (1152, 316, 330, 1.05)],
          15, 676).save(os.path.join(ART, "box.png"))
    paper(raw("machine"), [(499, 688, 138, 0.5), (535, 688, 142, 0.85), (556, 688, 144, 1.03), (580, 688, 146, 0.98), (696, 688, 152, 0.9), (708, 688, 158, 0.72), (716, 688, 170, 1.0), (768, 688, 250, 1.06)],
          9, 556).save(os.path.join(ART, "machine.png"))
    three(raw("pram"), (0.36, 0.66), (0.2, 0.47), 0.1).save(os.path.join(ART, "pram.png"))
    three(raw("waves"), (0.30, 0.62), (0.0, 1.1), 0.14, (0.74, 0.17, 0.79, 0.27)).save(os.path.join(ART, "waves.png"))


if __name__ == "__main__":
    main()
