"""Check the cartridge against tools/model.py.

    python3 tests/test_game.py            (after make)
    JOBS=4 python3 tests/test_game.py     (four games at once; the default is one for each processor, up to eight)

Drives the ROM with the joystick in the kit's cycle-exact 6507. Dates are entered as a player would, some of them
at the ends of months and years, and the count and its three sums read off the screen. Then the chart. Where each wave
is on each of its 96 lines is worked out from what the program wrote to the TIA, and compared with the model, with the
paper's shade and the numbers beside the days; and so are the words under it, and all five pages of the reading. More pairs of dates are put
straight into the RAM that keeps them, chosen so that every reading comes up. Then the stick, a day and a month at a time, to both ends of what
there is; the ways back; buttons at random; and the checks every kit cartridge owes: every
frame 262 lines, no stray read or write, the stack clear of the variables.
"""
import calendar, datetime, os, random, sys
from concurrent.futures import ProcessPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "kit", "tools"))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import model                                    # noqa: E402
from data import COLOURS, MED, big, med         # noqa: E402
from font import G, uncells                     # noqa: E402
from labtest import Lab, report                 # noqa: E402
import reading                                  # noqa: E402

GLYPH = {tuple(rows): ch for ch, rows in G.items()}
MEDIUM = {tuple(map(tuple, med(ch))): ch for ch in reversed(MED)}   # reversed: 0 and O are one shape, read as 0
LARGE = {tuple(map(tuple, big(ch))): ch for ch in "0123456789 "}
ROM, SYM = (os.path.join(ROOT, "build", "bioron." + e) for e in ("bin", "sym"))
WSYNC, NUSIZ0, COLUP0, COLUBK, CTRLPF, GRP0 = 0x02, 0x04, 0x06, 0x09, 0x0A, 0x1B
OBJECTS = {"m0": (0x12, 0x22, 0x1D), "m1": (0x13, 0x23, 0x1E), "bl": (0x14, 0x24, 0x1F)}     # reset, motion, enable
HMOVE, HMCLR = 0x2A, 0x2B
D = datetime.date
FIRST, LAST = D(1900, 1, 1), D(2099, 12, 31)


def text(d):
    return f"{model.DAYS[d.weekday()]} {d.day} {model.MONTHS[d.month - 1]} {d.year}"


