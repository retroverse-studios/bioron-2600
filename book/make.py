"""The beginner's book: how to draw your own biorhythms, and how to find out if there is anything in them.

    python3 book/make.py [--keep]      writes site/bioron-book.pdf (64 pages of A5) and site/print/book-small.jpg

The words are in pages.py, and the sums and the drawings in draw.py. The waves and the machine's own lines come from
tools/ and words/, so the book and the cartridge cannot disagree. Needs Pillow, numpy, pypdf, Chrome (set CHROME to its
path if it is elsewhere), pdftotext and pdftoppm. It fails if a page does not fit, if any words are missing from the PDF,
if a sum in the words is wrong, or if a page is not where the text says it is. --keep writes the PDF to
/tmp/bioron-book.pdf even if a page does not fit, to look at.
"""
import base64, html, io, os, re, subprocess, sys, tempfile

from PIL import Image
from pypdf import PdfReader, PdfWriter

import draw, pages

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(ROOT, "site", "bioron-book.pdf")
FONTS = os.path.join(ROOT, "site", "fonts")
CHROME = os.environ.get("CHROME", "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")
PAGES = 64


def curl(t):
    """Straight quotes in the files, printers' quotes on the page. Tags are left alone."""
    parts = re.split(r"(<[^>]+>)", t)
    for k in range(0, len(parts), 2):
        shut = k and parts[k - 1].startswith("</")      # a quote straight after </i> ends what was said
        p = re.sub(r'([\s(])"' if shut else r'(^|[\s(])"', r"\1“", parts[k]).replace('"', "”").replace("'", "’")
        # a short sum stays on one line
        parts[k] = re.sub(r"(?<![\d,.])\d[\d,.]*(?: [+×=−÷] \d[\d,.]*){1,5}", lambda m: m[0].replace(" ", "\u00a0"), p)
    return "".join(parts)


def book():
    out = pages.book()
    at = {i: n + 1 for n, (i, _, _) in enumerate(out)}
    assert len(at) == len(out)
    for a, b in (("diary", "lineup"), ("nella", "nellb"), ("diary2", "lineup2"), ("draw", "blank"), ("read", "example"), ("days", "years"), ("left", "places")):
        assert at[a] % 2 == 0 and at[b] == at[a] + 1, f"{a} and {b} have to face each other"
    contents = '<ul class="contents">' + "".join(f'<li><a href="#{i}"><span>{t}</span><i></i><b>{at[i]}</b></a></li>' for i, t in pages.CONTENTS) + "</ul>"
    body = "".join(f'<section class="{c}" id="{i}" data-n="{at[i]}">{curl(t.replace("@CONTENTS@", contents))}</section>\n' for i, c, t in out)
    return out, at, re.sub(r"@(\w+)@", lambda m: f'<a href="#{m[1]}">{at[m[1]]}</a>', body)


def b64(b, kind):
    return f"data:{kind};base64," + base64.b64encode(b if isinstance(b, bytes) else open(b, "rb").read()).decode()


