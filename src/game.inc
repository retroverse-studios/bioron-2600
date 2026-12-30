; game.inc: the kit's room 0. It asks for a birthday and for today's date, and counts the days between.
;
; Entering a date: up and down change the day, month or year, left and right
; move between them, fire goes on. It is NUMERON's. Then the days: a counter
; runs up to them, a digit at a time, and they are shared out by 23, by 28 and
; by 33. What is left over each time says how far along each wave is, and
; chart.inc draws it. tools/model.py has the same sums in Python.
;
; The screen, 96 dots by 80 rows:
;   rows  0-4   a small line      8-17  the middle line: the date
;        18     the mark         20-55  the opening picture, or the count
;        56-78  four small lines
; Nothing is drawn all at once: see Units.

ST_DATE = 0
ST_SUMS = 1
ST_BACK = 2                     ; from chart.inc: ask for the birthday again
ST_AGAIN = 3                    ; from chart.inc: today's chart again
ST_PAIR = 4                     ; from chart.inc: ask for a friend's birthday
OPEN    = 9
M_BLANK = 10                    ; the middle line's letters: tools/data.py's MED_ORDER
D_BLANK = 10                    ; and the large digits'

LINE_TICKS = TEXT_TICKS + 8     ; half a small line
MID_TICKS = 10                  ; a column of the middle line
UND_TICKS = 34                  ; the mark
BIG_TICKS = 21                  ; a column of the large picture

        SUBROUTINE
BiInit  lda #0                  ; switched on: 1 January 1980, 1 January 2027, and 1980 again for a friend
        sta room
        ldy #8
.d      lda First,y
        jsr Keep
        dey
        bpl .d
        bmi AskBorn             ; always

First   .byte 1, 1, 80, 1, 1, 127, 1, 1, 80

AskBorn lda #0
        beq Ask
AskToday
        lda #1
; Ask: for the date A, starting from the last one given.
Ask     sta who
        jsr GetDate
        lda #0
        sta state
        sta field
        sta rep
        sta hold
        sta fast
        sta iris
        sta lhalf
        sta dgend
        sta sfx
        sta sfx+1
        sta sfxt
        sta sfxt+1
        sta AUDV0
        sta AUDV1
        lda who
        clc
        adc #W_BORN
        sta head
        lda #$1F
        sta dl
        lda #12
        sta dg
        lda #OPEN
        sta irisT
; NewDate: the day no later than its month's last, and draw.
NewDate jsr LastDay
        cmp day
        bcc .short
        lda day
.short  sta eday
        lda #12
        sta dm
        lda #1
        sta du
        rts

; GetDate: date A, 0 to 2, from where they are kept to day, mon and yr, and eday. PutDate: and back.
        SUBROUTINE
GetDate jsr .third
.g      jsr Kept
        sta day,x
        iny
        inx
        cpx #3
        bne .g
        lda day
        sta eday
        rts
PutDate jsr .third
        lda eday
        sta day
.p      lda day,x
        jsr Keep
        iny
        inx
        cpx #3
        bne .p
        rts
.third  sta bi                  ; Y = 3 times A
        asl
        adc bi
        tay
        ldx #0
        rts

; Split: A, under 100, as tens in X and units in A.
        SUBROUTINE
Split   ldx #0
.t      cmp #10
        bcc .out
        sbc #10
        inx
        bne .t
.out    rts

; ---------------------------------------------------------------- the frame
; Called twice a frame by the kit, with A = 0 when the controls are new.
        SUBROUTINE
BiWork  cmp #0
        bne Units
        jsr Sound
        jsr Input
        lda room                ; gone to the chart, which has other uses for what Units looks at
        bne .out
        lda fast                ; from the chart, by way of the sums: nothing to see
        cmp #2
        beq .out
        jsr Colours
; Units: pieces of drawing, while there is time for one.
Units   lda dl
        beq .mid
        TIME_LEFT LINE_TICKS
        bcc .out
        jsr LineUnit
        jmp Units
.mid    lda dm
        beq .und
        TIME_LEFT MID_TICKS
        bcc .out
        jsr MidUnit
        jmp Units
.und    lda du
        beq .big
        TIME_LEFT UND_TICKS
        bcc .out
        jsr UndUnit
        jmp Units
.big    lda dg
        cmp dgend
        beq .out
        TIME_LEFT BIG_TICKS
        bcc .out
        jsr BigUnit
        jmp Units
.out    rts

; ---------------------------------------------------------------- the controls
        SUBROUTINE
