"""The page of options, the chart for two from the title, and the jump to your next birthday.

    python3 tests/test_options.py   (after make) under a minute

Up on the title opens the page. Both settings are changed there with the stick and fire, and must still be set in every
other room. What the display chip is sent is compared with the picture in RAM, dot by dot: steady, the top line of
each row has the even strips and the bottom line the odd ones, on every frame. Solid, every other frame has them the other way
round, so that two frames between them light both lines of every dot. With the sound off, no note is louder than 0.
"""
import calendar, datetime, os, sys
from concurrent.futures import ProcessPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(ROOT, "kit", "tools"), os.path.join(ROOT, "tools"), os.path.join(ROOT, "tests")]
import how                                                      # noqa: E402
import model                                                    # noqa: E402
import title                                                    # noqa: E402
from data import OPTIONS                                        # noqa: E402
from ink import DOES, OTHER, TELLS, does                        # noqa: E402
from labtest import report                                      # noqa: E402
from test_game import CHART, D, DATES, LAST, TITLE              # noqa: E402
from test_how import COLUP0, COLUP1, GRP0, GRP1                 # noqa: E402
from test_title import HOW, PICTURES, Title                     # noqa: E402

OPTS = 4
ROWS = (8, 24, 34, 44, 56, 62, 68)
AUDV, HMOVE = (0x19, 0x1A), 0x2A
ZONE = [18] * 6 + [19] * 12 + [20] * 2 + [k // 2 for k in range(36)] + [21 + k // 6 for k in range(24)]


class Options(Title):
    def quick(self):
        """Every frame is run in full here."""

    loud = None

    def frame(self, *a, **k):
        if self.loud is None:
            self.loud, write, m = [], self.m.write, self.m

            def spy(addr, v):
                if not addr & 0x1080 and addr & 0x3F in AUDV and v:
                    self.loud.append((self.n, v))
                write(addr, v)
            m.write = spy
        super().frame(*a, **k)

    def sent(self):
        out, m, was = {}, self.m, self.m.on_tia
        m.on_tia = lambda line, at, reg, v, pc: out.setdefault(line, []).append((at, reg, v))
        self.frame()
        m.on_tia = was
        return [w for _, w in sorted(out.items())]

    def rows(self):
        """One frame: every row drawn as strips, [(whole row, its colour)], and whether its lines are the other way round."""
        lines = [w for w in self.sent() if sum(r in (GRP0, GRP1) for _, r, _ in w) >= 6]
        lines = [([v for _, r, v in w if r in (GRP0, GRP1)][:6], [(c, v) for c, r, v in w if r in (COLUP0, COLUP1)], any(r == HMOVE and c < 10 for c, r, _ in w)) for w in lines]        # moved right as it began: the odd strips
        assert len(lines) % 2 == 0, len(lines)
        starts = [s for _, _, s in lines]
        turned = starts[0]
        out = []
        for a, b in zip(lines[::2], lines[1::2]):
            assert a[2] == turned and b[2] != turned, starts
            even, odd = (b, a) if turned else (a, b)
            c = [x for x in a[1] + b[1] if x[0] < 36]
            out.append(([v for two in zip(even[0], odd[0]) for v in two], c[-1][1] if c else None))
        return out, turned

    def kept(self, first):
        lit = self.picture()
        return [[sum(1 << (7 - i) for i in range(8) if (s * 8 + i, y) in lit) for s in range(12)] for y in range(first, 80)]

    def solid(self, first, on):
        """Ten frames of a picture that is in RAM, from row `first` down. -> what is wrong, or None"""
        turns = []
        for _ in range(10):
            want, inks = self.kept(first), [self.z("zc", ZONE[y]) for y in range(first, 80)]
            got, turned = self.rows()
            got = got[-(80 - first):]
            turns.append(turned)
            if want != [r for r, _ in got]:
                return "the dots are not those in RAM"
            if any(c != i for y, (r, c), i in zip(range(first, 80), got, inks) if any(r) and not 18 <= y < 56):
                return "a row has the wrong colour"
        return None if turns in ([[False, True] * 5, [True, False] * 5] if on else [[False] * 10]) else f"the lines turned round {turns}"

    def says(self):
        return [self.small(r) for r in ROWS]

    def settle(self):
        self.frames(20)
        assert not self.z("odraw")


def page(_):
    g, out = Options(), []
    g.to(TITLE)
    g.frames(60)
    g.press("U")
    g.to(OPTS)
    state = [0, 0]

    def check(what, pick):
        g.settle()
        W = OPTIONS["words"]
        two = lambda t, k: W[W.index(t) + state[k]]                     # noqa: E731
        want = [W[0], two("PICTURE: STEADY", 0), two("SOUND: ON", 1), "BACK TO THE TITLE",
                two(OPTIONS["why"][pick], pick) if pick < 2 else OPTIONS["why"][2], "UP, DOWN: CHOOSE", OPTIONS["fire"][pick]]
        inks = [g.z("zc", ZONE[y]) for y in ROWS]
        rule = [TELLS] + [DOES if k == pick else OTHER for k in range(3)] + [DOES if does(t) else TELLS for t in want[4:]]
        ok = g.says() == want and inks == rule and g.z("opts") == state[0] << 7 | state[1] << 6
        bad = None if ok else f"{g.says()} in {inks}, not {want} in {rule}"
        bad = bad or g.solid(0, state[0])
        out.append((not bad, what + (f"; NOT: {bad}" if bad else "")))
    check("up on the title: the options, steady and with sound", 0)
    g.press(fire=True)
    state[0] = 1
    check("fire: the picture is solid at once, every dot two lines tall", 0)
    g.press("L")
    state[0] = 0
    check("left: steady again", 0)
    g.press("D")
    g.press("R")
    state[1] = 1
    n = g.n
    check("down and right: no sound", 1)
    out.append((not any(at > n for at, _ in g.loud), "and not a sound"))
    g.press("U")
    g.press("U")
    check("up and up: round to the last line", 2)
    g.press("R")
    check("where left and right do nothing", 2)
    g.press("D")
    g.press(fire=True)
    state[0] = 1
    check("down: round to the first, and solid", 0)
    g.press("U")
    g.press(fire=True)
    g.to(TITLE)
    out.append((g.z("opts") == 0xC0, "fire on the last line: the title, with both settings kept"))
    for keys in ({"select": True}, {"reset": True}):
        g.frames(60)
        g.press("U")
        g.to(OPTS)
        g.settle()
        g.press(**keys)
        g.frames(3)
        g.to(TITLE)
    out.append((g.z("opts") == 0xC0, "and so do SELECT and RESET"))
    g.finish(out)
    return out


def everywhere(opts):
    """The settings in every room."""
    g, out = Options(), []
    on, name = opts & 0x80, {0: "steady, with sound", 0xC0: "solid, without sound"}[opts]
    g.to(TITLE)
    g.m.ram[g.sym["opts"] & 0x7F] = opts
    g.frames(60)
    turns, bad = [], None
    for _ in range(60):
        got, turned = g.rows()
        turns.append(turned)
        n = g.which([r for r, _ in got[:63]])
        inks = [title.HUE[title.ZONE[y]] for y in range(63)]
        if n >= title.TURN or [c for _, c in got[:63]] != inks:
            bad = f"picture {n}"
    ok = turns in ([[False, True] * 30, [True, False] * 30] if on else [[False] * 60])
    out.append((ok and not bad, f"{name}: the title" + (f"; NOT: {bad or turns}" if bad or not ok else "")))
    g.press("D")
    g.to(HOW)
    dots, ink = how.page(os.path.join(ROOT, "words", "how.txt"))
    want, turns = [[int(r[s:s + 8].replace(".", "0").replace("#", "1"), 2) for s in range(0, 96, 8)] for r in dots], []
    for _ in range(10):
        got, turned = g.rows()
        turns.append(turned)
        bad = bad or (None if want == [r for r, _ in got] and all(c == i for (r, c), i in zip(got, ink) if any(r)) else "the dots or their colours")
    ok = turns in ([[False, True] * 5, [True, False] * 5] if on else [[False] * 10])
    out.append((ok and not bad, f"{name}: how it works" + (f"; NOT: {bad or turns}" if bad or not ok else "")))
    g.press(fire=True)
    g.to(TITLE)
    g.frames(50)
    g.coin()
    g.ask()
    bad = g.solid(56, on)
    out.append((not bad, f"{name}: the dates" + (f"; NOT: {bad}" if bad else "")))
    for who in (0, 1):
        while g.z("who") == who and not g.z("state"):
            g.press(fire=True)
        if not who:
            g.ask()
    g.printed()                                                         # with the count, unhurried
    bad = g.solid(50, on) or g.check_chart(D(1980, 1, 1), D(2027, 1, 1))
    out.append((not bad, f"{name}: the chart" + (f"; NOT: {bad}" if bad else "")))
    g.choose(2)
    g.frames(30)
    if opts:
        out.append((not g.loud, f"{name}: not a note"))
    else:
        out.append((len(g.loud) > 50 and max(v for _, v in g.loud) < 16, f"{name}: {len(g.loud)} notes"))
    g.finish(out)
    return out


def for_two(_):
    """Two people from the title."""
    g, out = Title(), []
    you, them, day = D(1977, 9, 11), D(1991, 7, 3), D(2026, 12, 30)
    g.to(TITLE)
    g.frames(60)
    said = lambda: (g.until(lambda: not g.z("tdraw")), (g.small(68), g.small(74)))[1]         # noqa: E731
    for stick, want in (("R", title.TWO), ("L", title.SAY[1]), ("L", title.TWO)):
        g.press(stick)
        out.append((said() == want and g.z("opts") == (want == title.TWO), f"{stick} on the title: {' / '.join(said())}"))
    pairs = set()
    for _ in range(900):
        g.frame()
        if not g.z("tdraw"):
            pairs.add((g.small(68), g.small(74)))
    out.append((pairs == set(title.SAY) - {title.SAY[1]} | {title.TWO}, "and that is what it says from then on"))

    def give(who, d, says):
        g.ask()
        ok = g.z("who") == who and g.small(0) == says
        g.set(d)
        g.press(fire=True)
        out.append((ok, f"{says} {d}"))
    give(0, you, "WHEN WERE YOU BORN?")
    give(2, them, "YOUR FRIEND'S BIRTHDAY?")
    g.ask()
    today = g.small(0)
    give(1, D(1985, 1, 1), today)
    g.until(lambda: g.z("head") == g.sym["W_EARLY2"])
    give(1, D(1970, 1, 1), "THEY WERE NOT BORN YET!")
    g.until(lambda: g.z("who") == 1 and g.z("head") in (g.sym["W_EARLY"], g.sym["W_EARLY2"]))
    give(1, day, g.small(0) if g.drawn() else (g.until(g.drawn), g.small(0))[1])
    out.append((out[-1][1].split("!")[0] in ("THEY WERE NOT BORN YET", "YOU WERE NOT BORN YET"), "today before either of them"))
    g.printed()
    bad = g.check_pair(0, you, them, day)
    out.append((not bad, "the chart for two, straight away" + (f"; NOT: {bad}" if bad else "")))
    g.choose(1)
    g.frames(3)
    g.printed()
    bad = g.check_pair(0, you, them, D(2027, 9, 11))
    out.append((not bad, "both of them on your next birthday" + (f"; NOT: {bad}" if bad else "")))
    g.choose(2)
    g.printed()
    bad = g.check_chart(you, day)
    out.append((not bad, "back to your own" + (f"; NOT: {bad}" if bad else "")))
    g.choose(0)
    g.ask()
    for _ in range(70):
        g.frame(fire=True)
    g.printed()
    out.append((not g.check_chart(you, day), "fire held at another friend's birthday: your chart"))
    g.choose(3)
    g.ask()
    while g.z("who") == 0:
        g.press(fire=True)
    g.ask()
    out.append((g.z("who") == 2, "another birthday: and then a friend's, as before"))
    for _ in range(70):
        g.frame(fire=True)
    g.ask()
    out.append((g.z("who") == 0, "fire held there: the birthday"))
    g.finish(out)
    return out


def next_birthday(born, day):
    while day < LAST:
        day += datetime.timedelta(1)
        if day.month == born.month and day.day == min(born.day, calendar.monthrange(day.year, day.month)[1]):
            return day
    return day


def birthdays(jobs):
    g, out = Title(), []
    g.first_chart()
    for born, today in jobs:
        g.dates(born, today)
        day = today
        for _ in range(2):                                              # and then the one after
            day = next_birthday(born, day)
            g.choose(1)
            g.frames(3)
            g.printed()
            bad = (g.day() != day and f"it went to {g.day()}") or g.check_chart(born, day)
            out.append((not bad, f"born {born}, after {today}: {day}" + (f"; NOT: {bad}" if bad else "")))
    g.finish(out)
    return out


if __name__ == "__main__":
    days = [(D(1977, 9, 11), D(2026, 12, 30)), (D(2000, 2, 29), D(2026, 12, 30)), (D(2000, 2, 29), D(2027, 2, 28)), (D(1980, 1, 1), D(2026, 12, 31)),
            (D(1980, 1, 1), D(1980, 1, 1)), (D(1960, 12, 31), D(2098, 12, 31)), (D(1900, 1, 1), D(2099, 3, 1)), (D(1980, 2, 29), D(2095, 3, 1))]
    with ProcessPoolExecutor(int(os.environ.get("JOBS", min(6, os.cpu_count() or 1)))) as pool:
        jobs = [pool.submit(page, 0), pool.submit(everywhere, 0), pool.submit(everywhere, 0xC0), pool.submit(for_two, 0)] + [pool.submit(birthdays, days[i::3]) for i in range(3)]
        report([r for j in jobs for r in j.result()])
