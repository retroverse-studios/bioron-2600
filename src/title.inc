; title.inc: the title screen, the kit's room 0. The machine itself: it has tape reels for
; eyes, its wave for a mouth, and the paper for a tongue. SABLON's, with another picture.
;
; Down is how it works, and up the options. Left and right choose one person or two. Fire turns a coin on its edge and drops it in, a rainbow goes
; through the machine, the paper comes out, and the light goes. There are 15 whole
; pictures, each with a copy of the kernel in front of it, two to a slice: so the
; kernel can change slices as it runs. tools/title.py draws them. A picture
; is 63 rows, and NuFrom draws the two lines of words under it.

TI_SAY_FRAMES = 200             ; how long a line of words stays

; zc has the colour of each zone of rows, and the two lines of words. These lie over the dates' variables.
tmode   = state                 ; 0, or 1 to TI_AFTERS: what has happened since fire, and then the light goes
tlight  = who                   ; how many zones are lit, from the ground up
tsay    = field                 ; the lines of words,
twait   = day                   ; and for how long they have been up
tturn   = mon                   ; the reels
tleft   = yr                    ; frames this picture has left
tslice  = eday                  ; the slice of the picture,
thalf   = rep                   ; and which half of it: 0, or $80
tbase   = w                     ; the slice of the picture whose kernel does not flicker
tdraw   = hold                  ; halves of the lines of words still to draw

        MAC TITLE_KERNEL        ; {1} is the picture's address. {2}: 1 for the frames with each row's two lines the other way round
        SUBROUTINE
        IF {2} == 0
        ldy #62
        ldx .zone+62
.row    sta WSYNC               ; ---- the even strips. ARCANON's loop, but from the cartridge and not from RAM
        bit $80                 ; 3
        lda zc,x                ; 7
        sta COLUP0              ; 10
        sta COLUP1              ; 13
        nop                     ; 15
        lda {1},y               ; 19
        sta GRP0                ; 22
        lda {1}+$80,y           ; 26
        sta GRP1                ; 29
        ldx {1}+$200,y          ; 33
        lda {1}+$100,y          ; 37
        sta GRP0                ; 40
        lda {1}+$180,y          ; 44
        sta GRP1                ; 47
        stx GRP0                ; 50
        lda {1}+$280,y          ; 54
        sta GRP1                ; 57
        lda #$80                ; 59
        sta HMP0                ; 62
        sta HMP1                ; 65
        sta WSYNC               ; ---- 8 dots to the right, the odd strips
        sta HMOVE               ; 3
        lda {1}+$40,y           ; 7
        sta GRP0                ; 10
        lda {1}+$C0,y           ; 14
        sta GRP1                ; 17
        ldx {1}+$240,y          ; 21
        nop                     ; 23
        nop                     ; 25
        lda #0                  ; 27: the HM registers are left alone for 24 cycles
        sta HMP0                ; 30
        sta HMP1                ; 33
        bit frame               ; 36
        lda {1}+$140,y          ; 40
        sta GRP0                ; 43
        lda {1}+$1C0,y          ; 47
        sta GRP1                ; 50
        stx GRP0                ; 53
        lda {1}+$2C0,y          ; 57
        sta GRP1                ; 60
        ldx .zone-1,y           ; 64: the next row's colour
        nop                     ; 66
        nop                     ; 68
        dey                     ; 70
        sta HMOVE               ; 73: late, so 0 is 8 dots left
        bpl .row+2              ; 76, the next line's 0
        ELSE
        ldy #62
        lda #$80
        sta HMP0
        sta HMP1
