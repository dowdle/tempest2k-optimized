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
    .if ^^defined BIGMENU
    .else
BIGMENU equ 0                          ; BIGMENU=1: tempest 2026 a and b, level map, about pages
    .endif
    .if ^^defined TESTROM
    .else
TESTROM equ 0
    .endif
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
    .if ^^defined TINKKEY
    .else
TINKKEY equ 0                      ; TINKKEY=1: keypad # turns the spike tink off and on
    .endif
    .if SFXLIM
TINKHOOK equ 1
    .else
TINKHOOK equ TINKKEY
    .endif
TINKOFF equ $7A5E
PTY     equ 118                    ; y of the tink state on the pause screen                  ; tinkflag value for 'off' (anything else, e.g. power-on garbage: on)
    .if ^^defined GPWAIT
    .else
GPWAIT equ 0                       ; GPWAIT=1: gpuwait polls the GPU less often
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

    .if ^^defined MAKER
    .else
MAKER equ 0                            ; MAKER=1: level maker and the camera "tempest 3026" (maker.s), needs BIGMENU
    .endif
    .if ^^defined HELP
    .else
HELP equ 0                             ; HELP=1: the help pages (help2026.s), keypad # on the game type screen; needs BIGMENU
    .endif
    .if ^^defined SPINNER
    .else
SPINNER equ 0                          ; SPINNER=1: "spinner setup" always on the options screen; needs BIGMENU
    .endif
    .if ^^defined FEEDBACK
    .else
FEEDBACK equ 0                         ; FEEDBACK=1: Shinto's suggestions (set 22): level number at the bottom right, "button setup" and
    .endif                             ; "control setup", a firmer 3026 camera, the unused 1993 tunes; needs MAKER, SPINNER, NEWMUSIC
    .if ^^defined NEWMUSIC
    .else
NEWMUSIC equ 0                         ; NEWMUSIC=1: new songs in Tempest 2026
    .endif
    .if ^^defined NEWWEBS
    .else
NEWWEBS equ 0                      ; NEWWEBS=1: Tempest 2026 with new webs beside Tempest 2000
    .endif
    .if ^^defined PLAYTIME
    .else
PLAYTIME equ 0                     ; PLAYTIME=1: time played, on the pause and game over screens
    .endif
    .if PLAYTIME
    .if METER=0
    .error "PLAYTIME needs METER=1"
    .endif
    .if TINKKEY=0
    .error "PLAYTIME needs TINKKEY=1"
    .endif
        .extern bolev3
        .extern pongz
        .extern dohiscores
        .extern pausprite
        .extern auto
        .extern h2h
        .extern gpu_screen
        .extern pal
        .globl  newgame
        .globl  overtime
        .globl  overclr
; Fields per minute, measured in jagrun: NTSC 60.054 Hz, PAL 50.080 Hz
FPMNTSC equ 3603
FPMPAL  equ 3005
PTIMEY  equ 184                    ; y on the pause screen: below the volume display
OTIMEY  equ 35                     ; y on the game over screen: screen3 shows 48 rows, and the
LIVESY  equ 30                     ; lives' row (30-47) is free by then
    .endif

    .if METER
        .extern cscreen
        .extern dscreen
        .extern frames
        .extern cwave
        .extern warped
        .extern makepyr
        .extern ppyr
        .extern pc_1
        .extern pc_2
        .extern WaitBlit
        .extern CopyBlock
        .extern dowf
        .extern warp_flash
        .extern ud_score
        .extern BlitBlock
        .globl  meterswap
        .globl  showlevel
        .globl  meterbg
        .globl  sellevel
        .extern centext
        .extern cfont

screen3 equ $50000
TOKX    equ 320                    ; the first bonus token: its middle, and a row of it that is
TOKY    equ 24                     ; below the level number
TOKPIX  equ TOKY*384+TOKX*2+screen3  ; that pixel (rmac works strictly from left to right)
LVLY    equ 0                      ; y of the level number on screen3: its top row
pic2    equ $820000+$1f400

    .endif
    .if TINKHOOK
        .extern fox
        .extern frames
        .extern sfx_pri
        .extern sfx_vol
        .extern sfx_pitch
        .globl  tinkfox
    .endif
    .if TINKKEY
        .extern setmsg
        .extern s_db
        .extern pawsed
        .extern vadj
        .extern centext
        .extern cfont
        .globl  tinkkey
    .if HELP
        .extern _pauen
    .endif
        .globl  pausetink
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
    .if GPWAIT
        .globl  gpwslow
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
    .if NEWWEBS
        lea $90000,a0              ; the RAM of the 112 webs, cleared as the game does with its own
    .if MAKER
        move #($AD000-$90000)/4-1,d0
    .else
        move #($AB800-$90000)/4-1,d0
    .endif
rbclr:  clr.l (a0)+
        dbra d0,rbclr
    .endif
    .if BIGMENU
        clr lvloff                 ; bss may hold anything at power on
        clr newlev
        clr mapsel
        clr mapjump
        clr mapon
        clr mapreq
        clr mapgam
    .endif
    .if FEEDBACK
        clr lvdrawn
        clr phelp
        clr helpset
        clr muson
    .endif
    .if MAKER
        lea camrs,a0
        lea CAMRAM,a1
        move #(camre-camrs)/4,d0    ; one more: the size may not be a multiple of 4
rbcam:  move.l (a0)+,(a1)+
        dbra d0,rbcam
    .endif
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
    .if PLAYTIME
        tst pawsed                 ; once per field: count it, unless paused
        bne mbgnoc
        addq.l #1,playtime
mbgnoc:
    .endif
    .if FEEDBACK
; the level number's object: -1 not in use (the game clears the list for each new screen), -2 hidden for now, 0 shown
        cmp #-1,beasties+204
        beq mbgnol
        tst lvloff                 ; keypad *
        bne mbghid
        tst warped                 ; bonus levels
        bne mbghid
        tst beasties+76            ; the score's layer is off: the picture melts
        bmi mbghid
        clr beasties+204
        bra mbgnol
mbghid: move #-2,beasties+204
mbgnol:
    .endif
    .if NOTINT
        jmp dowf                   ; the original background (no tint)
    .endif
        tst.l warp_flash           ; warp flash running?
        beq mbgtint
        jmp dowf                   ; then the game's own routine (it returns for us)
mbgtint:
        move metercol,BG
        rts

    .if FEEDBACK
; The level number has its own small object at the bottom right (as in Tempest 3000), clear of the warp tokens.
; Its picture is only drawn when the number changes; meterbg shows and hides it.
LVLRAM  equ $AE000                     ; 32 x 19 pixels, free RAM behind the help pages' code
LVLROW  equ 187                        ; its first row: as far from the edge as the old place was on a tube TV
        .extern beasties
        .extern palside
        .extern paltop
showlevel:
        movem.l d0-d7/a0-a2,-(a7)
        tst h2h
        bne lvnone
        moveq #0,d6
        move cwave,d6
        addq #1,d6
        cmp #99,d6
        bls lvtwo
        move #99,d6                ; two digits
lvtwo:  cmp lvdrawn,d6
        beq lvsame
        move d6,lvdrawn
        divu #10,d6                ; low word tens, high word units
        move d6,d0
        lea LVLRAM,a1
        bsr lvdig
        swap d6
        move d6,d0
        lea LVLRAM+32,a1
        bsr lvdig
