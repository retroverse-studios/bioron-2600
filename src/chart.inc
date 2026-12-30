; chart.inc: the kit's room 2, the chart. Its kernel is ChKernel, in cart_fixed.inc.
;
; It comes out of a slot at the bottom of the screen a line at a time, from
; twelve days before today to twelve days after. Then the stick runs the paper
; through: up and down by a day, left and right by a month. The day in the middle is
; the one the words are about: eday, mon, yr, dow, rem and n are all its own.
;
; With a friend (view is not 0) one wave is on the paper at a time, and all three objects
; follow it: missile 0 is you, missile 1 the friend, and the ball hides under the
; friend. Left and right then change the wave, which is printed afresh.
;
; A line of the chart is a quarter of a day. Line t, counted from the first line of the day
; of birth, is entry -t of each table, so that the kernel, which counts down, reads a
; table forwards. All that moves is where in the tables it begins: ph and lp.

NEAR    = 12                    ; days from the middle to the edge, where a new one comes in
CH_RUN  = $80                   ; step, once the chart is there to use
CH_TICKS = TEXT_TICKS + 16      ; half a line of words, and making it

        SUBROUTINE
ChWork  cmp #0
        beq .first
        jmp ChUnits
.first  jsr Idle
        jsr Sound
        bit step
        bvs .new                ; $FF: just arrived
        bpl .set
        jsr ChInput
        lda room                ; gone again?
        cmp #ROOM_CHART
        bne .out
        jsr ChMove
        lda again
        beq .place
        jsr Redraw
.place  jsr ChPlace
        jmp ChUnits
.new    lda #0
        sta step
        sta paper               ; before anything is drawn: ph and lp lie over the colours
        ldx #24
.z      sta zc,x
        dex
        bpl .z
        sta dl
        sta lhalf
        sta fast
        sta hold
        sta rep
        sta head
        sta w
        sta page
        rts
.set    ldx step
        inc step
        cpx #24
        bcs .back
; Steps 0 to 23: the waves' moves, to the RAM the kernel reads, 32 bytes at a time.
        txa
        lsr
        lsr
        lsr
        tay
        ora #>$F400
        sta wp+1
        tya
        ldy #SL_MOVES
        ora #>MoveBODY
        sta sptr+1
        lda view
        beq .mine
        lda wp+1                ; a friend: one wave's moves for the left of the paper, twice, and then for the right
        and #3
        lsr
        clc
        adc view
        adc view
        adc #$EE
        sta sptr+1
        ldy #SL_PAIR
.mine   sty dslice
        txa
        asl
        asl
        asl
        asl
        asl
        sta sptr
        sta wp
        jmp MoveOut
; Steps 24 to 27: 24 days back, six at a time.
.back   cpx #28
        bcs .start
        lda #6
        sta bi
.b      jsr DayBack
        dec bi
        bne .b
.out    rts
; Step 28: where the lowest line of the paper is, on that day.
.start  bne .wait
        ldx #SET_UP
        jsr FarRead
        lda #NEAR               ; the number of the day already at the foot of it, which will be at the top. The rest come as the paper does
        ldx #126
        jsr Number
        ldx #ALL_INKS
        jsr FarRead
        lda #$FE                ; the date waits for the paper,
        ldx view
        beq .dl
        lda #$10                ; and all of a friend's lines but the last
.dl     sta dl
        rts
; Step 29: once the words are ready, show them, and print.
.wait   lda dl
        beq .print
        dec step
        rts
.print  jsr Own
        lda #24
        sta goal
        lda #0
        sta left
        lda #CH_RUN
        sta step
        rts

ChInk   .byte C_BODY, C_FEEL, C_MIND
Whole   .byte 23, 28, 33

; ---------------------------------------------------------------- the controls
        SUBROUTINE
ChInput lda btnNew
        and #$03                ; RESET or SELECT: the birthday again
        bne .born
        bit btn                 ; and fire held for a second
        bmi .held
        lda hold
        beq .stick
        lda #0                  ; let go sooner: the reading, a page at a time
        sta hold
        jsr Still
        bne .stick
        ldx page
        cpx #6
        beq .pick
