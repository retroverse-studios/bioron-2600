; The program's variables, from the kit's ROOMZP. Eight more sit in the kit's
; multiply pointers, which nothing uses in a cartridge with KIT_NO_MULTIPLY.
sptr    = pSL                   ; two bytes: what the fixed slice's copies read
dslice  = pSH                   ; and the slice they read it from
rows    = pSH+1                 ; how many rows a column copy has, less 1
bi      = pDL                   ; scratch
bj      = pDL+1
bk      = pDH
opts    = mb                    ; the options, until the power goes off. Bit 7: flicker, not scanlines. 6: no sound. 0: two people, chosen on the title
low     = pDH+1                 ; the kernel's index of a column copy's bottom row

; The colour of every row of the screen, by zone. The kernel reads it.
zc      ds 25
Z_BIG   = 0                     ; 0-17: the large picture, two rows each, top first
Z_DATE  = 15                    ; 15-17: on the chart, the date
Z_HEAD  = 18                    ; the small line at the top
Z_MID   = 19                    ; the middle line
Z_UND   = 20                    ; the mark under it
Z_LINE  = 21                    ; 21-24: the four small lines at the bottom

; The chart never shows zones 0 to 14, so its own variables lie over them.
ph      = zc                    ; three bytes: each wave's place in its cycle, in lines, on the chart's lowest line
lp      = zc+3                  ; and the place in the ring of numbers, one line lower
paper   = zc+4                  ; how many lines have come out of the slot
goal    = zc+5                  ; days still to go: forward, or if negative back
left    = zc+6                  ; lines of the day being passed still to go, likewise
pb      = zc+7                  ; the kernel's four pointers: body, feelings, mind and the numbers
pf      = zc+9
pm      = zc+11
pl      = zc+13

state   ds 1                    ; 0 asking for a date, 1 counting; ST_ from chart.inc
who     ds 1                    ; 0 the birthday, 1 today, 2 a friend's birthday, 3 their sums
field   ds 1                    ; the part of the date being changed: 0 day, 1 month, 2 year. Counting: sums on show. Chart: the kernel's
day     ds 1                    ; the day asked for, 1-31
mon     ds 1                    ; 1-12
yr      ds 1                    ; 0-199: years since 1900
eday    ds 1                    ; the day, no later than its month's last
rep     ds 1                    ; frames the stick has been held
hold    ds 1                    ; frames fire has been held
w       ds 1                    ; frames to wait before the next step
step    ds 1                    ; what happens next
fast    ds 1                    ; 1: fire was pressed, hurry
; Drawing is done a piece at a time, when a frame has time for a piece.
dl      ds 1                    ; bit n: small line n is to draw
lhalf   ds 1                    ; 0: its left half is next
dm      ds 1                    ; columns of the middle line still to draw
du      ds 1                    ; the mark is to draw
dg      ds 1                    ; columns of the large picture still to draw, down to
dgend   ds 1                    ; this one
head    ds 1                    ; the top line's words. Chart: the last line's
iris    ds 1                    ; the picture opens and closes from its middle, by colour alone: 0 shut to 9 open
irisT   ds 1                    ; where it is going
page    ds 1                    ; the chart: 0, or which page of the reading is under it
idle    = cur                   ; turns of `frame`, 256 each, since anything was touched. The kit's cursor, which this cartridge does not have
; The QR code's, over the colours and buf: it keeps the day, its sums and `view`, and the chart sets up the rest again.
qec     = zc                    ; 26: the correction bytes; before that, the message's digits
qstep   = buf                   ; what to do next
qi      = buf+1                 ; how far it has got
qready  = buf+2                 ; 1: there is a code to show
qk      = buf+3                 ; the byte of the message
qb      = buf+4                 ; and its bits, as they go
qmask   = buf+5                 ; the dots of a byte to turn over
qv      = buf+6                 ; QR_VARS, 13: the bytes that change
; The chart borrows these for the colours of the waves and of the numbers.
inkB    = iris
inkF    = irisT
inkM    = dg
inkT    = dgend
; And these: room 0 has nothing to draw while the chart is there.
view    = dm                    ; 0: your three waves. 1 to 3: you and a friend on body, feelings or mind
pick    = du                    ; the line of the menu, 0 to 4
again   = fast                  ; 1: the day changed while its words were being drawn, so draw them once more
rslice  = state                 ; the slice the reading's characters are in: dslice has other uses between one turn and the next
sfx     ds 2                    ; two sounds at once: a step in SfxTab each,
sfxt    ds 2                    ; and frames left of it
; The sums.
n       ds 3                    ; days since the birthday, low byte first
rem     ds 3                    ; what is left over, by 23, by 28 and by 33
dow     ds 1                    ; the day of the week, 0 Monday
buf     ds 24                   ; a line of words being made
big     = buf+12                ; five digits on show; 10 is blank
digits  = buf+17                ; and what they will be
ring    ds 4                    ; the chart: how many lines each of its three waves takes to come round, and the ring of numbers
