"""Check the cartridge against tools/model.py.

    python3 tests/test_game.py            (after make)
    JOBS=4 python3 tests/test_game.py     (four games at once; the default is one for each processor, up to eight)

Drives the ROM with the joystick in the kit's cycle-exact 6507. Dates are entered as a player would, some of them
at the ends of months and years, and the count and its three sums read off the screen. Then the chart. Where each wave
is on each of its 96 lines is worked out from what the program wrote to the TIA, and compared with the model, with the
paper's shade and the numbers beside the days; and so are the words under it, and all five pages of the reading. Then a friend: the chart of each wave for two, the gap, and what
the machine says about it. More pairs of dates are put
straight into the RAM that keeps them, chosen so that every reading comes up, for one person and for two. Then the stick, a day and a month at a time, to both ends of what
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
import qr                                       # noqa: E402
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
TITLE, DATES, CHART, QR = 0, 1, 2, 5                    # the rooms
D = datetime.date
FIRST, LAST = D(1900, 1, 1), D(2099, 12, 31)


def text(d):
    return f"{model.DAYS[d.weekday()]} {d.day} {model.MONTHS[d.month - 1]} {d.year}"


class Game(Lab):
    def __init__(self):
        super().__init__(ROM, SYM)
        self.quick()

    narrow = None

    def frame(self, *a, **k):
        """And after every frame, the sprites are three copies each again, as the kit has them: the chart has one, and a page
        drawn with those is only a third as wide."""
        super().frame(*a, **k)
        if self.n > 12 and self.narrow is None and (self.m.tia[NUSIZ0], self.m.tia[NUSIZ0 + 1], self.m.tia[CTRLPF]) != (6, 6, 0x10):
            self.narrow = self.n, self.z("room")

    def finish(self, out):
        super().finish(out)
        out.append((self.narrow is None, "every page has its whole width" + (f"; NOT: from frame {self.narrow[0]}, in room {self.narrow[1]}" if self.narrow else "")))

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

    seen = (None, None)

    def grid(self):
        """The picture, worked out once a frame."""
        if self.seen[0] != self.n:
            lit = self.picture()
            self.seen = self.n, [[(x, y) in lit for x in range(96)] for y in range(80)]
        return self.seen[1]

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
        while self.z("room") == TITLE:
            self.coin()
        self.until(lambda: self.z("room") == DATES and self.z("state") == 0 and not self.z("clearing") and self.z("mon"))
        self.until(self.drawn)

    def coin(self):
        """From the title, to the dates."""
        self.frames(12)                         # it may be only just switched on
        self.until(lambda: not self.z("clearing"))
        self.press(fire=True)
        self.until(lambda: self.z("room") == DATES and not self.z("clearing"))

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
        return self.z("room") == CHART and self.z("step") == 0x80 and self.z("paper") == model.LINES and self.still()

    def still(self):
        return not any(self.z(v) for v in ("goal", "left", "dl", "again"))

    def dates(self, born, today):
        """Two dates straight into the RAM that keeps them, from the chart, and the chart again."""
        self.keep(0, born)
        self.keep(3, today)
        self.again()

    def keep(self, at, d):
        self.m.e3ram[2][at:at + 3] = bytes([d.day, d.month, d.year - 1900])

    def menu(self):
        """On through the reading, to the menu. -> what is wrong with it, or None"""
        while self.z("page") != 6:
            self.press(fire=True)
            self.until(lambda: not self.z("dl"))
        got = [self.small(r) for r in (50, 56, 62, 68, 74)]
        inks = [self.z("zc", z) for z in (15, 21, 22, 23, 24)]
        want = reading.menu(self.z("view") != 0)
        ok = got == want and inks == [0x1C if i == self.z("pick") else 0x08 for i in range(5)]
        return None if ok else f"the menu is {got} in {inks}, not {want}"

    def choose(self, i):
        bad = self.menu()
        assert not bad, bad
        while self.z("pick") != i:
            self.press("D" if (i - self.z("pick")) % 5 in (1, 2) else "U")
        assert not self.menu(), self.menu()
        self.press(fire=True)

    def again(self):
        """Through the reading and the menu, to today's chart."""
        self.choose(3)
        self.printed()

    def today(self):
        d, m, y = self.m.e3ram[2][3:6]
        return D(1900 + y, m, d)

    def friend(self, d):
        """The chart for two, from any chart: the friend's birthday straight into the RAM, and past the question."""
        self.keep(6, d)
        self.choose(1)
        self.until(lambda: self.z("who") == 2 and self.z("room") == DATES)
        while self.z("room") == DATES:
            self.press(fire=True)
        self.printed()

    def check_pair(self, w, born, friend, day):
        """The chart for two and wave w, with `day` in the middle, and the lines under it. -> what is wrong, or None"""
        rows, (name, period) = self.beam(), model.WAVES[w]
        if self.z("view") != w + 1 or len(rows) != model.LINES:
            return f"view {self.z('view')}, {len(rows)} lines"
        for i, (x, shades) in enumerate(rows):
            at = {o: model.place(4 * model.days(b, day) - (model.LINES // 2 - 2) + i, period) for o, b in (("m0", born), ("m1", friend), ("bl", friend))}
            if x != at:
                return f"{name} on line {i} is at {x}, not {at}"
        bad = self.check_paper(rows, born, day)
        want = [text(day)] + reading.pair_page(0, w, born, friend, day)
        got = [self.small(r) for r in (50, 56, 62, 68)]
        inks = [self.z(v) for v in ("inkT", "inkB", "inkF", "inkM")] + [self.z("zc", z) for z in (15, 21, 22, 23, 24)]
        c = COLOURS[w]
        if inks != [0x0E, c, 0x0E, 0x0E, 0x0E, c, c, 0x0E, 0x1C]:
            bad = bad or f"the colours are {inks}"
        return bad or (f"{got}, not {want}" if got != want else None)

    def check_gap(self, w, born, friend, day):
        """What it says about the gap, and back. -> what is wrong, or None"""
        self.press(fire=True)
        self.until(lambda: not self.z("dl"))
        got, want = [self.small(r) for r in (50, 56, 62, 68, 74)], reading.pair_page(5, w, born, friend, day)
        inks = [self.z("zc", z) for z in (15, 21, 22, 23, 24)]
        bad = None if got == want and inks == [COLOURS[w], 0x0E, 0x0E, 0x0E, 0x1C] else f"{got} in {inks}, not {want}"
        bad = bad or self.menu()
        self.press("L")
        self.press("L")
        self.until(lambda: not self.z("dl"))
        name, period = model.WAVES[w]
        self.two |= {(w, reading.kind(model.apart(model.gap(born, friend, period), period), period))}
        return bad or self.check_pair(w, born, friend, day)

    two = frozenset()

    def wave(self, stick):
        """Left or right, with a friend: another wave, on fresh paper."""
        if stick:
            self.press(stick)
            self.until(lambda: self.z("step") != 0x80 or self.z("paper") != model.LINES, 5)
        self.printed()

    def drawn_heights(self):
        """Held on the paper: how many days old the oldest of the three heights is. None if one is half drawn."""
        born, day, worst = D(1900 + self.m.e3ram[2][2], self.m.e3ram[2][1], self.m.e3ram[2][0]), self.day(), 0
        for i, (name, period) in enumerate(model.WAVES):
            got = self.small(56 + 6 * i)
            ages = [a for a in range(12) if got == f"{name} {model.says((model.days(born, day) - a) % period, period)}"]
            if not ages:
                return 99
            worst = max(worst, ages[0])
        return worst

    def check_reading(self, born, day):
        """Every page about `day`, turned with fire or the stick, and back to the chart. -> what is wrong, or None"""
        n, words = model.days(born, day), []
        chart = [self.small(r) for r in (50, 56, 62, 68)]
        for k in range(1, 6):
            self.press(**({"fire": True} if k % 2 else {"stick": "R"}))
            self.until(lambda: not self.z("dl"))
            want = reading.page(k, n)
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

    def check_phone(self, born, friend=None):
        """The QR code of the chart on show, square by square against tools/qr.py, and the same chart printed again after it. -> what is wrong, or None"""
        day, wave = self.day(), self.z("view")
        self.choose(0)
        self.until(lambda: self.z("room") == QR and not self.z("clearing") and self.z("qready") and self.z("qstep") == self.sym["QS_DONE"], 300)
        self.frames(3)
        n = qr.SIZES[qr.VERSION][0]
        shown, found = bytes(self.m.e3ram[self.sym["RAM_QR"]][:6 * n]), ""
        for spots in qr.path(qr.VERSION):           # the bits, off the picture
            for y, x in spots:
                k, bit = qr.strip(qr.VERSION, x)
                found += str(int(bool(shown[k * n + n - 1 - y] & bit) ^ ((y + x) % 2 == 0)))
        key = [int(ch) for ch in f"{int(found[len(qr.FIXED) + 14:][:10], 2):03d}"]
        want = qr.message(born, day, friend, wave, key)
        bad = None if shown == bytes(qr.picture(qr.VERSION, qr.bioron(want))) else f"the QR code for {born}, {day}, {friend}, {wave}"
        self.link = want
        self.press(**({"fire": True} if self.n % 2 else {"select": True}))
        self.until(lambda: self.z("room") == CHART and not self.z("clearing"))
        self.printed()
        return bad or (self.check_pair(wave - 1, born, friend, day) if friend else self.check_chart(born, day))

    link = None

    def first_chart(self):
        """From the birthday, with the dates as they stand, hurrying through the sums."""
        self.ask()
        while self.z("who") == 0:               # fire moves from the day to the month to the year, and then on
            self.press(fire=True)
        self.ask()
        while self.z("room") == DATES:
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
        bad = self.check_paper(rows, born, day)
        if bad:
            return bad
        if self.small(50) != text(day):
            return f"the date is {self.small(50)}, not {text(day)}"
        for i, (name, period) in enumerate(model.WAVES):
            want = f"{name} {model.says(n % period, period)}"
            if self.small(56 + 6 * i) != want:
                return f"{self.small(56 + 6 * i)}, not {want}"
        return None

    def check_paper(self, rows, born, day):
        """Its shades, and the numbers beside the days."""
        n = model.days(born, day)
        for i, (_, shades) in enumerate(rows):
            t = 4 * n - (model.LINES // 2 - 2) + i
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
    g.until(lambda: g.z("room") == CHART and g.z("step") == 0x80)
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
        bad = g.check_chart(born, today) or g.check_reading(born, today)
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
        bad = bad or g.check_reading(born, day) or g.check_phone(born)
        out.append((not bad, f"{born} to {today}, then {day}" + (f"; NOT: {bad}" if bad else "")))
    g.finish(fin := [])
    return out, fin, g.n, g.read, frozenset()


def pairs_of(jobs):
    """Two people, all three waves, moved about, and what it says of each."""
    g, out = Game(), []
    g.first_chart()
    q = random.Random(str(jobs))
    for born, friend, today in jobs:
        g.dates(born, today)
        g.friend(friend)
        bad, day = None, today
        for turn in q.choice(("0LL", "0RR")):
            if turn != "0":
                g.wave(turn)
            w = g.z("view") - 1
            bad = bad or g.check_pair(w, born, friend, day) or g.check_gap(w, born, friend, day)
            stick = q.choice("UD")
            day = max(born, min(LAST, day + datetime.timedelta(1 if stick == "D" else -1)))
            g.press(stick)
            g.until(g.still)
            bad = bad or g.check_pair(w, born, friend, day)
        bad = bad or g.check_phone(born, friend)
        out.append((not bad, f"{born} and {friend}, on {today}" + (f"; NOT: {bad}" if bad else "")))
    g.finish(fin := [])
    return out, fin, g.n, frozenset(), g.two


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
    out.append((g.day() == D(2000, 2, 29), "after the reading, the menu goes back to today"))
    g.choose(3)
    g.frames(3)
    out.append((g.z("page") == 0 and g.z("room") == CHART and g.z("paper") == model.LINES, "and from today's reading, to the chart, with nothing printed again"))
    g.again()
    bad = g.check_chart(D(2000, 2, 29), D(2000, 2, 29))
    out.append((bad is None, "which has its own words back" + (f"; NOT: {bad}" if bad else "")))
    lines = set()
    for _ in range(1100):
        g.frame()
        if not g.z("dl"):
            lines.add(g.z("head"))
    out.append((lines == {0, 1, 2, 3}, "four lines of help take turns"))
    behind = 0
    for i in range(200):                        # held, every line under the paper keeps up: none is more than a few days old
        g.frame("D")
        if i > 40 and g.drawn_heights() is not None:
            behind = max(behind, g.drawn_heights())
    g.until(g.still)
    out.append((behind <= 4, f"the stick held for 200 frames: the words are never more than {behind} days behind"))
    g.finish(fin := [])
    return out, fin, g.n


def ways_two(_):
    """The menu, and the ways to a friend and back."""
    g, out = Game(), []
    g.first_chart()
    g.dates(D(2000, 2, 29), D(2000, 2, 29))
    g.choose(4)
    g.ask()
    out.append((g.z("who") == 0, "the menu's last line asks for another birthday"))
    while g.z("who") == 0:
        g.press(fire=True)
    g.ask()
    while g.z("room") == DATES:
        g.press(fire=True)
    g.printed()
    g.choose(1)
    g.ask()
    out.append((g.z("who") == 2 and g.small(0) == "YOUR FRIEND'S BIRTHDAY?" and g.middle().replace("O", "0") == "1 JAN 1980", "its first, for a friend's: " + g.middle()))
    g.set(D(2000, 3, 1))
    g.press(fire=True)
    g.until(lambda: g.z("head") == g.sym["W_EARLY2"])
    g.until(g.drawn)
    out.append((g.small(0) == "THEY WERE NOT BORN YET!" and g.z("who") == 2 and g.middle().replace("O", "0") == "1 MAR 2000", "a friend born tomorrow: " + g.small(0)))
    for _ in range(70):
        g.frame(fire=True)
    g.printed()
    bad = g.check_chart(D(2000, 2, 29), D(2000, 2, 29))
    out.append((bad is None and g.z("view") == 0, "fire held there: your own chart" + (f"; NOT: {bad}" if bad else "")))
    g.choose(1)
    g.ask()
    g.set(D(1999, 12, 25))
    g.press(fire=True)
    g.printed()
    for s, w in (("", 0), ("L", 2), ("L", 1), ("R", 2), ("R", 0)):
        g.wave(s)
        bad = g.check_pair(w, D(2000, 2, 29), D(1999, 12, 25), D(2000, 2, 29))
        out.append((bad is None, f"you and a friend, {s or 'to begin with'}: {model.WAVES[w][0]}" + (f"; NOT: {bad}" if bad else "")))
    lines = set()
    for _ in range(1100):
        g.frame()
        if not g.z("dl"):
            lines.add(g.small(74))
    out.append((lines == {"UP, DOWN: A DAY", "LEFT, RIGHT: THE WAVE", "FIRE: READ THE GAP", "HOLD FIRE: START AGAIN"}, "and its own four lines of help"))
    g.again()
    bad = g.check_chart(D(2000, 2, 29), D(2000, 2, 29))
    out.append((bad is None and g.z("view") == 0, "back to your chart" + (f"; NOT: {bad}" if bad else "")))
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
    if seed > 1:                                # and two of the four with a flickering picture and no sound
        g.m.ram[g.sym["opts"] & 0x7F] = 0xC0
    if seed % 2:                                # half of them from the chart for two
        g.first_chart()
        g.friend(D(1990, 5, 5))
    else:
        g.ask()
    end = g.n + 2500
    while g.n < end:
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
    two, left = [(D(1980, 1, 1), D(1980, 1, 1), D(2027, 1, 1)), (LAST, FIRST, LAST), (FIRST, LAST, LAST)], {(w, k) for w in range(3) for k in range(4)}

    def kinds(gap):
        return {(w, reading.kind(model.apart(gap % p, p), p)) for w, (_, p) in enumerate(model.WAVES)}
    left -= kinds(0)
    while left:                                         # and people who between them have every gap there is a reading for
        gap = max(q.sample(range(-20000, 20000), 3000), key=lambda n: len(kinds(n) & left))
        left -= kinds(gap)
        a = some(D(1960, 1, 1), D(2030, 1, 1))
        b = a - datetime.timedelta(gap)
        two.append((a, b, some(max(a, b), LAST)))
    two += [(a, b, some(max(a, b), LAST)) for a, b in ((some(FIRST, LAST), some(FIRST, LAST)) for _ in range(6))]
    stick = [(D(1977, 9, 11), D(2026, 12, 30), False), (D(2000, 2, 29), D(2024, 2, 29), True), (FIRST, LAST, True), (D(1999, 12, 31), D(2000, 1, 9), True)]
    jobs = int(os.environ.get("JOBS", min(8, os.cpu_count() or 1)))
    results, frames, count, read, gaps = [], [], 0, set(), set()
    with ProcessPoolExecutor(jobs) as ex:
        fs = [ex.submit(ways, 0), ex.submit(ways_two, 0)] + [ex.submit(played, j) for j in stick] + [ex.submit(many, pairs[i::12]) for i in range(12)]
        fs += [ex.submit(pairs_of, two[i::7]) for i in range(7)] + [ex.submit(mash, s) for s in range(4)]
        for f in fs:
            out, fin, n, *seen = f.result()
            if seen:
                read |= seen[0]
                gaps |= seen[1]
            results += out
            frames += fin
            count += n
    results.append((all(ok for ok, _ in frames), f"{len(fs)} games, {count} frames: 262 lines a frame, reads and writes in bounds, stack clear"
                    + "".join("; " + t for ok, t in frames if not ok)))
    results.append((len(read) == len(reading.READINGS), f"{len(read)} of {len(reading.READINGS)} readings came up on {len(pairs)} charts"))
    results.append((len(gaps) == len(reading.TWO), f"{len(gaps)} of {len(reading.TWO)} for two people, on {len(two)} pairs"))
    report(results)


if __name__ == "__main__":
    main()
