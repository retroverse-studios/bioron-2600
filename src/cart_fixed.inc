; This cartridge's own routines in the fixed slice: what must run while the
; cartridge's RAM, or a slice of data, is in the window instead of the program.
;
;   NuKernel  the picture, with a colour for every row, in scanlines
;   ChKernel  the chart, and five lines of the same picture under it
;   NuCol     a column of a picture, from a data slice to the RAM
;   NuStr     words from a data slice to the picture
;   NuPut     one byte to the picture
;   Peek      one byte of a data slice
;   Keep, Kept  one byte of the bank that keeps the dates
;   MoveOut, NumOut   to the chart's bank: 32 bytes of the waves' moves, and a row of a number
;   WordAt, FarWord, LastDay, Play0, Play1, FarRead, FarX, Tick
;
; NuKernel and its copies are NUMERON's, and Many Worlds' before that.

; The zone of each row, by the kernel's index: 79 - row.
; Rows 0-5 the top line; 6-17 the middle line; 18-19 the mark; 20-55 the
; large picture; 56-79 the four small lines, six rows each.
        IF >* != >(* + 79)
            ALIGN 256
        ENDIF
ZoneOf  ds 6, Z_LINE+3
        ds 6, Z_LINE+2
        ds 6, Z_LINE+1
        ds 6, Z_LINE
.z      SET 17
        REPEAT 18
        .byte .z, .z
.z      SET .z - 1
        REPEND
        ds 2, Z_UND
        ds 12, Z_MID
        ds 6, Z_HEAD
        IF >ZoneOf != >(ZoneOf + 79)
            ECHO "ZoneOf crosses a page: the kernel's ldx would take a cycle more"
            ERR
        ENDIF

; ---------------------------------------------------------------- the chart
; Time runs down the screen, four lines a day, so on any one line each wave is
; in one place only. Each is therefore one moving object of its own colour: body
; is missile 0, feelings missile 1 and mind the ball, moved a little on every
; line by the numbers in RAM_CHART. Player 0 is the numbers beside the days.
; Y counts the lines left. {1} is the paper's shade on the left, and {2} lightens it on the right.
        MAC CHLINE
        sta WSYNC
        sta HMOVE               ; 3
        lda (pb),y              ; 8: how far the wave moves, and the paper's shade in the low half
        tax                     ; 10
        {1}                     ; 12
        sta COLUBK              ; 15
        lda inkT                ; 18: player 0 is a number at the left edge,
        sta COLUP0              ; 21
        lda (pf),y              ; 26
        sta HMM1                ; 29: no sooner than 24 cycles after the HMOVE
        lda inkB                ; 32: and then the colour is its missile's
        sta COLUP0              ; 35
        stx HMM0                ; 38
        lda (pm),y              ; 43
        sta HMBL                ; 46
        and #$0F                ; 48
        ora #{2}                ; 50
        sta COLUBK              ; 53: the middle of the paper
        lda (pl),y              ; 58
        sta GRP0                ; 61: the next line's row of the number
        dey                     ; 63
        ENDM

; 100 lines, counting the one it is entered in, and then rows 50 to 79 of the picture.
        SUBROUTINE
ChKernel
        lda #RAM_CHART
        sta $3E
        lda #0
        sta COLUP0
        lda #LINES              ; nothing yet where the paper has not reached
        sec
        sbc paper
        tax
        beq .top
.dark   sta WSYNC
        dex
        bne .dark
.top    ldy paper
        bne .some
        jmp .none
.some
        jsr Return              ; past the numbers' place on this line
        jsr Return
        lda (pl),y
        sta GRP0
        lda #C_TELLS
        sta COLUP0
        lda #2
        dey
; The first line turns the waves on before the beam comes.
        sta WSYNC
        sta HMOVE               ; 3
        sta ENAM0               ; 6
        sta ENAM1               ; 9
        sta ENABL               ; 12
        lda (pb),y              ; 17
        tax                     ; 19
        and #$0F                ; 21
        sta COLUBK              ; 24
        nop                     ; 26
        lda inkB                ; 29
        sta COLUP0              ; 32
        lda (pm),y              ; 37
        sta HMBL                ; 40
        stx HMM0                ; 43
        and #$0F                ; 45
        nop                     ; 47
        bit frame               ; 50
        sta COLUBK              ; 53
        lda (pf),y              ; 58
        sta HMM1                ; 61
        lda (pl),y              ; 66
        sta GRP0                ; 69
        dey                     ; 71
.above  CHLINE and #$0F, 0
        cpy field               ; 66
        bne .above              ; 69
        cpy #$FF                ; still printing: there is no middle yet
        beq .end
.now    CHLINE lda #6, 8
        cpy #TODAY_END
        bne .now
.below  CHLINE and #$0F, 0
        bpl .below
.end    lda #0
        sta WSYNC
        sta COLUBK
        sta ENAM0
        sta ENAM1
        sta ENABL
        sta GRP0
        beq .give               ; always