.fwd    inx
        cpx #1
        bne .turn
        ldy view                ; two people have one page, 5, and then the menu
        beq .turn
        ldx #5
.turn   jmp Turn
.pick   lda #ST_PAIR
        ldx pick
        beq .leave
        dex
        bne .born
        lda view
        bne .today
        ldx #IS_TODAY
        jsr FarRead
        tya
        tax
        beq .turn               ; it is today: only the chart
.today  lda #ST_AGAIN
        bne .leave              ; always
.held   lda hold
        bne .count
        bit btnNew              ; still down from before the chart came: that does not count
        bpl .stick
.count  inc hold
        lda hold
        cmp #60
        bcc .stick
.born   lda #ST_BACK
.leave  sta state
        lda #0                  ; nothing is opening and nothing is to draw: the chart had other uses for these
        sta iris
        sta irisT
        sta dg
        sta dgend
        sta dl
        sta lhalf
        sta view
        sta pick
        dec room
.out    rts

.stick  lda page
        beq .chart
        ldx #MENU               ; the stick chooses in the menu,
        jsr FarRead
        ldx page                ; and turns pages too
        lda joyNew
        asl
        bcs .on1
        bpl .out
        dex
        ldy view
        beq .turn
        cpx #4
        bne .turn
        ldx #0
        beq .turn               ; always
.on1    cpx #6
        bne .fwd
        rts
.chart  lda joy
        bne .on
        sta rep
        inc w                   ; the last line takes turns
        bne .r
        ldx head
        inx
        txa
        and #3
        sta head
        lda dl
        ora #$10
        sta dl
.r      rts
; Left or right, with a friend: another wave, and fresh paper.
.wave   lda joyNew
        and #$C0
        beq .r
        jsr Still
        bne .r
        ldx view
        lda joyNew
        bmi .up
        dex
        bne .v
        ldx #3
        bne .v                  ; always
.up     inx
        cpx #4
        bne .v
        ldx #1
.v      stx view
        lda #$FF
        sta step
        lda #SFX_MOVE
        jmp Play0
.on     lda paper
        cmp #LINES
        bne .r                  ; still printing
        lda view
        beq .move
        lda joy
        and #$30
        beq .wave
.move
        jsr Still
        bne .busy               ; still on its way
        lda rep
        beq .go
        cmp #16                 ; held: on and on, after a moment
        bcc .busy
.go     lda joy
        ldx #1
        and #$20                ; down: tomorrow
        bne .set
        ldx #$FF
        lda joy
        and #$10                ; up: yesterday
        bne .set
        jsr LastDay
        tax
        lda joy
        bmi .set                ; right: a month on
        ldy mon                 ; left: a month back
        dey
        bne .m
        ldy #12
.m      jsr LastOf
        eor #$FF
        tax
        inx
.set    stx goal
.busy   lda rep
        cmp #16
        bcs .q
        inc rep
.q      rts

; Still: Z set if all the paper is out and it is not moving.
Still   lda paper
        eor #LINES
        ora goal
        ora left
        rts

; Turn: page X, 0 for the chart's own words. Its lines come up one by one.
        SUBROUTINE
Turn    stx page
        lda #1                  ; the push that turned it does not move the paper too
        sta rep
        lda #SFX_PRINT
        jsr Play0
        ldx #ALL_INKS           ; the waves' colours
        jsr FarRead
        lda #0
        sta lhalf
        sta again
        ldx #9
.z      sta zc+Z_DATE,x
        dex
        bpl .z
        stx rbit                ; no line is ready
        ldx page
        beq Own
        lda #$1F
        sta dl
        rts

; Own: the chart's own words, and their colours.
Own     lda #C_DOES
        sta zc+Z_LINE+3
        ldy #$1F
        lda view                ; a friend's lines come up when they are drawn, as a page's do
        bne .p
        ldx #2
