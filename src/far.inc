; far.inc: a slice of things that any room calls, by Far in the fixed slice with X saying
; which: the sounds, the sums, the days going by, and the page of options, which is a room.

FX_TICK = 0                     ; once a frame, in every room: the sounds, and how long nobody has touched it
FX_DAYS = 1                     ; n and dow, from today and birthday A. Carry clear: today is before it
FX_OVER = 2                     ; the three sums
FX_PAIR = 3                     ; a step of the sums for two people. Y: 0 go on, 1 done, 2 somebody is not born yet
FX_ON   = 4                     ; the chart's day, one later. Carry set: there are no more days
FX_BACK = 5                     ; and one earlier
FX_BDAY = 6                     ; on towards the next birthday, some days at a time. Carry set: there

        SUBROUTINE
        ldy .hi,x
        sty sptr+1
        ldy .lo,x
        sty sptr
        jmp (sptr)
.lo     .byte <TickOne, <DaysOne, <Over, <PairSums, <DayOn, <DayBack, <Birthday
.hi     .byte >TickOne, >DaysOne, >Over, >PairSums, >DayOn, >DayBack, >Birthday

; ---------------------------------------------------------------- once a frame
; RESET, or two minutes of nothing, goes to the title.
        SUBROUTINE
TickOne ldx #0
        lda btnNew
        lsr
        bcs .title
        lda btnNew
        ora joy
        bne .z
        lda frame
        bne Sound
        inc idle
        lda idle
        cmp #28
        bne Sound
.title  stx nextroom
.z      stx idle

; Two voices. A sound is a list of steps: tone, pitch, volume, frames. 0 frames ends it.
Sound   ldx #1
.v      lda sfxt,x
        beq .next
        dec sfxt,x
        jmp .n
.next   ldy sfx,x
        beq .n
        lda SfxTab+3,y
        beq .stop
        sta sfxt,x
        lda SfxTab,y
        sta AUDC0,x
        lda SfxTab+1,y
        sta AUDF0,x
        lda SfxTab+2,y
        bit opts                ; the options: no sound
        bvc .on
        lda #0
.on     sta AUDV0,x
        tya
        clc
        adc #4
        sta sfx,x
        bne .n
.stop   sta AUDV0,x
        sta sfx,x
.n      dex
        bpl .v
        rts

SfxTab  .byte 0
SFX_TICK  = * - SfxTab
        .byte 4, 17, 5, 1
SFX_HUSH  = * - SfxTab
        .byte 0, 0, 0, 0
SFX_MOVE  = * - SfxTab
        .byte 12, 14, 6, 2,  0, 0, 0, 0
SFX_GO    = * - SfxTab
        .byte 4, 29, 6, 5,   4, 23, 6, 5,   4, 19, 6, 9,   0, 0, 0, 0
SFX_LAND  = * - SfxTab          ; a digit is done
        .byte 6, 10, 10, 2,  6, 20, 7, 3,   0, 0, 0, 0
SFX_DING  = * - SfxTab          ; a sum is done
        .byte 4, 14, 8, 4,   4, 9, 8, 6,    4, 9, 4, 6,    4, 9, 2, 8,    0, 0, 0, 0
SFX_PRINT = * - SfxTab          ; a day is printed
        .byte 8, 2, 5, 1,    8, 5, 3, 1,    0, 0, 0, 0
SFX_STOP  = * - SfxTab          ; there is no way there
        .byte 6, 24, 6, 5,   0, 0, 0, 0

; ---------------------------------------------------------------- the sums
        MAC ADD_DAYS            ; A to bi, bj and bk. Keeps X
        clc
        adc bi
        sta bi
        bcc .added
        inc bj
        bne .added
        inc bk
.added
        ENDM

; Since: days from 1 January 1900 to eday, mon and yr, in bi, bj and bk.
        SUBROUTINE
