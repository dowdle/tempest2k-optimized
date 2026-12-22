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
    .if ^^defined NOTINT
    .else
NOTINT equ 0                       ; NOTINT=1: level number only, no speed tint
    .endif
    .if ^^defined POWERUP
    .else
POWERUP equ 0
    .endif
    .if ^^defined OVLCACHE
    .else
OVLCACHE equ 0
    .endif
    .if ^^defined EARLYACK
    .else
EARLYACK equ 0
    .endif
    .if ^^defined RAMCODE
    .else
RAMCODE equ 0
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
    .if OVLCACHE
        .extern lastloaded
        .extern fastvector
        .extern xvector
        .extern demons
        .extern parrot
        .extern xparrot
        .extern texter
        .extern bovine
        .extern equine
        .extern equine2
        .globl  ovlcache
; DRAM copies of the GPU modules (header + code), each slot phrase aligned.
; $20000-$25FFF is unused by the game (no bus writes seen there in play).
OVLRAM  equ $20000
OVLMAGIC equ $4F564C31             ; 'OVL1': the flags below are valid
    .endif
    .if EARLYACK
        .extern intmask
        .globl  earlyack
    .endif
    .if RAMCODE
        .extern Init
        .globl  ramboot
RAMBASE equ $C0000                 ; $85000-$FFFFF: never written by the game (filled-RAM test)
RAMSTART equ $802000
RAMEND  equ $820090                ; code, data template and GPU modules end at $82008A
    .endif

.text
    .if RAMCODE
; *******************************************************************
; RAMCODE=1: the cartridge's start address (first in extras: build-rom.sh relies on it). Copies the 68000 code region
; to RAM, then starts the game there. tools/rebase.py has pointed every
; reference into the region at the copy, so from here on the 68000 fetches
; its instructions from DRAM instead of the slow cartridge.
; *******************************************************************
ramboot:
        move #$2700,sr             ; no interrupts while the code moves
        lea RAMSTART,a0
        lea RAMBASE,a1
        move #(RAMEND-RAMSTART)/4-1,d0
rbcopy: move.l (a0)+,(a1)+
        dbra d0,rbcopy
        jmp Init                   ; rebased: Init in RAM
    .endif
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
    .if NOTINT
        jmp dowf                   ; the original background (no tint)
    .endif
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
    .if OVLCACHE
; *******************************************************************
; OVLCACHE=1: GPU module reloads copy from DRAM instead of the cartridge.
; Replaces 'move.l d1,lastloaded' in gpuload (a real reload, a0 = the module
; in ROM). The first time, the module is copied to its DRAM slot by the 68000;
; then a0 points at the copy, and gpuload's own blit reads it from DRAM.
; gpuload restores a0 itself at qrts.
; *******************************************************************
ovlcache:
        move.l d1,lastloaded       ; the move the jsr replaced
        movem.l d0/d2/a1-a2,-(a7)
        cmp.l #OVLMAGIC,ovlmagic   ; flags valid? (bss may hold anything at power on)
        beq ovlok
        move.l #OVLMAGIC,ovlmagic
        clr.l ovlhave
        clr.l ovlhave+4
        clr.l ovlhave+8
ovlok:  lea ovltab,a1
        lea ovlhave,a2
ovlfind:
        move.l (a1)+,d0            ; module in ROM, 0 = end of the table
        beq ovlout                 ; not one of ours: load from the cartridge as before
        move.l (a1)+,d2            ; its DRAM slot
        cmp.l d0,d1
        beq ovlfound
        addq.l #1,a2
        bra ovlfind
ovlfound:
        tst.b (a2)
        bne ovlcopied
        st (a2)                    ; first use: copy header + code to the slot
        move.l d0,a0
        move.l d2,a1
        move.l 4(a0),d0            ; code size in bytes
        add.l #8+3,d0              ; + header, rounded up to longs
        lsr.l #2,d0
        subq.l #1,d0
ovlcp:  move.l (a0)+,(a1)+
        dbra d0,ovlcp
ovlcopied:
        move.l d2,a0               ; gpuload now blits from DRAM
ovlout: movem.l (a7)+,d0/d2/a1-a2
        rts

; module in ROM, its DRAM slot; slot sizes are header + code rounded up to a phrase
OVL1    equ OVLRAM+(($a82+8+7)&$fff8)
OVL2    equ OVL1+(($c46+8+7)&$fff8)
OVL3    equ OVL2+(($e48+8+7)&$fff8)
OVL4    equ OVL3+(($68a+8+7)&$fff8)
OVL5    equ OVL4+(($d32+8+7)&$fff8)
OVL6    equ OVL5+(($2f6+8+7)&$fff8)
OVL7    equ OVL6+(($a3c+8+7)&$fff8)
OVL8    equ OVL7+(($b4a+8+7)&$fff8)
OVLEND  equ OVL8+(($9e0+8+7)&$fff8)
    .if OVLEND>$26000
    .error "GPU module copies do not fit below $26000"
    .endif
        .long
ovltab: dc.l fastvector,OVLRAM, xvector,OVL1, demons,OVL2, parrot,OVL3, xparrot,OVL4
        dc.l texter,OVL5, bovine,OVL6, equine,OVL7, equine2,OVL8, 0
    .endif
    .if EARLYACK
; *******************************************************************
; EARLYACK=1: acknowledge the interrupt at the start of 'Frame' instead of at
; its end. Until INT2 is written the 68000 outranks the GPU and the blitter on
; the bus, so they starved through the whole ~5 ms of game logic. Replaces
; 'move INT1,d0' at 'fr'; the end of 'Frame' still writes INT1/INT2 as before.
; *******************************************************************
earlyack:
        move INT1,d0               ; the move the jsr replaced
        move d0,d1                 ; d1 is saved by Frame
        lsl #8,d1                  ; clear bits of the pending sources, as at exxit
        move.b intmask,d1
        move d1,INT1
        move d1,INT2               ; normal bus priorities again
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
    .if OVLCACHE
        .long
ovlmagic: ds.l 1
ovlhave: ds.b 12                   ; one flag per module: copied to DRAM
    .endif