class Game(Lab):
    def __init__(self):
        super().__init__(ROM, SYM)
        self.quick()

    def quick(self):
        """Jump over the picture's rows, which take 152 cycles each whatever is drawn, but for one frame in 25, which is run in full to
        see that the jump lands where the kernel does. The chart's own lines are always run in full. The kit's waits
        for the timer are cut short by whole turns of their loop. NUMERON's."""
        m, step, top, end = self.m, self.m.step, self.sym["NuS"] & 0xFFFF, self.sym["HiOff"] & 0xFFFF
        due = [None]
        fixed = m.rom[-2048:]
        waits = {0xF800 + i for i in range(2040) if fixed[i:i + 4] == b"\xAD\x84\x02\x30" and fixed[i + 5:i + 7] == b"\xD0\xF9"}
        assert len(waits) == 2, "the kit's two waits for the timer"

        def quick():
            if m.pc == top and due[0] is None:
                due[0] = m.clk + (m.y + 1) * 152 + 2
                if self.n % 25:
                    m.clk, m.pc, m.a, m.y = due[0], end, 0, 0xFF
                    due[0] = None
            elif m.pc == end:
                assert m.clk == due[0] or due[0] is None, "the rows did not take 152 cycles each"
                due[0] = None
            elif m.pc in waits:                 # lda INTIM, bmi, bne: 9 cycles a turn, and nothing else happens
                left = m._timer_expires_at() - m.clk
                if m.t_armed and left > 300:
                    m.clk += (left - 200) // 9 * 9
            step()
        m.step = quick

    def until(self, what, limit=900):
        for _ in range(limit):
            if what():
                return
            self.frame()
        raise AssertionError("a test has lost its way")

    def grid(self):
        lit = self.picture()
        return [[(x, y) in lit for x in range(96)] for y in range(80)]

    def small(self, top):
        g = self.grid()
        cell = [tuple("".join("#" if v else "." for v in g[top + r][c * 4:c * 4 + 4]) for r in range(5)) for c in range(24)]
        return " ".join(uncells("".join(GLYPH.get(c, "?") for c in cell)).split())

    def middle(self):
        g = self.grid()
        return "".join(MEDIUM.get(tuple(tuple(g[8 + r][c * 8:c * 8 + 8]) for r in range(10)), "?") for c in range(12)).strip()

    def large(self):
        g = self.grid()
        return "".join(LARGE.get(tuple(tuple(g[20 + r][8 + c * 16:24 + c * 16]) for r in range(36)), "?") for c in range(5)).strip()

    def drawn(self):
        return not any(self.z(v) for v in ("dl", "lhalf", "dm", "du")) and self.z("dg") == self.z("dgend")

    def ask(self):
        self.until(lambda: self.z("room") == 0 and self.z("state") == 0 and not self.z("clearing") and self.z("mon"))
        self.until(self.drawn)

    def set(self, d):
        """The date on show to d, with the stick, the shorter way round. The month first, so that the day has its whole range."""
        goal = {1: ("mon", d.month, 12), 2: ("yr", d.year - 1900, 200), 0: ("eday", d.day, calendar.monthrange(d.year, d.month)[1])}
        for f in (1, 2, 0, 2):
            while self.z("field") != f:
                self.press("R" if self.z("field") < f else "L")
            name, want, n = goal[f]
            up = (want - self.z(name)) % n
            stick = "U" if up <= n - up else "D"
            left = lambda: min((want - self.z(name)) % n, (self.z(name) - want) % n)    # noqa: E731
            if left() > 12:
                while left() > 2:
                    self.frame(stick)
                self.frames(2)
            while self.z(name) != want:
                self.press(stick)

    def enter(self, born, today):
        self.ask()
        self.set(born)
        self.press(fire=True)
        self.until(lambda: self.z("who") == 1)
        self.ask()
        self.set(today)
        self.press(fire=True)

    def printed(self):
        self.until(self.printed_yet)

    def printed_yet(self):
        return self.z("room") == 1 and self.z("step") == 0x80 and self.z("paper") == model.LINES and self.still()

    def still(self):
        return not any(self.z(v) for v in ("goal", "left", "dl"))

    def dates(self, born, today):
        """Two dates straight into the RAM that keeps them, from the chart, and the chart again."""
        keep = self.m.e3ram[2]
        keep[0:6] = bytes([born.day, born.month, born.year - 1900, today.day, today.month, today.year - 1900])
        self.again()

    def again(self):
        """Through the reading, and today's chart afresh."""
        while self.z("room"):
            self.press(fire=True)
            self.until(lambda: self.z("room") == 0 or not self.z("dl"))
            assert self.z("page") or self.z("room") == 0, "the reading ended, and today did not come"
        self.printed()

    def check_reading(self, born, day, today):
        """Every page about `day`, turned with fire or the stick, and back to the chart. -> what is wrong, or None"""
        n, words = model.days(born, day), []
        chart = [self.small(r) for r in (50, 56, 62, 68)]
        for k in range(1, 6):
            self.press(**({"fire": True} if k % 2 else {"stick": "R"}))
            self.until(lambda: not self.z("dl"))
            want = reading.page(k, n, day == today)
            got = [self.small(r) for r in (50, 56, 62, 68, 74)]
            if got != want:
                return f"page {k} on {day} is {got}, not {want}"
            if k < 5:
                words.append(reading.number(k, n))
            inks = [self.z(v) for v in ("inkB", "inkF", "inkM")]
            if inks != [c if k in (w + 1, 4, 5) else c & 0xF0 | 2 for w, c in enumerate(COLOURS)]:
                return f"page {k} has the waves in {inks}"
            lines = [self.z("zc", z) for z in (15, 21, 22, 23, 24)]
            if lines != [COLOURS[k - 1] if k < 4 else 0x0E, 0x0E, 0x0E, 0x0E, 0x1C]:
                return f"page {k} has its lines in {lines}"
        self.read |= set(words)
        for _ in range(5):                      # and back again
            self.press("L")
        self.until(lambda: not self.z("dl"))
        if self.z("page") or [self.small(r) for r in (50, 56, 62, 68)] != chart:
            return f"the chart's own words did not come back: page {self.z('page')}, {[self.small(r) for r in (50, 56, 62, 68)]}, not {chart}"
        return None

    read = frozenset()

    def first_chart(self):
        """From the birthday, with the dates as they stand, hurrying through the sums."""
        self.ask()
        while self.z("who") == 0:               # fire moves from the day to the month to the year, and then on
            self.press(fire=True)
        self.ask()
        while self.z("room") == 0:
            self.press(fire=True)
        self.printed()

    def day(self):
        return D(1900 + self.z("yr"), self.z("mon"), self.z("eday"))

    # -------------------------------------------------------------- the chart, from the TIA's side
    def beam(self):
        """One frame: for each line of paper, top first, where each wave is, the number's row, and the paper's two shades."""
        log = []
        self.m.on_tia = lambda line, at, reg, v, pc: log.append((line, at, reg, v))
        self.frame()
        self.m.on_tia = None
        x, motion, on = dict.fromkeys(OBJECTS, 0), dict.fromkeys(OBJECTS, 0), dict.fromkeys(OBJECTS, 0)
        rows, cur, numbers, colour = {}, None, 0, 0
        for line, at, reg, v in log:
            if cur != line:
                cur = line
                shade = []
            for o, (res, hm, en) in OBJECTS.items():
                if reg == res:
                    x[o] = (3 * at - 68 + 4) % 160
                elif reg == hm:
                    motion[o] = (v >> 4) - (16 if v & 0x80 else 0)
                elif reg == en:
                    on[o] = v & 2
            if reg == HMOVE:
                x = {o: (x[o] - motion[o]) % 160 for o in x}
                moved = line
            elif reg == HMCLR:
                motion = dict.fromkeys(OBJECTS, 0)
            elif reg == COLUP0:
                colour = v
            elif reg == GRP0:
                if at > 60:
                    numbers = v
            elif reg == COLUBK:
                shade.append((at, v))
                if len(shade) == 2:
                    rows[line] = shade
            if line in rows and len(rows[line]) == 2 and reg == COLUBK and all(on.values()) and moved == line:
                rows[line] = (dict(x), rows[line])
        self.numbers = self.rows_of_numbers(log, [k for k in sorted(rows) if isinstance(rows[k], tuple)])
        return [rows[k] for k in sorted(rows) if isinstance(rows[k], tuple)]

    @staticmethod
    def rows_of_numbers(log, lines):
        """What player 0 shows on each line: the last thing written before it."""
        out = []
        for k in lines:
            last = [v for line, at, reg, v in log if reg == GRP0 and (line < k or line == k and at < 26)]
            out.append(last[-1])
        return out

    def check_chart(self, born, day):
        """The whole chart and the words under it, with `day` in the middle. -> what is wrong with it, or None"""
        n = model.days(born, day)
        rows = self.beam()
        if len(rows) != model.LINES:
            return f"{len(rows)} lines"
        top = 4 * n - (model.LINES // 2 - 2)
        for i, (x, shades) in enumerate(rows):
            t = top + i
            for o, (name, period) in zip(("m0", "m1", "bl"), model.WAVES):
                if x[o] != model.place(t, period):
                    return f"{name} on line {i} is at {x[o]}, not {model.place(t, period)}"
            now = model.LINES // 2 - 2 <= i < model.LINES // 2 + 2
            ruled = t % 4 == 0
            want = (6 if now else 2 if ruled else 0, 8 | (4 if ruled else 2) if now else 4 if ruled else 2)
            if tuple(v for _, v in shades) != want or shades[0][0] > 24 or shades[1][0] != 53:
                return f"the paper on line {i} is {shades}, not {want}"
            d = day + datetime.timedelta(t // 4 - n) if FIRST <= day + datetime.timedelta(t // 4 - n) else None
            label = model.label(d.day, t % 4, G)
            if d.day == 1 and t % 4 == 0:
                before = (d - datetime.timedelta(1)).day
                label = model.label(before + 1, 0, G) if before % 2 == 0 else 0
            if self.numbers[i] != label:
                return f"the number on line {i}, {d}, is {self.numbers[i]:02X}, not {label:02X}"
        if self.small(50) != text(day):
            return f"the date is {self.small(50)}, not {text(day)}"
        for i, (name, period) in enumerate(model.WAVES):
            want = f"{name} {model.says(n % period, period)}"
            if self.small(56 + 6 * i) != want:
                return f"{self.small(56 + 6 * i)}, not {want}"
        return None


def played(job):
    """Dates entered with the stick, the count, and the chart."""
    born, today, hurry = job
    g, out = Game(), []
    g.enter(born, today)
    name = f"{born} to {today}"
    n = model.days(born, today)
    g.until(lambda: g.z("step") >= 5)
    if hurry:
        g.press(fire=True)
    g.until(lambda: g.z("step") == 13 and g.drawn())
    out.append((g.large() == str(n), f"{name}: {g.large()} days"))
    out.append((g.middle().replace("O", "0") == f"{today.day} {model.MONTHS[today.month - 1]} {today.year}".replace("O", "0"), f"{name}: the date, {g.middle()}"))
    for i, (w, p) in enumerate(model.WAVES):
        want = f"{w} BY {p}, {n % p} OVER"
        got = g.small(56 + 6 * i)
        out.append((got == want, f"{name}: {got}"))
    seen = []
    g.until(lambda: g.z("room") == 1 and g.z("step") == 0x80)
    while g.z("paper") < model.LINES:                   # it comes out a line at a time
        rows = g.beam()
        seen.append(len(rows))
    out.append((seen == sorted(seen) and len(set(seen)) > 90, f"{name}: the paper comes out a line at a time"))
    g.printed()
    bad = g.check_chart(born, today)
    out.append((bad is None, f"{name}: the chart" + (f"; NOT: {bad}" if bad else "")))
    g.finish(fin := [])
    return out, fin, g.n


def many(jobs):
    """Pairs of dates put into the RAM. The stick then takes each chart somewhere else."""
    g, out = Game(), []
    g.first_chart()
    q = random.Random(str(jobs))
    for born, today in jobs:
        g.dates(born, today)
        bad = g.check_chart(born, today) or g.check_reading(born, today, today)
        day = today
        for stick in q.sample("UDLR", 2):
            last = lambda y, m: calendar.monthrange(y, m)[1]            # noqa: E731
            month = last(day.year, day.month) if stick == "R" else last(day.year, day.month - 1) if day.month > 1 else 31
            step = {"U": -1, "D": 1, "L": -month, "R": month}[stick]
            day += datetime.timedelta(step)
            day = max(born, min(LAST, day))
            g.press(stick)
            g.until(g.still)
            bad = bad or (g.day() != day and f"{stick} went to {g.day()}, not {day}") or g.check_chart(born, day)
        bad = bad or g.check_reading(born, day, today)
        out.append((not bad, f"{born} to {today}, then {day}" + (f"; NOT: {bad}" if bad else "")))
    g.finish(fin := [])
    return out, fin, g.n, g.read


def ways(_):
    g, out = Game(), []
    g.ask()
    out.append((g.small(0) == "WHEN WERE YOU BORN?", g.small(0)))
    out.append(([g.small(r) for r in (56, 62, 68, 74)] == ["UP, DOWN CHANGE IT", "LEFT, RIGHT MOVE", "FIRE GO ON", ""], "the help under it"))
    g.enter(D(2000, 2, 29), D(2000, 2, 28))
    g.until(lambda: g.z("head") == g.sym["W_EARLY"])
    g.until(g.drawn)
    out.append((g.small(0) == "YOU WERE NOT BORN YET!" and g.z("state") == 0, "a birthday tomorrow: " + g.small(0)))
    g.press("U")
    g.set(D(2000, 2, 29))
    g.press(fire=True)                          # born today
    g.until(g.printed_yet, 1500)
    bad = g.check_chart(D(2000, 2, 29), D(2000, 2, 29))
    out.append((bad is None, "born today: all three start together" + (f"; NOT: {bad}" if bad else "")))
    g.press("U")
    g.until(g.still)
    out.append((g.day() == D(2000, 2, 29), "and no day before it"))
    for _ in range(40):                         # held: day after day
        g.frame("D")
    g.until(g.still)
    out.append((g.day() > D(2000, 3, 4), f"the stick held goes on and on: {g.day()}"))
    bad = g.check_chart(D(2000, 2, 29), g.day())
    out.append((bad is None, "and the chart is right there" + (f"; NOT: {bad}" if bad else "")))
    g.again()
    out.append((g.day() == D(2000, 2, 29), "after the reading, fire goes back to today"))
    for _ in range(6):
        g.press(fire=True)
    g.until(lambda: not g.z("dl"))
    out.append((g.z("page") == 0 and g.z("room") == 1 and g.z("paper") == model.LINES, "and from today's reading, to the chart"))
    lines = set()
    for _ in range(1100):
        g.frame()
        if not g.z("dl"):
            lines.add(g.z("head"))
    out.append((lines == {0, 1, 2, 3}, "four lines of help take turns"))
    g.frames(5)
    for _ in range(70):
        g.frame(fire=True)
    g.ask()
    out.append((g.z("who") == 0 and g.day() == D(2000, 2, 29), "fire held: the birthday again, as it was"))
    while g.z("who") == 0:
        g.press(fire=True)
    g.ask()
    for _ in range(70):
        g.frame(fire=True)
    g.ask()
    out.append((g.z("who") == 0, "and from today's date"))
    while g.z("who") == 0:
        g.press(fire=True)
    g.ask()
    while g.z("state") == 0:
        g.press(fire=True)
    g.until(lambda: g.z("step") == 11)
    g.press(select=True)
    g.ask()
    out.append((g.z("who") == 0, "SELECT, from the sums"))
    g.first_chart()
    g.press(reset=True)
    g.ask()
    out.append((g.z("who") == 0, "RESET, from the chart"))
    g.finish(fin := [])
    return out, fin, g.n


def mash(seed):
    g, q = Game(), random.Random(seed)
    g.ask()
    while g.n < 2500:
        stick, fire = q.choice(["", "", "U", "D", "L", "R"]), q.random() < .3
        for _ in range(q.choice((1, 3, 8, 30))):
            g.frame(stick, fire, reset=q.random() < .001, select=q.random() < .001)
    g.finish(fin := [])
    return [], fin, g.n


def main():
    q = random.Random(1977)

    def some(lo, hi):
        return lo + datetime.timedelta(q.randrange((hi - lo).days + 1))
    pairs = [(FIRST, LAST), (FIRST, D(1900, 3, 1)), (D(1999, 12, 31), D(2000, 1, 1)), (D(1904, 2, 29), D(2028, 2, 29)), (D(1980, 1, 1), LAST),
             (D(1950, 6, 1), D(1950, 6, 1) + datetime.timedelta(model.TOGETHER))]
    def shows(n):
        return {reading.number(k, n) for k in range(1, 5)}
    left = set(range(len(reading.READINGS))) - set().union(*(shows(model.days(*p)) for p in pairs))
    while left:                                         # days that between them have every reading
        n = max(q.sample(range(model.TOGETHER), 4000) + [n for n in range(model.TOGETHER) if len(left) < 12 and shows(n) & left],
                key=lambda n: len(shows(n) & left))
        left -= shows(n)
        a = some(FIRST, LAST - datetime.timedelta(n))
        pairs.append((a, a + datetime.timedelta(n)))
    stick = [(D(1977, 9, 11), D(2026, 12, 30), False), (D(2000, 2, 29), D(2024, 2, 29), True), (FIRST, LAST, True), (D(1999, 12, 31), D(2000, 1, 9), True)]
    jobs = int(os.environ.get("JOBS", min(8, os.cpu_count() or 1)))
    results, frames, count, read = [], [], 0, set()
    with ProcessPoolExecutor(jobs) as ex:
        fs = [ex.submit(played, j) for j in stick] + [ex.submit(many, pairs[i::8]) for i in range(8)]
        fs += [ex.submit(ways, 0)] + [ex.submit(mash, s) for s in range(4)]
        for f in fs:
            out, fin, n, *seen = f.result()
            read = read.union(*seen)
            results += out
            frames += fin
            count += n
    results.append((all(ok for ok, _ in frames), f"{len(fs)} games, {count} frames: 262 lines a frame, reads and writes in bounds, stack clear"
                    + "".join("; " + t for ok, t in frames if not ok)))
    results.append((len(read) == len(reading.READINGS), f"{len(read)} of {len(reading.READINGS)} readings came up on {len(pairs)} charts"))
    report(results)


if __name__ == "__main__":
    main()
