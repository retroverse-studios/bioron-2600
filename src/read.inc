; read.inc: the reading, a slice of its own, called by FarRead from the chart's.
;
; Five pages of words under the paper, about the day in the middle of it: a page for each
; wave, one for the three together, and one with two sums that are sure. Then a menu, page 6.
; With a friend, the lines under the paper itself are made here too, and page 5 is about the gap. tools/reading.py
; says the same in Python, and words/readings.txt and words/two.txt have the words.
;
; X says what is wanted:
;   0 to 4          line X of the page: tptr and rslice are where its 24 characters are
;   LINE_INK + 0-4  that line is drawn: give it its colour
;   SET_UP          the paper is to be printed: ring, ph and lp
;   ALL_INKS        the waves' colours for the page. The one it is about is bright and the others are dim
;   IS_TODAY        Y = 0 if the day is the one the machine was told is today
;   MENU            every frame of a page: the stick may be choosing

LINE_INK = $80
SET_UP  = $A0
ALL_INKS = $C0
IS_TODAY = $E0
MENU    = $F0
rbit    = who                   ; the line that is ready to draw. Nothing asks for a date here

        SUBROUTINE
        cpx #LINE_INK
        bcs .n0
        jmp RdLine
.n0     cpx #SET_UP
        bcc .ink
        bne .n1
        jmp SetUp
.n1     cpx #IS_TODAY
        bcc .waves
        beq .today
        jmp Menu
; Is it today?
.today  ldy #K_TODAY
        lda eday
        jsr .same
        lda mon
        jsr .same
        lda yr
        jsr .same
        ldy #0
        rts
.same   sta bj
        jsr Kept
        iny
        cmp bj
        beq .r
        pla                     ; no: back to FarRead, with Y not 0
        pla
.r      rts

.waves  lda #C_TELLS
        sta inkT
        ldy view
        bne .two
        ldx #2
.w      txa
        clc
        adc #1
        eor page
        beq .bright
        ldy page
        beq .bright
        cpy #4
        bcs .bright
        lda DimInk,x
        bne .put                ; always
.bright lda ReadInk+1,x
.put    ldy InkAt,x
        sta.wy 0,y
        dex
        bpl .w
        rts
.two    sta inkF                ; you in the wave's colour, the friend white, and the ball under the friend
        sta inkM
        lda ReadInk,y
        sta inkB
        rts

.ink    txa
        and #$0F
        tax
        lda page
        cmp #6
        beq .menu
        ldy view
        beq .plain
        cmp #0
        bne .plain
        cpx #3                  ; under a friend's chart: the gap and you in the wave's colour
        bcs .white
        lda ReadInk,y
        bne .p                  ; always
.plain  cpx #0
        beq .head
.white  lda #C_TELLS
        cpx #4
        bne .p
.does   lda #C_DOES
.p      sta zc+Z_LINE-1,x
        rts
.head   ldx view                ; a friend's page is about the wave on show
        bne .h
        ldx page
.h      lda ReadInk,x
.date   sta zc+Z_DATE
        sta zc+Z_DATE+1
        sta zc+Z_DATE+2
        rts
.menu   lda #C_TELLS            ; the question, and then the list: only the line the stick is on is yellow
        cpx #0
        beq .date
        dex
        cpx pick
        beq .on
        lda #C_QUIET
        bne .line               ; always
.on     lda #C_DOES
.line   inx
        bne .p                  ; always
C_QUIET = $08                   ; tools/ink.py has the rule
ReadInk .byte 0, C_BODY, C_FEEL, C_MIND, C_TELLS, C_TELLS
DimInk  .byte C_BODY & $F0 | 2, C_FEEL & $F0 | 2, C_MIND & $F0 | 2
InkAt   .byte inkB, inkF, inkM

; ---------------------------------------------------------------- the menu, and setting up the paper
; Menu: on page 6, up and down choose.
        SUBROUTINE
Menu    lda page
        eor #6
        ora dl                  ; once it is all there
        bne .r
        ldx pick
        lda joyNew
        and #$30
        beq .r
        and #$20
        beq .up
        inx
        cpx #4
        bcc .set
        ldx #0
        beq .set                ; always
.up     dex
        bpl .set
        ldx #3
.set    stx pick
        lda #SFX_TICK
        jsr Play0
        ldx #4
