"""The drawings, and the sums they and the words are checked by.

The waves and their heights come from tools/model.py and the machine's own lines from words/, so the book and the
cartridge cannot disagree. Every chart runs down the page, as the cartridge's does: a day is a row, and up is to the right.
"""
import datetime as dt
import math, os, sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "tools"))
import model
import reading

D, DAY = dt.date, dt.timedelta(1)
WAVES = [("Body", 23), ("Feelings", 28), ("Mind", 33)]
assert [p for _, p in WAVES] == [p for _, p in model.WAVES]
INK, FAINT, BAR, GRID = "#2a1710", "#8b7261", "#e3efd9", "#c3cfb8"
COLOUR = ["#c42c28", "#1d8439", "#2262c4"]
DASH = ["", ' stroke-dasharray="3.4 1.3"', ' stroke-dasharray=".1 1.75" stroke-linecap="round"']     # so that they can be told apart without the colours
THICK = [.95, .95, 1.15]

NELL, GEORGE, DAD, ATARI = D(1988, 4, 26), D(1985, 10, 19), D(1952, 5, 19), D(1977, 9, 11)
FLIESS, ADA = D(1858, 10, 24), D(1815, 12, 10)
CARD = D(1979, 8, 25)                   # the day on the card in the story
VISIT = D(2026, 10, 18)                 # and the day that Nell looks at it
MONTH = D(2026, 11, 2)                  # the first day of Nell's diary
SPAN = 33

days = model.days
left = lambda born, day: [days(born, day) % p for _, p in WAVES]
high = lambda born, day: [model.height(r, p) for r, (_, p) in zip(left(born, day), WAVES)]
total = lambda born, day: sum(h or 0 for h in high(born, day))
side = lambda r, p: 0 if model.height(r, p) is None else 1 if model.height(r, p) > 0 else -1
nice = lambda d, year=True: f"{d.day} {d:%B}" + (f" {d.year}" if year else "")
MINUS = "−"


def svg(w, h, body, wide=None, cls="fig"):
    return f'<svg class="{cls}" viewBox="0 0 {w} {h}" style="width:{wide or w}mm" xmlns="http://www.w3.org/2000/svg">{body}</svg>'


def text(x, y, s, size=3, more=""):
    return f'<text x="{x:.2f}" y="{y:.2f}" font-size="{size}" {more}>{s}</text>'


start = 'style="text-anchor:start"'
end = 'style="text-anchor:end"'