Input   lda btnNew
        and #$03                ; RESET or SELECT: back to the birthday
        bne .born
        lda state
        cmp #ST_BACK
        beq .born
        cmp #ST_PAIR
        beq .friend
        cmp #ST_AGAIN
        bne .show
.again
        jsr StartSums           ; today's date, and its sums, and straight to the chart
        lda #2
        sta fast
        rts
; Fire held, and no friend after all: today's sums again, and the chart.
.chart  inc who
        sta step                ; 2
        lsr
        sta fast
        lda #0
        sta irisT
        rts
.born   jmp AskBorn
.friend lda #2
        jmp Ask
.show   bit btn                 ; fire held for a second goes back
        bmi .held
        lda #0
        sta hold
        beq .run
.held   inc hold
        lda hold
        cmp #60                 ; just once: it may still be held when it gets there
        bne .run
        lda state
        ora who
        beq .run                ; it is the birthday already
        cmp #2
        beq .chart
        bcc .born
.run    lda state
        beq DateInput
        bit btnNew
        bpl .step
        lda fast
        ora #1
        sta fast
        lda #0
        sta w
.step   jmp Steps

DateInput
        lda who
        cmp #3
        bne .date
        jmp PairSums
.date   bit btnNew
        bpl .nofire
        ldx field
        cpx #2
        bcc .on
        lda who
        jsr PutDate
        lda who
        beq .today
        lsr
        beq .sums
        inc who                 ; a friend's
        lda #0
        sta step
        rts
.sums   jmp StartSums
.today  jsr AskToday
        lda #SFX_GO
        jmp Play0
.on     inc field
        bne .moved              ; always
.nofire lda joyNew
        asl
        bcs .right
        bmi .left
        lda joy
        and #$30                ; up or down?
        beq .none
        inc rep
        ldx rep
        cpx #1
        beq .change
        cpx #24                 ; held: again after 24 frames, then every 3
        bne .out
        ldx #21
        stx rep
        bne .change
.none   sta rep
.out    rts
.right  ldx field
        cpx #2
        bcs .out
        inc field
        bcc .moved
.left   lda field
        beq .out
        dec field
.moved  lda #1
        sta du
        lda #SFX_MOVE
        jmp Play0
.change ldx field
        and #$10                ; up?
        beq .down
        lda DateMax,x           ; up: one more, and from the last to the first
        cpx #0
        bne .m
        ldy eday
        sty day
        jsr LastDay
.m      sec
        sbc day,x
        beq .wrap
        bcc .wrap
        inc day,x
        bne .done
.wrap   lda DateMin,x
        sta day,x
        jmp .done
.down   cpx #0
        bne .d
        lda eday
        sta day
.d      lda day,x
        cmp DateMin,x
        beq .top
        dec day,x
        jmp .done
.top    lda DateMax,x
        sta day,x               ; day 31 is cut to its month's last by NewDate
.done   lda #SFX_TICK
        jsr Play0
        jmp NewDate

; PairSums: a step a frame. The friend's three remainders, less yours, are how far ahead they are, today and always.
        SUBROUTINE
PairSums
        ldx step
        inc step
        dex
        beq .over
        dex
        beq .you
        dex
        beq .gap
        dex
        bpl .shut
        lda #2                  ; step 0
        jsr Days
        bcs .born
        lda #2
        sta who
        jsr GetDate             ; Days left today's
        lda #W_EARLY2
        jsr Early
        jmp NewDate
.born   lda #0                  ; the picture shuts
        sta irisT
        rts
.over   jsr Over                ; step 1
        ldy #K_GAP+2
.k      lda.wy rem-K_GAP,y
        jsr Keep
        dey
        cpy #K_GAP-1
        bne .k
        rts
.you    lda #0                  ; step 2
        jmp Days
.gap    jsr Over                ; step 3
        ldy #K_GAP+2
.g      jsr Kept
        sec
        sbc.wy rem-K_GAP,y
        bcs .put
        adc Period-K_GAP,y
.put    jsr Keep
        dey
        cpy #K_GAP-1
        bne .g
.out    rts
.shut   lda iris                ; and then
        bne .out
        sta pick
        lda fast                ; 1: fire was held, and there is no friend
        eor #1
        sta view
        jmp ToChart

DateMin .byte 1, 1, 0
DateMax .byte 31, 12, 199

; ---------------------------------------------------------------- the sums
; Since: days from 1 January 1900 to eday, mon and yr, in bi, bj and bk.
        SUBROUTINE
Since   lda #0
        sta bi
        sta bj
        sta bk
        ldx #8                  ; 365 a year: 109 times the year, and 256 times
