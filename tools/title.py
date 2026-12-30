"""The title screen: the machine itself. It has tape reels for eyes, its own waves for a mouth, and the paper for a tongue.

    python3 tools/title.py OUTDIR               the pictures, their colours and the words, for src/title.inc
    python3 tools/title.py OUT.png [SCALE]      a look at every picture, in its colours

96 dots by 63 rows, and then two lines of words. The rows are in zones, ZONE, each with a colour, HUE. PICTURES says
what is in each picture: the reels turn and the wave goes by for as long as nobody presses fire. Then a coin comes
down on the slot, a frame at a time, and the paper comes out.
"""
import math, os, sys

from PIL import Image, ImageDraw

W, H, ASPECT, BIG = 96, 63, 1.17, 8             # a dot is narrower than a row is high
TURN = 8                                        # pictures until the reels and the wave are back where they began
COINS = (5.2, 3.6, 1.7, 0.9)                    # how wide the coin is as it turns on its edge, and then it has gone in
PAPER = (5, 7, 10)                              # and then the paper, longer and longer
PICTURES = [(k, 0, 0) for k in range(TURN)] + [(0, c, 0) for c in COINS] + [(2 + 2 * k, 0, p) for k, p in enumerate(PAPER)]


def draw(turn=0, coin=0, paper=0):
    im = Image.new("L", (W * BIG, H * BIG), 0)
    d = ImageDraw.Draw(im)

    def box(x0, y0, x1, y1, r=0, on=1):
        d.rounded_rectangle([x0 * BIG, y0 * BIG, x1 * BIG - 1, y1 * BIG - 1], r * BIG, fill=255 * on)

    def oval(x, y, r, on=1, wide=None):
        w = r if wide is None else wide
        d.ellipse([(x - w * ASPECT) * BIG, (y - r) * BIG, (x + w * ASPECT) * BIG, (y + r) * BIG], fill=255 * on)
    # the machine, all in one piece
    box(10, 16, 86, 56, 3)
    # two reels of tape for eyes, each with three windows
    for x in (28, 68):
        oval(x, 25.5, 8.6, 0)
        oval(x, 25.5, 7.4)
        for k in range(3):
            a = 2 * math.pi * (k / 3 + turn / TURN / 3)
            oval(x + 4.2 * math.cos(a) * ASPECT, 25.5 + 4.2 * math.sin(a), 2.1, 0)
        oval(x, 25.5, 1.0, 0)
    # the slot for the coin, for a nose
    if coin:
        oval(48, 26, 6.6, 0, coin + 1.2)
        oval(48, 26, 5.4, 1, coin)
        if coin > 3:
            box(47, 23, 49, 29, 0, 0)
    else:
        box(47, 22, 49, 31, 0, 0)
    # the mouth: a screen, with its wave
    box(14, 36, 82, 51, 2, 0)
    wave = [((x / 4) * BIG, (43.5 - 5.0 * math.sin(2 * math.pi * ((x / 4 - 48) / 32 + turn / TURN))) * BIG) for x in range(17 * 4, 79 * 4 + 1)]
    d.line(wave, fill=255, width=int(2.1 * BIG), joint="curve")
    # the slot the paper comes out of, and the paper, hanging down in front
    box(30, 53, 66, 55, 0, 0)
    if paper:
        box(31, 54, 65, 54 + paper, 0, 0)
        box(33, 54, 63, 53 + paper)
    out = im.resize((W, H), Image.BOX).point(lambda v: 255 * (v > 127))
    px = out.load()
    for y in range(55, 53 + paper):             # its holes, down both sides
        if (y - paper) % 3 == 0:
            for x in (34, 35, 60, 61):
                px[x, y] = 0
    return out


LETTERS = {                                     # 13 by 12, SABLON's. I and R are new
    "B": "###########.. ############. ###.......### ###.......### ###......###. ###########.. ############. ###......#### ###.......### ###.......### ############. ###########..",
    "I": "############# ############# .....###..... .....###..... .....###..... .....###..... .....###..... .....###..... .....###..... .....###..... ############# #############",
    "O": "..#########.. .###########. ###.......### ###.......### ###.......### ###.......### ###.......### ###.......### ###.......### ###.......### .###########. ..#########..",
    "R": "###########.. ############. ###.......### ###.......### ###......###. ###########.. ##########... ###...###.... ###....###... ###.....###.. ###......###. ###.......###",
    "N": "###.......### ####......### #####.....### ######....### ###.###...### ###..###..### ###...###.### ###....###### ###.....##### ###......#### ###.......### ###.......###",
}
NAME, NAME_ROW = "BIORON", 2
ZONE = [0] * 4 + [1] * 2 + [2] * 2 + [3] * 2 + [4] * 2 + [5] * 3 + [6] * 5 + [7] * 5 + [8] * 5 + [9] * 5 + [10] * 5 + [11] * 2 + [12] * 3 + [13] * 2 + [14] * 3 + [15] * 3 + [16] * 3 + [17] * 7
HUE = [0x46, 0x36, 0x2A, 0xCA, 0xAA, 0x9A]      # the name, through the colours of the three waves
HUE += [0x3C, 0x3A, 0x3A, 0x38]                 # the cabinet's orange
HUE += [0x46, 0x2A, 0xCA, 0xAA, 0x9A]           # and the waves' colours again, up to down
HUE += [0x38, 0x36, 0x0E]                       # and the paper

