"""What the machine says about a day: words/readings.txt, and which of them a day gets.

    python3 tools/reading.py [BIRTHDAY DAY]       check them all, or print one day's reading; dates are 1977-09-11
"""
import datetime, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from font import cells  # noqa: E402
import model  # noqa: E402

STATES = ("CROSSING UP", "RISING", "HIGH", "EASING OFF", "CROSSING DOWN", "SINKING", "LOW", "COMING UP")
SHORT = ("CROSSING", "RISING", "HIGH", "EASING OFF", "CROSSING", "SINKING", "LOW", "COMING UP")     # beside the wave's name
DAYS = ("ALL UP", "ALL DOWN", "ONLY BODY UP", "ONLY FEELINGS UP", "ONLY MIND UP", "ONLY BODY DOWN", "ONLY FEELINGS DOWN",
        "ONLY MIND DOWN", "ONE CROSSES", "TWO CROSS", "THREE CROSS")
BY_WAVE = (1, 2, 3, 7, 4, 6, 5, 0)      # by which are up: 1 body, 2 feelings, 4 mind
PEAK = 85                               # high, or low, from this height on
WIDTH = 24


def state(r, period):
    """Which of STATES a wave is in on day r of its cycle."""
    h = model.height(r, period)
    if h is None:
        return 0 if r == 0 else 4
    if abs(h) >= PEAK:
        return 2 if h > 0 else 6
    if h > 0:
        return 1 if r < period / 4 else 3
    return 5 if r < period * 3 / 4 else 7


def next_crossing(r, period):
    """Days until the wave crosses again, from 1."""
    return next(d for d in range(1, period) if model.height((r + d) % period, period) is None)


def load():
    out = {}
    for text in open(os.path.join(HERE, "..", "words", "readings.txt")):
        if text.strip() and text[0] != "#":
            who, how, *three = [x.strip() for x in text.split("|")]
            assert len(three) == 3, text
            for x in three:
                assert len(cells(x)) <= WIDTH, f"{len(cells(x))} cells: {x}"
            out.setdefault((who, how), []).append(three)
    keys = [(w, s) for w, _ in model.WAVES for s in STATES] + [("DAY", d) for d in DAYS]
    assert sorted(out) == sorted(keys), set(out) ^ set(keys)
    assert all(len(v) == 2 for v in out.values())
    return [three for k in keys for three in out[k]]       # in the cartridge's order


READINGS = load()


def turn(n):
    """Which of its two readings a day gets. Not simply odd or even: the 28 always crosses on an even day."""
    return (n ^ n >> 2) & 1


def number(page, n):
    """Which of READINGS page 1 to 4 shows on day n of a life."""
    states = [state(n % p, p) for _, p in model.WAVES]
    if page < 4:
        return (page - 1) * 16 + states[page - 1] * 2 + turn(n)
    crossing = sum(s in (0, 4) for s in states)
    if crossing == 3:
        return 48 + 20 + (n != 0)
    if crossing:
        return 48 + (7 + crossing) * 2 + turn(n)
    return 48 + BY_WAVE[sum((s < 4) << i for i, s in enumerate(states))] * 2 + turn(n)


def days(n):
    return f"{n} DAY" + "S" * (n != 1)


def page(k, n, today=True):
    """The five lines of page k, 1 to 5, on day n: `today` if that is the day the machine was told it is."""
    if k == 5:
        wait = min(next_crossing(n % p, p) for _, p in model.WAVES)
        return [f"DAY {n} OF YOUR LIFE", "NEXT CROSSING" + (" TOMORROW" if wait == 1 else ": " + days(wait)),
                "ALL THREE START AGAIN", "IN " + days(model.TOGETHER - n % model.TOGETHER),
                "FIRE: BACK TO THE CHART" if today else "FIRE: BACK TO TODAY"]
    if k == 4:
        head = "ALL THREE TOGETHER"
    else:
        name, period = model.WAVES[k - 1]
        head = f"{name} {SHORT[state(n % period, period)]}"
    return [head] + READINGS[number(k, n)] + ["FIRE: GO ON"]


if __name__ == "__main__":
    if len(sys.argv) == 3:
        a, b = map(datetime.date.fromisoformat, sys.argv[1:])
        for k in range(1, 6):
            print("\n".join(x.center(WIDTH) for x in page(k, model.days(a, b))), end="\n\n")
    else:
        used = {}
        for n in range(model.TOGETHER):
            for k in range(1, 5):
                used[number(k, n)] = used.get(number(k, n), 0) + 1
        print(len(READINGS), "readings;", len(READINGS) - len(used), "never come up; the rarest:",
              sorted((v, READINGS[i][0]) for i, v in used.items())[:4])
