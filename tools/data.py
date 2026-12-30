"""Make the cartridge's pictures, words and tables, in build/gen/.

    python3 tools/data.py OUTFOLDER

pics.inc     slice 1: the opening picture (96 dots by 36 rows) and the large digits (16 by 36)
words.inc    slice 2: the letters of the middle line (8 by 10) and every line of small words, 24 cells each
tables.inc   the addresses the dates' room looks up
names.inc    the names of the words, which are 24 bytes each, and the colours
moves.inc    slice 4: how the three waves move from line to line, and where they are on each
pairs.inc    slice 9: the moves again, each wave's for the left of the paper and for the right, for two people on one wave
reading*.inc the readings, 28 to a slice, and what the reading's room looks up
opts_words.inc      the page of options, for far.inc
chart_tables.inc    what the chart's room looks up: the numbers beside the days, and how high a wave is
A picture is stored a column of 8 dots at a time, bottom row first, as the kernel counts.
"""
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from font import G as SMALL, cells  # noqa: E402
from ink import DOES, TELLS, ink  # noqa: E402
import model  # noqa: E402
import reading  # noqa: E402

H = 36
# The middle line's letters: 7 dots by 5, each row drawn twice. NUMERON's.
MED = {
    "0": ".#####. ##...## ##...## ##...## .#####.", "1": "..###.. .####.. ...##.. ...##.. .######",
    "2": "######. .....## .#####. ##..... #######", "3": "######. .....## ..####. .....## ######.",
    "4": "##...## ##...## ####### .....## .....##", "5": "####### ##..... ######. .....## ######.",
    "6": ".#####. ##..... ######. ##...## .#####.", "7": "####### .....## ....##. ...##.. ...##..",
    "8": ".#####. ##...## .#####. ##...## .#####.", "9": ".#####. ##...## .###### .....## .#####.",
    " ": "....... ....... ....... ....... .......", "A": "..###.. .##.##. ##...## ####### ##...##",
    "B": "######. ##...## ######. ##...## ######.", "C": ".###### ##..... ##..... ##..... .######",
    "D": "######. ##...## ##...## ##...## ######.", "E": "####### ##..... #####.. ##..... #######",
    "F": "####### ##..... #####.. ##..... ##.....", "G": ".###### ##..... ##..### ##...## .######",
    "I": ".###### ...##.. ...##.. ...##.. .######", "J": ".....## .....## .....## ##...## .#####.",
    "L": "##..... ##..... ##..... ##..... #######", "M": "##...## ###.### ##.#.## ##...## ##...##",
    "N": "##...## ###..## ##.#.## ##..### ##...##", "O": ".#####. ##...## ##...## ##...## .#####.",
    "P": "######. ##...## ######. ##..... ##.....", "R": "######. ##...## ######. ##..##. ##...##",
    "S": ".###### ##..... .#####. .....## ######.", "T": ".###### ...##.. ...##.. ...##.. ...##..",
    "U": "##...## ##...## ##...## ##...## .#####.", "V": "##...## ##...## ##...## .##.##. ..###..",
    "Y": "##...## .##.##. ..###.. ...##.. ...##..",
}
MED_ORDER = "".join(MED)

# The opening picture's name, 5 by 7.
BIG = {
    "B": "####. #...# #...# ####. #...# #...# ####.", "I": "##### ..#.. ..#.. ..#.. ..#.. ..#.. #####",
    "O": ".###. #...# #...# #...# #...# #...# .###.", "R": "####. #...# #...# ####. #.#.. #..#. #...#",
    "N": "#...# ##..# ##..# #.#.# #..## #..## #...#",
}

# Every line of small words, 24 cells. The three sums start at the left; the rest are centred.
WORDS = [
    ("BLANK", ""), ("BORN", "WHEN WERE YOU BORN?"), ("TODAY", "WHAT IS THE DATE TODAY?"), ("FRIEND", "YOUR FRIEND'S BIRTHDAY?"),
    ("EARLY", "YOU WERE NOT BORN YET!"), ("EARLY2", "THEY WERE NOT BORN YET!"),
    ("COUNT", "YOUR DAYS SO FAR"),
    ("HELP1", "UP, DOWN  CHANGE IT"), ("HELP2", "LEFT, RIGHT  MOVE"), ("HELP3", "FIRE  GO ON"), ("HELP4", "HOLD FIRE  GO BACK"),
    ("OVER1", "BODY|BY 23,    OVER"), ("OVER2", "FEELINGS|BY 28,    OVER"), ("OVER3", "MIND|BY 33,    OVER"),
    ("CHART1", "  BODY|"), ("CHART2", "  FEELINGS|"), ("CHART3", "  MIND|"),
    ("STICK1", "UP, DOWN: A DAY"), ("STICK2", "LEFT, RIGHT: A MONTH"), ("STICK3", "FIRE: READ THIS DAY"), ("STICK4", "HOLD FIRE: START AGAIN"),
    ("PAIR2", "LEFT, RIGHT: THE WAVE"), ("PAIR3", "FIRE: READ THE GAP"),
]
COLOURS = (0x46, 0xCA, 0x9A)            # body, feelings, mind: the lights on the cabinet's painting