.i      lda ChInk,x
        sta zc+Z_LINE,x
        dex
        bpl .i
        ldy #$FF
.p      ldx paper               ; the date waits for the paper
        cpx #LINES
        bne .r
        sty dl
.r      rts

; ---------------------------------------------------------------- moving the paper
; ChMove: a line or, a month at a time or with a friend, four. A day's sums are done as it begins to pass.
        SUBROUTINE
ChMove  ldx #1
        lda paper
        cmp #LINES
        beq .far
        lda view
        beq .n
        bne .four               ; always
.far    lda goal
        bpl .p
        eor #$FF
.p      cmp #3
        bcc .n
.four   ldx #4
.n      stx bj
.l      lda left
        bne .line
        lda goal
        bne .day
        rts
.day    bmi .back
        dec goal
        jsr DayOn
        bcc .ok
.end    jmp .stop
.ok
        lda #4
        sta left
        ldx #2                  ; the day that comes in at the bottom
        lda #NEAR
        bne .num                ; always
.back   inc goal
        lda n                   ; not before the birthday
        ora n+1
        ora n+2
        beq .end
        jsr DayBack
        lda #256-4
        sta left
        ldx #26                 ; and at the top
        lda #256-NEAR
.num    jsr Number
        ldx paper
        cpx #LINES
        beq .words
        lda #SFX_PRINT          ; the words wait for the paper
        bne .play               ; always
.words  jsr Redraw
        lda #SFX_TICK
.play   jsr Play0
.line   bit left
        bpl .on
        jmp .up
.on
        dec left
        ldx #3
.f      inc ph,x                ; lp follows the three phases, and has 128 places
        lda ph,x
        cmp ring,x
        bne .f2
        lda #0
        sta ph,x
.f2     dex
        bpl .f
        lda paper
        cmp #LINES
        beq .next
        inc paper
        cmp #LINES-1            ; all of it is out
        bne .more
        jsr Redraw
        jmp .next
.more   cmp #0                  ; never one line: the kernel needs two
        bne .next
        inc paper
        bne .next               ; always
.up     inc left
        ldx #3
.b      dec ph,x
        bpl .b2
        lda ph,x                ; 128 to 131 are places too
        cmp #$FF
        bne .b2
        lda ring,x
        sec
        sbc #1
        sta ph,x
.b2     dex
        bpl .b
.next   dec bj
        beq .out
        jmp .l
.out    rts
.stop   lda #0
        sta goal
        lda #SFX_STOP
        jmp Play0

; Redraw: the date and the three lines under it are to draw. If they still are, for the day before, they are finished
; first and then done again, so that a stick held down does not keep the last of them waiting.
Redraw  lda dl
        and #$0F
        tax
        beq .now
        lda #1
.now    sta again
        bne .r2
        lda dl
        ora #$0F
        sta dl
        stx lhalf
        dex
        stx rbit
.r2     rts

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

; Number: beside the day A days from the middle one, its number, or part of one. Its first line is X lines on from lp, round the ring.
        SUBROUTINE
Number  stx bi
        ldy #0
        sty bk                  ; the last day of the month before, if that matters
        clc
        adc eday
        beq .before
        bmi .before
        sta low
        jsr LastDay
        cmp low
        bcs .got
        sta bk
        lda low
        sec
        sbc bk
        bne .d                  ; always
.got    lda low
        cmp #1                  ; the first of this month
        bne .d
        ldy mon
        dey
        bne .l
        ldy #12
.l      jsr LastOf
        sta bk
        lda #1
        bne .d                  ; always
.before sta low
        ldy mon                 ; in the month before
        dey
        bne .b
        ldy #12
.b      jsr LastOf
        clc
        adc low
