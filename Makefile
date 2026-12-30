# BIORON for the Atari 2600. `make` builds the cartridge; `make test` checks
# it. The framework is the lab kit, copied into kit/: see kit/KIT.md.

NAME     := bioron
KIT      := kit
ROM      := build/$(NAME).bin
GEN      := build/gen
DASM_INC := $(shell dirname $$(dirname $$(readlink -f $$(which dasm))))/machines/atari2600
PY       := python3
SRC      := $(wildcard src/*.asm src/*.inc $(KIT)/src/*.inc)

all: $(ROM) site/report/data.js

site/report/data.js: tools/web_data.py tools/reading.py tools/model.py tools/title.py words/readings.txt words/two.txt
	$(PY) tools/web_data.py

$(GEN)/font.inc: tools/font.py $(KIT)/tools/make_font.py
	@mkdir -p $(GEN)
	$(PY) tools/font.py $@
$(GEN)/pics.inc: tools/data.py tools/font.py tools/model.py tools/ink.py tools/reading.py words/readings.txt words/two.txt
	@mkdir -p $(GEN)
	$(PY) tools/data.py $(GEN)

$(GEN)/title_say.inc: tools/title.py tools/data.py tools/font.py tools/ink.py
	@mkdir -p $(GEN)
	$(PY) tools/title.py $(GEN)
$(GEN)/how_pic.inc: tools/how.py tools/qr.py tools/font.py words/how.txt
	@mkdir -p $(GEN)
	$(PY) tools/how.py $@

$(GEN)/qr_base.inc: tools/qr.py
	@mkdir -p $(GEN)
	$(PY) tools/qr.py $(GEN)

$(ROM): $(SRC) $(GEN)/qr_base.inc $(GEN)/font.inc $(GEN)/pics.inc $(GEN)/title_say.inc $(GEN)/how_pic.inc
	dasm src/main.asm -Isrc -I$(KIT)/src -I$(GEN) -I$(DASM_INC) -f3 -v0 -o$@ -lbuild/$(NAME).lst -sbuild/$(NAME).sym
	@size=$$(wc -c < $@); if [ $$size -ne 65536 ]; then echo "FAIL: ROM is $$size bytes, not 65536"; exit 1; fi

test: $(ROM) site/report/data.js
	$(PY) $(KIT)/tools/vendor.py --check .
	$(PY) tests/test_how.py
	$(PY) tests/test_title.py
	$(PY) tests/test_options.py
	$(PY) tests/test_game.py
	node tests/test_report.mjs

# The things to print, the pages made from the documents, and the manual's PDF. Needs Pillow, numpy, pdftoppm, Node, pandoc, Chrome and the studio's landing-kit beside this folder.
site: $(ROM) site/report/data.js
	cp $(ROM) site/bioron.bin
	python3 tools/art.py
	python3 tools/poster.py site/print
	python3 tools/compose_print.py site/print
	node ../landing-kit/pages.mjs
	node ../landing-kit/pages.mjs check

# The book for beginners. Needs Pillow, numpy, pypdf, Chrome, pdftotext and pdftoppm.
book:
	python3 book/make.py

.PHONY: all test site book
.DELETE_ON_ERROR:
