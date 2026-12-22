; *******************************************************************
; extras.s: added code for the optimize branch, each part behind its switch.
; Linked last, in the room the ROM's end fill used, so nothing else moves.
; METER=1:
;  - meterswap: the buffer swap from 'setdb'; picks a background tint for the
;    number of fields the new picture took (green 1, yellow 2, orange 3, red 4+)
;  - meterbg: replaces 'jsr dowf' in the interrupt: the warp flash while it runs,
;    otherwise the meter tint in BG (BGEN is on, so black screen pixels show it)
;  - showlevel: the level number (cwave+1) at the top right of screen3,
;    then the two instructions of 'setlives' that its jsr replaced
; *******************************************************************
        .include "jaguar.inc"
    .if ^^defined METER
    .else
METER equ 0
    .endif
    .if ^^defined SFXLIM
    .else
SFXLIM equ 0
    .endif
    .if ^^defined POWERUP
    .else
POWERUP equ 0
    .endif

    .if METER
        .extern cscreen
        .extern dscreen
        .extern frames
        .extern cwave
        .extern CopyBlock
        .extern dowf
        .extern warp_flash
        .globl  meterswap
        .globl  showlevel
        .globl  meterbg

screen3 equ $50000
pic2    equ $820000+$1f400

    .endif
    .if SFXLIM
        .extern fox
        .extern frames
        .extern sfx_pri
        .extern sfx_vol
        .extern sfx_pitch
        .globl  tinkfox
    .endif
    .if POWERUP
        .extern laser_type
        .extern hilaser
        .globl  forcelaser
    .endif

.text
    .if METER
meterswap:
        move.l cscreen,d1          ; the three moves the jsr replaced
        move.l dscreen,cscreen
        move.l d1,dscreen
        movem.l d0/a0,-(a7)
        move frames,d0
        sub lastfr,d0              ; fields since the last new picture
        move frames,lastfr
        cmp #4,d0
        bls mfok
        move #4,d0
mfok:   lsl #2,d0
        lea fpscol,a0
        move 0(a0,d0.w),metercol
        movem.l (a7)+,d0/a0
        rts

meterbg:
        tst.l warp_flash           ; warp flash running?
        beq mbgtint
        jmp dowf                   ; then the game's own routine (it returns for us)
mbgtint:
        move metercol,BG
        rts

showlevel:
        movem.l d2-d7/a0-a2,-(a7)
        moveq #0,d6
        move cwave,d6
        add #1,d6
        divu #10,d6                ; low word tens, high word units
        move d6,d0
        move #304,d4
        bsr lvdigit
        swap d6
        move d6,d0
        move #320,d4
        bsr lvdigit
        movem.l (a7)+,d2-d7/a0-a2
        move #148,d0               ; the two moves the jsr replaced
        move #111,d1
        rts

lvdigit:                           ; d0 digit, d4 x
        lea screen3,a1
        lea pic2,a0
        lsl #4,d0
        add #148,d0
        move #89,d1
        move #16,d2
        move #19,d3
        move #10,d5
        movem.l d4/d6,-(a7)
        jsr CopyBlock
        movem.l (a7)+,d4/d6
        rts

        .even
; CRY background tints for 0..4 fields per picture: colour byte, intensity $40.
; Measured in jagrun (same value written for two fields, then the screenshot):
; $8F green (4,64,0), $FF yellow (64,64,0), $F8 orange (64,34,0), $F0 red (64,0,0).
fpscol: dc.w $8F40,0               ; 0: green
        dc.w $8F40,0               ; 1: green  60 fps
        dc.w $FF40,0               ; 2: yellow 30 fps
        dc.w $F840,0               ; 3: orange 20 fps
        dc.w $F040,0               ; 4+: red  15 fps or less
    .endif

    .if SFXLIM
; *******************************************************************
; SFXLIM=N: 'Tink For Spike' (a shot hitting a spike) at most once per N fields; 65535: never.
; Replaces the 'jsr fox' in 'decspike'. Rapid fire on spikes triggered up to
; 19 tinks a second on the 4 effect channels, cutting each other off.
; *******************************************************************
tinkfox:
    .if SFXLIM=65535               ; SFXLIM=65535: no spike tink at all
    .else
        move frames,d0
        sub lasttink,d0
        cmp #SFXLIM,d0
        bcs tinkskip               ; fewer than N fields since the last tink
        move frames,lasttink
        jmp fox
    .endif
tinkskip:
        clr sfx_pri                ; what fox does after playing
        clr sfx_vol
        clr.l sfx_pitch
        rts
    .endif
    .if POWERUP
; *******************************************************************
; POWERUP=1 (test aid): every shot has the particle laser. Replaces the
; 'tst laser_type' in the firing code; grants the power-up if it is missing
; (start of level, after a death), then leaves the flags of that test.
; *******************************************************************
forcelaser:
        movem.l d0/a0,-(a7)        ; hilaser uses d0 and a0; the caller needs a0
        tst laser_type
        bne flhave
        jsr hilaser
flhave: movem.l (a7)+,d0/a0
        tst laser_type             ; the test the jsr replaced
        rts
    .endif
        .phrase                    ; whole 8-byte phrases, as the linker counts them

.bss
    .if METER
lastfr: ds.w 1
metercol: ds.w 1
    .endif
    .if SFXLIM
lasttink: ds.w 1
    .endif