.none   sta WSYNC
        sta WSYNC
.give   lda #$10
        sta CTRLPF
        lda #6                  ; the kit's sprites again
        sta NUSIZ0
        sta NUSIZ1
        sta WSYNC
        lda PlaceP0             ; 4
        sta HMP0                ; 7
        lda PlaceP1             ; 11
        sta HMP1                ; 14
        jsr Return              ; 26
        nop                     ; 28
        nop                     ; 30
        sta RESP0               ; 33
        nop                     ; 35
        sta RESP1               ; 38
        sta WSYNC
        sta HMOVE
        jsr Return
        jsr Return
        sta HMCLR
        ldy #29
        bne NuFrom              ; always
TODAY_TOP = LINES/2+1           ; the day in the middle is these four lines, the last not included
TODAY_END = LINES/2-3

; ---------------------------------------------------------------- the picture
; The kit's scanline picture (kit/KIT.md, "Scanlines, not flicker") with a
; colour for each row, set while the beam is still left of the picture. The
; top line of a row shows the even strips and the bottom line the odd ones,
; so nothing flickers. An HMOVE at the start of the bottom line moves the
; players 8 dots right, and one at its very end, cycle 73, moves them back.
        SUBROUTINE
NuKernel
        ldy #79
NuFrom  lda #RAM_PIC
        sta $3E
        lda frame               ; the options: scanlines, or flicker?
        lsr
        bcc .steady
        bit opts
        bpl .steady
; Flicker. On every other frame each row has its two lines the other way round: the odd strips on
; the top one and the even strips on the bottom one. So every dot is two lines tall, and solid, but each line of it is
; lit on every other frame only.
        lda #$80
        sta HMP0
        sta HMP1
NuB     sta WSYNC               ; ---- 8 dots to the right, the odd strips
        sta HMOVE               ; 3
        lda COL1,y              ; 7
        sta GRP0                ; 10
        lda COL3,y              ; 14
        sta GRP1                ; 17
        ldx ZoneOf,y            ; 21
        lda zc,x                ; 25
        sta COLUP0              ; 28: before the sprites begin
        sta.w COLUP1            ; 32
        ldx COL9,y              ; 36
        lda COL5,y              ; 40
        sta GRP0                ; 43
        lda COL7,y              ; 47
        sta GRP1                ; 50
        stx GRP0                ; 53
        lda COL11,y             ; 57
        sta GRP1                ; 60
        lda #0                  ; 62
        sta HMP0                ; 65
        sta HMP1                ; 68
        nop                     ; 70
        sta HMOVE               ; 73: late, so 0 is 8 dots left
        jsr Return              ; 85, which is 9 of the next line: ---- the even strips
        nop                     ; 11
        nop                     ; 13
        nop                     ; 15
        lda COL0,y              ; 19
        sta GRP0                ; 22
        lda COL2,y              ; 26
        sta GRP1                ; 29
        ldx COL8,y              ; 33
        lda COL4,y              ; 37
        sta GRP0                ; 40
        lda COL6,y              ; 44
        sta GRP1                ; 47
        stx GRP0                ; 50
        lda COL10,y             ; 54
        sta GRP1                ; 57
        lda #$80                ; 59
        sta HMP0                ; 62
        sta HMP1                ; 65
        dey                     ; 67
        bpl NuB                 ; 70
        sta WSYNC
        jmp HiOff
.steady
        IF (<*) > $94           ; the loop must not cross a page
            jmp .go
            ALIGN 256
        ENDIF
.go     sta WSYNC
NuS     ldx ZoneOf,y            ; 4
        lda zc,x                ; 8
        sta COLUP0              ; 11
        sta.w COLUP1            ; 15
        lda COL0,y              ; 19
        sta GRP0                ; 22
        lda COL2,y              ; 26
        sta GRP1                ; 29
        ldx COL8,y              ; 33
        lda COL4,y              ; 37
        sta GRP0                ; 40
        lda COL6,y              ; 44
        sta GRP1                ; 47
        stx GRP0                ; 50
        lda COL10,y             ; 54
        sta GRP1                ; 57
        lda #$80                ; 59
        sta HMP0                ; 62
        sta HMP1                ; 65
        sta WSYNC
        sta HMOVE               ; 3
        lda COL1,y              ; 7
        sta GRP0                ; 10
        lda COL3,y              ; 14
        sta GRP1                ; 17
        ldx COL9,y              ; 21
        jsr Return              ; 33: time to pass. The stack is empty here
        bit frame               ; 36
        lda COL5,y              ; 40
        sta GRP0                ; 43
        lda COL7,y              ; 47
        sta GRP1                ; 50
        stx GRP0                ; 53
        lda COL11,y             ; 57
        sta GRP1                ; 60
        lda #0                  ; 62
        sta HMP0                ; 65
        sta HMP1                ; 68
        dey                     ; 70
        sta HMOVE               ; 73: late, so 0 is 8 dots left
        bpl NuS                 ; 76, the next line's 0
        IF >NuS != >*
            ECHO "NuKernel's loop crosses a page: the branch back would take a cycle more"
            ERR
        ENDIF
        jmp HiOff

