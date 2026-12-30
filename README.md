# BIORON

Biorhythms for the Atari 2600. Enter a birthday and see three waves, for body, feelings and mind. They were a craze in the 1970s, with their own calculators and arcade machines, and this is the cartridge that should have been on the shelf in 1977.

**[Play it in your browser](https://bioron-2600.retroverse.studio/)**, or [download the cartridge](https://bioron-2600.retroverse.studio/bioron.bin). There is [a manual](https://bioron-2600.retroverse.studio/manual.html), [a book for beginners](https://bioron-2600.retroverse.studio/bioron-book.pdf), and [a box, labels and a poster to print](https://bioron-2600.retroverse.studio/print.html).

**Status, 2026-12-30:** it can be played from start to finish, and its page plays it in a browser. It has a title screen and a page about how it works. It asks for a birthday and today's date, counts the days, prints the chart, reads any day on it, and puts you and a friend on one chart. A page of options has the picture and the sound. A QR code takes the chart to a phone. It has [a manual](MANUAL.md), a book for beginners, a box, labels, a poster and a trailer. It began with a [brief](BRIEF.md), and the [journal](JOURNAL.md) tells how it goes.

The sums are exact. Biorhythms have been tested, many times, and they do not work. It is for fun: there is no scientific evidence that it tells anybody anything, and nothing here predicts anything.

## Playing it

Build it, then open `build/bioron.bin` in [Stella](https://stella-emu.github.io/):

    make
    stella -bs 3E build/bioron.bin

The arrow keys are the stick and the space bar is fire. Up and down change a date, left and right move along it, and fire goes on. On the title, fire drops a coin, down is how it works, and up is the options. Left and right choose a chart for one or for two. RESET goes back to the title. The chart runs down the screen like a paper printout, with today in the middle. A wave to the right is up and one to the left is down. Up and down move by a day, left and right by a month, and fire reads the day in the middle: a page for each wave, one for the three together, and one with two sums that are sure. After the last page comes a menu, which can also take the chart on to your next birthday.

The menu's first line, SEND TO MY PHONE, draws a QR code. A phone's camera opens it as [a long strip of computer paper](https://bioron-2600.retroverse.studio/report.html), with the same words, six weeks of the chart and the days when a wave crosses. It can be saved, printed and moved to another day, and the page can make a chart from dates typed into it. The dates are in the part of the link after the #, which a browser never sends to a server. They are scrambled, so nobody reads them at a glance, but whoever has the link can open it.

The options are the picture and the sound, and they stay as they are set until the power goes off. The picture is steady with a dark line between its lines, or solid with a flicker, and which is better depends on the screen.

The title or the menu can put a friend on the chart. It asks for their birthday, and then shows one wave at a time: yours in the wave's colour, theirs in white. Left and right change the wave, up and down move by a day, and fire reads the gap between you, which never changes. Hold fire to start again.

## How it is built

A 64K cartridge of the 3E kind, on the studio's lab kit, which is copied into `kit/`. It needs [dasm](https://dasm-assembler.github.io/) and Python 3, and Node for the report page's test. On any one line of the screen each wave is in only one place, so each is a single moving dot of its own colour and nothing flickers. `tools/model.py` has the sums in Python, `words/readings.txt` and `words/two.txt` have the readings, and `python3 tools/reading.py 1977-09-11 2027-01-01` prints one. `make test` checks the cartridge against them.

## The family

BIORON is one of the Fortune Machines, with [NUMERON](https://github.com/retroverse-studios/numeron-2600), [ASTRON](https://github.com/retroverse-studios/astron-2600), [ARCANON](https://github.com/retroverse-studios/arcanon-2600), [HEXON](https://github.com/retroverse-studios/hexon-2600), [ESPERON](https://github.com/retroverse-studios/esperon-2600) and [SABLON](https://github.com/retroverse-studios/sablon-2600), which are finished too. [RUNON](https://github.com/retroverse-studios/runon-2600) is still to come.

## The page

`site/report.html` and `site/report/` are the report, and `tools/web_data.py` gives it the cartridge's words. The front page, `site/index.html`, runs the cartridge with `site/play.js`, and the emulator is in `site/player/`. `tools/art.py` finishes [the paintings](art/README.md), `tools/compose_print.py` makes the box and the labels, and `tools/poster.py` the poster. `make site` copies the cartridge to the page, runs those three, and makes the manual, the journal and the other documents into pages with the studio's landing-kit.

[BIORON for the web](https://bioron.retroverse.studio/) tests the waves on you, with a diary of three taps a day.

## The book

`make book` writes `site/bioron-book.pdf`, 64 pages of A5. The words are in `book/pages.py`, and `book/draw.py` draws the charts. The waves and the machine's sayings come from `tools/` and `words/`, so the book and the cartridge cannot disagree. It stops if a page is too long, or if a sentence about the sums is no longer true. [`book/TO-CHECK.md`](book/TO-CHECK.md) lists what was left out because no good source was found, and what rests on only one.

## Who made this, and how

BIORON is made with the help of generative AI models, under the direction of Michael Borck. [`AI-USE.md`](AI-USE.md) says which parts, and how the work is checked.

## Licence

The code and the cartridge are under the MIT licence ([`LICENSE`](LICENSE)). The words, pictures and documents are under CC BY-NC-SA 4.0 ([`LICENSE-DOCS`](LICENSE-DOCS)).