def med(ch):
    return [[c == "#" for c in row + "."] for row in MED[ch].split() for _ in range(2)]


def big(ch):
    """A digit twice the middle line's size, 16 by 20, in the middle of 36 rows."""
    g = [[v for v in row for _ in (0, 1)] for row in med(ch) for _ in (0, 1)]
    empty = [[False] * 16]
    return empty * 8 + g + empty * 8


def logo():
    """The name, over three waves of dots."""
    g = [[False] * 96 for _ in range(H)]
    for i, ch in enumerate("BIORON"):
        for r, row in enumerate(BIG[ch].split()):
            for c, v in enumerate(row):
                if v == "#":
                    for y in range(3):
                        g[r * 3 + y][13 + i * 12 + c * 2] = g[r * 3 + y][14 + i * 12 + c * 2] = True
    for period in (23, 28, 33):
        for x in range(96):
            y = round(29.5 - 5.5 * math.sin(2 * math.pi * x / (period * 2)))
            g[y][x] = True
    return g


def columns(grid):
    """A picture's bytes: each column of 8 dots, bottom row first."""
    return [sum(0x80 >> i for i in range(8) if row[x + i]) for x in range(0, len(grid[0]), 8) for row in reversed(grid)]


# The page of options. A line about a setting is followed by the same line for the other way.
OPTIONS = {
    "words": ["OPTIONS", "PICTURE: STEADY", "PICTURE: SOLID", "SOUND: ON", "SOUND: OFF", "BACK TO THE TITLE",
              "STEADY, WITH DARK LINES", "SOLID, BUT IT FLICKERS", "TICKS, DINGS AND PAPER", "NOT A SOUND", "KEPT UNTIL POWER IS OFF",
              "UP, DOWN: CHOOSE", "FIRE: CHANGE IT", "FIRE: GO BACK"],
    "page": ["OPTIONS", "PICTURE: STEADY", "SOUND: ON", "BACK TO THE TITLE", "OPTIONS", "UP, DOWN: CHOOSE", "OPTIONS"],     # lines 4 and 6 are the next two
    "why": ["STEADY, WITH DARK LINES", "TICKS, DINGS AND PAPER", "KEPT UNTIL POWER IS OFF"],
    "fire": ["FIRE: CHANGE IT", "FIRE: CHANGE IT", "FIRE: GO BACK"],
}