.i      stx bj
        txa
        ora #LINE_INK
        tax
        jsr $F000
        ldx bj
        dex
        bne .i
.r      rts

; SetUp: how long each of the three objects takes to come round, and where the lowest line of the paper is on its way.
        SUBROUTINE
SetUp   ldx #2
.p      stx bi
        lda view
        beq .own
        cpx #0
        beq .you
        jsr Theirs
        jmp .got
.you    tax
        dex
.own    lda rem,x
.got    sta bj
        lda Cycle,x
        asl
        asl
        ldx bi
        sta ring,x
        lda bj
        asl
        asl
        clc
        adc #LINES/2+1
        cmp ring,x
        bcc .s
        sbc ring,x
.s      sta ph,x
        dex
        bpl .p
        lda #128
        sta ring+3
        lda #LINES/2+2
        sta lp
        rts

; Gap: days the friend is ahead on the wave on show, in A. X = the wave, 0 to 2.
; Theirs: the friend's day of that wave, likewise. Apart: the gap the shorter way round, in A and bi.
        SUBROUTINE
Gap     ldx view
        dex
        txa
        clc
        adc #K_GAP
        tay
        jmp Kept
Theirs  jsr Gap
        clc
        adc rem,x
        cmp Cycle,x
        bcc .r
        sbc Cycle,x
.r      rts
Apart   jsr Gap
        sta bi
        lda Cycle,x
        sec
        sbc bi
        cmp bi
        bcs .is
        sta bi
.is     lda bi
        rts

; ---------------------------------------------------------------- a line
        SUBROUTINE
RdLine  lda page
        cmp #6
        beq .menu
        cmp #5
        bne .say
        cpx #4                  ; both end alike
        beq .last
        lda view
        beq .sure
        jmp Always
.sure   jmp Sure
.last   lda #RL_NEXT
        jmp Fixed
.menu   txa
        ldy view
        beq .m
        adc #4                  ; carry set
.m      tay
        lda MenuTab,y
        jmp Fixed
.say    cmp #0
        bne .page
        jmp Under
.page   cpx #0
        beq .head
        cpx #4
        bcc .three
        lda #RL_GO
        jmp Fixed

; the page's heading
.head   cmp #4
        bne .wave
        lda #RL_DAY
        jmp Fixed
.wave   tax                     ; the wave's name, and how it is
        jsr StateOf             ; page 1 is wave 0
        asl
        asl
        sta bi
        asl
        adc bi
        tax                     ; 12 a word
        ldy #12
.h      lda StateWord,x
        sta.wy buf,y
        inx
        iny
        cpy #24
        bne .h
        lda page
        asl
        asl
        sta bi
        asl
        adc bi
        tax
        ldy #0
.n      lda WaveWord-12,x
        sta.wy buf,y
        inx
        iny
        cpy #12
        bne .n
InBuf   lda #buf
        sta tptr
        lda #0
        sta tptr+1
        jmp Here

; line X, 1 to 3, of a reading: which reading, and where is it?
.three  stx low
        cmp #4
        beq .day
        tax                     ; 16 for each wave, 2 for how it is
        jsr StateOf
        sta bi
        lda page
        asl
        asl
        asl
        adc bi
        sec
        sbc #8
        bne .turn
        beq .turn
.day    lda #0                  ; the day: how many cross, and which are up
        sta bi
        sta bj
        ldx #3
.s      jsr StateOf
        tay
        and #3                  ; 0 and 4 are the crossings
        bne .not
        inc bi
.not    cpy #4                  ; under 4, up: carry clear
        lda bj
        rol
        eor #1
        sta bj                  ; body is the lowest bit
        dex
        bne .s
        lda bi
        beq .none
        cmp #3
        bcc .some
        lda #48+20              ; all three: the day of birth, or another
        ldy n
        bne .other
        ldy n+1
        bne .other
        ldy n+2
        beq .at
.other  lda #48+21
        bne .at                 ; always
.some   clc
        adc #24+7
        bne .turn               ; always
.none   ldx bj
        lda ByWave,x
        clc
        adc #24
.turn   sta bi                  ; twice that, and which of the two
        lda n                   ; the first and third bits, so that a crossing of the 28 gets both of its readings
        lsr
        lsr
        eor n
        lsr
        rol bi
        lda bi