Since   lda #0
        sta bi
        sta bj
        sta bk
        ldx #8                  ; 365 a year: 109 times the year, and 256 times
.m      asl bi
        rol bj
        lda Bit8-1,x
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
        ADD_DAYS
.y      ldx mon
        lda CumLo-1,x
        ADD_DAYS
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
        ADD_DAYS
.d      ldx eday
        dex
        txa
        ADD_DAYS
        rts

Bit8    .byte $01, $02, $04, $08, $10, $20, $40, $80
CumLo   .byte 0, 31, 59, 90, 120, 151, 181, 212, 243, <273, <304, <334
CumHi   .byte 0, 0, 0, 0, 0, 0, 0, 0, 0, >273, >304, >334

; GET_DATE: date A from where they are kept to day, mon and yr, and eday: game.inc's GetDate, but not a routine, as the
; stack is at its deepest here.
        MAC GET_DATE
        sta bi
        asl
        adc bi
        tay
        ldx #0
.g      jsr Kept
        sta day,x
        iny
        inx
        cpx #3
        bne .g
        lda day
        sta eday
        ENDM

; Days: n and dow, from today and birthday A, 0 or 2. Carry clear: today is before it. day, mon and yr are left at today's.
        SUBROUTINE
DaysOne lda #0                  ; yours
Days    sta rows
        lda #1
        GET_DATE
        jsr Since
        ldx #2
.t      lda bi,x
        sta n,x
        dex
        bpl .t
        lda #7                  ; 1 January 1900 was a Monday
        jsr Share
        sta dow
        lda rows
        GET_DATE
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
        rol sptr                ; the carry waits there
        lda #1
        GET_DATE
        lsr sptr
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
.born   ldy #0
        bcs .r
        ldy #2                  ; not born yet
.r      rts
.over   jsr Over                ; step 1
        ldy #K_GAP+2
.k      lda.wy rem-K_GAP,y
        jsr Keep
        dey
        cpy #K_GAP-1
        bne .k
.no     ldy #0
        rts
.you    lda #0                  ; step 2
        jsr Days
        bcc .born
        lda #0                  ; the picture shuts
        sta irisT
        beq .no                 ; always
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
        beq .no                 ; always
.shut   lda iris                ; and then
        bne .no
        sta pick
        lda fast                ; 1: fire was held, and there is no friend
        eor #1
        sta view
        ldy #1
        rts

; ---------------------------------------------------------------- the days
; DayOn: a day later. Carry set: there are no more days.
        SUBROUTINE
DayOn   lda yr
        cmp #199
        bne .ok
        lda mon
        cmp #12
        bne .ok
        lda eday
        cmp #31
        bcs .none
.ok     inc n
        bne .w
        inc n+1
        bne .w
        inc n+2
.w      ldx dow
        inx
        cpx #7
        bne .d
        ldx #0
.d      stx dow
        ldx #2
.r      ldy rem,x
        iny
        tya
        cmp Whole,x
        bne .s
        lda #0
.s      sta rem,x
        dex
        bpl .r
        jsr LastDay
        cmp eday
        beq .month
        inc eday
        clc
        rts
.month  lda #1
        sta eday
        inc mon
        lda mon
        cmp #13
        bne .y
        lda #1
        sta mon
        inc yr
.y      clc
.none   rts

; DayBack: a day earlier.
        SUBROUTINE
DayBack lda n
        bne .n
        lda n+1
        bne .n1
        dec n+2
.n1     dec n+1
.n      dec n
        dec dow
        bpl .d
        lda #6
        sta dow
.d      ldx #2
.r      dec rem,x
        bpl .s
        lda Whole,x
        sec
        sbc #1
        sta rem,x
.s      dex
        bpl .r
        dec eday
        bne .out
        dec mon
        bne .m
        lda #12
        sta mon
        dec yr
.m      jsr LastDay
        sta eday
.out    rts
Whole   .byte 23, 28, 33

