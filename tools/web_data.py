"""What the web page needs to give the cartridge's own readings.

    python3 tools/web_data.py                       writes site/report/data.js
    python3 tools/web_data.py --cases 300           charts and what is right for them, for tests/test_report.mjs

The words are the cartridge's, from the files it is built from.
"""
import datetime, json, os, random, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import model, qr, reading, title  # noqa: E402

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")


def everything():
    return {"waves": [list(w) for w in model.WAVES], "states": reading.SHORT, "peak": reading.PEAK, "byWave": reading.BY_WAVE,
            "readings": [" ".join(r) for r in reading.READINGS], "two": [" ".join(r) for r in reading.TWO],
            "letters": [title.LETTERS[ch].split() for ch in title.NAME]}


def cases(count):
    rng, out = random.Random(6), []
    first, last = datetime.date(1900, 1, 1), datetime.date(2099, 12, 31)
    some = lambda lo, hi: lo + datetime.timedelta(rng.randrange((hi - lo).days + 1))       # noqa: E731
    for i in range(count):
        born = first if i == 0 else some(first, last)
        day = last if i == 0 else born if i % 40 == 1 else born + datetime.timedelta(model.TOGETHER) if i % 40 == 2 and born.year < 2040 else some(born, last)
        friend = None if i % 2 else born if i % 40 == 4 else some(first, day)
        wave, key = rng.randrange(1, 4) if friend else 0, [rng.randrange(10) for _ in range(3)]
        n = model.days(born, day)
        out.append({"code": qr.message(born, day, friend, wave, key), "key": key, "born": str(born), "day": str(day), "friend": friend and str(friend), "wave": wave, "n": n,
                    "says": [model.says(n % p, p) for _, p in model.WAVES], "pages": [[x[0], " ".join(x[1:4])] for x in (reading.page(k, n) for k in range(1, 5))],
                    "sums": reading.page(5, n)[1:4],
                    "pair": friend and [[*reading.pair_page(0, w, born, friend, day), " ".join(reading.pair_page(5, w, born, friend, day)[1:4])] for w in range(3)]})
    return out


if __name__ == "__main__":
    if sys.argv[1:2] == ["--cases"]:
        print(json.dumps(cases(int(sys.argv[2]))))
    else:
        with open(os.path.join(ROOT, "site", "report", "data.js"), "w") as f:
            f.write("// Made by tools/web_data.py from the cartridge's own words. Do not edit.\nexport default " + json.dumps(everything(), indent=0) + ";\n")
