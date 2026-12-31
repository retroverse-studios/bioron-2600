# How AI was used

BIORON is made with the help of generative AI models. This page says what they did, what I did, and how the work is checked. It covers the work up to 2026-12-30: a brief, a page, a cartridge, a page that plays it, a report page for its charts, a manual, a book for beginners, a box, labels, a poster and a trailer.

## What generative AI models did

- **The brief.** Looked up the history, suggested the name and how it could work on the console, and wrote [`BRIEF.md`](BRIEF.md).
- **The cartridge.** Designed the chart that runs down the screen, and wrote the 6502 assembly code, the Python programs that make its tables and pictures, the sounds and the words.
- **The readings.** Wrote all 70 for one person and the 12 for two, and chose which kind of day gets which.
- **The title.** Drew the machine with a face, in code, after the cabinet painted for the series' page, and wrote the page about how it works.
- **The QR code and the page it opens.** Wrote the code that draws the QR code on the console, and the page that prints the chart as a strip of paper, with its design, words and script.
- **The tests.** Wrote the model of the sums and the program that plays the cartridge and checks it.
- **The page.** Wrote the words, the HTML, the styles and the script. An image model painted the cabinet and the dust sheets, from descriptions that a language model wrote. A program drew the three waves on its screen.
- **The manual.** Wrote it, checked its history against what could be found, and took its pictures from the cartridge in an emulator.
- **The book for beginners.** Looked up more of the history and the tests, wrote the words, the story and the line-up test, and wrote the program that lays out its pages, does its sums and draws its charts. Its cover is the painting from the box.
- **The box, the labels and the poster.** An image model made the paintings, and [`art/README.md`](art/README.md) has the words it was given. It could not draw a chart, or keep three colours apart, so a program drew the paper in the machine's mouth and coloured the waves. Programs set the type and drew the poster.
- **The trailer.** Wrote its words and the program that plays the cartridge for it. Generative AI models made its voice and its music. The play in it is the cartridge in an emulator.
- **The documents.** Wrote the README, the journal and this page.

## What I did

I asked what could follow NUMERON, ASTRON and ARCANON. When this one was suggested I asked for a brief, and I agreed to the name. I asked for every one to work on the Atari 2600. When SABLON was finished I said to start this one. I looked at the first chart and kept it running down the screen. I agreed to the plan for the readings before they were written, and to putting two people on one chart. I played it and found the date pages cut to a third. I asked for the options, for a way straight to a chart for two, and for the jump to a birthday, and I asked not to have Christmas or any other day that not everybody keeps. I asked for the box, the label, the poster and the trailer, and said yes to publishing the trailer. I asked for a beginner's book, and whether it should show people how to look for the days that are coming and how to keep a diary to check the waves. I agreed to the plan for it before it was written.

I have followed the Atari 2600 scene for years and I am not an expert on this machine. The people who worked out how to program it are.

## The song

*Your Ups and Downs*, the song on the game's page, is not in the cartridge. Generative AI models wrote its words, from the cartridge's manual, its readings and README, and made its music and singing. Michael Borck picked it by ear from three takes. [How the song was made](https://third-voice.retroverse.studio/making-of.html) is told in the Third Voice project, which keeps a song for each game.

## What AI did not make

The fonts on the page are Limelight, by Eben Sorkin, and Alegreya Sans, by Juan Pablo del Peral. The machine's words in the book are in IBM Plex Mono, by Mike Abbink and Bold Monday. Wilhelm Fliess, Hermann Swoboda and Alfred Teltscher thought of the three cycles. The lab kit under the cartridge is this studio's own, made in the same way. dasm assembles the code. On the page the cartridge runs in [6502.ts](https://github.com/6502ts/6502.ts), an emulator by Christian Speckner. Casio’s Biolator, a calculator of the 1970s, and the arcade machines of the time did these sums long before this. The brief lists where the facts came from.

## How the work is checked

- I will play it in Stella, in the browser, and from a Harmony cartridge on a real Atari 2600, early in the build and again when it is finished. I plan to try it on an UnoCart and a Wi-Fi cartridge too.
- I check the work by playing it. I do not review the code line by line; the automated checks below do that job.
- A program plays the cartridge with the joystick, in an emulator of the console's processor that counts every cycle. It enters dates, reads the count and the sums off the screen, and works out where each wave is on every line of the chart. It compares them all with the same sums done in Python, for pairs of dates from 1900 to 2099, chosen so that every reading comes up, and it reads every page. It does the same for pairs of people, on all three waves. It changes each option and checks that every screen follows it, down to every dot, and that sound off means no sound. It also presses buttons at random, and checks that every frame has the right number of lines.
- It compares the QR code with one made in Python, square by square, for every pair of dates it plays, and a separate program read one off a picture of the screen. Another test compares the report page's dates, heights and words with the cartridge's for 3,000 charts, and feeds the page broken links and files.
- The book is made from the same sums and sayings as the cartridge. It is not made if a page is too long, if a sentence is missing from it, or if one of the numbers in it is wrong. [`book/TO-CHECK.md`](book/TO-CHECK.md) lists what was left out because no good source was found, and what rests on one source.
- The front page and the report were opened by a program at several screen sizes. It played the cartridge there with the page's own buttons, from the title to the QR code and back, used the report's buttons, and looked for errors.

Mistakes may remain. If you find one, please [open an issue](https://github.com/retroverse-studios/bioron-2600/issues) or send a pull request.

## The project history

Commits that a model helped with carry a `Co-Authored-By` line. So far that is all of them.