; Birthday: eight days on, or as far as your birthday. Somebody born on 29 February has it on the 28th in other years.
        SUBROUTINE
Birthday
        lda #8
        sta bk
.d      jsr DayOn
        bcs .end                ; the last day there is
        ldy #K_BORN+1
        jsr Kept
        cmp mon
        bne .n
        jsr LastDay
        sta bj
        ldy #K_BORN
        jsr Kept
        cmp bj
        bcc .has
        lda bj
.has    cmp eday
        beq .there
.n      dec bk
        bne .d
        clc
.r      rts
.there  sec
        rts
.end    lda #SFX_STOP
        jsr Play0
        sec
        rts

; ---------------------------------------------------------------- the options: the kit's room 4
; Up on the title comes here. Two settings, in opts until the power goes off, and the way back. The page
; is drawn by them too, so a change is seen or heard at once.
opick   = field                 ; the line it is on, 0 to 2
odraw   = hold                  ; halves of lines still to draw
OP_LINES = 7

        SUBROUTINE
OpInit  lda #0
        sta opick
        sta idle
OpAll   lda #OP_LINES*2
        sta odraw
        ldx #24                 ; white, and in the list grey, with the line it is on in yellow
        lda #C_TELLS
.w      sta zc,x
        dex
        bpl .w
        ldx #17
        lda #C_QUIET
.g      sta zc,x
        dex
        bpl .g
        ldx opick
        ldy OpZone,x
        lda #C_DOES
        sta.wy zc,y
        sta.wy zc+1,y
        sta.wy zc+2,y
        sta zc+Z_LINE+1
        sta zc+Z_LINE+2
        rts
OpZone  .byte 2, 7, 12          ; rows 24, 34 and 44

        SUBROUTINE
OpWork  cmp #0
        bne .draw
        jsr TickOne
        ldx opick
        lda btnNew
        bmi .fire
        and #$02                ; SELECT goes back too
        bne .back
        lda joyNew
        beq .draw
        and #$C0
        bne .change
        lda joyNew
        and #$20
        beq .up
        inx
        cpx #3
        bcc .set
        ldx #0
        beq .set                ; always
.up     dex
        bpl .set
        ldx #2
.set    stx opick
        lda #SFX_TICK
        bne .on                 ; always
.fire   cpx #2
        bne .change
.back   lda #0
        sta nextroom
        rts
.change cpx #2
        beq .draw
        lda opts
        eor OpBit,x
        sta opts
        lda #SFX_DING
.on     jsr Play0
        jsr OpAll
.draw   lda odraw
        beq .out
        TIME_LEFT TEXT_TICKS+8
        bcc .out
        dec odraw
        lda odraw
        lsr
        tax                     ; the line. Carry: its right half
        lda #0
        bcc .l
        lda #12
.l      sta tcol
        lda OpRow,x
        sta trow
        lda OpSays,x            ; which words,
        ldy #2                  ; and is it about a setting?
        cpx #1
        bcc .is
        cpx #3
        bcc .item
        cpx #4
        bne .n4
        ldy opick
        lda OpWhy,y
.n4     cpx #6
        bne .is
        ldx opick
        lda OpFire,x
        bne .is                 ; always
.item   ldy OpSet,x
.is     sta bi
        cpy #2
        bcs .got
        lda opts
        and OpBit,y
        beq .got
        inc bi                  ; the other way: the next words
.got    ldx bi
        lda OpLo,x
        clc
        adc tcol
        sta tptr
        lda OpHi,x
        adc #0
        sta tptr+1
        lda #12
        sta tlen
        lda #SL_FAR
        sta dslice
        jmp NuStr
.out    rts
OpBit   .byte $80, $40          ; flicker, no sound
OpRow   .byte 8, 24, 34, 44, 56, 62, 68
OpSet   = * - 1                 ; lines 1 and 2
        .byte 0, 1

        include "opts_words.inc"