.d      sta low
        lda lp                  ; where its first line is in the ring: minus the line
        clc
        adc bi
        eor #$FF
        clc
        adc #1
        and #127
        sta bi
        lda low
        asl
        asl
        tax
        lda LabTab,x
        ldy low
        cpy #1                  ; the first has the foot of the 28 or the 30 before it
        bne .put
        lda bk
        lsr
        lda #0
        bcs .put
        lda bk
        asl
        asl
        tay
        lda LabTab+4,y
.put    stx low
        ldy bi
        jsr NumOut
        lda #3
        sta bk
.r      inc low
        dec bi
        lda bi
        and #127
        sta bi
        tay
        ldx low
        lda LabTab,x
        jsr NumOut
        dec bk
        bne .r
        rts

; ---------------------------------------------------------------- the kernel's pointers
; ChPlace: where in its tables the kernel begins, and each wave at its place on the first line of paper. Nine lines of the blank.
        SUBROUTINE
ChPlace ldx #TODAY_TOP
        lda paper
        cmp #LINES
        beq .f
        ldx #$FF
.f      stx field
        ldx #6                  ; 6, 4, 2, 0: numbers, mind, feelings, body
        ldy #3
.p      lda ph,y
        beq .z
        eor #$FF
        sec
        adc.wy ring,y
.z      sta pb,x
        tya
        ora #$F0
        sta pb+1,x
        dex
        dex
        dey
        bpl .p
        lda #SL_MOVES
        sta dslice
        ldx #2
.w      stx bi
        txa
        asl
        tay
        lda view
        beq .o
        tax                     ; a friend: all on the one wave
        dex
.o      lda.wy pb,y
        clc
        adc PlaceLo,x
        sta sptr
        lda PlaceHi,x
        adc #0
        sta sptr+1
        ldy paper
        beq .n
        dey
.n      jsr Peek
        ldx bi
        clc
        adc #1                  ; a missile and the ball are drawn a clock left of where a player would be
        pha
        inx
        inx                     ; missile 0 is object 2, missile 1 is 3 and the ball 4
        pla
        jsr PosObject
        ldx bi
        dex
        bpl .w
        lda #11
        ldx #0
        jsr PosObject
        sta WSYNC
        sta HMOVE
        lda #$20                ; one copy, and dots 4 wide
        sta NUSIZ0
        sta NUSIZ1
        sta CTRLPF
        lda inkF
        sta COLUP1
        lda inkM
        sta COLUPF
        nop
        nop
        sta HMCLR
        rts
PlaceLo .byte <PlaceBODY, <PlaceFEELINGS, <PlaceMIND
PlaceHi .byte >PlaceBODY, >PlaceFEELINGS, >PlaceMIND

; ---------------------------------------------------------------- the words
; ChUnits: half a line at a time. dl: bit 0 the date, 1 to 3 how high each wave is, 4 the last line, 5 to 7 the waves' names.
        SUBROUTINE
ChUnits bit step
        bvs .out
        lda dl
        beq .out
        TIME_LEFT CH_TICKS
        bcc .out
        jsr .unit
        jmp ChUnits
.out    rts
.unit   ldx #0
        lda dl
.f      lsr
        bcs .got
        inx
        bne .f
.got    lda ChRow,x
        sta trow
        lda page
        bne .read
        cpx #4
        bcs .words
        txa
        beq .date
        lda view
        bne .read
        jsr High                ; right half only
        lda #12
        sta tcol
        jmp .clear
.date   lda lhalf               ; made once, and drawn in halves
        bne .made
        jsr Date
        lda #0
.made   sta tcol
        clc
        adc #buf
        sta tptr
        ldx #0
        jsr .turn
        bne .half
        lda #C_TELLS
        sta zc+Z_DATE
        sta zc+Z_DATE+1
        sta zc+Z_DATE+2
.half   jmp DrawStr
.clear  lda dl
        and ChClr,x
        sta dl
        jmp DrawStr
; turn: the other half next, and after that the line is done
.turn   lda lhalf
        eor #12
        sta lhalf
        bne .t
        lda dl
        and ChClr,x
        sta dl
        lda lhalf               ; Z set: it was the second