.at
Says72  ldy #SL_SAYS
.sl     cmp #IN_SLICE
        bcc .in
        sbc #IN_SLICE
        iny
        bne .sl                 ; always
.in     sty rslice
        tax                     ; 72 bytes a reading, and 24 a line
        ldy low
        lda Line24-1,y
        ldy #$F0
.next   dex
        bmi .got
        clc
        adc #72
        bcc .next
        iny
        bne .next               ; always
.got    sta tptr
        sty tptr+1
        jmp Twelve

; Fixed: the line at ReadLines + A, in this slice.
Fixed   clc
        adc #<ReadLines
        sta tptr
        lda #0
        adc #>ReadLines
        sta tptr+1
Here    lda #SL_READ
        sta rslice
Twelve  lda #12
        sta tlen
        rts
Line24  .byte 0, 24, 48
MenuTab .byte RL_WHAT, RL_FRIEND, RL_BDAY, RL_TODAY, RL_BIRTH
        .byte RL_WHAT, RL_OTHER, RL_BDAY, RL_YOURS, RL_BIRTH

; StateOf: how wave X, 1 to 3, is: 0 to 7. Keeps X.
        SUBROUTINE
StateOf lda rem-1,x
        clc
        adc WaveAt-1,x
        tay
        lda StateAt,y
        rts
WaveAt  .byte 0, 23, 51

; ---------------------------------------------------------------- the page with two sums
        SUBROUTINE
Sure    cpx #3
        bcc .top
        jmp .wait
.top    cpx #2
        bne .made
        lda #RL_AGAIN
        jmp Fixed

.made   jsr Clear               ; the rest are made in buf
        cpx #0
        bne .cross
        lda n                   ; DAY 17167 OF YOUR LIFE
        sta bi
        lda n+1
        sta bj
        lda n+2
        sta bk
        ldy #1
        ldx #SayDay-Says
        jsr Say
        jsr Decimal
        ldx #SayLife-Says
        jsr Say
        jmp InBuf
.cross  ldy #0                  ; NEXT CROSSING: 3 DAYS, by the wave that is soonest
        ldx #SayNext-Says
        jsr Say
        sty low
        ldx #3
        lda #99
        sta bi
.c      lda rem-1,x
        clc
        adc WaveAt-1,x
        tay
        lda NextAt,y
        cmp bi
        bcs .no
        sta bi
.no     dex
        bne .c
        ldy low
        lda bi
        cmp #1
        bne .days
        ldx #SayTom-Says
        jsr Say
        jmp InBuf
.days   ldx #SayTo-Says
        jsr Say
        lda #0
        sta bj
        sta bk
.count  jsr Decimal
        ldx #SayDays-Says
        lda t0
        bne .many
        ldx #SayOne-Says
.many   jsr Say
        jmp InBuf

.wait   jsr Clear               ; IN 4085 DAYS: what is left of the 21252
        lda n
        sta bi
        lda n+1
        sta bj
        lda n+2
        sta bk
.m      lda bi                  ; take them away until it goes under
        sec
        sbc #<TOGETHER
        sta bi
        lda bj
        sbc #>TOGETHER
        sta bj
        lda bk
        sbc #0
        sta bk
        bcs .m
        lda #0                  ; and turn it over
        sec
        sbc bi
        sta bi
        lda #0
        sbc bj
        sta bj
        lda #0
        sta bk
        ldy #6
        ldx #SayIn-Says
        jsr Say
        jmp .count

; Clear: 24 blanks to buf. Keeps X.
Clear   ldy #23
        lda #" "
.b      sta.wy buf,y
        dey
        bpl .b
        rts

; ---------------------------------------------------------------- two people
; Always: page 5. How far apart, and what that means: a reading for each wave and each of four gaps, after the other 70.
        SUBROUTINE
Always  cpx #0
        bne .says
        jsr Clear
        jsr Apart
        ldy #4
        cmp #0
        beq .say
        ldy #2
.say    ldx #SayAlw-Says
        jsr Say
        jsr GapSays
        jmp InBuf
.says   stx low
        lda low
        pha
        jsr Apart               ; which uses low
        pla
        sta low
        lda bi
        beq .got                ; in step: 0
        cmp Most,x
        beq .most
        ldy #1                  ; close
        cmp Quart,x
        beq .y
        bcc .y
        iny                     ; far
        bne .y                  ; always