SCENE = 6                                       # the first zone under the name: once the coin is in, a rainbow runs through these
# The two lines of words: white tells, over yellow for what the stick and fire do.
SAY = [("YOUR UPS AND DOWNS", "FIRE: DROP A COIN"), ("JUST YOU", "RIGHT: YOU AND A FRIEND"),
       ("NEVER WRONG, IT SAYS.", "DOWN: HOW IT WORKS"), ("NOBODY ELSE SAYS SO.", "UP: OPTIONS")]
TWO = ("YOU AND A FRIEND", "LEFT: JUST YOU")    # in place of the second pair, when the chart is for two
AFTER = [(8, 9), (9, 6), (10, 6), (11, 7), (0, 10), (12, 8), (13, 8), (14, 16)]     # after fire: a picture, and frames of it
SPIN = 6                                        # frames of each picture before that


def picture(n):
    im = draw(*PICTURES[n])
    for i, ch in enumerate(NAME):
        for y, row in enumerate(LETTERS[ch].split()):
            for x, v in enumerate(row):
                if v == "#":
                    im.putpixel((4 + i * 15 + x, NAME_ROW + y), 255)
    return [[int(im.getpixel((x, y)) > 0) for x in range(W)] for y in range(H)]


def main(out):
    from data import line
    from ink import DOES, TELLS, does
    assert len(ZONE) == H and len(HUE) == max(ZONE) + 1 <= 23
    pairs = SAY + [TWO]
    lines = sorted({t for two in pairs for t in two})
    assert all(does(b) and not does(a) for a, b in pairs) and len(lines) <= 10
    head = "; Made by tools/title.py. Do not edit.\n"

    def table(name, vals):
        return (name + "\n" if name else "") + "".join("        .byte " + ",".join(f"${v:02X}" for v in vals[i:i + 16]) + "\n" for i in range(0, len(vals), 16))
    for n in range(len(PICTURES)):              # a strip of 8 dots is 63 bytes, the bottom row first, and one over: four to a page
        g = picture(n)
        with open(os.path.join(out, f"title_pic{n}.inc"), "w") as f:
            f.write(head + "".join(table("", [sum(v << (7 - i) for i, v in enumerate(r[k:k + 8])) for r in reversed(g)] + [0]) for k in range(0, W, 8)))
    for base, k, name in (("SL_MENU", 0, "title_pics"), ("SL_MENU_F", 1, "title_pics_f")):
        with open(os.path.join(out, name + ".inc"), "w") as f:
            f.write(head + ("; All 15 pictures again, with the kernel that flickers\n" if k else "; Pictures 1 to 14, two to a slice, each with its copy of the kernel\n"))
            for n in range(1 - 2 * k, len(PICTURES), 2):
                f.write(f"        org [{base}+{(n + 1) // 2}] * $800\n        rorg $F000\n        TITLE_PIC {k}\n        include \"title_pic{max(n, 0)}.inc\"\n")
                if n > 0:
                    f.write(f"        TITLE_KERNEL $F500, {k}\n        ALIGN 256\n        include \"title_pic{n + 1}.inc\"\n")
    with open(os.path.join(out, "title_zone.inc"), "w") as f:
        f.write(head + table("", ZONE[::-1]))
    with open(os.path.join(out, "title_say.inc"), "w") as f:
        f.write(head + f"TI_ZONES = {len(HUE)}\nTI_SCENE = {SCENE}\nTI_SAYS = {len(SAY)}\nTI_LINES = {len(lines)}\nTI_TURN = {TURN}\nTI_SPIN = {SPIN}\nTI_AFTERS = {len(AFTER)}\n"
                f"TI_TELLS = ${TELLS:02X}\nTI_DOES = ${DOES:02X}\n" + table("TiHue", HUE) + table("TiShow", [a for a, _ in AFTER]) + table("TiLong", [b for _, b in AFTER])
                + table("TiUpper", [lines.index(a) * 24 for a, _ in pairs]) + table("TiLower", [lines.index(b) * 24 for _, b in pairs])
                + "TiWords\n" + "".join(table("", [ord(c) for c in line(t)]) for t in lines))


def look(path, scale=3):
    from palette import rgb
    n = len(PICTURES)
    im = Image.new("RGB", (5 * 100, (n + 4) // 5 * 70), "#222")
    for n in range(n):
        for y, row in enumerate(picture(n)):
            for x, v in enumerate(row):
                im.putpixel((n % 5 * 100 + x, n // 5 * 70 + y), rgb(HUE[ZONE[y]] if v else 0))
    im.resize((int(im.width * 1.71 * scale), im.height * 2 * scale), 0).save(path)


if __name__ == "__main__":
    look(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 3) if sys.argv[1].endswith(".png") else main(sys.argv[1])