; ---------------------------------------------------------------- copies
; NuCol: rows+1 bytes from sptr, in slice dslice, to column X (0-11) of the
; picture, bottom row first, from the kernel's index `low` up.
; MoveOut: 32 bytes, likewise, to the chart's RAM, at the address in wp.
        SUBROUTINE
MoveOut lda #31
        sta rows
        lda #RAM_CHART
        bne .to                 ; always
NuCol   lda ColWLo,x
        clc
        adc low
        sta wp
        lda ColWHi,x
        sta wp+1
        lda #RAM_PIC
.to     sta bi
        ldy rows
.c      ldx dslice
        stx $3F
        lda (sptr),y
        ldx bi
        stx $3E
        sta (wp),y
        dey
        bpl .c
NuBack  ldx curslice
        stx $3F
        rts

; NuStr: tlen characters from tptr, in slice dslice, at tcol, trow. DrawStr
; puts curslice back after every pair, so for this call curslice is dslice.
        SUBROUTINE
NuStr   lda curslice
        pha
        lda dslice
        sta curslice
        sta $3F
        jsr DrawStr
        pla
        sta curslice
        sta $3F
        rts

; NuPut: byte A to column X (0-11), kernel index Y (79 - row).
        SUBROUTINE
NuPut   pha
        lda ColWLo,x
        sta wp
        lda ColWHi,x
        sta wp+1
        lda #RAM_PIC
        sta $3E
        pla
        sta (wp),y
        jmp NuBack

; The QR code's: what must run while its bank of RAM is in the window. SABLON's.
;   QrPut   A to the RAM at wp, and Y        QrTurn  the dots qmask of byte X, turned over
;   QrShow  the kernel, in the RAM
QrPut   ldx #RAM_QR
        stx $3E
        sta (wp),y
        jmp NuBack
QrTurn  lda #RAM_QR
        sta $3E
        lda $F000,x
        eor qmask
        sta $F000+WOFF,x
        jmp NuBack
QrShow  lda #RAM_QR
        sta $3E
        jmp $F100               ; QrKern's copy

; WordAt: line A of the words to tptr and dslice, 12 characters of it. Keeps X. FarWord: A = its character Y. Keeps X.
; Peek: A = the byte at sptr,Y in slice dslice. Changes X.
        SUBROUTINE
WordAt  ldy #0                  ; 24 bytes a line: 8 and 16
        sty tptr+1
        asl
        asl
        asl
        sta tptr
        asl
        rol tptr+1
        adc tptr                ; Words begins a page
        sta tptr
        lda tptr+1
        adc #>Words
        sta tptr+1
        lda #SL_WORDS
        sta dslice
        lda #12
        sta tlen
        rts
FarWord lda #SL_WORDS
        sta $3F
        lda (tptr),y
        pha
        lda curslice
        sta $3F
        pla
        rts
Peek    ldx dslice
        stx $3F
        lda (sptr),y
        jmp NuBack

; Keep: A to byte Y of the bank that keeps things. Kept: and back. Both keep X and Y.
        SUBROUTINE
Keep    stx low
        ldx #RAM_KEEP
        stx $3E
        sta $F400,y
        bne .b                  ; always: X is not 0
Kept    stx low
        ldx #RAM_KEEP
        stx $3E
        lda $F000,y
.b      ldx curslice
        stx $3F
        ldx low
        rts

; FarRead: the reading's slice, for line X. FarX: far.inc's, for X. Tick: its work for every frame. Changes X. All go back to the
; room's own slice, and keep Y and the carry on the way.
FarRead lda #SL_READ
        bne Far                 ; always
Tick    ldx #FX_TICK
FarX    lda #SL_FAR
Far     jsr .in
        jsr $F000
        ldx room
        lda RoomSlice,x
.in     sta curslice
        sta $3F
        rts

; NumOut: A to byte Y, 0-127, of the ring of numbers, which is kept twice over so that the kernel can read on past its end.
NumOut  ldx #RAM_CHART
        stx $3E
        sta $F700,y
        sta $F780,y
        jmp NuBack

; LastDay: the days in mon of yr, in A. Keeps X.
        SUBROUTINE
LastDay ldy mon
LastOf  lda MonLen-1,y          ; or of month Y
        cpy #2
        bne .out
        lda yr
        beq .feb
        and #3
        bne .feb
        lda #29
        rts
.feb    lda #28
.out    rts
MonLen  .byte 31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31

; ---------------------------------------------------------------- sound
; far.inc plays them. These only say which, for each of the two voices.
        SUBROUTINE
Play0   ldx #0
        beq .p
Play1   ldx #1
.p      sta sfx,x
        lda #0
        sta sfxt,x
        rts