.row    sta WSYNC               ; ---- 8 dots to the right, the odd strips. NuKernel's other loop
        sta HMOVE               ; 3
        lda {1}+$40,y           ; 7
        sta GRP0                ; 10
        lda {1}+$C0,y           ; 14
        sta GRP1                ; 17
        ldx .zone,y             ; 21
        lda zc,x                ; 25
        sta COLUP0              ; 28
        sta.w COLUP1            ; 32
        ldx {1}+$240,y          ; 36
        lda {1}+$140,y          ; 40
        sta GRP0                ; 43
        lda {1}+$1C0,y          ; 47
        sta GRP1                ; 50
        stx GRP0                ; 53
        lda {1}+$2C0,y          ; 57
        sta GRP1                ; 60
        lda #0                  ; 62
        sta HMP0                ; 65
        sta HMP1                ; 68
        nop                     ; 70
        sta HMOVE               ; 73: late, so 0 is 8 dots left
        jsr Return              ; 9 of the next line: ---- the even strips
        nop                     ; 11
        nop                     ; 13
        nop                     ; 15
        lda {1},y               ; 19
        sta GRP0                ; 22
        lda {1}+$80,y           ; 26
        sta GRP1                ; 29
        ldx {1}+$200,y          ; 33
        lda {1}+$100,y          ; 37
        sta GRP0                ; 40
        lda {1}+$180,y          ; 44
        sta GRP1                ; 47
        stx GRP0                ; 50
        lda {1}+$280,y          ; 54
        sta GRP1                ; 57
        lda #$80                ; 59
        sta HMP0                ; 62
        sta HMP1                ; 65
        dey                     ; 67
        bpl .row                ; 70
        sta WSYNC
        ENDIF
        iny                     ; two blank lines, and then the words
        sty GRP0
        sty GRP1
        sta WSYNC
        ldy #15
        jmp NuFrom
        .byte 0                 ; for the row after the last
.zone
        include "title_zone.inc"
        IF >* != >.row
            ECHO "the title's kernel is over a page"
            ERR
        ENDIF
        ENDM

; Two pictures to a slice, at the same places in each.
        MAC TITLE_PIC           ; what begins each slice, up to its first picture
        lda tslice
        sta $3F                 ; the next picture's slice goes on from here
        bit thalf
        bpl .here
        jmp $F400
.here
        TITLE_KERNEL $F100, {1}
        ALIGN 256
        ENDM

TiKernel
        TITLE_PIC 0
        include "title_pic0.inc"

        SUBROUTINE
TiInit  ldx #0
        stx idle
        stx tmode
        stx tlight
        stx tturn
        stx thalf
        stx sfx
        stx sfx+1
        stx sfxt
        stx sfxt+1
        ldy #24
        txa
.z      sta.wy zc,y             ; dark
        dey
        bpl .z
        lda #SL_MENU
        sta tslice
        sta tbase
        lda #TI_SPIN
        sta tleft
        ldy #8                  ; whoever comes next: 1 January 1980, 1 January 2027, and 1980 again for a friend
.d      lda First,y
        jsr Keep
        dey
        bpl .d
; falls through
; TiSay: pair X of the words.
TiSay   stx tsay
        lda #0
        sta twait
        lda #4
        sta tdraw
        rts
First   .byte 1, 1, 80, 1, 1, 127, 1, 1, 80

        SUBROUTINE
TiWork  cmp #0
        bne .draw
        jsr Tick
        jsr TiInput
        jsr TiLive
        jsr TiColours
        lda frame               ; the options: every other frame has the other kernel, in other slices
        lsr                     ; carry: this one, if any
        lda tbase
        bit opts
        bpl .same
        bcc .same
        adc #SL_MENU_F-SL_MENU-1
.same   sta tslice
.draw   lda tdraw               ; the next half of a line of words, if there is time
        beq .out
        TIME_LEFT TEXT_TICKS+6
        bcc .out
        dec tdraw
        ldx tdraw
        lda opts                ; the second pair says who the chart is for
        lsr
        ldy tsay
        bcc .one
        cpy #1
        bne .one
        ldy #TI_SAYS
.one    lda TiUpper,y
        cpx #2
        bcs .first
        lda TiLower,y