.t      rts
.read   cpx rbit                ; a line of the reading: found or made in one turn,
        beq .ready
        stx rbit
        jmp FarRead
.ready  lda rslice
        sta dslice
        jsr .halfof             ; drawn in the next two, and once it is whole given its colour
        lda lhalf
        bne .nr
        lda rbit
        ora #LINE_INK
        tax
        jmp FarRead
.nr     rts
.words  bne .name
        ldy head
        lda Helps,y
        ldy view
        beq .help
        ldy head
        lda Helps+4,y
.help   jsr WordAt
.halfof lda lhalf
        sta tcol
        clc
        adc tptr
        sta tptr
        bcc .nc
        inc tptr+1
.nc     jsr .turn
        jmp NuStr
.name   txa
        sec
        sbc #5-W_CHART1
        jsr WordAt
        lda #0
        sta tcol
        lda dl
        and ChClr,x
        sta dl
        jmp NuStr

Helps   .byte W_STICK1, W_STICK2, W_STICK3, W_STICK4, W_STICK1, W_PAIR2, W_PAIR3, W_STICK4
ChRow   .byte 50, 56, 62, 68, 74, 56, 62, 68
ChClr   .byte $FE, $FD, $FB, $F7, $EF, $DF, $BF, $7F

; High: how high wave X (1 to 3) is, in buf. Keeps X.
        SUBROUTINE
High    stx bk
        lda rem-1,x
        clc
        adc HeightAt-1,x
        tay
        lda Height,y
        sta bj
        ldx paper               ; nothing, until the paper is out
        cpx #LINES
        beq .is
        ldx #11
        lda #" "
.n      sta buf,x
        dex
        bpl .n
        jmp .done
.is     ldx #11
        cmp #$7F
        beq .cross
        asl
        bcs .down
.u      lda SayUp,x
        sta buf,x
        dex
        bpl .u
        bmi .num                ; always
.cross  lda SayCross,x
        sta buf,x
        dex
        bpl .cross
        bmi .done               ; always
.down   lda SayDown,x
        sta buf,x
        dex
        bpl .down
.num    lda bj
        and #$7F
        cmp #100
        bne .two
        lda #"1"
        sta buf+6
        lda #0
        jsr .put
        lda #"0"
        sta buf+7
        bne .done               ; always
.two    jsr .put
.done   lda #buf
        sta tptr
        lda #0
        sta tptr+1
        lda #12
        sta tlen
        ldx bk
        rts
.put    ldy #"0"-1
        sec
.t      iny
        sbc #10
        bcs .t
        adc #10+"0"
        sta buf+8
        cpy #"0"
        beq .o
        sty buf+7
.o      rts

; Date: WED 30 DEC 2026, in buf. A wide letter takes two cells, so a name has four.
        SUBROUTINE
Date    ldx #23
        lda #" "
.b      sta buf,x
        dex
        bpl .b
        lda dow
        asl
        asl
        tax
        ldy #3
.d      lda DayName,x
        sta.wy buf,y
        inx
        iny
        cpy #7
        bne .d
        lda mon
        asl
        asl
        tax
        ldy #11
.m      lda MonName-4,x
        sta.wy buf,y
        inx
        iny
        cpy #15
        bne .m
        lda eday
        ldx #buf+8
        jsr .two
        cpy #"0"
        bne .y
        lda #" "
        sta buf+8
.y      lda #"1"
        ldx #"9"
        ldy yr
        cpy #100
        bcc .c
        lda #"2"
        ldx #"0"
.c      sta buf+16
        stx buf+17
        tya
        bcc .c2
        sbc #100
.c2     ldx #buf+18
        jsr .two
        lda #0
        sta tptr+1
        lda #12
        sta tlen
        rts
.two    ldy #"0"-1              ; A, under 100, as two digits at X. Y is the first
        sec
.t      iny
        sbc #10
        bcs .t
        adc #10+"0"
        sta 1,x
        sty 0,x
        rts

        include "chart_tables.inc"