.most   ldy #3                  ; and opposite
.y      tya
.got    sta bi
        txa
        asl
        asl
        adc bi
        adc #70
        jmp Says72

; Under: under the paper, lines 1 to 3: the gap, you and the friend.
        SUBROUTINE
Under   jsr Clear
        cpx #2
        beq .you
        bcs .friend
        lda view
        asl
        asl
        sta bi
        asl
        adc bi
        tax
        ldy #0
.n      lda WaveWord-12,x
        sta.wy buf,y
        inx
        iny
        cpy #10
        bne .n
        jsr Apart
        ldy #11
        jsr GapSays
        jmp InBuf
.friend ldy #2
        ldx #SayThem-Says
        jsr Say
        jsr Theirs
        jmp .day
.you    ldy #2
        ldx #SayYou-Says
        jsr Say
        ldx view
        dex
        lda rem,x
.day    clc                     ; how high wave X is on day A of it
        adc TallAt,x
        tax
        lda Tall,x
        sta bi
        ldy #11
        ldx #SayCr-Says
        cmp #$7F
        beq .cross
        ldx #SayUp1-Says
        asl
        bcc .up
        lsr
        sta bi
        ldx #SayDn-Says
.up     jsr Say
        lda #0
        sta bj
        sta bk
        ldy #18                 ; the number, its units under each other
        lda bi
        cmp #10
        bcs .ten
        iny
.ten    cmp #100
        bcc .num
        dey
.num    jsr Decimal
        jmp InBuf
.cross  jsr Say
        jmp InBuf
TallAt  .byte 0, 23, 51

; GapSays: bi days apart, to buf from Y on.
        SUBROUTINE
GapSays lda bi
        bne .some
        ldx #SayStep-Says
        jmp Say
.some   lda #0
        sta bj
        sta bk
        jsr Decimal
        ldx #SayAp1-Says
        lda t0
        beq .one
        ldx #SayAp-Says
.one    jmp Say

; Say: the characters at Says + X, up to a 0, to buf from Y on.
        SUBROUTINE
Say     lda Says,x
        beq .r
        sta.wy buf,y
        inx
        iny
        bne Say                 ; always
.r      rts

; Decimal: bi, bj and bk to buf from Y on, with no noughts in front. t0 is 0 if it was 1.
        SUBROUTINE
Decimal lda #0
        sta low                 ; has it begun?
        ldx bi
        dex
        txa
        ora bj
        ora bk
        sta t0
        ldx #0
.d      lda #"0"
        sta rows
.s      lda bi
        sec
        sbc Ten2Lo,x
        sta sptr
        lda bj
        sbc Ten2Hi,x
        sta sptr+1
        lda bk
        sbc #0
        bcc .less
        sta bk
        lda sptr+1
        sta bj
        lda sptr
        sta bi
        inc rows
        bne .s                  ; always
.less   lda rows
        cmp #"0"
        bne .put
        lda low
        beq .skip
        lda #"0"
.put    sta.wy buf,y
        sta low
        iny
.skip   inx
        cpx #4
        bne .d
        lda bi
        ora #"0"
        sta.wy buf,y
        iny
        rts
Ten2Lo  .byte <10000, <1000, <100, <10
Ten2Hi  .byte >10000, >1000, >100, >10

Says
SayDay  .byte "DAY ", 0
SayLife .byte " OF YOUR LIFE", 0
SayNext .byte "NEXT CROSSING", 0
SayTo   .byte ": ", 0
SayTom  .byte " TO", $5B, $5C, "ORRO", $5D, $5E, 0      ; the wide M and W, each in two cells
SayDays .byte " DAYS", 0
SayOne  .byte " DAY", 0
SayIn   .byte "IN ", 0
SayAlw  .byte "AL", $5D, $5E, "AYS ", 0                 ; and the W
SayAp   .byte " DAYS APART", 0
SayAp1  .byte " DAY APART", 0
SayStep .byte "IN STEP", 0
SayYou  .byte "YOU", 0
SayThem .byte "FRIEND", 0
SayUp1  .byte "UP", 0
SayDn   .byte "DO", $5D, $5E, "N", 0
SayCr   .byte "CROSSING", 0

        include "reading_tables.inc"