.first  ldy TiRow,x
        sty trow
        ldy TiCol,x
        sty tcol
        clc
        adc TiCol,x
        adc #<TiWords
        sta tptr
        lda #>TiWords
        adc #0
        sta tptr+1
        lda #12
        sta tlen
        lda #SL_MENU
        sta dslice
        jmp NuStr
.out    rts
TiRow   .byte 74, 74, 68, 68
TiCol   .byte 12, 0, 12, 0

; ---------------------------------------------------------------- the controls
        SUBROUTINE
TiInput lda tmode
        bne .r
        lda btnNew
        bmi .fire
        and #$02                ; SELECT: the date, without the coin
        bne .in
        lda joyNew
        beq .r
        and #$30
        beq .who
        and #$20                ; down: how it works. Up: the options
        beq .up
        lda #ROOM_HOW
        bne .to                 ; always
.up     lda #ROOM_OPTS
        bne .to                 ; always
.in     lda #ROOM_DATES
.to     sta nextroom
.r      rts
.who    lda opts                ; left or right: one person, or two?
        eor #1
        sta opts
        lda #SFX_MOVE
        jsr Play0
        ldx #1
        jmp TiSay
.fire   inc tmode
        ldx #0
        jmp TiAfter

; ---------------------------------------------------------------- the light, the words, the machine
        SUBROUTINE
TiLive  lda frame
        lsr
        bcs .say
        lda tmode
        cmp #TI_AFTERS+1
        bcs .out
        lda tlight
        cmp #TI_ZONES
        bcs .say
        inc tlight
.say    lda tmode
        bne .turn
        inc twait
        lda twait
        cmp #TI_SAY_FRAMES
        bcc .turn
        ldx tsay
        inx
        cpx #TI_SAYS
        bcc .s
        ldx #0
.s      jsr TiSay
.turn   dec tleft
        bne .r
        ldx tmode
        bne .after
        lda #TI_SPIN
        sta tleft
        ldx tturn
        inx
        txa
        and #TI_TURN-1
        sta tturn
        jmp TiPic
.after  cpx #TI_AFTERS
        inc tmode
        bcs .r
        jmp TiAfter
.out    dec tlight              ; and the light goes, from the top
        bne .r
        lda #ROOM_DATES
        sta nextroom
.r      rts

; TiAfter: X, 0 on: what happens next after fire.
        SUBROUTINE
TiAfter lda TiLong,x
        sta tleft
        lda TiNoise,x
        beq .q
        stx bi
        jsr Play1
        ldx bi
.q      lda TiShow,x
; falls through
; TiPic: picture A, 0 to 14.
TiPic   cmp #1                  ; two to a slice, but the first has this for company
        adc #0
        lsr
        tax
        lda #0
        ror
        sta thalf
        txa
        clc
        adc #SL_MENU
        sta tbase
        rts
; The coin turns, drops and rings, and the paper is printed.
TiNoise .byte SFX_MOVE, 0, SFX_MOVE, SFX_LAND, SFX_DING, SFX_PRINT, SFX_PRINT, SFX_PRINT

        SUBROUTINE
TiColours
        ldx #TI_ZONES-1
.z      txa
        clc
        adc tlight
        cmp #TI_ZONES
        lda #0
        bcc .put
        ldy tmode
        cpy #6                  ; the coin is in
        bcc .own
        cpx #TI_SCENE
        bcc .own
        txa
        clc
        adc frame
        asl
        asl
        asl
        asl
        ora #$0A
        bne .put                ; always
.own    lda TiHue,x
.put    sta zc,x
        dex
        bpl .z
        lda tlight              ; and the words, while there is any light
        beq .w
        lda #TI_TELLS
.w      sta zc+Z_LINE+2
        beq .y
        lda #TI_DOES
.y      sta zc+Z_LINE+3
        rts

        include "title_say.inc"