HOLES = "url(\"data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='30' height='40'%3E%3Ccircle cx='15' cy='20' r='6' fill='%23fff' stroke='%23d9d2c2' stroke-width='1.2'/%3E%3C/svg%3E\")"
CSS = """
@page { size: 148mm 210mm; margin: 0; }
* { box-sizing: border-box; margin: 0; padding: 0; }
html { -webkit-print-color-adjust: exact; }
body { font: 11.2pt/15.2pt 'AS', sans-serif; color: #2a1710; --ink: #b04a0c; --pale: #eef5e8; --line: #d5dccb; }
section { width: 148mm; height: 210mm; padding: 16mm 16mm 19mm; break-after: page; position: relative; overflow: hidden; background: HOLES 1.5mm 0 / 7.5mm 10mm repeat-y, HOLES right 1.5mm top 0 / 7.5mm 10mm repeat-y; }
section:last-child { break-after: auto; }
section::after { content: attr(data-n); position: absolute; bottom: 9mm; left: 0; right: 0; text-align: center; font: 9.5pt 'LL'; color: #8b7261; }
h1, h2, h3 { font-family: 'LL', serif; font-weight: 400; color: var(--ink); }
h2 { font-size: 20.5pt; line-height: 25pt; margin-bottom: 3mm; } h3 { font-size: 12.8pt; line-height: 17pt; margin: 3.4mm 0 .6mm; }
p { margin-bottom: 2.3mm; } a { color: inherit; text-decoration: none; } p a { text-decoration: underline; text-decoration-color: #e0a878; text-underline-offset: 2px; }
.part { color: #8b7261; font-size: 11pt; margin: -2.4mm 0 3.4mm; }
ul, ol { margin: 0 0 2.4mm 5.6mm; } li { margin-bottom: 1.1mm; } ul { list-style: none; } ul li { position: relative; }
ul:not([class]) > li::before, ul.steps > li::before { content: ''; position: absolute; left: -4.6mm; top: 2mm; width: 1.5mm; height: 1.5mm; border-radius: 50%; background: var(--ink); }
ul.steps li { margin-bottom: 1.9mm; }
table { border-collapse: collapse; } td, th { text-align: left; vertical-align: top; }
.plain { width: 100%; margin: 1.5mm 0 3.2mm; font-size: 10.6pt; line-height: 13.6pt; } .plain td, .plain th { border-bottom: .25mm solid var(--line); padding: 1.1mm 2.5mm 1.1mm 0; } .plain th { color: var(--ink); white-space: nowrap; }
.two td, .two th { width: 50%; } .ask th { font: 13pt 'LL'; width: 26mm; }
.sums td { border: 0; padding: .4mm 2mm .4mm 0; } .sums td:nth-child(2), .sums td:nth-child(5) { text-align: right; } .sums td:nth-child(3) { width: 14mm; } .sums .last td { border-top: .3mm solid var(--ink); } .sums .last td:nth-child(3), .sums .last td:nth-child(1), .sums .last td:nth-child(4) { border: 0; }
.sum { text-align: center; font-size: 13.5pt; line-height: 18pt; background: var(--pale); padding: 2mm 0; margin: 2.5mm 0 3mm; }
.years, .months, .heights { width: 100%; font-size: 9.7pt; line-height: 11.4pt; font-variant-numeric: tabular-nums; } .years tr:nth-child(even), .heights tr:nth-child(even) { background: var(--pale); }
.years th { color: var(--ink); } .years td, .years th { padding: .27mm 0; } .years td:nth-child(odd), .years th:nth-child(odd) { padding-left: 2mm; font-weight: 700; width: 10mm; } .years td:nth-child(even) { text-align: right; padding-right: 3.5mm; }
.months { margin: 3.2mm 0 2.6mm; } .months td, .months th { text-align: center; padding: .7mm 0; border: .25mm solid var(--line); } .months th { color: var(--ink); }
.heights { font-size: 9.9pt; line-height: 11.4pt; } .heights td, .heights th { padding: .21mm 3mm; width: 27%; } .heights th:first-child { width: 19%; } .heights .x { font-weight: 700; }
.fig { display: block; max-width: 100%; margin: 2mm auto 3mm; } .fig text { text-anchor: middle; font-family: 'AS'; fill: #2a1710; } .sheet, .sheetpage .fig { margin: 0 auto; }
.sheetpage { padding-top: 13mm; } .sheetpage h2 { margin-bottom: 1.5mm; }
.card { margin: 3.4mm auto 4mm; }
.three { display: flex; justify-content: space-between; margin: 2mm 0 3mm; } .three .fig { margin: 0; }
.says { display: block; font: 8.7pt/11.8pt 'PM', monospace; color: #33413a; background: var(--pale); padding: .7mm 2mm; margin-bottom: .8mm; } p.after { margin-top: 3mm; }
.machinepage p { margin-bottom: 1.5mm; } .machine { width: 100%; } .machine th { width: 27mm; padding: .5mm 2mm .5mm 0; font-size: 10.4pt; line-height: 12.6pt; color: #2a1710; } .machine th small { font-weight: 400; color: #8b7261; font-size: 9pt; } .machine .says { font-size: 8pt; line-height: 10.4pt; margin-bottom: .55mm; } .machine td { padding: .55mm 0 .35mm; }
#together .machine th { width: 25mm; }
.slips .fig { margin: 0 0 5mm; }
.cover, .back { padding: 0; background: none; } .cover::after, .back::after, .mine::after { content: none; } .cover img, .back img { position: absolute; inset: 0; width: 148mm; height: 210mm; display: block; }
.cover p { position: absolute; left: 0; right: 0; text-align: center; font-family: 'LL'; color: #ffe3b0; } .cover .name { top: 4mm; font-size: 43pt; line-height: 46pt; color: #ffb347; } .cover .sub { top: 20.2mm; font-size: 16pt; line-height: 20pt; } .cover .by { bottom: 0; height: 14mm; margin: 0; padding-top: 4mm; font-size: 14pt; line-height: 17pt; background: #1c0f08; }
.mine { display: flex; align-items: center; text-align: center; } .mine > div { width: 100%; } .line { border-bottom: .3mm solid #c9a878; height: 13mm; margin: 0 6mm 8mm; } .mine .line + h2 { margin-top: 12mm; }
.contents { margin: 0; } .contents li { margin: 0 0 3.4mm; } .contents li a { display: flex; align-items: baseline; gap: 2mm; font-size: 12pt; } .contents li i { flex: 1; border-bottom: .3mm dotted #b9c7ac; } .contents li b { color: var(--ink); }
.tale p { margin-bottom: 2.1mm; }
.people { width: 100%; margin: 2mm 0 3mm; } .people td, .people th { border: .25mm solid #c9d3be; } .people th { color: var(--ink); font-size: 9.6pt; padding: .8mm 1.5mm; } .score td { height: 6.4mm; vertical-align: middle; } .score td:first-child { width: 9mm; text-align: center; font-weight: 700; } .score th:nth-child(n+2):nth-child(-n+4) { width: 18mm; }
.crossing td { height: 7mm; vertical-align: middle; } .crossing td:first-child { width: 14mm; padding-left: 1.5mm; color: #8b7261; }
.envelopes td { height: 9.6mm; } .envelopes th:first-child { width: 20mm; } .envelopes th:last-child { width: 14mm; } .tally .me td { background: #fbe3c0; } .tally td:nth-child(n+3), .tally th:nth-child(n+3) { text-align: right; } .tally td:first-child { font-weight: 700; padding-left: 1.5mm; }
dl.words dt { color: var(--ink); font-weight: 700; margin-top: 1.5mm; } .fine { font-size: 9.6pt; line-height: 12.8pt; } #about p { margin-bottom: 1.8mm; font-size: 10.4pt; line-height: 13.6pt; } #sources .fine { margin-bottom: 2mm; }
"""