def line(text):
    """A line's 24 cells: in the middle, or, with a |, what is before it in the first ten."""
    if "|" in text:
        a, b = map(cells, text.split("|"))
        t = a.ljust(10) + b
        t = t.ljust(24)
    else:
        t = cells(text)
        t = (" " * ((24 - len(t)) // 2) + t).ljust(24)
    assert len(t) == 24, text
    return t


def bytes_(f, vals):
    for i in range(0, len(vals), 16):
        f.write("        .byte " + ",".join(f"${v:02X}" for v in vals[i:i + 16]) + "\n")


def table(f, name, exprs):
    """The addresses exprs as two tables, low bytes and high."""
    for half, op in (("Lo", "<"), ("Hi", ">")):
        f.write(f"{name}{half}\n")
        for i in range(0, len(exprs), 12):
            f.write("        .byte " + ",".join(f"{op}({e})" for e in exprs[i:i + 12]) + "\n")


def heights(period):
    """Each day's height, for the cartridge: bit 7 for down, and $7F for crossing."""
    return [0x7F if h is None else (0x80 if h < 0 else 0) | abs(h) for h in (model.height(r, period) for r in range(period))]


def chars(text):
    return [ord(c) for c in cells(text)]


def main(out):
    def new(name):
        f = open(os.path.join(out, name), "w")
        f.write("; made by tools/data.py. Do not edit.\n")
        return f
    with new("pics.inc") as f:
        f.write("Logo\n")
        bytes_(f, columns(logo()))
        f.write("Digits\n")
        for d in "0123456789 ":
            bytes_(f, columns(big(d)))
    with new("words.inc") as f:
        f.write("Words\n")                     # first, because WordAt wants it at the start of a page
        for _, text in WORDS:
            bytes_(f, [ord(c) for c in line(text)])
        f.write("Med\n")
        for ch in MED_ORDER:
            bytes_(f, columns(med(ch)))
    with new("names.inc") as f:
        for i, (name, _) in enumerate(WORDS):
            f.write(f"W_{name} = {i}\n")
        for name, c in zip(("C_BODY", "C_FEEL", "C_MIND"), COLOURS):
            f.write(f"{name} = ${c:02X}\n")
        f.write(f"C_TELLS = ${TELLS:02X}\nC_DOES = ${DOES:02X}\nLINES = {model.LINES}\n")
    with new("tables.inc") as f:
        table(f, "Logo", [f"Logo+{c * H}" for c in range(12)])
        table(f, "Digit", [f"Digits+{i * 2 * H}" for i in range(11)])
        table(f, "Med", [f"Med+{i * 10}" for i in range(len(MED_ORDER))])
        f.write("Mon3\n")
        for m in model.MONTHS:
            bytes_(f, [MED_ORDER.index(c) for c in m])
    with new("moves.inc") as f:
        for name, period in model.WAVES:
            v = model.moves(period, (2, 4) if name == "MIND" else (0, 2))     # body's are the left of the paper, mind's the right
            f.write(f"Move{name}\n")
            bytes_(f, v + [0] * (256 - len(v)))
        for name, period in model.WAVES:
            f.write(f"Place{name}\n")
            bytes_(f, model.places(period))
    with new("pairs.inc") as f:
        for name, period in model.WAVES:
            for shades in ((0, 2), (2, 4)):
                v = model.moves(period, shades)
                bytes_(f, v + [0] * (256 - len(v)))
    for i in range(3):
        with new(f"reading{i}.inc") as f:
            for three in (reading.READINGS + reading.TWO)[i * 28:i * 28 + 28]:
                for x in three:
                    bytes_(f, [ord(c) for c in line(x)])
    with new("reading_tables.inc") as f:
        f.write("StateAt                       ; how each wave is on each day of its cycle\n")
        for _, period in model.WAVES:
            bytes_(f, [reading.state(r, period) for r in range(period)])
        f.write("NextAt                        ; and how many days until it crosses again\n")
        for _, period in model.WAVES:
            bytes_(f, [reading.next_crossing(r, period) for r in range(period)])
        f.write("Tall                          ; how high each is, as in chart_tables.inc\n")
        for _, period in model.WAVES:
            bytes_(f, heights(period))
        f.write("Cycle\n")
        bytes_(f, [p for _, p in model.WAVES])
        f.write("Quart                         ; two people this far apart are close,\n")
        bytes_(f, [p // 4 for _, p in model.WAVES])
        f.write("Most                          ; and this is as far as they can be\n")
        bytes_(f, [p // 2 for _, p in model.WAVES])
        f.write("ByWave\n")
        bytes_(f, reading.BY_WAVE)
        f.write(f"TOGETHER = {model.TOGETHER}\nStateWord                     ; 12 cells each\n")
        for x in reading.SHORT:
            bytes_(f, [ord(c) for c in cells(x).ljust(12)])
        f.write("WaveWord\n")
        for x, _ in model.WAVES:
            bytes_(f, [ord(c) for c in ("  " + cells(x)).ljust(12)])
        f.write("ReadLines\n")
        for name, text in (("GO", "FIRE: GO ON"), ("NEXT", "FIRE: WHAT NEXT?"),
                           *zip(("PHONE", "FRIEND", "BDAY", "TODAY", "BIRTH"), reading.menu(False)),
                           *zip(("OTHER", "YOURS"), reading.menu(True)[1::2]), ("DAY", "ALL THREE TOGETHER"), ("AGAIN", "ALL THREE START AGAIN")):
            f.write(f"RL_{name} = * - ReadLines\n")
            bytes_(f, [ord(c) for c in line(text)])
    with new("opts_words.inc") as f:             # the page of options, for far.inc
        words = list(dict.fromkeys(t for v in OPTIONS.values() for t in v))
        at = lambda k: [words.index(v) for v in OPTIONS[k]]
        for name, vals in (("OpSays", at("page")), ("OpWhy", at("why")), ("OpFire", at("fire"))):
            f.write(name + "\n")
            bytes_(f, vals)
        for c, name in (("<", "OpLo"), (">", "OpHi")):
            f.write(name + "".join(f"\n        .byte {c}(OpWords+{24 * n})" for n in range(len(words))) + "\n")
        f.write("OpWords\n")
        for t in words:
            bytes_(f, [ord(c) for c in line(t)])
    with new("chart_tables.inc") as f:
        f.write("LabTab\n")
        bytes_(f, [0] * 4 + [model.label(d, r, SMALL) for d in range(1, 32) for r in range(4)])
        f.write("HeightAt .byte 0, 23, 51\nHeight                        ; bit 7: down. $7F: crossing\n")
        for _, period in model.WAVES:
            bytes_(f, heights(period))
        for name, text in (("SayUp", "UP          "), ("SayDown", "DOWN        "), ("SayCross", "CROSSING    ")):
            f.write(name + "\n")
            bytes_(f, [ord(c) for c in cells(text)[:12]])
        f.write("DayName\n")                   # four cells each: a wide letter takes two
        for d in model.DAYS:
            bytes_(f, [ord(c) for c in cells(d).ljust(4)])
        f.write("MonName\n")
        for m in model.MONTHS:
            bytes_(f, [ord(c) for c in cells(m).ljust(4)])


if __name__ == "__main__":
    main(sys.argv[1])