.m      asl bi
        rol bj
        lda Bits-1,x
        and #109
        beq .no
        lda bi
        clc
        adc yr
        sta bi
        bcc .no
        inc bj
.no     dex
        bne .m
        lda bj
        clc
        adc yr
        sta bj
        rol bk
        ldx yr                  ; a day for each leap year before it. 1900 was not one
        beq .y
        dex
        txa
        lsr
        lsr
        jsr .add
.y      ldx mon
        lda CumLo-1,x
        jsr .add
        lda CumHi-1,x
        clc
        adc bj
        sta bj
        bcc .l
        inc bk
.l      cpx #3                  ; and one if this year's has gone by
        bcc .d
        lda yr
        beq .d
        and #3
        bne .d
        lda #1
        jsr .add
.d      ldx eday
        dex
        txa
.add    clc
        adc bi
        sta bi
        bcc .out
        inc bj
        bne .out
        inc bk
.out    rts

Bits    .byte $01, $02, $04, $08, $10, $20, $40, $80
CumLo   .byte 0, 31, 59, 90, 120, 151, 181, 212, 243, <273, <304, <334
CumHi   .byte 0, 0, 0, 0, 0, 0, 0, 0, 0, >273, >304, >334

; Days: n and dow, from today and birthday A, 0 or 2. Carry clear: today is before it. day, mon and yr are left at today's.
        SUBROUTINE
Days    pha
        lda #1
        jsr GetDate
        jsr Since
        ldx #2
.t      lda bi,x
        sta n,x
        dex
        bpl .t
        lda #7                  ; 1 January 1900 was a Monday
        jsr Share
        sta dow
        pla
        jsr GetDate
        jsr Since
        lda n
        sec
        sbc bi
        sta n
        lda n+1
        sbc bj
        sta n+1
        lda n+2
        sbc bk
        sta n+2
        php
        lda #1
        jsr GetDate
        plp
        rts

; Share: what is left of n when it is shared out by A. In A.
        SUBROUTINE
Share   sta bk
        lda n
        sta sptr
        lda n+1
        sta sptr+1
        lda n+2
        sta low
        lda #0
        ldx #24
.b      asl sptr
        rol sptr+1
        rol low
        rol
        cmp bk
        bcc .n
        sbc bk
.n      dex
        bne .b
        rts

; Over: the three sums.
        SUBROUTINE
Over    ldy #2
.w      lda Period,y
        jsr Share
        sta.wy rem,y
        dey
        bpl .w
        rts
Period  .byte 23, 28, 33

; The sums take a step each, so that no frame has too much to do.
StartSums
        SUBROUTINE
        lda #ST_SUMS
        sta state
        lda #0
        sta step
        sta fast
        sta field
        sta w
        rts
SDays   lda #0
        jsr Days
        bcs .out
        lda #ST_DATE            ; not born yet: say so, and ask again
        sta state
        lda #2
        sta field
        lda #W_EARLY
Early   sta head
        lda dl
        ora #1
        sta dl
        lda #0
        sta lhalf
        lda #SFX_STOP
        jmp Play0
.out    rts
SOver   jsr Over
        lda fast
        cmp #2
        bne .out
        jmp ToChart             ; the count has been seen already
SCount  lda n                   ; n in five digits: take away ten thousands, thousands, hundreds and tens
        sta bi
        lda n+1
        sta bj
        lda n+2
        sta bk
        ldx #0
.d      lda #0
        sta digits,x
.s      lda bi
        sec
        sbc TenLo,x
        tay
        lda bj
        sbc TenHi,x
        pha
        lda bk
        sbc #0
        bcc .less
        sta bk
        pla
        sta bj
        sty bi
        inc digits,x
        bne .s                  ; always
.less   pla
        inx
        cpx #4
        bne .d
        lda bi
        sta digits,x
        lda #D_BLANK
.b      sta big,x
        dex
        bpl .b
        lda #0
        sta irisT
        lda #20
        sta w
        lda #1
        sta du                  ; the mark goes
        lda #W_COUNT
        sta head
        lda #$1F
        sta dl                  ; and so do the instructions
        lda #SFX_GO
        jmp Play0

TenLo   .byte <10000, <1000, <100, <10
TenHi   .byte >10000, >1000, >100, >10

; Steps: when the wait is over, everything is drawn and the picture has
; stopped opening or closing, the next step.
Steps
        SUBROUTINE
        lda w
        beq .ready
        dec w
        rts