def jpeg(im, quality=86):
    out = io.BytesIO()
    im.convert("RGB").save(out, "JPEG", quality=quality, optimize=True)
    return out.getvalue()


def cover():
    """The painted machine from the box, with room over its head for the name"""
    im = Image.open(os.path.join(ROOT, "art", "box.png")).convert("RGB")
    w, h = 896, round(896 * 210 / 148)
    out = Image.new("RGB", (w, h), im.getpixel((8, 8)))
    out.paste(im, (0, h - im.height))
    top = h - im.height                     # the painting's top rows are nearly black, and fade into the colour above them
    for y in range(60):
        row = Image.blend(Image.new("RGB", (w, 1), im.getpixel((8, 8))), im.crop((0, y, w, y + 1)), y / 60)
        out.paste(row, (0, top + y))
    return jpeg(out)


def back():
    """The end of the paper: the console's chart, torn off at the bottom"""
    from draw import ATARI, D, curve, paper, svg
    w, h, x, pitch = 148, 210, 38, 4.2
    edge = "".join(f"L{x + 72 - k * 3} {163 + (k % 2) * 2.4 + (k * 7 % 5) * .5}" for k in range(25))
    body = f'<rect width="{w}" height="{h}" fill="#1c0f08"/><clipPath id="torn"><path d="M{x} -2H{x + 72}{edge}Z"/></clipPath><g clip-path="url(#torn)">' + paper(x, -1.6, 72, 40 * pitch, pitch)
    body += f'<path d="M74 0v170" stroke="#2a1710" stroke-width=".3"/>' + "".join(curve(ATARI, D(2026, 12, 30), 40, 74, 25, -1.6, pitch, i) for i in range(3)) + "</g>"
    return svg(w, h, body, 148, "whole")


def page(body):
    put = lambda i, t: re.subn(rf'(id="{i}" data-n="\d+">)', lambda m: m[1] + t, body, count=1)[0]
    body = put("cover", f'<img src="{b64(cover(), "image/jpeg")}" alt=""><p class="name">BIORON</p><p class="sub">Winding people up</p><p class="by">A book for beginners</p>')
    body = put("back", back())
    face = lambda name, path, more="": f"@font-face {{ font-family: '{name}'; src: url({b64(path, 'font/woff2')}); {more} }}\n"
    mine = os.path.join(HERE, "fonts")
    css = face("LL", os.path.join(FONTS, "limelight-latin-400-normal.woff2")) + "".join(face("AS", os.path.join(FONTS, f"alegreya-sans-latin-{w}-normal.woff2"), f"font-weight: {w};") for w in (400, 700))
    css += face("AS", os.path.join(mine, "alegreya-sans-latin-400-italic.woff2"), "font-style: italic;") + "".join(face("PM", os.path.join(mine, f"ibm-plex-mono-latin-{w}-normal.woff2"), f"font-weight: {w};") for w in (400, 700))
    return f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>BIORON: winding people up, a book for beginners</title><style>{css}{CSS.replace("HOLES", HOLES)}.whole {{ position: absolute; inset: 0; }}</style></head><body>{body}</body></html>'


plain = lambda t: re.sub(r"[\s-]+", "", html.unescape(re.sub("<[^>]+>", "", t)))


def main():
    # what page `fair` says about the line-up
    yes, no = draw.odds(.75), draw.odds(None)
    assert .96 < yes < .985 and .14 < no < .18, (yes, no)
    out, at, body = book()
    with tempfile.TemporaryDirectory() as tmp:
        src, new = os.path.join(tmp, "b.html"), os.path.join(tmp, "b.pdf")
        # a page that is too long is found by looking, as the page itself would hide it
        spill = """<script>document.fonts.ready.then(() => { for (const s of document.querySelectorAll('section')) { if (s.matches('.cover, .back')) continue; const b = s.getBoundingClientRect(), foot = b.bottom - 53, side = b.right - 40; let low = 0, wide = 0; for (const e of s.querySelectorAll('*')) { const r = e.getBoundingClientRect(); low = Math.max(low, r.bottom); wide = Math.max(wide, r.right); } if (low > foot || wide > side) document.title += ` | ${s.id} ${Math.round(low - foot)} ${Math.round(wide - side)}`; } });</script>"""
        text = page(body)
        open(src, "w", encoding="utf8").write(text.replace("</body>", spill + "</body>"))
        run = lambda *a: subprocess.run([CHROME, "--headless=new", "--disable-gpu", f"--user-data-dir={tmp}/p", *a, "file://" + src], check=True, capture_output=True, text=True, timeout=170).stdout
        title = re.search(r"<title>(.*?)</title>", run("--dump-dom", "--virtual-time-budget=4000"))[1]
        if " | " in title:
            print("These stick out (down and to the side, in dots):" + title.split("|", 1)[1])
            if "--keep" not in sys.argv:
                sys.exit(1)
        open(src, "w", encoding="utf8").write(text)
        run("--no-pdf-header-footer", "--generate-pdf-document-outline", f"--print-to-pdf={new}")
        if "--keep" in sys.argv:
            open("/tmp/bioron-book.pdf", "wb").write(open(new, "rb").read())
        said = [plain(p) for p in subprocess.run(["pdftotext", new, "-"], capture_output=True, text=True, check=True).stdout.split("\f")[:-1]]
        if len(said) != PAGES or len(out) != PAGES:
            sys.exit(f"{len(said)} pages in the PDF and {len(out)} written, not {PAGES}")
        for n, (i, c, t) in enumerate(out):
            for s in re.findall(r"<(?:p|h2|h3|dd|li)(?: [^>]*)?>(.*?)</(?:p|h2|h3|dd|li)>", re.sub(r"@(\w+)@", lambda m: str(at.get(m[1], "")), curl(t)), flags=re.S):
                for part in re.split(r"(?<=[.!?]) ", re.sub("<[^>]+>", "", s)):
                    if plain(part) not in said[n]:
                        sys.exit(f"Not on page {n + 1}, {i}: {part}")
        w = PdfWriter(clone_from=PdfReader(new))
        w.page_layout = "/TwoPageRight"             # opens as a book: the cover, and then two pages at a time
        for p in w.pages:                           # Chrome rounds the paper up to 420 points and the ink down to 559 pixels, which leaves a white line
            p.mediabox.right = p.cropbox.right = 559 * .75
        w.write(OUT)
        subprocess.run(["pdftoppm", "-r", "150", "-f", str(PAGES), "-l", str(PAGES), "-png", "-singlefile", OUT, tmp + "/edge"], check=True)
        edge = Image.open(tmp + "/edge.png").convert("L")
        if max(edge.getpixel((edge.width - 2, edge.height // 2)), edge.getpixel((edge.width // 2, edge.height - 2))) > 60:
            sys.exit("The colour does not reach the edge of the page: something sticks out")
        print(f"{os.path.relpath(OUT, ROOT)}: {PAGES} pages, {os.path.getsize(OUT) / 1e6:.1f} MB")
        open_book(at["read"], tmp)


def open_book(n, tmp):
    """The picture of the open book, for the page of things to print"""
    subprocess.run(["pdftoppm", "-r", "130", "-f", str(n), "-l", str(n + 1), "-png", OUT, tmp + "/o"], check=True)
    a, b = [Image.open(os.path.join(tmp, f)).convert("RGB").resize((700, 993), Image.LANCZOS) for f in sorted(os.listdir(tmp)) if f.startswith("o-")]
    m = Image.new("RGB", (1400, 993))
    m.paste(a, (0, 0)), m.paste(b, (700, 0))
    for x in range(-30, 30):                        # the fold
        s = m.crop((700 + x, 0, 701 + x, 993))
        m.paste(s.point(lambda v: int(v * (0.82 + 0.18 * abs(x) / 30))), (700 + x, 0))
    m.resize((1000, 709), Image.LANCZOS).save(os.path.join(ROOT, "site", "print", "book-small.jpg"), quality=84)


if __name__ == "__main__":
    main()
