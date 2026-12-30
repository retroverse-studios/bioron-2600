"""BIORON's sums, in Python. The cartridge is checked against these, and its tables are made from them.

Three waves start together on the day of birth: body, 23 days; feelings, 28; mind, 33. How far along a wave is
on a day is the days since birth, divided by its length, and the remainder is all that matters.
"""
import datetime, math

WAVES = (("BODY", 23), ("FEELINGS", 28), ("MIND", 33))
DAYS = "MON TUE WED THU FRI SAT SUN".split()
MONTHS = "JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC".split()
TOGETHER = 23 * 28 * 33                 # days until all three start together again


def days(birth, day):
    return (day - birth).days


def height(r, period):
    """The wave's height on day r of its cycle, -100 to 100. None: it crosses the middle that day.

    It crosses on the day it starts and halfway through. The halfway point of an odd cycle falls between two
    days, and the day it has crossed by is the one that counts.
    """
    if r == 0 or r == (period + 1) // 2:
        return None
    return round(100 * math.sin(2 * math.pi * r / period))


def says(r, period):
    h = height(r, period)
    return "CROSSING" if h is None else ("UP" if h > 0 else "DOWN") + f" {abs(h)}"



def gap(a, b, period):
    """How far b's wave is ahead of a's, 0 to period-1. It is the same on every day there is."""
    return (a - b).days % period


def apart(g, period):
    """The same gap the shorter way round: the days between two people."""
    return min(g, period - g)


# ---------------------------------------------------------------- the chart
L = 4                                   # TV lines in a day
LINES = 96                              # and in the chart: 24 days
MIDDLE = 91                             # the colour clock where the paper changes shade
SWING = 44                              # how far a wave goes either side


def place(t, period):
    """The left edge, in colour clocks, of a wave's 4-wide dot on TV line t, counted from the first line of the day of birth.

    A day's four lines are drawn about its middle.
    """
    return round(MIDDLE + SWING * math.sin(2 * math.pi * (t - (L - 1) / 2) / (L * period))) - 2


def moves(period, shades=(0, 2)):
    """For each table index i, which stands for line t = -i: the move from line t to the next, for a TIA HM register, with the shade
    of the paper on line t, plain or ruled, in the low four bits, which the register ignores."""
    out = []
    n = L * period
    for i in range(n + LINES - 1):
        t = -i % n
        d = place(t + 1, period) - place(t, period)
        assert -7 <= d <= 7, d
        out.append(((-d) & 15) << 4 | shades[t % L == 0])
    return out


def places(period):
    n = L * period
    return [place(-i % n, period) for i in range(n + LINES - 1)]


def label(d, r, glyphs):
    """The byte beside line r (0 to 3) of the day of the month d. Even days have a number, five lines tall, so its last row falls
    on the odd day after. A new month has a line instead."""
    def row(day, k):
        text = f"{day:2d}"
        bits = "".join(glyphs[ch][k][:4] for ch in text)
        return sum(0x80 >> i for i, c in enumerate(bits) if c == "#")
    if d == 1:
        return 0xFE if r == 2 else 0
    if d % 2 == 0:
        return row(d, r)
    return row(d - 1, 4) if r == 0 else 0