lvsame: lea beasties+192,a0        ; the fourth object
        move #SIDE22+312,d0
        sub palside,d0
        swap d0
        clr d0
        move.l d0,(a0)
        move #LVLROW*2+TOP22,d1
        add paltop,d1
        swap d1
        clr d1
        move.l d1,4(a0)
        move #3,14(a0)             ; the type: 32 x 19
        move.l #LVLRAM,16(a0)
        move #1,20(a0)             ; black is transparent
        tst 12(a0)
        beq lvdone
        move #-2,12(a0)            ; meterbg shows it from the next field on
        bra lvdone
lvnone: move #-1,beasties+204
lvdone: movem.l (a7)+,d0-d7/a0-a2
        move #148,d0               ; the two moves the jsr replaced
        move #111,d1
        rts
TOP22   equ 60                         ; TOP and SIDE of yak.s
SIDE22  equ -8
lvdig:  and.l #$f,d0                   ; digit d0 to a1
        lsl.l #5,d0
        lea pic2+(89*640)+296,a0
        add.l d0,a0
        moveq #18,d1
lvdig1: movem.l (a0),d2-d5
        movem.l d2-d5,(a1)
        movem.l 16(a0),d2-d5
        movem.l d2-d5,16(a1)
        lea 640(a0),a0
        lea 64(a1),a1
        dbra d1,lvdig1
        rts
    .else
showlevel:
        movem.l d0-d7/a0-a2,-(a7)
    .if TINKKEY
        tst lvloff                 ; keypad * turned it off: clear where it was
        beq lvshow
        tst lvdrawn                ; only once: clearing at every score change would also cut
        beq lvdone                 ; into a bonus token drawn there since
        clr lvdrawn
        move #312,d0
        move #LVLY,d1
        move #32,d2
        move #19,d3
        moveq #0,d4
        lea screen3,a0
        jsr BlitBlock
; The first bonus token reaches up into that rectangle. If it is there (a pixel of it below the
; number is set), draw it again, the way showscore does.
        jsr WaitBlit
        tst TOKPIX
        beq lvdone
        move.l gpu_screen,-(a7)
        move.l #screen3,gpu_screen
        move #TOKX,d6
        move #31,d0
        move #20,d1
        move #20,d7
        move.l #$40000,pc_1
        move.l #$560100,pc_2
        jsr makepyr
        jsr ppyr
        move.l (a7)+,gpu_screen
        bra lvdone
lvshow:
    .endif
        tst warped                 ; not in the bonus levels (the game has cleared the corner
        bne lvdone                 ; before them, and has the score redrawn after them)
    .if TINKKEY
        move #1,lvdrawn
    .endif
        moveq #0,d6
        move cwave,d6
        add #1,d6
        divu #10,d6                ; low word tens, high word units
        move d6,d0
        move #312,d4               ; tens: ends at the right edge of the visible area (was 304)
        bsr lvdigit
        swap d6
        move d6,d0
        move #328,d4
        bsr lvdigit
lvdone: movem.l (a7)+,d0-d7/a0-a2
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
        move #LVLY,d5
        movem.l d4/d6,-(a7)
        jsr CopyBlock
        movem.l (a7)+,d4/d6
        rts
    .endif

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

    .if TINKHOOK
; *******************************************************************
; SFXLIM=N: 'Tink For Spike' (a shot hitting a spike) at most once per N fields; 65535: never.
; Replaces the 'jsr fox' in 'decspike'. Rapid fire on spikes triggered up to
; 19 tinks a second on the 4 effect channels, cutting each other off.
; *******************************************************************
tinkfox:
    .if TINKKEY
        cmp #TINKOFF,tinkflag      ; turned off with keypad #?
        beq tinkskip
    .endif
    .if SFXLIM=0
        jmp fox                    ; no limit
    .else
    .if SFXLIM=65535               ; SFXLIM=65535: no spike tink at all
    .else
        move frames,d0
        sub lasttink,d0
        cmp #SFXLIM,d0
        bcs tinkskip               ; fewer than N fields since the last tink
        move frames,lasttink
        jmp fox
    .endif
    .endif
tinkskip:
        clr sfx_pri                ; what fox does after playing
        clr sfx_vol
        clr.l sfx_pitch
        rts
    .endif
    .if TINKKEY