.ready  lda dl
        ora dm
        ora du
        bne .out
        lda dg
        cmp dgend
        bne .out
        lda iris
        cmp irisT
        bne .out
        ldx step
        cpx #10
        bcc .early
        jmp .late
.early
        cpx #5
        bcs .digit
        inc step
        dex
        bpl .one
        jmp SDays               ; step 0
.one    bne .two
        jmp SOver               ; 1
.two    dex
        bne .three
        jmp SCount              ; 2
.three  dex
        bne .open
        lda #12                 ; step 3: shut on the opening picture, draw nothing yet
        sta dg
        lda #0
        sta dgend
.out    rts
.open   lda #OPEN               ; step 4
        sta irisT
        ldx #0                  ; no noughts in front
.z      lda digits,x
        bne .f
        inx
        cpx #4
        bne .z
.f      txa
        clc
        adc #5
        sta step
        rts

.digit  lda big-5,x             ; steps 5 to 9: a digit counts up
        cmp #D_BLANK
        beq .first
        cmp digits-5,x
        bcs .done
        adc #1
        bne .show               ; always
.first  lda #0
        ldy fast
        beq .show
        lda digits-5,x          ; or all at once
.show   sta big-5,x
        lda big-5,x             ; higher as it goes
        eor #$1F
        sta AUDF0
        lda #4
        sta AUDC0
        lda #6
        sta AUDV0
        lda #SFX_HUSH
        sta sfx
        lda #2
        sta sfxt
        txa                     ; draw its two columns
        asl
        sec
        sbc #7
        sta dg
        sbc #2
        sta dgend
        lda #3
        bne .wait               ; always
.done   inc step
        lda #SFX_LAND
        jsr Play1
        lda #6
.wait   ldx fast
        beq .w
        lda #0
.w      sta w
        rts

.late   cpx #13
        bcs .go
        inc step                ; steps 10 to 12: shared out by 23, 28 and 33
        ldy field
        inc field
        lda Bits+1,y
        sta dl
        lda #SFX_DING
        jsr Play0
        lda #50
        ldx step
        cpx #13
        bne .wait
        lda #110
        bne .wait               ; always
.go     bne ToChart
        inc step                ; step 13: shut
        lda #0
        sta irisT
        rts

ToChart lda #0                  ; and to the chart, with no paper out
        sta paper
        inc room
        lda #$FF
        sta step
        rts

; ---------------------------------------------------------------- colour
; Every frame: the picture opens or shuts by a step, and each zone is given its colour.
        SUBROUTINE
Colours lda iris
        cmp irisT
        beq .still
        bcs .shut
        inc iris
        bcc .still
.shut   dec iris
.still  ldx #17
.z      lda NDist,x
        cmp iris
        bcs .dark
        lda state
        beq .rain
        lda Grad,x              ; the count, in the cabinet's orange
        ora #$20
        bne .put
.rain   stx bi                  ; the opening picture: a rainbow, moving up
        lda frame
        lsr
        lsr
        clc
        adc bi
        and #$0F
        tax
        lda NRain,x
        ldx bi
        jmp .put
.dark   lda #0
.put    sta zc+Z_BIG,x
        dex
        bpl .z
        lda #C_TELLS
        sta zc+Z_HEAD
        sta zc+Z_MID
        ldx state
        beq .date
        ldx #2
.l      lda #0
        cpx field               ; a sum not done yet
        bcs .p
        lda WaveInk,x
.p      sta zc+Z_LINE,x
        dex
        bpl .l
        rts
.date   lda frame
        and #$10
        beq .m
        lda #C_DOES
.m      sta zc+Z_UND
        ldx #3
        lda #C_DOES
.i      sta zc+Z_LINE,x
        dex
        bpl .i
        rts

Grad    .byte $04, $04, $04, $04, $06, $06, $08, $0A, $0C, $0E, $0C, $0A, $08, $06, $04, $04, $04, $04
NDist   .byte 8, 7, 6, 5, 4, 3, 2, 1, 0, 0, 1, 2, 3, 4, 5, 6, 7, 8
NRain   .byte $1A, $2A, $3A, $4A, $5A, $6A, $7A, $8A, $9A, $AA, $BA, $CA, $DA, $EA, $FA, $1C
WaveInk .byte C_BODY, C_FEEL, C_MIND

; ---------------------------------------------------------------- drawing, a piece at a time
; LineUnit: half of the lowest small line that dl asks for.
        SUBROUTINE
LineUnit
        ldx #0
        lda dl
.f      lsr
        bcs .got
        inx
        bne .f
