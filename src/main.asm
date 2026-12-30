; BIORON for the Atari 2600: a birthday, the days since, and three waves that began on it.
;
; Built on the lab kit (kit/KIT.md): a 3E cartridge of 2K ROM slices with 1K banks
; of RAM. Room 0 is the title, title.inc, and room 3 is how it works, how.inc. Room 1, in
; slice 0, asks for the two dates and counts the days. Room 2, in slice 3, is the chart, which has a kernel of its own in the fixed slice
; (cart_fixed.inc), and slice 5 is the reading that goes under it. tools/data.py makes the pictures, the words and the tables.

        processor 6502

SLICES          = 32            ; 64K, with room to spare. Each slice is 2K; the last is the kit's fixed slice
SL_DATES        = 0             ; room 1: the dates and the days
SL_PICS         = 1
SL_WORDS        = 2
SL_CHART        = 3             ; room 2: the chart
SL_MOVES        = 4             ; and how its waves move
SL_READ         = 5             ; the reading, under the chart
SL_SAYS         = 6             ; and its words: 28 readings here, 28 in the next and 14 in the one after
IN_SLICE        = 28
SL_PAIR         = 9             ; the waves' moves again, for two people on one of them
SL_MENU         = 10            ; room 0: the title, and its pictures after the first in slices 11 to 17
SL_HOW          = 18            ; room 3: how it works
SL_FAR          = 19            ; the sums, the sounds, and room 4: the options
SL_MENU_F       = 20            ; the title's pictures again, 20 to 27, each with the kernel that flickers
SL_QR           = 28            ; room 5: the QR code,
SL_QRPATH       = 29            ; and where its squares are
ROOM_DATES      = 1
ROOM_CHART      = 2
ROOM_HOW        = 3
ROOM_OPTS       = 4
ROOM_QR         = 5
HOW_OPTS        = opts          ; it flickers if the options say so
HOW_BACK        = 0             ; where it goes back to
RAM_CHART       = 1             ; the RAM bank its kernel reads: three pages of moves, and one of numbers
RAM_QR          = 3             ; the bank that the QR code is shown from
RAM_KEEP        = 2             ; and the bank that keeps the dates
K_BORN          = 0             ; day, month, year of birth
K_TODAY         = 3             ; and of today
K_FRIEND        = 6             ; and of a friend's birth
K_GAP           = 9             ; three bytes: how many days the friend's waves are ahead

KIT_SCANLINES   = 1             ; a picture that does not flicker
KIT_NO_MULTIPLY = 1
KIT_NO_MULSA    = 1
KIT_NO_CELLS    = 1
KIT_NO_DOTS     = 1
KIT_NO_HELP     = 1
KIT_KEEP_SELECT = 1             ; SELECT goes back to the date without starting afresh

        include "kit_defs.inc"
        include "names.inc"

        org ROOMZP
        include "game_zp.inc"
ZPEND
        IF ZPEND > $F4
            ECHO "the variables leave under 12 bytes for the stack"
            ERR
        ENDIF

        seg code

        org SL_DATES * $800
        rorg $F000
        include "game.inc"
        ECHO "slice 0, the program:", [$F800 - *]d, "bytes free"

        org SL_PICS * $800
        rorg $F000
        include "pics.inc"
        ECHO "slice 1, the pictures:", [$F800 - *]d, "bytes free"

        org SL_WORDS * $800
        rorg $F000
        include "words.inc"
        ECHO "slice 2, the words:", [$F800 - *]d, "bytes free"

        org SL_CHART * $800
        rorg $F000
        include "chart.inc"
        ECHO "slice 3, the chart:", [$F800 - *]d, "bytes free"

        org SL_MOVES * $800
        rorg $F000
        include "moves.inc"
        ECHO "slice 4, the waves:", [$F800 - *]d, "bytes free"

        org SL_READ * $800
        rorg $F000
        include "read.inc"
        ECHO "slice 5, the reading:", [$F800 - *]d, "bytes free"

        org SL_SAYS * $800
        rorg $F000
        include "reading0.inc"
        org [SL_SAYS+1] * $800
        rorg $F000
        include "reading1.inc"
        org [SL_SAYS+2] * $800
        rorg $F000
        include "reading2.inc"

        org SL_PAIR * $800
        rorg $F000
        include "pairs.inc"

        org SL_MENU * $800
        rorg $F000
        include "title.inc"
        ECHO "slice 10, the title:", [$F800 - *]d, "bytes free"
        include "title_pics.inc"

        org SL_HOW * $800
        rorg $F000
        include "how.inc"
        ECHO "slice 18, how it works:", [$F800 - *]d, "bytes free"

        org SL_FAR * $800
        rorg $F000
        include "far.inc"
        ECHO "slice 19, the sums and the options:", [$F800 - *]d, "bytes free"
        include "title_pics_f.inc"
        include "qr.inc"
        ECHO "slice 28, the QR code:", [$F800 - *]d, "bytes free"

        org SL_QRPATH * $800
        rorg $F000
        include "qr_path.inc"

        SUBROUTINE              ; the kit's local labels start afresh
        include "kit_fixed.inc"