def paper(x, y, w, h, pitch, band=4):
    """Computer paper: pale green bars, and the holes that the printer pulls it by"""
    out = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#fdfcf6" stroke="{GRID}" stroke-width=".25"/>'
    n = 0
    while n * pitch < h - .01:
        if (n // band) % 2 == 0:
            out += f'<rect x="{x + 6}" y="{y + n * pitch}" width="{w - 12}" height="{min(pitch, h - n * pitch)}" fill="{BAR}"/>'
        n += 1
    k = int(h // 6)
    for i in range(k):
        for cx in (x + 3, x + w - 3):
            out += f'<circle cx="{cx}" cy="{y + (i + .5) * h / k:.2f}" r="1.05" fill="#fff" stroke="{GRID}" stroke-width=".3"/>'
    return out


def curve(born, day, n, mid, swing, y, pitch, i, more=""):
    """A wave, from the middle of the first row to the middle of the last"""
    p, t0 = WAVES[i][1], days(born, day)
    pts = " ".join(f"{mid + swing * math.sin(2 * math.pi * (t0 + k / 4) / p):.2f},{y + (k / 4 + .5) * pitch:.2f}" for k in range(4 * (n - 1) + 1))
    return f'<polyline points="{pts}" fill="none" stroke="{COLOUR[i]}" stroke-width="{THICK[i]}" stroke-linejoin="round"{DASH[i]}{more}/>'


def key(x, y, gap=24):
    out = ""
    for i, (name, _) in enumerate(WAVES):
        out += f'<path d="M{x + i * gap} {y}h8" fill="none" stroke="{COLOUR[i]}" stroke-width="{THICK[i]}"{DASH[i]}/>' + text(x + i * gap + 9.5, y + 1, name, 3.1, start)
    return out


def chart(born, day, n, pitch=4.4, wide=112, rings=False, note=None, waves=(0, 1, 2), other=None):
    """Somebody's chart: a row for each day, with the date at the left"""
    x, y, w, h = 24, 7, wide - 24, n * pitch
    mid, swing = x + w / 2, w / 2 - 9
    out = text(x + 7, 5, "down", 3, start) + text(mid, 5, "the line", 3) + text(x + w - 7, 5, "up", 3, end) + paper(x, y, w, h, pitch)
    out += f'<path d="M{mid} {y}v{h}" stroke="{INK}" stroke-width=".3"/>'
    for k in range(n):
        d = day + k * DAY
        out += text(x - 2, y + (k + .5) * pitch + 1, f"{d:%a} {d.day} {d:%b}", 2.9, end + (' font-weight="700"' if k == note else ""))
    if note is not None:
        out += f'<rect x="{x}" y="{y + note * pitch}" width="{w}" height="{pitch}" fill="#f6b63c" opacity=".45"/>'
    for i in waves:
        out += curve(born, day, n, mid, swing, y, pitch, i)
        if other:
            out += curve(other, day, n, mid, swing, y, pitch, i, ' opacity=".55"')
    if rings:
        for k in range(n):
            for i in waves:
                if side(left(born, day + k * DAY)[i], WAVES[i][1]) == 0:
                    out += f'<circle cx="{mid}" cy="{y + (k + .5) * pitch}" r="2.1" fill="none" stroke="{INK}" stroke-width=".45"/>'
    if len(waves) == 3:
        out += key(x + 6, y + h + 5)
    return svg(wide, round(y + h + (8 if len(waves) == 3 else 1), 2), out)


STATE = ["Crossing, going up", "Rising", "High", "Easing off", "Crossing, going down", "Sinking", "Low", "Coming up"]


def spans(p):
    """Which left-overs are in each of the eight places"""
    at = [[] for _ in STATE]
    for r in range(p):
        at[reading.state(r, p)].append(r)
    for a in at:
        assert a == list(range(a[0], a[-1] + 1))
    return [f"{a[0]} to {a[-1]}" if len(a) > 1 else str(a[0]) for a in at]


def eight():
    """One wave, with the eight places on it"""
    w, h, mid, swing, top = 116, 104, 58, 24, 3
    y = lambda f: top + f * (h - 6)
    out = "".join(f'<rect x="{mid - 32}" y="{y(k / 8):.2f}" width="64" height="{(h - 6) / 16:.2f}" fill="{BAR}"/>' for k in range(8)) + f'<path d="M{mid} {top}V{h - 3}" stroke="{INK}" stroke-width=".3"/>'
    pts = " ".join(f"{mid + swing * math.sin(2 * math.pi * k / 96):.2f},{y(k / 96):.2f}" for k in range(97))
    out += f'<polyline points="{pts}" fill="none" stroke="#c2570f" stroke-width="1.1"/>'
    for f, name, right in ((0, STATE[0], 0), (.09, STATE[1], 1), (.25, STATE[2], 1), (.41, STATE[3], 1), (.5, STATE[4], 0), (.59, STATE[5], 0), (.75, STATE[6], 0), (.91, STATE[7], 0)):
        x = mid + swing * math.sin(2 * math.pi * f)
        out += f'<circle cx="{x:.2f}" cy="{y(f):.2f}" r="1.5" fill="#fff" stroke="#c2570f" stroke-width=".7"/>'
        out += text(x + 4 if right else x - 4, y(f) + 1.2, name, 3.9, start if right else end)
    return svg(w, h, out, 104)


def blank_chart(pitch=4.42):
    """A chart to draw on: 33 days, and a grid of tens"""
    x, y, w, h = 21, 6, 95, SPAN * pitch
    at = lambda v: x + w / 2 + v * (w / 2 - 4) / 100
    out = "".join(f'<rect x="{x}" y="{y + k * pitch}" width="{w}" height="{pitch}" fill="{BAR}"/>' for k in range(0, SPAN, 2)) + f'<rect x="0" y="{y}" width="{x + w}" height="{h}" fill="none" stroke="{GRID}" stroke-width=".3"/>'
    for v in range(-100, 101, 10):
        big = v % 50 == 0
        out += f'<path d="M{at(v):.2f} {y}v{h}" stroke="{INK if v == 0 else "#9fb090" if big else GRID}" stroke-width="{.4 if v == 0 else .3 if big else .15}"/>'
        if big:
            out += text(at(v), 4, "the line" if v == 0 else f"{abs(v)} {'up' if v > 0 else 'down'}", 2.9)
    out += text(10, 4, "date", 2.9) + "".join(f'<path d="M0 {y + k * pitch}h{x}" stroke="{GRID}" stroke-width=".2"/>' for k in range(1, SPAN))
    return svg(x + w, round(y + h + .3, 2), out)


# ---------------------------------------------------------------- the tables for doing it with a pencil
BASE = D(1920, 1, 1)
year_number = lambda y: (D(y, 1, 1) - BASE).days
MONTHS = [0, 31, 59, 90, 120, 151, 181, 212, 243, 273, 304, 334]
leap = lambda y: y % 4 == 0 and (y % 100 != 0 or y % 400 == 0)
number = lambda d: year_number(d.year) + MONTHS[d.month - 1] + d.day + (1 if leap(d.year) and d.month > 2 else 0)
assert all(number(BASE + dt.timedelta(k)) == k + 1 for k in range(130 * 365))


def years():
    rows, first = 26, 1920
    out = '<table class="years"><tr>' + "<th>Year</th><th></th>" * 5 + "</tr>"
    for r in range(rows):
        out += "<tr>" + "".join(f'<td>{y}{"*" if leap(y) else ""}</td><td>{year_number(y):,}</td>' for y in (first + r + c * rows for c in range(5))) + "</tr>"
    return out + "</table>"


def months():
    names = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
    return '<table class="months"><tr>' + "".join(f"<th>{n}{'*' if i > 1 else ''}</th>" for i, n in enumerate(names)) + "</tr><tr>" + "".join(f"<td>{n}</td>" for n in MONTHS) + "</tr></table>"


def says(r, p):
    h = model.height(r, p)
    return "crosses" if h is None else f"{h} up" if h > 0 else f"{-h} down"


def heights():
    out = '<table class="heights"><tr><th>Left over</th>' + "".join(f'<th style="color:{COLOUR[i]}">{n}</th>' for i, (n, _) in enumerate(WAVES)) + "</tr>"
    top = [max(model.height(r, p) or 0 for r in range(p)) for _, p in WAVES]
    for r in range(33):
        out += f"<tr><th>{r}</th>" + "".join(f"<td{' class=x' if r < p and (model.height(r, p) is None or abs(model.height(r, p)) >= t) else ''}>{says(r, p) if r < p else ''}</td>" for t, (_, p) in zip(top, WAVES)) + "</tr>"
    return out + "</table>"


def crossings(born, day, n):
    """[(date, wave, going up)] for n days from day"""
    out = []
    for k in range(n):
        for i, (r, (_, p)) in enumerate(zip(left(born, day + k * DAY), WAVES)):
            if model.height(r, p) is None:
                out.append((day + k * DAY, i, r == 0))
    return out


def lines(wave):
    """What the machine says: [(state, [two sentences])]"""
    names = reading.STATES if wave != "DAY" else reading.DAYS
    first = {"BODY": 0, "FEELINGS": 1, "MIND": 2, "DAY": 3}[wave] * len(reading.STATES)
    return [(s, [" ".join(x) for x in reading.READINGS[(first + k) * 2:(first + k) * 2 + 2]]) for k, s in enumerate(names)]


# ---------------------------------------------------------------- the card in the story
def card():
    """What the machine on the pier printed. It is made up, and its sums are not."""
    r = left(DAD, CARD)
    out = '<rect x=".4" y=".4" width="99.2" height="53.2" rx="1.5" fill="#f7e9c4" stroke="#b99a5c" stroke-width=".4"/><path d="M4 11.5h92M4 45h92" stroke="#b5401f" stroke-width=".5"/>'
    out += text(50, 8.6, "YOUR COMPUTER BIORHYTHM", 5, 'style="font-family:PM;font-weight:700;fill:#b5401f"')
    mono = lambda x, y, s, size=3.6, more="text-anchor:start": text(x, y, s, size, f'style="font-family:PM;fill:#33302a;{more}"')
    out += mono(5, 17.5, f"BORN {DAD:%d %b %Y}".upper()) + mono(95, 17.5, f"TODAY {CARD:%d %b %Y}".upper(), 3.6, "text-anchor:end")
    mid = 72
    out += f'<path d="M{mid} 21v21" stroke="#33302a" stroke-width=".3"/>'
    for i, (name, p) in enumerate(model.WAVES):
        y = 25.5 + i * 7
        h = model.height(r[i], p) or 0
        out += mono(5, y + 1.2, name) + mono(28, y + 1.2, ["CROSSING", "LOW", "LOW"][i]) + f'<path d="M{mid - 21} {y}h42" stroke="#b99a5c" stroke-width=".25"/><circle cx="{mid + h * .21}" cy="{y}" r="1.7" fill="#b5401f"/>'
    out += mono(50, 50.6, "THE COMPUTER ADVISES YOU TO STAY AT HOME", 3.3, "text-anchor:middle")
    return svg(100, 54, out, 100, "fig card")


def gapped(a, b, i, day, n=28):
    """Two people and one wave"""
    x, y, w, h = 0, 6, 34, n * 2.5
    out = paper(x, y, w, h, 2.5) + f'<path d="M{w / 2} {y}v{h}" stroke="{INK}" stroke-width=".25"/>' + text(w / 2, 4, WAVES[i][0], 3.6, f'style="fill:{COLOUR[i]}"')
    for who, more in ((a, ""), (b, "")):
        p, t0 = WAVES[i][1], days(who, day)
        pts = " ".join(f"{w / 2 + 10 * math.sin(2 * math.pi * (t0 + k / 4) / p):.2f},{y + (k / 4 + .5) * 2.5:.2f}" for k in range(4 * (n - 1) + 1))
        out += f'<polyline points="{pts}" fill="none" stroke="{COLOUR[i] if who == a else INK}" stroke-width="{1.5 if who == a else .6}"/>'
    return svg(w, y + h, out)


# ---------------------------------------------------------------- the diary, and the line-up that goes beside it, row for row
ROW, TOP = 4.45, 9.5


def _month():
    """Nell's answers: 33 days, three a day. Made up by a sum with a bit of luck in it, and it has not looked at any birthday."""
    g = np.random.default_rng(25)
    z = np.zeros(SPAN)
    for i in range(1, SPAN):
        z[i] = .55 * z[i - 1] + g.normal()
    a = np.zeros((3, SPAN), int)
    for k in range(3):
        x = z * .6 + g.normal(size=SPAN)
        a[k] = np.where(x > .55, 1, np.where(x < -.55, -1, 0))
    return a


ANSWERS = _month()
WHO = {"A": FLIESS, "B": GEORGE, "C": NELL, "D": ADA, "E": ATARI, "F": DAD}


def score(born, answers=ANSWERS, day=MONTH):
    """(right, wrong)"""
    v = [answers[i][k] * side((days(born, day) + k) % p, p) for i, (_, p) in enumerate(WAVES) for k in range(SPAN)]
    return int(sum(x > 0 for x in v)), int(sum(x < 0 for x in v))


def beaten(born, answers=ANSWERS, day=MONTH):
    """How many of the 21,252 different birthdays do better"""
    tot = np.zeros((23, 28, 33), int)
    for i, (_, p) in enumerate(WAVES):
        s = np.array([side(r, p) for r in range(p)])
        mine = np.array([sum(answers[i][k] * s[(days(born, day) + k + j) % p] for k in range(SPAN)) for j in range(p)])
        tot += mine.reshape([-1 if j == i else 1 for j in range(3)])
    return int((tot > tot[0, 0, 0]).sum())


def odds(agree, people=2000, empty=.25):
    """How often your own chart comes first by itself in a line-up of six. agree: how often an answer goes with the wave, or None
    for good and bad days that come in runs and know nothing about waves."""
    g, first = np.random.default_rng(5), 0
    table = [np.array([side(r, p) for r in range(p)]) for _, p in WAVES]
    for _ in range(people):
        points, z = np.zeros(6), np.zeros(SPAN)
        for i in range(1, SPAN):
            z[i] = .8 * z[i - 1] + g.normal()
        for s, (_, p) in zip(table, WAVES):
            at = [s[(np.arange(SPAN) + k) % p] for k in g.integers(0, p, 6)]
            a = np.where(z + .7 * g.normal(size=SPAN) > 0, 1, -1) if agree is None else np.where(g.random(SPAN) < agree, at[0], -at[0])
            a = np.where(g.random(SPAN) < empty, 0, a)
            points += [(a * x).sum() for x in at]
        first += points[0] > points[1:].max()
    return first / people


def fives(x0):
    """A line under every row, and a thicker one under every fifth, so that two pages can be read across"""
    return "".join(f'<path d="M{x0} {TOP + k * ROW:.2f}H116" stroke="{"#5d6b52" if k % 5 == 0 else GRID}" stroke-width="{.4 if k % 5 == 0 else .2}"/>' for k in range(SPAN + 1))


def grid(cols, x0, h):
    return "".join(f'<path d="M{x} {TOP - 5}v{h + 5}" stroke="#b9c7ac" stroke-width=".25"/>' for x in cols) + fives(x0)


def bars(x0):
    return "".join(f'<rect x="{x0}" y="{TOP + k * ROW:.2f}" width="{116 - x0}" height="{ROW}" fill="{BAR}"/>' for k in range(0, SPAN, 2))


def diary(filled=False):
    h, cols = SPAN * ROW, [8, 40, 65, 90, 116]
    out = bars(0) + grid([0] + cols, 0, h)
    for c, (name, _) in zip((52.5, 77.5, 103), WAVES):
        out += text(c, TOP - 1.4, name, 3.5)
    out += text(24, TOP - 1.4, "date", 3.5)
    for k in range(SPAN):
        y = TOP + (k + .5) * ROW
        out += text(4, y + 1, k + 1, 2.8, f'style="fill:{FAINT}"')
        if filled:
            d = MONTH + k * DAY
            out += text(10, y + 1.2, f"{d:%a} {d.day} {d:%b}", 3.3, start)
            for c, i in zip((52.5, 77.5, 103), range(3)):
                a = ANSWERS[i][k]
                out += text(c, y + 1.7, {1: "+", -1: MINUS, 0: ""}[int(a)], 5, 'font-weight="700"')
    return svg(116, round(TOP + h + .3, 2), out, None, "fig sheet")


def lineup(filled=False):
    """Six people, three waves each: a line where it crosses, and the part above the line shaded"""
    h, w = SPAN * ROW, 116 / 18
    out = "".join(f'<path d="M{k * w:.2f} {TOP - (5 if k % 3 else 9)}v{h + (5 if k % 3 else 9)}" stroke="{"#c3cfb8" if k % 3 else "#5d6b52"}" stroke-width="{.2 if k % 3 else .45}"/>' for k in range(19))
    out += fives(0)
    for n, (letter, born) in enumerate(WHO.items()):
        out += text((n * 3 + 1.5) * w, TOP - 5.4, letter, 4.4, 'font-weight="700"')
        for i, (name, p) in enumerate(WAVES):
            x = (n * 3 + i) * w
            out += text(x + w / 2, TOP - 1.4, name[0], 3.2)
            if not filled:
                continue
            for k in range(SPAN):
                s, y = side((days(born, MONTH) + k) % p, p), TOP + k * ROW
                if s > 0:
                    out += f'<rect x="{x + .5:.2f}" y="{y:.2f}" width="{w - 1:.2f}" height="{ROW + .04}" fill="{COLOUR[i]}" opacity=".6"/>'
                elif s == 0:
                    out += f'<path d="M{x + .5:.2f} {y + ROW / 2:.2f}h{w - 1:.2f}" stroke="{INK}" stroke-width=".7"/>'
    return svg(116, round(TOP + h + .3, 2), out, None, "fig sheet")


# ---------------------------------------------------------------- for the parts about the tests
def near(born, day):
    """Is a crossing on this day, or the one before or after?"""
    return any(side(r, p) == 0 for k in (-1, 0, 1) for r, (_, p) in zip(left(born, day + k * DAY), WAVES))


SHARE = sum(any(side(d % p, p) == 0 for _, p in WAVES) for d in range(model.TOGETHER)) / model.TOGETHER
NEAR = sum(any(side((d + k) % p, p) == 0 for k in (-1, 0, 1) for _, p in WAVES) for d in range(model.TOGETHER)) / model.TOGETHER


def squares(born, day, n=35):
    """A month and a bit: the crossing days dark, and the days beside them pale"""
    s, out = 15.5, ""
    for k in range(n):
        d = day + k * DAY
        x, y = (k % 7) * s, 6 + (k // 7) * 11
        on = any(side(r, p) == 0 for r, (_, p) in zip(left(born, d), WAVES))
        fill = "#c2570f" if on else "#f6cf9a" if near(born, d) else "#fff"
        out += f'<rect x="{x + .4}" y="{y}" width="{s - 1}" height="10" rx="1" fill="{fill}" stroke="#c9a878" stroke-width=".3"/>' + text(x + s / 2, y + 6.4, d.day, 4, f'style="fill:{"#fff" if on else INK}"')
        if k < 7:
            out += text(x + s / 2, 4, f"{d:%a}", 3.2)
    return svg(7 * s, 6 + ((n + 6) // 7) * 11, out)


def crashes():
    """What was said, what luck would do, and what was found"""
    out = ""
    for n, (label, a, b, fill) in enumerate((("What believers said", 40, 80, "#e8a34a"), ("What luck alone would give", 0, 20, "#9fb090"), ("What was found, in 205 crashes", 0, 20, "#c42c28"))):
        y = 3 + n * 13
        out += text(0, y + 1, label, 3.7, start) + f'<rect x="0" y="{y + 2.8}" width="110" height="5.4" fill="#f1ece2"/><rect x="{a * 1.1}" y="{y + 2.8}" width="{(b - a) * 1.1}" height="5.4" fill="{fill}"/>'
        out += text(b * 1.1 + 2, y + 6.9, f"{a} to {b} in a hundred" if a else f"about {b} in a hundred", 3.4, start) if b < 60 else text(a * 1.1 - 2, y + 6.9, f"{a} to {b} in a hundred", 3.4, end)
    return svg(112, 42, out)


def slip():
    """A forecast to cut out and seal up"""
    out = f'<rect x=".4" y=".4" width="115.2" height="71.2" rx="1.5" fill="#fff" stroke="{FAINT}" stroke-width=".35" stroke-dasharray="1.6 1.2"/>'
    for k, (label, y) in enumerate((("For (the day)", 11), ("I will be doing", 21))):
        out += text(5, y, label, 3.8, start) + f'<path d="M34 {y + .8}H111" stroke="#c9a878" stroke-width=".3"/>'
    for i, (name, _) in enumerate(WAVES):
        y = 32 + i * 9
        out += text(5, y, name, 3.8, start) + "".join(f'<rect x="{34 + j * 25}" y="{y - 3}" width="3.8" height="3.8" fill="none" stroke="{INK}" stroke-width=".3"/>' + text(40 + j * 25, y, t, 3.6, start) for j, t in enumerate(("up", "down", "crossing")))
    out += text(5, 58, "So I say", 3.8, start) + '<path d="M34 58.8H111" stroke="#c9a878" stroke-width=".3"/>' + text(5, 67, "Sealed up on", 3.8, start) + '<path d="M34 67.8H111" stroke="#c9a878" stroke-width=".3"/>'
    return svg(116, 72, out)


if __name__ == "__main__":
    for k, b in WHO.items():
        print(k, b, score(b), beaten(b))
    print("Nell, first day", days(NELL, MONTH), left(NELL, MONTH), [(nice(d), WAVES[i][0], up) for d, i, up in crossings(NELL, MONTH, SPAN)])
    print("Dad", [(nice(d), days(DAD, d), left(DAD, d), high(DAD, d)) for d in (CARD, CARD + 2 * DAY, NELL, VISIT)])
    print("crossing", SHARE, "near", NEAR, [spans(p) for _, p in WAVES])
    print("squares", sum(near(NELL, MONTH + k * DAY) for k in range(35)), sum(0 in [side(r, p) for r, (_, p) in zip(left(NELL, MONTH + k * DAY), WAVES)] for k in range(35)))
    print("answers", (ANSWERS > 0).sum(), (ANSWERS < 0).sum(), (ANSWERS == 0).sum())