.got    lda LineRow,x
        sta trow
        lda head                ; which words?
        cpx #0
        beq .words
        ldy state
        bne .sum
        txa
        cpx #4
        bcc .help
        ldy who                 ; today's has a fourth line: the way back
        bne .help
.blank  lda #W_BLANK
        beq .words              ; always
.help   clc
        adc #W_HELP1-1
        bne .words              ; always
.sum    dex                     ; a sum, once it has been done
        cpx field
        inx
        bcs .blank
        lda lhalf
        bne .over
        txa
        clc
        adc #W_OVER1-1
.words  jsr WordAt
        lda lhalf
        beq .left
        lda #12
        sta tcol
        clc
        adc tptr
        sta tptr
        bcc .nc
        inc tptr+1
.nc     jsr .drawn
        jmp NuStr
.left   sta tcol                ; 0
        lda #12
        sta lhalf
        jmp NuStr
.drawn  lda dl
        eor Bits,x
        sta dl
        lda #0
        sta lhalf
        rts
.over   txa                     ; a sum's right half has its number put in
        pha
        clc
        adc #W_OVER1-1
        jsr WordAt
        ldy #23
.c      jsr FarWord
        sta buf-12,y
        dey
        cpy #12
        bcs .c
        pla
        tax
        jsr .drawn
        lda rem-1,x
        jsr Split
        ora #"0"
        sta buf+6
        txa
        beq .one
        ora #"0"
        sta buf+5
.one    lda #12
        sta tcol
        lda #buf
        sta tptr
        lda #0
        sta tptr+1
        jmp DrawStr

LineRow .byte 0, 56, 62, 68, 74

; MidUnit: the next column of the middle line.
        SUBROUTINE
MidUnit dec dm
        ldx dm
        stx bk
        jsr MidChar
        tay
        lda MedLo,y
        sta sptr
        lda MedHi,y
        sta sptr+1
        lda #SL_WORDS
        sta dslice
        lda #9
        sta rows
        lda #79-17
        sta low
        ldx bk
        jmp NuCol

; MidChar: what column X of the middle line holds, in A: 30 DEC 2026.
        SUBROUTINE
MidChar cpx #2
        beq .blank
        bcs .mon
        lda eday
        stx bi
        jsr Split
        ldy bi
        bne .out
        txa
        bne .out                ; no nought before a day of one digit
.blank  lda #M_BLANK
.out    rts
.mon    cpx #6
        beq .blank
        bcs .year
        lda mon                 ; three letters a month
        asl
        adc mon
        stx bi
        adc bi
        tay
        lda Mon3-6,y
        rts
.year   cpx #11
        beq .blank
        lda yr
        ldy #1
        cmp #100
        bcc .c
        sbc #100
        iny
.c      cpx #7
        bne .d
        tya                     ; 1 or 2,
        rts
.d      cpx #8
        bne .e
        cpy #2                  ; 9 or 0,
        beq .nought
        lda #9
        rts
.nought lda #0
        rts
.e      stx bi
        jsr Split
        ldy bi
        cpy #10                 ; and the rest
        beq .out
        txa
        rts

; UndUnit: the mark, under the part of the date being changed.
        SUBROUTINE
UndUnit lda #0
        sta du
        ldx #11
.c      stx bi
        lda #0
        ldy state
        bne .put
        ldy field
        lda UndHi,y
        cmp bi
        lda #0
        bcc .put
        txa
        cmp UndLo,y
        lda #0
        bcc .put
        lda #$FE
.put    ldy #79-18
        jsr NuPut
        ldx bi
        dex
        bpl .c
        rts

UndLo   .byte 0, 3, 7
UndHi   .byte 1, 5, 10

; BigUnit: the next column of the opening picture, or of the count.
        SUBROUTINE
BigUnit dec dg
        lda #SL_PICS
        sta dslice
        lda #35
        sta rows
        lda #79-55
        sta low
        ldx dg
        lda state
        beq .logo
        ldy #D_BLANK
        txa                     ; five digits, in columns 1 to 10
        beq .half
        cpx #11
        beq .edge
        sec
        sbc #1
        lsr
        tay
        lda big,y
        tay
        lda #0
        rol                     ; the carry: its right half
        bpl .half               ; always
.edge   lda #0
.half   tax
        lda DigitLo,y
        clc
        adc Times36,x
        sta sptr
        lda DigitHi,y
        adc #0
        sta sptr+1
        bne .go                 ; always
.logo   lda LogoLo,x
        sta sptr
        lda LogoHi,x
        sta sptr+1
.go     ldx dg
        jmp NuCol

Times36 .byte 0, 36

        include "tables.inc"