; *******************************************************************
; TINKKEY=1: keypad # toggles the spike tink. Replaces 'and.l #$10,d0' (the
; keypad 0 test) in 'donkeys', which checks the keypad every field; d0 holds
; the pad bits (... 2580369#). Shows "spike tink off/on" like "warp enabled".
; *******************************************************************
tinkkey:
    .if TESTROM*MAKER
; test ROM: option in play changes the averaging of the camera "tempest 3026"
        btst.b #1,pad_now+2
        beq tkcam2
        tst camkey
        bne tkcam3
        move #1,camkey
        btst.b #0,sysflags+1       ; the camera is off
        beq tkcam3
        tst _pauen
        beq tkcam3
        tst chenable               ; the cheat: option goes to the next level
        bne tkcam3
        move camsm,d0
        addq #6,d0
        cmp #24,d0
        blt tkcam1
        moveq #0,d0
tkcam1: move d0,camsm
        clr.l camptab              ; work the angles out again
        lea tkcamt,a0
        mulu #3,d0                 ; 18 bytes each
        add.l d0,a0
        move.l a0,a2
        addq.l #4,a7               ; return from 'donkeys' itself
        bra tkmsg
tkcamt: dc.b "camera 7 lanes",0,0,0,0
        dc.b "camera 9 lanes",0,0,0,0
        dc.b "camera 1 lane old",0
        dc.b "camera 5 lanes",0,0,0,0
        .even
        .extern chenable
tkcam2: clr camkey
tkcam3:
    .endif
    .if FEEDBACK
; * with # is the reset, and one of them is always down first. So one alone counts when it is let go, and only if the
; other was not pressed in the meantime.
        move.l d0,d1
        and.l #$10001,d1
        beq tkup
        btst #0,d1
        beq tkdn1
        or #1,keywait
tkdn1:  btst #16,d1
        beq tkorig
        or #2,keywait
        bra tkorig
tkup:   move keywait,d1
        beq tkorig
        clr keywait
        tst z                      ; the reset is under way
        bne tkorig
        subq #1,d1
        beq tkhit
        subq #1,d1
        beq tkstar
        bra tkorig
    .else
        btst #0,d0                 ; keypad #
        bne tkhit
    .if METER
        btst #16,d0                ; keypad * (alone; * with # is the game's reset)
        bne tkstar
    .endif
    .endif
tkorig: and.l #$10,d0              ; the test the jsr replaced
        rts
tkhit:
    .if HELP
        tst _pauen                 ; not in a game: # is the help key
        beq tkorig
    .endif
    .if METER
        btst #16,d0                ; * and # together: leave it to the reset
        bne tkorig
    .endif
        addq.l #4,a7               ; return from 'donkeys' itself
        move #10,s_db              ; wait for the keys to be released, as the game does
        cmp #TINKOFF,tinkflag
        beq tkon
        move #TINKOFF,tinkflag
        lea tktxtoff,a0
        lea tkpoff,a2
        bra tkmsg
tkon:   clr tinkflag
        lea tktxton,a0
        lea tkpon,a2
        bra tkmsg
    .if METER
; keypad *: the level number in play off and on (the level select screen keeps it)
tkstar:
    .if HELP
        tst _pauen
        beq tkorig
    .endif
        addq.l #4,a7
        move #10,s_db
        move #1,ud_score           ; redraw score, lives and level number
        tst lvloff
        beq tklvoff
        clr lvloff
        lea lvtxton,a0
        lea lvpon,a2
        bra tkmsg
tklvoff:move #1,lvloff
        lea lvtxtoff,a0
        lea lvpoff,a2
    .endif
tkmsg:  tst pawsed                 ; paused: the pause screen shows it, under "PAUSED"
        beq tkplay
        move.l a2,pausemsg
        move #90,tinkshow
        rts
tkplay: clr.l d0                   ; as for "warp enabled"
        move.l #$8000,d1
        jmp setmsg
    .if FEEDBACK
phhint: dc.b "PRESS C FOR HELP",0
    .endif
tktxtoff: dc.b "spike tink off",0
tktxton:  dc.b "spike tink on",0
tkpoff:   dc.b "SPIKE TINK OFF",0
tkpon:    dc.b "SPIKE TINK ON",0
    .if METER
lvtxtoff: dc.b "level number off",0
lvtxton:  dc.b "level number on",0
lvpoff:   dc.b "LEVEL NUMBER OFF",0
lvpon:    dc.b "LEVEL NUMBER ON",0
    .endif
        .even
; *******************************************************************
; pausetink: replaces 'tst vadj' in paustuff, which draws the pause screen
; every frame: for a while after # was pressed, the tink state in the small
; font below "PAUSED"; then the test it replaced.
; *******************************************************************
pausetink:
    .if PLAYTIME
        tst pausprite              ; "PAUSED" hidden for a clear view: hide the time too
        beq ptnot
        bsr timetext
        lea cfont,a1
        move #PTIMEY,d0
        jsr centext
    .if FEEDBACK
        lea phhint,a0
        lea cfont,a1
        move #PTIMEY+12,d0
        jsr centext
    .endif
ptnot:
    .endif
        tst tinkshow
        beq ptdone
        sub #1,tinkshow
        move.l pausemsg,a0         ; set by the key that was pressed
        lea cfont,a1
        move #PTY,d0
        jsr centext
ptdone: tst vadj                   ; the test the jsr replaced
        rts
    .endif
    .if METER
; *******************************************************************
; sellevel: replaces the last 'jmp centext' of draw_o on the level select
; screen: draws the bonus line as before, then "LEVEL nn" above it.
; *******************************************************************
sellevel:
        jsr centext                ; the bonus line (a0, a1, d0 as set by draw_o)
    .if NEWWEBS
        move #4,d0                 ; 3 rows above the bonus line, the same gap as below it
lvname: move d0,-(a7)              ; row d0
    .endif
        moveq #0,d1
        move cwave,d1
        addq #1,d1                 ; the level number
        lea lvltxt,a0
        lea lvlhead,a1
        moveq #5,d2
slhead: move.b (a1)+,(a0)+         ; "LEVEL "
        dbra d2,slhead
        moveq #0,d3                ; set once a digit is written
        cmp #100,d1
        bcs sl10
        divu #100,d1
        move d1,d2
        add.b #'0',d2
        move.b d2,(a0)+
        swap d1
        and.l #$ffff,d1
        moveq #1,d3
sl10:   divu #10,d1
        tst d3
        bne sltens
        tst d1
        beq slunit                 ; no tens digit
sltens: move d1,d2
        add.b #'0',d2
        move.b d2,(a0)+
slunit: swap d1
        add.b #'0',d1
        move.b d1,(a0)+
        clr.b (a0)
    .if NEWWEBS
        jsr addname
    .endif
        lea lvltxt,a0
        lea cfont,a1               ; the small font, as "up and down to select level"
    .if NEWWEBS
        move (a7)+,d0
    .else
        move #4,d0                 ; 3 rows above the bonus line, the same gap as below it
    .endif
        jmp centext
lvlhead: dc.b "LEVEL "
        .even
    .endif
    .if PLAYTIME
; *******************************************************************
; PLAYTIME=1: 'playtime' counts the fields of this game, in meterbg.
; newgame replaces 'clr bolev3', the last of the new-game settings (not
; reached again when a life is lost).
; *******************************************************************
newgame:
        clr bolev3                 ; the clr the jsr replaced
        clr.l playtime
    .if FEEDBACK
        clr keywait
    .endif
        rts
; *******************************************************************
; overtime: replaces 'clr.l pongz' in 'gameover': the final time, once, on
; screen3 (the score's layer), which the feedback effect does not touch.
; overclr: replaces 'jsr dohiscores' there: clears it for the next screens.
; *******************************************************************
overtime:
        clr.l pongz                ; the clr the jsr replaced
    .if BIGMENU
        tst mapgam
        beq otreal
        move.l mapkeep,t2k_max     ; practice: as before the game
otreal:
    .endif
        tst auto                   ; not after the demo
        bne otdone
        tst h2h
        bne otdone
        movem.l d0-d7/a0-a6,-(a7)
        move.l gpu_screen,-(a7)
        move.l #screen3,gpu_screen
        bsr otclear                ; the row of the lives
        bsr timetext
        lea cfont,a1
        move #OTIMEY,d0
        jsr centext
        move.l (a7)+,gpu_screen
        movem.l (a7)+,d0-d7/a0-a6
otdone: rts

overclr:
        movem.l d0-d7/a0-a2,-(a7)
        bsr otclear
        movem.l (a7)+,d0-d7/a0-a2
    .if BIGMENU
        tst mapgam
        beq ochi
        clr mapgam
    .if MAKER
        tst mkback                 ; back to the level maker, without the title screens
        beq ocnomk
        clr mkback
        move #1,mkret
        move #1,misstit
ocnomk:
    .endif
        rts                        ; practice: no high score, no Key
ochi:
    .endif
        jmp dohiscores             ; returns for us

otclear:
        moveq #0,d0
        move #LIVESY,d1
        move #384,d2
        move #18,d3
        moveq #0,d4
        lea screen3,a0
        jmp BlitBlock
; *******************************************************************
; timetext: "TIME PLAYED h:mm:ss" from 'playtime'; returns a0 = the text
; *******************************************************************
timetext:
        lea timebuf,a0
        lea timehead,a1
tthead: move.b (a1)+,(a0)+
        bne tthead
        subq.l #1,a0
        move #FPMNTSC,d0
        moveq #60,d2
        tst pal
        beq ttrate
        move #FPMPAL,d0
        moveq #50,d2
ttrate: move.l playtime,d1
        divu d0,d1                 ; low word minutes, high word fields of this minute
        move.l d1,d3
        clr d3
        swap d3
        divu d2,d3                 ; seconds
        cmp #59,d3                 ; the last 3 to 5 fields of a minute
        bls ttsec
        moveq #59,d3
ttsec:  and.l #$ffff,d1
        divu #60,d1                ; low word hours, high word minutes
        moveq #0,d4
        move d1,d4
        moveq #0,d5
tthour: divu #10,d4                ; the digits of the hours, last one first
        swap d4
        move d4,-(a7)
        clr d4
        swap d4
        addq #1,d5
        tst d4
        bne tthour
tthout: move (a7)+,d4
        add.b #'0',d4
        move.b d4,(a0)+
        subq #1,d5
        bne tthout
        swap d1
        bsr tttwo
        move d3,d1
        bsr tttwo
        clr.b (a0)
        lea timebuf,a0
        rts
tttwo:  move.b #':',(a0)+          ; ":nn" from d1
        and.l #$ffff,d1
        divu #10,d1
        add.b #'0',d1
        move.b d1,(a0)+
        swap d1
        add.b #'0',d1
        move.b d1,(a0)+
        rts
timehead: dc.b "TIME PLAYED ",0
        .even
    .endif
    .if GPWAIT
; *******************************************************************
; GPWAIT=1: replaces 'lea G_CTRL,a0' in gpuwait and does the whole wait here,
; with three slow multiplies (70 clocks, one bus access each) between polls,
; so the waiting 68000 stays off the bus the GPU and blitter draw through.
; gpuwait's own loop then sees the GPU stopped and leaves at once.
; *******************************************************************
gpwslow:
        movem.l d1-d2,-(a7)
        move.l #$ffff,d2           ; 16 one bits: mulu takes 70 clocks
        lea G_CTRL,a0
gpws:   move.l (a0),d0
        btst #0,d0
        beq gpwsd
        move d2,d1
        mulu d2,d1
        mulu d2,d1
        mulu d2,d1
        bra gpws
gpwsd:  movem.l (a7)+,d1-d2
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
    .if NEWWEBS
; *******************************************************************
; NEWWEBS=1: five games on the game type screen. "tempest 2026" is Tempest 2000 (selected = 2 from
; here on) with the third set of webs: webbase $30 instead of $10.
; *******************************************************************
        .extern selected
        .extern webbase
        .extern the_option
        .extern o1t1
        .extern o1t2
        .extern o1s1
        .extern o1s2
        .extern o1s4
        .globl  option1n
        .globl  menudef
        .globl  pickgame
        .globl  demoset
        .globl  setbase
        .globl  optrow0
        .globl  optstep
        .globl  selrow
        .globl  msgname
        .extern msg
        .extern wmes2
        .extern msgtim1
        .extern weband
        .extern cweb
        .extern webnames
        .extern t2k
        .extern gpuwait
        .even
menudef:
    .if MAKER
        clr.l camang               ; and camrot: the last game's camera
        clr mkback
        tst mkret                  ; after a game from the level maker
        beq mdnorm
        clr mkret
        addq.l #4,a7
        jmp maker
mdnorm:
    .endif
        move #3,selected           ; tempest 2026
        rts
pickgame:
    .if FEEDBACK
        move selected,gamesel      ; 0 traditional, 1 plus: which help the pause screen has
    .endif
        clr newlev
    .if BIGMENU
        clr mapgam
        cmp #5,selected            ; duel: back with eq
        beq pgx
        cmp #3,selected
        bcs pgx                    ; the older games: ne
        move selected,newlev       ; 3 and 4: 1 for "2026 a", 2 for "2026 b"
        subq #2,newlev
    .else
        cmp #4,selected            ; duel: back with eq
        beq pgx
        cmp #3,selected
        bne pgx
        move #1,newlev
    .endif
        move #2,selected           ; and back with ne
pgx:    rts
demoset:move #1,newlev
        move #2,selected
        rts
setbase:move #$10,webbase
        move #$1f,weband
        tst newlev
        beq pgx
    .if MAKER
        cmp #3,newlev
        bcs sbnomk
        move #MKFIRST,webbase      ; my levels
        move #3,weband
        cmp #3,newlev
        beq pgx
        move #MKFIRST+4,webbase    ; the one in the level maker
        clr weband
        rts
sbnomk:
    .endif
        move #$30,webbase
    .if BIGMENU
        cmp #2,newlev              ; two games of 32 levels
        bne pgx
        move #$50,webbase
    .else
        move #$3f,weband           ; 64 levels before they repeat
    .endif
        rts
; the level's name in lower case (the font's other color), from the end of the text at a0;
; nothing in the other games (without BIGMENU also not in tempest 2000). Changes d0, a0, a1.
    .if BIGMENU
addname:tst newlev
        bne adnew
        tst mapon
        bne adorg
        tst t2k                    ; no names in traditional, plus and duel
        beq pgx
adorg:  move cweb,d0
        and #$1f,d0
        lea orgnames,a1            ; the 32 levels of tempest 2000
        bra adget
adnew:
    .if MAKER
        cmp #3,newlev
        bcc mkname
    .endif
        bsr newnum
    .else
addname:tst newlev
        beq pgx
        move cweb,d0
        and #$3f,d0
    .endif
        lea webnames,a1
adget:  lsl #2,d0
        move.l 0(a1,d0.w),a1
        move.b #' ',(a0)+
        move.b #' ',(a0)+
anloop: move.b (a1)+,(a0)+
        bne anloop
        rts
    .if BIGMENU
; the current level's place among the 64 new ones, in d0
newnum:
    .if MAKER
        cmp #3,newlev              ; a made level: its number chooses the song
        bcs nnmk
        bsr mkcode
        and #$3f,d0
        rts
nnmk:
    .endif
        move cweb,d0
        and #$1f,d0
        cmp #2,newlev
        bne pgx
        add #32,d0
        rts
    .endif
; the end of drawmsg: with "superzapper recharge", while the next web comes closer, its number and name
msgname:jsr gpuwait
    .if BIGMENU
        tst newlev
        bne mnm2
        tst t2k                    ; tempest 2000 and 2026 only
        beq pgx
mnm2:
    .else
        tst newlev
        beq pgx
    .endif
        cmp.l #wmes2,msg
        bne pgx
        tst msgtim1
        bmi pgx                    ; not while the message flies off
        move #62,d0
        jmp lvname
optrow0:move #4,d7                 ; up to five lines, the first at y 100, 30 apart
        move #100,d5
    .if BIGMENU
        bsr tight
    .else
        cmp.l #option1n,the_option
    .endif
        bne pgx
        move #96,d5                ; five lines: from 96, 26 apart
    .if BIGMENU
    .if MAKER
        bsr six
    .else
        cmp.l #option1n,the_option
    .endif
        bne pgx
        moveq #5,d7                ; six lines: from 94, 22 apart
        move #94,d5
    .endif
        rts
    .if BIGMENU
tight:  cmp.l #option1n,the_option ; eq for the screens with up to five lines
        beq tight2
        cmp.l #optram,the_option
tight2: rts
    .if MAKER
six:    cmp.l #option1n,the_option ; eq for the screens with up to six lines
        beq tight2
        cmp.l #optram,the_option
        rts
    .endif
    .endif
optstep:add #30,d5
    .if BIGMENU
        bsr tight
    .else
        cmp.l #option1n,the_option
    .endif
        bne ostep2
        sub #4,d5
    .if BIGMENU
    .if MAKER
        bsr six
    .else
        cmp.l #option1n,the_option
    .endif
        bne ostep2
        subq #4,d5
    .endif
ostep2: subq #1,d7                 ; back with mi after the last
        rts
    .if BIGMENU
selrow: cmp.l #option1n,the_option
        bne selro2
        movem.l d0-d7/a0-a6,-(a7)
        lea maphint,a0             ; under "press option for game options"
        lea cfont,a1
    .if HELP
        move #22,d0
    .else
        move #26,d0
    .endif
        jsr centext
    .if HELP
        lea helphint,a0
        lea cfont,a1
        move #32,d0
        jsr centext
        move #HASHX,d0             ; the small font has no #: four bars
        moveq #30,d1
        tst pal
        beq selha
        add #HASHPAL,d1
selha:  move #$88ff,d4
        addq #2,d0
        moveq #1,d2
        moveq #7,d3
        bsr mapbar
        addq #3,d0
        bsr mapbar
        subq #5,d0
        addq #2,d1
        moveq #7,d2
        moveq #1,d3
        bsr mapbar
        addq #2,d1
        bsr mapbar
    .endif
        movem.l (a7)+,d0-d7/a0-a6
selro3: mulu #22,d7
        add #99,d7
        rts
maphint:dc.b "PRESS pause FOR LEVEL MAP",0
    .if HELP
helphint:dc.b "PRESS keypad   FOR HELP",0
    .endif
        .even
selro2:
    .if MAKER
        bsr six
        beq selro3
    .endif
        bsr tight
    .else
selrow: cmp.l #option1n,the_option ; the pyramid beside the selected line
    .endif
        beq srow5
        mulu #30,d7
        add #105,d7
        rts
srow5:  mulu #26,d7
        add #101,d7
        rts
    .if NEWMUSIC
        .extern webtunes
        .globl  levsong
        .globl  getsong
; the tune (modnum) for this level in d0; changes a0 like the code it replaces
levsong:tst newlev
        bne lsnew
        move cwave,d0              ; the original way: one tune for 16 levels
    .if FEEDBACK
; From level 65 on the original began its four tunes again: four that were left out in 1994 instead.
; Tempest 2000 ends after level 99, so there they change every nine levels, and all are heard.
        tst t2k
        beq lsold
        cmp #64,d0
        bcs lsold
        ext.l d0
        sub #64,d0
        divu #9,d0
        bra lslate
lsold:  lsr #4,d0
        and #$07,d0
        subq #4,d0
        bpl lslate
        addq #4,d0
        bra lsorig
lslate: and #3,d0
        lea latesong,a0
        move.b 0(a0,d0.w),d0
        ext.w d0
        rts
lsorig:
    .else
        lsr #4,d0
        and #$07,d0
    .endif
        lea webtunes,a0
        move.b 0(a0,d0.w),d0
        rts
lsnew:
    .if BIGMENU
        bsr newnum
    .else
        move cweb,d0
        and #$3f,d0
    .endif
        lea levsongs,a0
        move.b 0(a0,d0.w),d0
        ext.w d0
        rts
; the address in a0 of tune d0/4: 0 to 6 the game's own, 8 on the new songs
getsong:lea modbase,a0
        cmp #32,d0
        bcs gsold
        lea newsongs-32,a0
gsold:  move.l 0(a0,d0.w),a0
        rts
modbase equ $8d6800                    ; as in yak.s
        .include "music2026.s"
    .endif
    .if BIGMENU
; *******************************************************************
; BIGMENU=1: "tempest 2026" as two games of 32 levels, a and b; on the game options screen "about" (three
; pages) and "level map" (also with pause on the game type screen): three cards of 32 levels, drawn by
; tools/cards2026.py. Fire starts the level at once, option goes back. A game started from the map is
; practice: it leaves the high scores, the Keys and the highest level reached as they were.
; *******************************************************************
        .extern attract
        .extern thang
        .extern optionscreen
        .extern opling
        .extern gooff
        .extern zoomto
        .extern rrts
        .extern demo_routine
        .extern routine
        .extern attime
        .extern optpress
        .extern selectable
        .extern pad_now
        .extern z
        .extern sysflags
        .extern keyplay
        .extern players
        .extern bulland
        .extern bullmax
        .extern entities
        .extern clrscreen
        .extern o2t1
        .extern o2t2
        .extern o2s1
        .extern o2s2
        .extern o2s3
        .globl  optram
        .globl  setopt2
        .globl  sopt2n
        .globl  nxtopt
        .globl  mapset
        .globl  mapzoom
        .extern t2k_max
        .globl  optpau
    .if MAKER
OPTNEW  equ 5
    .else
OPTNEW  equ 4                  ; lines before "controller type"
    .endif
setopt2:tst mapreq                 ; pause was pressed: straight to the map
        beq so2go
    .if HELP
        move mapreq,d0
    .endif
        clr mapreq
        addq #4,a7
    .if HELP
        cmp #2,d0
        beq helpscr
    .endif
        bra levmap
so2go:  lea opt2tab,a0
        lea optram,a1
        moveq #8,d0
so2cp:  move.l (a0)+,(a1)+
        dbra d0,so2cp
        move.l #optram,the_option
        move #OPTNEW-1,selectable
    .if SPINNER
        bset.b #6,sysflags         ; as if pause had been pressed on both controllers here
        bra sopt2n
    .else
        rts
    .endif
    .if FEEDBACK
opt2tab:dc.l o2t1,o2t2,o2s1,o2sbut,o2s2,o2sab,o2smap,o2smak,0 ; o2s2, "control setup", is the spinner's now
o2sbut: dc.b "button setup",0
    .else
opt2tab:dc.l o2t1,o2t2,o2s1,o2s2,o2sab
    .endif
    .if MAKER
    .if FEEDBACK
    .else
        dc.l o2smap,o2smak,0,0
    .endif
o2smak: dc.b "level maker",0
        .even
    .else
        dc.l o2smap,0,0,0
    .endif
    .if HELP
o2sab:  dc.b "help",0
    .else
o2sab:  dc.b "about",0
    .endif
    .if SPINNER
o2sspin:dc.b "spinner setup",0
    .endif
o2smap: dc.b "level map",0
        .even
    .if FEEDBACK
sopt2n:                                ; its line is always there
    .else
    .if SPINNER
sopt2n: move.l #o2sspin,OPTNEW*4+optram+8
    .else
sopt2n: move.l #o2s3,OPTNEW*4+optram+8 ; rotary controllers are enabled: their line too
    .endif
    .endif
        move #OPTNEW,selectable
        rts
; on the game type screen, every field: ne if option or pause is pressed
optpau:
    .if HELP
        cmp.l #option1n,the_option ; the other menus have neither the map nor the help key
        bne oppau2
        btst.b #0,pad_now+3        ; keypad #
        beq oppau1
        btst.b #0,pad_now+1        ; with *: the reset
        bne oppau1
        move #2,mapreq
        rts
oppau1:
    .endif
        btst.b #4,pad_now
        beq oppau2
        move #1,mapreq
        rts                        ; ne from the move
oppau2: btst.b #1,pad_now+2
        rts
; line d0 (2 on) of the options was chosen; not back to the caller for about and the map
nxtopt:
    .if FEEDBACK
        subq #1,d0                 ; the new order: 2 control setup, 3 help, 4 map, 5 level maker
        cmp #1,d0
        beq pgx
    .endif
        cmp #OPTNEW,d0
        beq pgx
        addq #4,a7
        cmp #3,d0
        beq levmap
    .if MAKER
        cmp #4,d0
        beq maker
    .endif
; the about pages
    .if HELP
; *******************************************************************
; HELP=1: the help pages, drawn and packed by tools/help2026.py into the second half of the cartridge.
; Page 0 is the contents. Left and right turn the pages, fire opens the marked one or turns on,
; option goes back to the contents and from there to the game type screen.
; *******************************************************************
helpscr:lea hdrow,a0               ; the unpacker runs from RAM, three times as fast
        lea HLPRAM,a1
        moveq #(hdret-hdrow)/4,d0
hscopy: move.l (a0)+,(a1)+
        dbra d0,hscopy
        clr helppg
        clr helpsel
    .if FEEDBACK
        clr helpset
        clr mussel
        clr muson
    .endif
        move #16,maprep
        clr.l rot_cum
hsloop: move #3,picclr
        move.l #helpdraw,demo_routine
        move.l #helpnav,routine
        jsr attract
        tst z
        bne scrout
        tst optpress
        bne hsopt
        tst helppg                 ; fire
    .if FEEDBACK
        beq hsopen
        cmp #MUSPG,helppg          ; the music page: play the marked song
        bne hsnext
        lea mustab,a0
        move mussel,d0
        move.b 0(a0,d0.w),d0
        ext.w d0
        bsr mustart
        move #1,muson
        bra hsloop
hsopen:
    .else
        bne hsnext
    .endif
        move helpsel,helppg
hsnext: addq #1,helppg
        cmp #NHELP,helppg
        blt hsloop
        clr helppg
        bra hsloop
hsopt:  tst helppg
        beq scrout
        clr helppg
        move #3,picclr
hsrel:  jsr thang                  ; until option is up again
        tst z
        bne scrout
        btst.b #1,pad_now+2
        bne hsrel
        bra hsloop
helpnav:bsr aboutnav               ; every field
        bsr navkeys
        bne hnkey
        clr maprep
        rts
hnkey:  tst maprep
        beq hnfst
        subq #1,maprep
        bne pgx
        move #9,maprep             ; repeats while held
        bra hngo
hnfst:  move #24,maprep
hngo:   move helppg,d1
        btst #7,d0
        beq hn1
        addq #1,d1                 ; right
    .if FEEDBACK
        bsr hlpcnt
        cmp d0,d1
    .else
        cmp #NHELP,d1
    .endif
        blt hnset
        moveq #0,d1
        bra hnset
hn1:    btst #6,d0
        beq hn2
        subq #1,d1                 ; left
        bpl hnset
    .if FEEDBACK
        bsr hlpcnt
        move d0,d1
        subq #1,d1
    .else
        moveq #NHELP-1,d1
    .endif
hnset:  move d1,helppg
        move #3,picclr
        rts
hn2:
    .if FEEDBACK
        tst helpset                ; no marker in the help of a game
        bne pgx
        cmp #MUSPG,d1
        bne hn2c
        move mussel,d1             ; the marker of the music page
        btst #5,d0
        beq hnmus1
        addq #1,d1
        cmp #NMUS,d1
        blt hnmus2
        moveq #0,d1
        bra hnmus2
hnmus1: subq #1,d1
        bpl hnmus2
        moveq #NMUS-1,d1
hnmus2: move d1,mussel
        rts
; start song d0 as domod does it; domod itself starts none in the menus, they count as demo mode
        .extern lastmod
        .extern modtimer
FADEDN  equ $407c                      ; FADEDOWN in yak.s, part of the sound code
mustart:cmp lastmod,d0
        beq pgx
        move d0,lastmod
        neg d0
        move d0,-(a7)
        jsr FADEDN
        move #50,modtimer
        move (a7)+,modnum
        rts
; pages in this set in d0
hlpcnt: move.l a0,-(a7)
        move helpset,d0
        lsl #2,d0
        lea helpsets,a0
        move 2(a0,d0.w),d0
        move.l (a7)+,a0
        rts
hn2c:
    .endif
        tst d1                     ; up and down: the marker of the contents
        bne pgx
        move helpsel,d1
        btst #5,d0
        beq hn3
        addq #1,d1
        cmp #NHELP-1,d1
        blt hnsel
        moveq #0,d1
        bra hnsel
hn3:    subq #1,d1
        bpl hnsel
        moveq #NHELP-2,d1
hnsel:  move d1,helpsel
        rts
; Once for each picture. A page is unpacked into each of the two screens (and once more), then it stays.
; It starts with its 16 colors; then bytes: color * 16 + pixels - 1, or color * 16 + 15 and pixels - 16.
helpdraw:
        bsr picwipe
        beq hdmark
        jsr WaitBlit
        bsr mapy
        mulu #768,d5
        move.l gpu_screen,a2
        lea 48(a2),a2
        add.l d5,a2
    .if FEEDBACK
; A page is three parts, each packed for itself: title and page number, text, and what the keys do. So a page
; can be in the help of several games. All have the same colors.
        lea helppal,a0
        lea HLPRAM+$100,a1
        moveq #7,d0
hdpal:  move.l (a0)+,(a1)+
        dbra d0,hdpal
        lea helpsets,a0
        move helpset,d0
        lsl #2,d0
        move 0(a0,d0.w),d0         ; the first page of this set
        add helppg,d0
        mulu #12,d0
        lea helptab,a4
        add.l d0,a4
        move.l (a4)+,a0
        lea HLPRAM+$100,a1
        move #HLPR1-1,d3
        jsr HLPRAM
        move.l (a4)+,a0
        move #HLPR2-1,d3
        jsr HLPRAM
        move.l (a4)+,a0
        move #HLPR3-1,d3
        jsr HLPRAM
hdmark: tst helpset
        bne pgx
        cmp #MUSPG,helppg
        bne hdmar2
        bsr mapy                   ; the music page: a block beside the marked song
        move #MUSX+24,d0
        move #MUSY,d1
        add d5,d1
        moveq #6,d2
        move #NMUS*MUSH,d3
        moveq #0,d4
        bsr mapbar
        move mussel,d3
        mulu #MUSH,d3
        add d3,d1
        addq #2,d1
        moveq #6,d3
        move #$f0ff,d4
        bra mapbar
hdmar2:
    .else
        lea helptab,a0
        move helppg,d0
        lsl #2,d0
        move.l 0(a0,d0.w),a0
        lea HLPRAM+$100,a1         ; the colors
        moveq #7,d0
hdpal:  move.l (a0)+,(a1)+
        dbra d0,hdpal
        lea HLPRAM+$100,a1
        move #223,d3
        jsr HLPRAM
hdmark:
    .endif
        tst helppg                 ; the contents: a block beside the marked line
        bne pgx
        bsr mapy
        move #HLPX+24,d0
        move #HLPY,d1
        add d5,d1
        moveq #6,d2
        move #NHELP-1*HLPH,d3      ; rmac works from left to right
        moveq #0,d4
        bsr mapbar
        move helpsel,d3
        mulu #HLPH,d3
        add d3,d1
        addq #2,d1
        moveq #7,d3
        move #$f0ff,d4
        bra mapbar
    .if FEEDBACK
; *******************************************************************
; The help of the game being played: C on the pause screen. Left and right turn the pages; C, B, A, option or
; pause go back to the pause screen. phelp: 1 C still down, 2 reading, 3 a button is down, 4 leave.
; *******************************************************************
        .extern text2_setup
        .extern pausing
        .extern pframes
        .extern db
        .extern modnum
        .extern screen_ready
        .extern sync
        .globl  phdraw
        .globl  pauhk
PHKEYS  equ $32002200                  ; A, B, C, option, pause
phkeys: move.l pad_now,d0
        or.l pad_now+4,d0
        and.l #PHKEYS,d0
        rts
pauhk:  add #1,pframes             ; what the jsr replaced
        move.l pad_now,d0
        or.l pad_now+4,d0
        and.l #$2000,d0            ; C
        beq pgx
        move #1,phelp
        move #16,maprep
        clr.l rot_cum
        move.l #phnav,routine
        addq.l #4,a7               ; nothing else of the pause screen this time
        rts
phnav:  bsr phkeys                 ; every field
        beq phup
        cmp #2,phelp
        bne pgx
        move #3,phelp
        rts
phup:   cmp #1,phelp               ; no button is down
        bne phup2
        move #2,phelp
phup2:  cmp #3,phelp
        bne phturn
        move #4,phelp
        move.l #pausing,routine
        rts
phturn: cmp #2,phelp
        bne pgx
        bsr navkeys
        bne hnkey
        clr maprep
        rts
; in place of text2_setup at the start of the pause screen's drawing
phdraw: tst phelp
        bne phgo
        jmp text2_setup
phgo:   addq.l #4,a7               ; back to the main loop from here
        move #5,d0                 ; which help: duel
        tst h2h
        bne phset
        moveq #4,d0                ; 2026, also from the level maker
        tst newlev
        bne phset
        moveq #3,d0                ; 2000
        tst t2k
        bne phset
        moveq #2,d0                ; plus
        cmp #1,gamesel
        beq phset
        moveq #1,d0                ; traditional
phset:  move d0,helpset
        clr helppg
        move beasties+76,-(a7)     ; the score's layer; meterbg hides the level number with it
        move #-1,beasties+76
        lea hdrow,a0
        lea HLPRAM,a1
        moveq #(hdret-hdrow)/4,d0
phcopy: move.l (a0)+,(a1)+
        dbra d0,phcopy
        move #3,picclr
phloop: bsr helpdraw
        move #1,screen_ready
        jsr db                     ; shown, and the other screen to draw on
        tst z                      ; reset
        bne phend
        cmp #4,phelp
        bne phloop
phend:  move (a7)+,beasties+76
        move #1,sync               ; the main loop waits for the next field again: without this it draws on the shown screen
        clr phelp
        clr helpset
        rts
    .endif
HLPRAM  equ $AD000                 ; free, behind the level maker's
hdrow:  lea 640(a2),a3             ; only branches inside this block: it is copied to HLPRAM
hdtok:  moveq #0,d0
        move.b (a0)+,d0
        moveq #0,d1
        move.b d0,d1
        and #15,d0
        lsr #4,d1
        cmp #15,d0
        bne.s hdrun
        move.b (a0)+,d0
        add #15,d0
hdrun:  add d1,d1
        bne.s hdcol
        add d0,d0                  ; color 0: black is there already
        lea 2(a2,d0.w),a2
        cmp.l a3,a2
        bcs.s hdtok
        bra.s hdnext
hdcol:  move 0(a1,d1.w),d1
hdpix:  move d1,(a2)+
        dbra d0,hdpix
        cmp.l a3,a2
        bcs.s hdtok
hdnext: lea 128(a2),a2
        dbra d3,hdrow
hdret:  rts
        nop
    .else
        move.l #picabout,aboutpic
        bsr aboutscr
        tst z
        bne scrout
        tst optpress
        bne scrout
        move.l #piccredits,aboutpic
        bsr aboutscr
        tst z
        bne scrout
        tst optpress
        bne scrout
        move.l #picmade,aboutpic   ; the tools and the people behind them
        bsr aboutscr
    .endif
scrout:
    .if FEEDBACK
        tst muson                  ; back to the title song
        beq scrou0
        clr muson
        moveq #1,d0
        bsr mustart
scrou0:
    .endif
        jsr thang                  ; wait until option is up again: the next screen looks at it too
        tst z
        bne scrou2
        btst.b #1,pad_now+2
        bne scrout
scrou2: jmp optionscreen
    .if HELP=0
aboutscr:
        move #3,picclr
        move.l #aboutdraw,demo_routine
        move.l #aboutnav,routine
        jmp attract
aboutdraw:
        move.l aboutpic,a0
    .endif
; A picture of 320x224 from a0 on the screen being drawn. In strips of 8 lines and by whole phrases:
; one large blit keeps the 68000 off the bus so long that it renews the object list too late.
bigpic: move.l a0,-(a7)
    .if HELP
        bsr picwipe
        bra bpnc
picwipe:tst picclr
        beq pgx
        subq #1,picclr
        moveq #0,d1
pwclr:  move.l gpu_screen,a0
        moveq #0,d0
        move #384,d2
        moveq #8,d3
        moveq #0,d4
        jsr BlitBlock
        addq #8,d1
        cmp #280,d1
        blt pwclr
        moveq #1,d0                ; ne: there is a picture to draw
        rts
    .else
        tst picclr                 ; first the whole screen, once for each buffer and one more
        beq bpnc
        subq #1,picclr
        moveq #0,d1
bpclr:  move.l gpu_screen,a0
        moveq #0,d0
        move #384,d2
        moveq #8,d3
        moveq #0,d4
        jsr BlitBlock
        addq #8,d1
        cmp #280,d1
        blt bpclr
    .endif
bpnc:   move.l (a7)+,a0
        bsr mapy
        moveq #0,d0                ; line in the picture
bpstrip:jsr WaitBlit
        move.l #PITCH1|PIXEL16|WID320|XADDPHR,A1_FLAGS
        move.l #PITCH1|PIXEL16|WID384|XADDPHR,A2_FLAGS
        move.l a0,A1_BASE
        move.l gpu_screen,A2_BASE
        move.l d0,d1
        swap d1
        clr d1
        move.l d1,A1_PIXEL
        clr.l A1_FPIXEL
        moveq #0,d1
        move d0,d1
        add d5,d1
        swap d1
        move #24,d1                ; the middle of the visible area
        move.l d1,A2_PIXEL
        move.l #$1fec0,A1_STEP     ; one line down, 320 back
        move.l #$1fec0,A2_STEP
        move.l #$80140,d1          ; 8 lines of 320
    .if HELP
        cmp #MAPROWS-4,d0          ; the last strip of a card has 4
        bne bpfull
        move.l #$40140,d1
bpfull:
    .endif
        move.l d1,B_COUNT
        move.l #SRCEN|UPDA1|UPDA2|DSTA2|LFU_A|LFU_AN,B_CMD
        addq #8,d0
    .if HELP
        cmp #MAPROWS,d0
    .else
        cmp #224,d0
    .endif
        blt bpstrip
        jmp WaitBlit
mapy:   move #MAPY,d5
        tst pal
        beq pgx
        add #20,d5
        rts
MAPY    equ 0
aboutnav:                          ; every field
        move #1000,attime          ; no demo while it is read
        btst.b #1,pad_now+2
        beq pgx
        move #1,optpress
        rts
    .if HELP+SPINNER
        .extern rot_cum
; joypad 1 in d0: right 7, left 6, down 5, up 4; eq when nothing is pressed. A spinner turns on the lines of
; left and right, which mean nothing one at a time: its left and right come from the steps it was turned.
navkeys:moveq #0,d0
        move.b pad_now+1,d0
        and #$f0,d0
        btst.b #3,sysflags
        beq nkend
        and #$30,d0
        cmp.l #NAVSTEP,rot_cum
        bge nkright
        cmp.l #-NAVSTEP,rot_cum
        bgt nkend
        clr.l rot_cum
        bset #6,d0
nkend:  tst d0
        rts
nkright:clr.l rot_cum
        bset #7,d0
        bra nkend                  ; bset has set the flags for the bit as it was
HASHX   equ 208                        ; the help key's # in the hint line
HASHPAL equ 0
NAVSTEP equ $c000                  ; about three steps
    .endif
    .if HELP=0
HLPRAM  equ $AD000
    .endif
levmap: move #1,mapon
        move #-1,mapcard           ; no card in RAM yet
        lea mapun,a0               ; the unpacker runs from RAM
        lea HLPRAM,a1
        moveq #(mapune-mapun)/4,d0
lmcopy: move.l (a0)+,(a1)+
        dbra d0,lmcopy
        clr optpress
        move #3,picclr
        move #16,maprep
        move.l #mapdraw,demo_routine
        move.l #mapnav,routine
        jsr attract
        clr mapon
        tst z
        bne scrout
        tst optpress
        bne scrout
        moveq #0,d0                ; a level was chosen: what the game type screen does for one player
        move mapsel,d0
        bsr mapgame
        move d0,mapjump
        move #1,mapgam
        move.l t2k_max,mapkeep     ; and t2k_high
        move #2,selected
        move #1,players
        move #$1c,bulland
        move #7,bullmax
        move #1,entities
        move #-1,keyplay
        jmp opling
; cell d0 (0 to 95): newlev, and the level number (1 to 32) in d0
mapgame:clr newlev
        addq #1,d0
        cmp #32,d0
        ble pgx
        sub #32,d0
        move #1,newlev
        cmp #32,d0
        ble pgx
        sub #32,d0
        move #2,newlev
        rts
mapdraw:moveq #0,d0
        move mapsel,d0
        lsr #5,d0
        cmp mapcard,d0
        beq mdhave
        move d0,mapcard
        lsl #2,d0
        lea mappics,a0
        move.l 0(a0,d0.w),a0
        lea MAPBUF,a1
        jsr HLPRAM
mdhave: lea MAPBUF,a0
        bsr bigpic
        bsr mapy                   ; the lines below the card, for the name and the keys
        move #24,d0
        move d5,d1
        add #MAPROWS,d1
        move #320,d2
        move #224-MAPROWS,d3
        moveq #0,d4
        bsr mapbar
        move mapsel,d6             ; the frame around the selected level, its color changes
        move d6,d0
        and #7,d0
        mulu #38,d0
        add #32,d0
        move d6,d1
        lsr #3,d1
        and #3,d1
        mulu #47,d1
        add #16,d1
        bsr mapy
        add d5,d1
        move frames,d4
        lsl #8,d4
        lsl #2,d4
        or #$ff,d4
        move #38,d2
        moveq #2,d3
        bsr mapbar                 ; top
        add #45,d1
        bsr mapbar                 ; bottom
        sub #45,d1
        moveq #2,d2
        move #47,d3
        bsr mapbar                 ; left
        add #36,d0
        bsr mapbar                 ; right
        move d6,d0
        bsr mapgame
        subq #1,d0
        move d0,cwave
        move d0,cweb
        bsr mapy
        move d5,d0
        add #208,d0
        jsr lvname                 ; "LEVEL nn  name"
        bsr mapy
        move d5,d0
        add #217,d0
        lea mapkeys,a0
        lea cfont,a1
        jmp centext
mapkeys:dc.b "FIRE practice  OPTION back",0
        .even
mapbar: movem.l d0-d6,-(a7)
        move.l gpu_screen,a0
        jsr BlitBlock
        movem.l (a7)+,d0-d6
        rts
mappics:dc.l piccard1,piccard2,piccard3
; A card is packed (tools/lz16.py): words literals * 256 + match, the literals, how far back the match is in bytes.
MAPROWS equ 204
MAPBUF  equ $E0000                 ; to $FFE00, behind the game's code; nothing else is there
MAPEND  equ $FFE00
mapun:  move (a0)+,d0              ; only branches inside this block: it is copied to HLPRAM
        moveq #0,d1
        move.b d0,d1
        lsr #8,d0
        beq.s munom
        subq #1,d0
mulit:  move (a0)+,(a1)+
        dbra d0,mulit
munom:  tst d1
        beq.s munext
        moveq #0,d2
        move (a0)+,d2
        move.l a1,a2
        sub.l d2,a2
        subq #1,d1
mumat:  move (a2)+,(a1)+
        dbra d1,mumat
munext: cmp.l #MAPEND,a1
        bcs.s mapun
        rts
mapune: nop
        nop
mapnav: bsr aboutnav
    .if SPINNER
        bsr navkeys
    .else
        moveq #0,d0
        move.b pad_now+1,d0
        and #$f0,d0
    .endif
        bne mnkey
        clr maprep                 ; nothing pressed: the next press counts at once
        rts
mnkey:  tst maprep
        beq mnfst
        subq #1,maprep
        bne pgx
        move #6,maprep             ; repeats while held
        bra mngo
mnfst:  move #18,maprep
mngo:   move mapsel,d1
        move d1,d2
        and #7,d2
        btst #7,d0
        beq mn1
        addq #1,d1                 ; right, from the last column on to the next card
        cmp #7,d2
        bne mnset
        add #24,d1
        cmp #96,d1
        blt mnset
        sub #96,d1
        bra mnset
mn1:    btst #6,d0
        beq mn2
        subq #1,d1                 ; left
        tst d2
        bne mnset
        sub #24,d1
        bpl mnset
        add #96,d1
        bra mnset
mn2:    move d1,d2
        and #$18,d2
        btst #5,d0
        beq mn3
        addq #8,d1                 ; down, round within the card
        cmp #$18,d2
        bne mnset
        sub #32,d1
        bra mnset
mn3:    subq #8,d1                 ; up
        tst d2
        bne mnset
        add #32,d1
mnset:  move d1,mapsel
        rts
; the level select screen: the level it starts on is d0, or the one from the map
mapset: tst mapjump
        beq msdef
        move mapjump,d0
        subq #1,d0
msdef:  move d0,cwave
        move d0,cweb
        rts
mapzoom:move.l #zoomto,routine
        tst mapjump
        beq pgx
        clr mapjump
        move.l #gooff,routine      ; as if fire was pressed there
        rts
        .include "cards2026.s"
    .if HELP
        .include "help2026.s"
    .endif
    .if MAKER
        .include "maker.s"
    .endif
    .endif
    .if BIGMENU
option1n: dc.l o1t1,o1t2,o1s1,o1s2,o1s3n,o1s5n,o1s6n,o1s4,0
o1s6n:  dc.b "tempest 2026 b",0
o1s5n:  dc.b "tempest 2026 a",0
    .else
option1n: dc.l o1t1,o1t2,o1s1,o1s2,o1s3n,o1s5n,o1s4,0
o1s5n:  dc.b "tempest 2026",0
    .endif
o1s3n:  dc.b "tempest 2000",0
        .even
    .endif
        .phrase                    ; whole 8-byte phrases, as the linker counts them

.bss
    .if METER
lastfr: ds.w 1
lvloff: ds.w 1                     ; keypad * turned the level number off
metercol: ds.w 1
    .endif
    .if SFXLIM
lasttink: ds.w 1
    .endif
    .if TINKKEY
tinkflag: ds.w 1
tinkshow: ds.w 1                   ; frames left to show the state on the pause screen
pausemsg: ds.l 1                   ; and which message
    .endif
    .if PLAYTIME
playtime: ds.l 1                   ; fields played in this game, without pauses
timebuf: ds.b 28
    .endif
    .if METER
    .if NEWWEBS
lvltxt: ds.b 40
    .else
lvltxt: ds.b 12
    .endif
lvdrawn: ds.w 1                    ; the level number is on screen3
    .endif
    .if NEWWEBS
newlev: ds.w 1                     ; 1: tempest 2026 (a), the new webs; 2: tempest 2026 b
    .endif
    .if OVLCACHE
        .long
ovlmagic: ds.l 1
ovlhave: ds.b 12                   ; one flag per module: copied to DRAM
    .endif
    .if BIGMENU
        .long
optram: ds.l 9                     ; the lines of the options screen
aboutpic: ds.l 1
mapsel: ds.w 1                     ; selected cell on the map: 32 for each card
mapjump: ds.w 1                    ; level to start, 0: none
maprep: ds.w 1
picclr: ds.w 1
mapon:  ds.w 1
mapcard: ds.w 1                    ; the card in MAPBUF, -1: none
mapreq: ds.w 1                     ; pause on the game type screen
mapgam: ds.w 1                     ; this game was started from the map
    .if HELP
helppg: ds.w 1
    .if FEEDBACK
helpset: ds.w 1                    ; 0 the general help, 1 to 5 that of a game
phelp:  ds.w 1                     ; the help over the pause screen
gamesel: ds.w 1                    ; the line chosen on the game type screen
mussel: ds.w 1                     ; marked song of the music page
muson:  ds.w 1                     ; one was played
    .endif
helpsel: ds.w 1                    ; marked line of the contents
    .endif
mapkeep: ds.l 1                    ; t2k_max and t2k_high before it
    .endif
