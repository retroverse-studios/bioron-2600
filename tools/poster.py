#!/usr/bin/env python3
"""A poster of every day until all three waves start together again.

    python3 tools/poster.py OUT_DIR

Writes, in OUT_DIR:
  bioron-poster-a3.pdf    21,252 days in 69 rows of 308, with every birthday marked, and how to use it with a pencil. It prints well at A2
  poster-small.jpg        the top middle of it, for the web page: shrunk whole, the three colours run together into grey

A row is 308 days because that is 11 of the 28-day wave, so the green one is the same in every row and the other two move past it.
The sums are the cartridge's, from tools/model.py, and so is the lettering. Chrome makes the PDF, so the lines stay
sharp at any size. SABLON's poster lent the rest. Needs Pillow, Chrome and pdftoppm.
"""
import base64, math, os, subprocess, sys, tempfile

from PIL import Image

import model
from how import glyph

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHROME = os.environ.get("CHROME", "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")
SITE = "bioron-2600.retroverse.studio"
NIGHT, ORANGE, PAPER, SOFT = "#170a04", "#ff9a3c", "#fbf3e4", "#c89a72"
INKS = ("#ff5a4e", "#4fd06a", "#5aa2ff")
ACROSS = 308                                            # days in a row
ROWS = model.TOGETHER // ACROSS
assert ROWS * ACROSS == model.TOGETHER
DAY, HIGH = 0.84, 4.3                                   # mm: a day across, and a row down
SWING = 1.75


def dots(rows, colour, dot):
    """Rows of # and . as an SVG, each dot `dot` mm wide"""
    w, h = len(rows[0]), len(rows)
    path = "".join(f"M{x} {y}h1v1h-1z" for y, r in enumerate(rows) for x, c in enumerate(r) if c == "#")
    return (f'<svg width="{w * dot:.3f}mm" height="{h * dot * 8 / 7:.3f}mm" viewBox="0 0 {w} {h}" preserveAspectRatio="none" '
            f'shape-rendering="crispEdges"><path fill="{colour}" d="{path}"/></svg>')


def line(text):
    """A line in the cartridge's lettering, 5 rows, the letters set close together"""
    return [".".join(p) for p in zip(*map(glyph, text))]


def fonts():
    out = ""
    for weight in (400, 700):
        with open(os.path.join(ROOT, "site", "fonts", f"alegreya-sans-latin-{weight}-normal.woff2"), "rb") as b:
            out += f"@font-face {{ font-family:'Alegreya Sans'; font-weight:{weight}; src:url(data:font/woff2;base64,{base64.b64encode(b.read()).decode()}); }}"
    return out


def crossings():
    """The days when all three cross, the first and the last left out"""
    return [d for d in range(1, model.TOGETHER) if all(model.height(d % p, p) is None for _, p in model.WAVES)]


def life():
    """Every day there is, as an SVG in millimetres"""
    w, h = ACROSS * DAY, ROWS * HIGH
    out = [f'<svg width="{w + 24:.2f}mm" height="{h + 4:.2f}mm" viewBox="-14 -2 {w + 24:.2f} {h + 4:.2f}" font-family="Alegreya Sans">']
    for r in range(ROWS):
        y = (r + 0.5) * HIGH
        if r % 2:
            out.append(f'<rect x="0" y="{r * HIGH:.2f}" width="{w:.2f}" height="{HIGH}" fill="#24120a"/>')
        out.append(f'<text x="-3" y="{y + 0.8:.2f}" font-size="2.3" text-anchor="end" fill="{SOFT}">{r * ACROSS:,}</text>')
    out.append(f'<path d="{"".join(f"M{i * DAY:.2f} 0v{h:.2f}" for i in range(0, ACROSS + 1, 7))}" stroke="{SOFT}" stroke-width="0.12" opacity="0.5"/>')       # the weeks
    for (_, p), ink in zip(model.WAVES, INKS):
        for r in range(ROWS):
            pts = " ".join(f"{i / 2 * DAY:.2f},{(r + 0.5) * HIGH - SWING * math.sin(2 * math.pi * (r * ACROSS + i / 2) / p):.2f}" for i in range(2 * ACROSS + 1))
            out.append(f'<polyline points="{pts}" fill="none" stroke="{ink}" stroke-width="0.42" stroke-linejoin="round"/>')
    spot = lambda d: ((d % ACROSS) * DAY, (d // ACROSS + 0.5) * HIGH)             # noqa: E731
    for age in range(1, 59):
        x, y = spot(round(age * 365.2425))
        out.append(f'<path d="M{x:.2f} {y - HIGH / 2:.2f}v{HIGH}" stroke="{PAPER}" stroke-width="0.35"/>'
                   f'<rect x="{x + 0.2:.2f}" y="{y - HIGH / 2 + 0.1:.2f}" width="{2 + 1.1 * (age > 9):.1f}" height="2.5" fill="{PAPER}"/>'
                   f'<text x="{x + 0.55:.2f}" y="{y - HIGH / 2 + 2.12:.2f}" font-size="2.5" font-weight="700" fill="{NIGHT}">{age}</text>')
    for d in crossings():
        x, y = spot(d)
        out.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="2.1" fill="none" stroke="#ffd95e" stroke-width="0.55"/>')
    for x, y in ((0, 0.5 * HIGH), (w, (ROWS - 0.5) * HIGH)):
        out.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="1.7" fill="#ffd95e"/>')
    return "".join(out) + "</svg>"


STEPS = [("FIND YOUR DAY", "Find your age in a white box. From there, the thin lines down the page are a week apart. Move right as far as you are from your birthday. Give or take a day, that is you."),
         ("READ THE WAVES", f'<b style="color:{INKS[0]}">Red</b> is body, 23 days. <b style="color:{INKS[1]}">Green</b> is feelings, 28. <b style="color:{INKS[2]}">Blue</b> is mind, 33. Above the middle of the row is up.'),
         ("BE EXACT", "Count the days you have lived. The numbers at the left are the day each row begins. Divide by 23, 28 and 33: what is left over says where each wave is."),
         ("BRING CAKE", "Yellow rings are days when all three cross at once. At the last dot, day 21,252, they start again together. You are 58.")]


def poster():
    how = "".join(f"<div>{dots(line(t), ORANGE, .62)}<p>{p}</p></div>" for t, p in STEPS)
    return f"""<style>{fonts()} @page {{ size:297mm 420mm; margin:0; }} html, body {{ margin:0; background:{NIGHT}; }} svg {{ display:block; }} p {{ margin:0; }}
main {{ width:297mm; height:420mm; background:{NIGHT}; color:{PAPER}; font:400 4.1mm/1.25 'Alegreya Sans'; display:flex; flex-direction:column; align-items:center; justify-content:space-between; box-sizing:border-box; padding:11mm 0 8mm; overflow:hidden; -webkit-print-color-adjust:exact; }}
header, footer {{ display:flex; flex-direction:column; align-items:center; gap:3.4mm; }} footer {{ gap:2.2mm; }}
.h {{ display:grid; grid-template-columns:repeat(4,60mm); gap:7mm; }} .h p {{ margin-top:2.2mm; }}</style>
<main><header>{dots(line("BIORON"), ORANGE, 3)}{dots(line("21,252 DAYS. THREE WAVES. ONE OF YOU."), PAPER, .8)}</header>{life()}<div class="h">{how}</div>
<footer>{dots(line("IT HAS BEEN TESTED, AND IT DOES NOT WORK. IT DOES LOOK GOOD ON A WALL."), PAPER, .5)}{dots(line(SITE.upper()), SOFT, .5)}</footer></main>"""


def chrome(html, out):
    with tempfile.TemporaryDirectory() as d:
        page = os.path.join(d, "page.html")
        with open(page, "w") as f:
            f.write('<!doctype html><meta charset="utf-8">' + html)
        for go in (1, 2, 3):                                # a busy computer can make it give up
            try:
                return subprocess.run([CHROME, "--headless", "--disable-gpu", "--no-pdf-header-footer", f"--user-data-dir={d}/profile",
                                       f"--print-to-pdf={out}", "file://" + page], check=True, capture_output=True, timeout=60)
            except subprocess.SubprocessError:
                if go == 3:
                    raise


def main(out):
    out = os.path.abspath(out)
    os.makedirs(out, exist_ok=True)
    pdf = os.path.join(out, "bioron-poster-a3.pdf")
    chrome(poster(), pdf)
    got = subprocess.run(["pdfinfo", pdf], capture_output=True, text=True, check=True).stdout
    assert int(got.split("Pages:")[1].split()[0]) == 1, got
    big = os.path.join(out, "poster-big")
    subprocess.run(["pdftoppm", "-singlefile", "-scale-to-x", "2100", "-scale-to-y", "-1", "-png", pdf, big], check=True)
    im = Image.open(big + ".png").convert("RGB")
    im.crop((640, 0, 1460, 1160)).resize((700, 990), Image.LANCZOS).save(os.path.join(out, "poster-small.jpg"), quality=88)
    os.remove(big + ".png")
    print(f"the poster in {os.path.relpath(out, ROOT)}; all three cross on days", crossings())


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
