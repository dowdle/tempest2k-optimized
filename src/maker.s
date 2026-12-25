; *******************************************************************
; MAKER=1: the level maker, and the camera "tempest 3026". Included by extras.s.
;
; The level maker makes a web from a number, 1 to 65535: the same number is always the same web.
; It is levelmaker/jag.py (optimized/tools/jag.py) line by line, and must stay so: people exchange the
; numbers. Webs 112-115 are the four kept ones, 116 is the one on the screen of the level maker.
; *******************************************************************
        .globl  mkboot
        .globl  camupd
        .globl  camweb
        .globl  camobj
        .globl  camsol
        .globl  cambolt
        .globl  setopt3
        .globl  dcc3n
        .globl  optcam
        .extern extrude
        .extern vadd
        .extern vertex_ptr
        .extern connect_ptr
        .extern web_otab
        .extern web_ptab
        .extern web_max
        .extern web_firstseg
        .extern web_x
        .extern web_z
        .extern connect
        .extern eeread
        .extern eewrite
        .extern eepromsave
        .extern fade
        .extern clvp
        .extern initobjects
        .extern setweb
        .extern circa
        .extern gamefx
        .extern fx
        .extern warp_add
        .extern warp_count
        .extern vp_sfs
        .extern vp_x
        .extern vp_y
        .extern tblock
        .extern _web
        .extern _claw
        .extern draw_objects
        .extern e_attract
        .extern selbutt
        .extern h2h
        .extern auto
        .extern draw
        .extern draw_vxc
        .extern draw_z
        .extern dsclaw2
        .extern nutargg
        .extern changex
        .extern draw_fw
        .extern moveclaw
        .extern rotate_web
        .extern bovine
        .extern voe
        .extern o3t1
        .extern o3t2
        .extern o3s10
        .extern o3s20
        .extern o3s3
        .extern afont
        .extern sf_on
        .extern webs26
        .extern webcol
        .extern l_solidweb
        .extern l_soltarg
        .extern blanka
        .extern tunrun
        .extern m7run
        .extern vicrun
        .extern misstit
        .globl  mkclear
; variables: RAM the game never uses, cleared at power-on by ramboot
mkraw   equ $AC000
mkp     equ $AC320
mkv     equ $AC370
mkq     equ $AC3C0
mkh     equ $AC460
mkds    equ $AC490
mkx     equ $AC4C0
mkval   equ $AC4C4
mkhave  equ $AC4C8
mkkept  equ $AC4D4
mkline  equ $AC4DC
camtmp  equ $AC50C
camang  equ $AC54C
camrot  equ $AC54E
optcam  equ $AC554
mkkind  equ $AC570
mkone   equ $AC572
mkhn    equ $AC574
mkbend  equ $AC576
mkcl    equ $AC578
mknp    equ $AC57A
mkn     equ $AC57C
mkw     equ $AC57E
mkhh    equ $AC580
mkcx    equ $AC582
mkcy    equ $AC584
mkmy    equ $AC586
mkbends equ $AC588
mkstr   equ $AC58A
mkshp   equ $AC58C
mkthin  equ $AC58E
mkedge  equ $AC590
mkpos   equ $AC592
mkneg   equ $AC594
mkar    equ $AC596
mknum   equ $AC598
mktries equ $AC59A
mkcur   equ $AC59C
mkwant  equ $AC59E
mktried equ $AC5A0
mktyped equ $AC5A2
mkplace equ $AC5A4
mkmsg   equ $AC5A6
mkact   equ $AC5A8
mkheld  equ $AC5AA
mktick  equ $AC5AC
mkseed  equ $AC5AE
mkback  equ $AC5B0
mkret   equ $AC5B2
camsm   equ $AC5B4                 ; the camera's averaging: a line of camws
camkey  equ $AC5B6
keywait equ $AC5B8                 ; keypad * and # held since both were up: 1 #, 2 *, 3 both (tinkkey)
camknow equ $AC5BA                 ; not 0: camtab has angles
camptab equ $AC5BC                 ; the web they are for (web_ptab)
camtab  equ $AC5C0                 ; the averaged angle of each lane, 1: not known yet
CAMTABN equ 64
        .extern connect
        .extern web_max
CAMLAG  equ $1000                  ; 256 is one of the 256 steps of a turn
CAMRAM  equ $AC800                 ; the camera's code for each object
WEBS    equ $A8000                 ; as in yak.s
MKZ     equ 128                    ; a little farther than webz (110), to leave room for the text
IN_BUF  equ $F03F60                ; as in_buf in yak.s
RAWLEN  equ 160                    ; bytes for one web's data
MKFIRST equ 112                    ; its first slot
EEKEPT  equ 58                     ; the four free words of the EEPROM
MKLIMIT equ 1500                   ; tries for one number

; ------------------------------------------------------------------- the generator
; the next random number below d0
mkrnd:  movem.l d1-d2,-(a7)
        move.l mkx,d1
        move d1,d2
        mulu #36969,d2
        clr d1
        swap d1
        add.l d1,d2
        move.l d2,mkx
        mulu d2,d0
        clr d0
        swap d0
        movem.l (a7)+,d1-d2
        rts
; mkds: d4 directions from d1 on; d2 = bend, d3 = highest direction (0: any)
mksteps:lea mkds,a0
        move d1,(a0)+
        moveq #0,d5                ; run
        moveq #0,d6                ; turn
mks1:   subq #1,d4
        beq pgx
        tst d5
        bne mks5
        tst d6
        beq mks2
        moveq #3,d0
        bsr mkrnd
        tst d0
        bne mks4
mks2:   moveq #2,d0
        bsr mkrnd
        move d0,d5
        addq #1,d5
        move d2,d0
        bsr mkrnd
        move d0,d6
        addq #1,d6
        moveq #3,d0
        bsr mkrnd
        tst d0
        bne mks5
        neg d6
        bra mks5
mks4:   moveq #4,d0
        bsr mkrnd
        move d0,d5
        addq #1,d5
        moveq #0,d6
mks5:   add d6,d1
        subq #1,d5
        tst d3
        beq mks7
        tst d1
        bpl mks6
        moveq #0,d1
mks6:   cmp d3,d1
        ble mks7
        move d3,d1
mks7:   move d1,(a0)+
        bra mks1
; one try: the points in mkp, how many in mknp, mkcl; ne if it is nothing
mktry:  cmp #1,mkkind
        bgt mkt2
        moveq #2,d0                ; a mirrored web
        bsr mkrnd
        move d0,mkone
        moveq #5,d0
        bsr mkrnd
        move d0,d4
        addq #4,d4
        move d4,mkhn
        moveq #0,d3
        moveq #8,d0
        tst mkkind
        beq mkt1
        moveq #9,d3
        moveq #7,d0
mkt1:   bsr mkrnd
        move d0,d1
        tst mkkind
        beq mkt1b
        addq #1,d1
mkt1b:  move mkbend,d2
        bsr mksteps
        lea mkds,a0
        lea mkh,a1
        lea mkst,a2
        move mkone,d1              ; x
        moveq #0,d2                ; y
        move d1,(a1)+
        move d2,(a1)+
        move mkhn,d4
mkt3:   move (a0)+,d0
        and #15,d0
        lsl #2,d0
        add 0(a2,d0.w),d1
        add 2(a2,d0.w),d2
        move d1,(a1)+
        move d2,(a1)+
        subq #1,d4
        beq mkt4
        cmp #1,d1
        blt mkno
        bra mkt3
mkt4:   tst mkkind
        bne mktop
        cmp #1,d1                  ; a ring: it must end at the middle
        bhi mkno
        lea mkp,a0                 ; the right half, then its mirror image upwards
        lea mkh,a2
        move mkhn,d4
mkt5:   move.l (a2)+,(a0)+
        dbra d4,mkt5
        move mkhn,d4               ; the last point is a1-4
        subq.l #4,a1
        tst (a1)
        bne mkt6
        subq.l #4,a1
        subq #1,d4
mkt6:   tst mkone
        bne mkt7
        subq #1,d4
mkt7:   bsr mkmirr
        move #1,mkcl
        bra mkcnt
mktop:  cmp #1,d1                  ; an open one: the mirror image from the end down, then the half
        blt mkno
        lea mkp,a0
        subq.l #4,a1
        move mkhn,d4
        tst mkone
        bne mkt8
        subq #1,d4
mkt8:   bsr mkmirr
        lea mkh,a2
        move mkhn,d4
mkt9:   move.l (a2)+,(a0)+
        dbra d4,mkt9
        clr mkcl
mkcnt:  move.l a0,d0
        sub.l #mkp,d0
        lsr #2,d0
        move d0,mknp
        moveq #0,d0
        rts
mkmirr: move (a1),d0               ; d4+1 points from a1 down
        neg d0
        move d0,(a0)+
        move 2(a1),(a0)+
        subq.l #4,a1
        dbra d4,mkmirr
        rts
mkno:   moveq #1,d0
        rts
mkt2:   cmp #4,mkkind
        beq mkt20
        moveq #0,d3                ; a pattern turned two or four times
        cmp #2,mkkind
        bne mkt11
        moveq #3,d0
        bsr mkrnd
        move d0,d4
        addq #2,d4
        bra mkt12
mkt11:  moveq #5,d0
        bsr mkrnd
        move d0,d4
        addq #4,d4
mkt12:  move d4,mkhn
        moveq #16,d0
        bsr mkrnd
        move d0,d1
        moveq #5,d2
        bsr mksteps
        moveq #3,d5                ; the other turns
        moveq #4,d6
        cmp #2,mkkind
        beq mkt13
        moveq #1,d5
        moveq #8,d6
mkt13:  move d5,d0
        mulu mkhn,d0
        subq #1,d0
        move mkhn,d1               ; each as the one before, turned
        add d1,d1
        neg d1
mkt14:  move 0(a0,d1.w),d2
        add d6,d2
        move d2,(a0)+
        dbra d0,mkt14
        move #1,mkcl
        bra mkt21
mkt20:  moveq #9,d0                ; a free open one
        bsr mkrnd
        move d0,d4
        add #9,d4
        moveq #7,d0
        bsr mkrnd
        move d0,d1
        addq #1,d1
        move mkbend,d2
        moveq #8,d3
        bsr mksteps
        clr mkcl
mkt21:  move.l a0,d4               ; walk along mkds
        sub.l #mkds,d4
        lsr #1,d4
        lea mkds,a1
        lea mkp,a0
        lea mkst,a2
        moveq #0,d1
        moveq #0,d2
        clr.l (a0)+
        subq #1,d4
mkt22:  move (a1)+,d0
        and #15,d0
        lsl #2,d0
        add 0(a2,d0.w),d1
        add 2(a2,d0.w),d2
        move d1,(a0)+
        move d2,(a0)+
        dbra d4,mkt22
        tst mkcl
        beq mkcnt
        subq.l #4,a0               ; a ring: without the first point again
        bra mkcnt
; is it any good? eq: yes
mkgood: move mknp,d7
        tst mkcl
        bne mkg1
        subq #1,d7
mkg1:   move d7,mkn                ; lanes
        cmp #8,d7
        blt mkno
        cmp #18,d7
        bgt mkno
        bsr mkbox
        move mkw,d0
        move mkhh,d1
        cmp #22,d0
        bgt mkno
        cmp #20,d1
        bgt mkno
        cmp #6,d0
        blt mkno
        tst mkcl
        beq mkg2
        cmp #6,d1
        blt mkno
        cmp #14,d7
        blt mkno
mkg2:   move d0,d2
        add d1,d2
        cmp #18,d2
        blt mkno
        cmp #12,d7
        bge mkg3
        cmp #16,d0
        blt mkno
mkg3:   lea mkp,a0                 ; the first point again at the end
        move mknp,d0
        lsl #2,d0
        move.l (a0),0(a0,d0.w)
        lea mkv,a1                 ; the lanes as steps, and the first again at the end
        move d7,d0
        subq #1,d0
mkg4:   move 4(a0),d1
        sub (a0)+,d1
        move d1,(a1)+
        move 4(a0),d1
        sub (a0)+,d1
        move d1,(a1)+
        dbra d0,mkg4
        move.l mkv,(a1)
; corners
        lea mkv,a0
        moveq #0,d3                ; straight on
        moveq #0,d4                ; sharp
        moveq #0,d5                ; bends that change side
        moveq #0,d6                ; the side of the last one
        clr mkbends
        move d7,d2
        tst mkcl
        bne mkg5
        subq #1,d2
mkg5:   move (a0),d0
        muls 4(a0),d0
        move 2(a0),d1
        muls 6(a0),d1
        add d1,d0
        cmp #-2,d0
        blt mkno
        tst d0
        bgt mkg6
        addq #1,d4
mkg6:   move (a0),d0
        muls 6(a0),d0
        move 2(a0),d1
        muls 4(a0),d1
        sub d1,d0
        bne mkg7
        addq #1,d3
        bra mkg10
mkg7:   cmp #1,d2                  ; not over the end of a ring
        bne mkg8
        tst mkcl
        bne mkg10
mkg8:   addq #1,mkbends
        muls d0,d6
        tst.l d6
        bpl mkg9
        addq #1,d5
mkg9:   moveq #1,d6
        tst d0
        bpl mkg10
        moveq #-1,d6
mkg10:  addq.l #4,a0
        subq #1,d2
        bne mkg5
        cmp #3,mkbends
        blt mkno
        cmp #9,d5
        bgt mkno
        moveq #4,d0
        tst mkcl
        beq mkg11
        moveq #2,d0
mkg11:  cmp d0,d3
        blt mkno
        move d3,mkstr
        move d4,mkshp
; lanes seen edge-on from the middle of the screen
        move mkcx,d5
        move mkcy,d6
        tst mkcl
        bne mkg12
        cmp #9,mkhh
        bge mkg12
        sub #12,d6
mkg12:  clr mkthin
        clr mkedge
        clr mkpos
        clr mkneg
        sub.l a3,a3                ; the sum
        lea mkp,a0
        lea mkv,a1
        move d7,d4
        subq #1,d4
mkg13:  move (a0)+,d0
        add d0,d0
        sub d5,d0
        move (a0)+,d1
        add d1,d1
        sub d6,d1
        muls 2(a1),d0
        muls (a1),d1
        sub.l d1,d0                ; d
        add.l d0,a3
        tst.l d0
        beq mkg15
        bmi mkg14
        addq #1,mkpos
        bra mkg15
mkg14:  addq #1,mkneg
mkg15:  muls d0,d0
        lsl.l #2,d0                ; 4dd
        move (a1)+,d1
        muls d1,d1
        move (a1)+,d2
        muls d2,d2
        add.l d2,d1
        lsl.l #2,d1                ; q
        cmp.l d1,d0
        bge mkg16
        addq #1,mkedge
mkg16:  mulu #9,d1
        cmp.l d1,d0
        bge mkg17
        addq #1,mkthin
mkg17:  dbra d4,mkg13
        cmp #2,mkedge
        bgt mkno
        moveq #2,d0
        tst mkcl
        beq mkg18
        moveq #4,d0
mkg18:  cmp mkthin,d0
        blt mkno
        move mkneg,d0
        move.l a3,d1
        bpl mkg19
        move mkpos,d0
mkg19:  cmp #4,d0
        bgt mkno
; ends and middles of lanes that are not neighbours keep apart
        lea mkp,a0
        lea mkv,a1
        lea mkq,a2
        move d7,d4
        subq #1,d4
mkg20:  move (a0)+,d0
        add d0,d0
        move (a0)+,d1
        add d1,d1
        move d0,(a2)+
        move d1,(a2)+
        add (a1)+,d0
        add (a1)+,d1
        move d0,(a2)+
        move d1,(a2)+
        dbra d4,mkg20
        move d7,d5
        add d5,d5                  ; how many
        tst mkcl
        bne mkg21
        move (a0)+,d0
        add d0,d0
        move d0,(a2)+
        move (a0)+,d0
        add d0,d0
        move d0,(a2)+
        addq #1,d5
mkg21:  lea mkq+12,a0              ; point i = 3 on
        moveq #3,d6
mkg22:  lea mkq,a1
        move d6,d4
        subq #3,d4                 ; j from 0 to i-3
        tst mkcl
        beq mkg23
        move d6,d0                 ; a ring: not j < i+3-2n
        addq #3,d0
        sub d5,d0
        ble mkg23
        sub d0,d4
        lsl #2,d0
        add d0,a1
mkg23:  move (a0)+,d2
        move (a0)+,d3
mkg24:  move (a1)+,d0
        sub d2,d0
        muls d0,d0
        move (a1)+,d1
        sub d3,d1
        muls d1,d1
        add.l d1,d0
        cmp.l #14,d0
        blt mkno
        dbra d4,mkg24
        addq #1,d6
        cmp d5,d6
        blt mkg22
        tst mkcl
        beq mkyes
; a ring: its area, and the area inside a rubber band around it
        bsr mkarea
        tst.l d0
        bpl mkg25
        neg.l d0
mkg25:  cmp #100,d0
        blt mkno
        move d0,mkar
        lea mkp,a0
        lsl #2,d7                  ; all as offsets of points from here
        moveq #0,d6                ; the leftmost one
        moveq #4,d0
mkg26:  move 0(a0,d0.w),d1
        cmp 0(a0,d6.w),d1
        blt mkg27
        bne mkg28
        move 2(a0,d0.w),d1
        cmp 2(a0,d6.w),d1
        bge mkg28
mkg27:  move d0,d6
mkg28:  addq #4,d0
        cmp d7,d0
        blt mkg26
        move d6,d5                 ; c
        sub.l a2,a2                ; the area
mkg30:  moveq #0,d4                ; b
        tst d5
        bne mkg31
        moveq #4,d4
mkg31:  moveq #0,d3                ; i
mkg32:  cmp d5,d3
        beq mkg36
        move 0(a0,d4.w),d0
        sub 0(a0,d5.w),d0
        move 2(a0,d3.w),d1
        sub 2(a0,d5.w),d1
        muls d1,d0
        move 2(a0,d4.w),d1
        sub 2(a0,d5.w),d1
        move 0(a0,d3.w),d2
        sub 0(a0,d5.w),d2
        muls d2,d1
        sub.l d1,d0
        bmi mkg35
        bne mkg36
        move d3,d0                 ; in line: the farther one
        bsr mkfar
        move d1,-(a7)
        move d4,d0
        bsr mkfar
        cmp (a7)+,d1
        bge mkg36
mkg35:  move d3,d4
mkg36:  addq #4,d3
        cmp d7,d3
        blt mkg32
        move 0(a0,d5.w),d0
        muls 2(a0,d4.w),d0
        move 0(a0,d4.w),d1
        muls 2(a0,d5.w),d1
        sub.l d1,d0
        add.l d0,a2
        move d4,d5
        cmp d6,d5
        bne mkg30
        lsr #2,d7
        move.l a2,d1
        bpl mkg37
        neg.l d1
mkg37:  move d1,d0                 ; h
        sub mkar,d0
        mulu #100,d0               ; notch
        move d1,d2
        mulu #6,d2
        cmp.l d2,d0
        bge mkg38
        cmp #8,mkstr               ; a warped donut: only with long straight sides
        blt mkno
        cmp #16,d7
        blt mkno
        move mkw,d0
        move mkhh,d1
        move d0,d2
        add d2,d2
        move d1,d3
        mulu #3,d3
        cmp d3,d2
        bge mkno
        add d1,d1
        mulu #3,d0
        cmp d0,d1
        bge mkno
mkyes:  moveq #0,d0
        rts
mkg38:  cmp #3,mkshp
        bge mkyes
        cmp #2,mkshp
        bne mkno
        mulu #9,d1
        cmp.l d1,d0
        blt mkno
        bra mkyes
mkfar:  move 0(a0,d0.w),d1         ; how far point d0 is from c, across and down
        sub 0(a0,d5.w),d1
        bpl mkfa1
        neg d1
mkfa1:  move 2(a0,d0.w),d2
        sub 2(a0,d5.w),d2
        bpl mkfa2
        neg d2
mkfa2:  add d2,d1
        rts
; twice the area of the ring in mkp (first point again at the end), with its sign, in d0
mkarea: lea mkp,a0
        moveq #0,d0
        move mkn,d3
        subq #1,d3
mkar1:  move (a0),d1
        muls 6(a0),d1
        add.l d1,d0
        move 4(a0),d1
        muls 2(a0),d1
        sub.l d1,d0
        addq.l #4,a0
        dbra d3,mkar1
        rts
; mkw, mkhh: width and height; mkcx, mkcy: twice the middle; mkmy: the lowest point. d7 is kept
mkbox:  lea mkp,a0
        move (a0),d0
        move d0,d1
        move 2(a0),d2
        move d2,d3
        move mknp,d4
        subq #1,d4
mkb1:   move (a0)+,d5
        cmp d0,d5
        bge mkb2
        move d5,d0
mkb2:   cmp d1,d5
        ble mkb3
        move d5,d1
mkb3:   move (a0)+,d5
        cmp d2,d5
        bge mkb4
        move d5,d2
mkb4:   cmp d3,d5
        ble mkb5
        move d5,d3
mkb5:   dbra d4,mkb1
        move d3,mkmy
        move d0,d4
        add d1,d4
        move d4,mkcx
        move d2,d4
        add d3,d4
        move d4,mkcy
        sub d0,d1
        move d1,mkw
        sub d2,d3
        move d3,mkhh
        rts
; the web of number d0 as data at a4 (as web1 in yak.s); ne if the number gives none
mkmake: move d0,mknum
        move d0,d1
        swap d1
        move d0,d1
        eor #$5a5a,d1
        move.l d1,mkx
        moveq #3,d1
mkm1:   moveq #1,d0
        bsr mkrnd
        dbra d1,mkm1
        moveq #16,d0
        bsr mkrnd
        lea mkmix,a0
        move.b 0(a0,d0.w),d0
        ext d0
        move d0,mkkind
        moveq #4,d0
        bsr mkrnd
        addq #2,d0
        move d0,mkbend
        move #MKLIMIT,mktries
mkm2:   bsr mktry
        bne mkm3
        bsr mkgood
        beq mkm4
mkm3:   subq #1,mktries
        bne mkm2
        bra mkno
mkm4:   tst mkcl                   ; rings run the way the game's do
        beq mkm6
        bsr mkarea
        ble mkm6
        lea mkp,a0
        move mknp,d0
        lsl #2,d0
        lea 0(a0,d0.w),a1
mkm5:   move.l -(a1),d0
        move.l (a0),(a1)
        move.l d0,(a0)+
        cmp.l a1,a0
        bcs mkm5
mkm6:   moveq #8,d1                ; to its place on the grid
        move mkcx,d0
        asr #1,d0
        sub d0,d1
        moveq #8,d2
        move mkcy,d0
        asr #1,d0
        sub d0,d2
        tst mkcl
        bne mkm7
        cmp #9,mkhh
        bge mkm7
        moveq #14,d2
        sub mkmy,d2
mkm7:   lea mkp,a0
        move mknp,d3
        subq #1,d3
mkm8:   add d1,(a0)+
        add d2,(a0)+
        dbra d3,mkm8
        move.l mkp,(a0)
        lea mkp,a0                 ; start in the lowest lane, the one nearest the middle
        move mkn,d4
        moveq #0,d3
        moveq #0,d5                ; the best so far
        move #-32768,d6
mkm9:   move 2(a0),d0
        add 6(a0),d0
        lsl #6,d0
        move (a0),d1
        add 4(a0),d1
        sub #16,d1
        bpl mkm10
        neg d1
mkm10:  sub d1,d0
        cmp d6,d0
        ble mkm11
        move d0,d6
        move d3,d5
mkm11:  addq.l #4,a0
        addq #1,d3
        cmp d4,d3
        blt mkm9
        move mknp,d0               ; write it all
        subq #1,d0
        move d0,(a4)+
        move d5,(a4)+
        lea mkp,a0
        move mknp,d0
mkm12:  move.l (a0)+,(a4)+
        dbra d0,mkm12
        move mkcl,d0
        neg d0
        move d0,(a4)+
        lea mkp,a0
        lea mkang,a1
        move mkn,d4
        subq #1,d4
        move d4,d3
mkm13:  move 4(a0),d0
        sub (a0)+,d0
        addq #2,d0
        mulu #5,d0
        move 4(a0),d1
        sub (a0)+,d1
        addq #2,d1
        add d1,d0
        add d0,d0
        move 0(a1,d0.w),(a4)+
        dbra d3,mkm13
        moveq #0,d3                ; the colors, brightest in the middle; d4 = lanes-1
mkm14:  move d4,d0
        sub d3,d0
        cmp d3,d0
        ble mkm15
        move d3,d0
mkm15:  mulu #28,d0
        add d4,d0
        move d4,d1
        add d1,d1
        divu d1,d0
        move d0,d1
        lsl #4,d1
        move mknum,d2
        and #3,d2
        beq mkm18
        subq #1,d2
        beq mkm17
        subq #1,d2
        beq mkm16
        add #7,d1
        sub d0,d1
        bra mkm18
mkm16:  add d0,d1
        bra mkm18
mkm17:  move d0,d1
mkm18:  move d1,(a4)+
        addq #1,d3
        cmp d4,d3
        ble mkm14
        moveq #0,d0
        rts
mkst:   dc.w 0,-2,1,-2,2,-2,2,-1,2,0,2,1,2,2,1,2,0,2,-1,2,-2,2,-2,1,-2,0,-2,-1,-2,-2,-1,-2
mkang:  dc.w -96,-112,128,112,96,-80,0,0,0,80,-64,0,0,0,64,-48,0,0,0,48,-32,-16,0,16,32
mkmix:  dc.b 0,0,0,0,0,1,1,1,1,1,2,2,3,4,4,4
        .even
; ------------------------------------------------------------------- the webs of the numbers
; at power-on, for make_webs: five webs of 18 open lanes, the largest there can be, reserve the memory
mkboot: lea mkraw,a0
        moveq #4,d1
mkbo1:  move.l a0,a1
        move.l #$120009,(a1)+
        moveq #0,d0
mkbo2:  move d0,(a1)+
        move #14,(a1)+
        addq #1,d0
        cmp #20,d0
        blt mkbo2
        moveq #36,d0
mkbo3:  clr (a1)+
        dbra d0,mkbo3
        lea RAWLEN(a0),a0
        dbra d1,mkbo1
        lea webs26,a6              ; the instruction the jsr replaced
        rts
; make web d0 (0 to 4) from number d1; ne if the number gives none
mkbuild:movem.l d0-d7/a0-a6,-(a7)
        move d0,d7
        add d7,d7
        lea mkhave,a0
        cmp 0(a0,d7.w),d1          ; there already
        beq mkbok
        clr 0(a0,d7.w)
        move d0,d2
        mulu #RAWLEN,d2
        lea mkraw,a4
        add.l d2,a4
        move.l a4,-(a7)
        movem.w d1/d7,-(a7)
        move d1,d0
        bsr mkmake
        movem.w (a7)+,d1/d7        ; keeps the flags
        move.l (a7)+,a1
        bne mkbad
        lea mkhave,a0
        move d1,0(a0,d7.w)
        lsl #6,d7                  ; 128 bytes for each web
        lea MKFIRST*128+WEBS,a5
        add d7,a5
        move.l vadd,-(a7)
        move.l vertex_ptr,-(a7)
        move.l connect_ptr,-(a7)
        move.l (a5),a0             ; into the memory it got at power-on
        move.l a0,vadd
        move.l 36(a0),d0
        subq.l #4,d0
        move.l d0,vertex_ptr
        move.l 40(a0),connect_ptr
        move.l a5,-(a7)            ; as make_webs
        move.l #40,a2
        moveq #1,d0
        moveq #1,d1
        moveq #1,d2
        moveq #0,d3
        moveq #8,d4
        moveq #0,d5
        moveq #0,d6
        moveq #0,d7
        lea 32(a5),a5
        jsr extrude
        move.l (a7)+,a5
        move.l a0,(a5)
        move.l web_otab,4(a5)
        move.l web_ptab,8(a5)
        move web_max,12(a5)
        move.l web_firstseg,14(a5)
        move web_x,18(a5)
        move web_z,20(a5)
        move connect,22(a5)
        move.l (a7)+,connect_ptr
        move.l (a7)+,vertex_ptr
        move.l (a7)+,vadd
mkbok:  movem.l (a7)+,d0-d7/a0-a6
        cmp d0,d0
        rts
mkbad:  movem.l (a7)+,d0-d7/a0-a6
        cmp.l a7,a7
        and #$fb,ccr               ; ne
        rts
; the number of the current level of "my levels" or of the one being tried, in d0
mkcode: move mkcur,d0
        cmp #4,newlev
        beq pgx
        move cweb,d0
        and #3,d0
        add d0,d0
        lea mkhave,a1
        move 0(a1,d0.w),d0
        rts
; " code 12345" at a0
mkname: bsr mkcode
        lea mkcodet,a1
mkna1:  move.b (a1)+,(a0)+
        bne mkna1
        subq.l #1,a0
; the five digits of d0 at a0, and a 0
mkdig:  movem.l d0-d2,-(a7)
        and.l #$ffff,d0
        move.l #10000,d1
mkdi1:  divu d1,d0
        move d0,d2
        add #'0',d2
        move.b d2,(a0)+
        clr d0
        swap d0
        divu #10,d1
        bne mkdi1
        clr.b (a0)
        movem.l (a7)+,d0-d2
        rts
; ------------------------------------------------------------------- the screen of the level maker
maker:  clr optpress
        clr auto                   ; no "demo" text; the options screen's caller clears it too
        clr t2k                    ; also after a game
        clr l_solidweb
        clr l_soltarg
        clr blanka
        clr.l camang               ; and camrot
        jsr fade
        lea mkkept,a2              ; the kept numbers from the EEPROM
        moveq #EEKEPT,d3
mkl1:   move d3,d1
        movem.l d3/a2,-(a7)
        jsr eeread
        movem.l (a7)+,d3/a2
        cmp #-1,d0                 ; never written
        bne mkl2
        moveq #0,d0
mkl2:   move d0,(a2)+
        addq #1,d3
        cmp #EEKEPT+4,d3
        blt mkl1
        clr mkmsg
        clr mktyped
        clr mkplace
        move mkcur,d1
        beq mknew
        bra mkshow
; a new number
mknew:  move frames,d0
        move mkseed,d1
        mulu #36969,d1
        add.l mkx,d1
        and.l #$ffff,d0
        add.l d0,d1
        move.l d1,d0
        swap d0
        add d0,d1
        move d1,mkseed
        beq mknew
mkshow: moveq #4,d0                ; show number d1
        move d1,mkwant
        bsr mkbuild
        beq mkok
        move mkwant,d1             ; none for this one: a typed code says so, else the next number
        cmp mktried,d1
        beq mknone
        addq #1,d1
        beq mknew
        bra mkshow
mknone: clr mktried
        move #mknonet-mkmsgs+1,mkmsg
        move mkcur,d1              ; back to the one before
        beq mknew
        moveq #4,d0
        bsr mkbuild
mkok:   clr mktried
        move d1,mkcur
        move #4,newlev
        clr cweb
        clr cwave
        bsr setbase
        move #1,tblock
        move #1,webcol
        jsr clvp
        jsr initobjects
        jsr setweb
        clr tblock
        lea _web,a0
        move.l #MKZ*65536,12(a0)
        move #1,34(a0)
        move #248,40(a0)
        clr sf_on
mkloop: clr mkact
        move.l #mkdraw,demo_routine
        move.l #mknav,routine
        jsr attract
        tst z
        bne mkout
        tst optpress
        bne mkout
        move mkact,d0
        beq mkbut
        subq #1,d0
        beq mkgo                   ; 1: another number, in mkwant
        bra mkmine                 ; 2: play my levels
mkgo:   move mkwant,d1
        bra mkshow
mkbut:  clr mkmsg
        clr mktyped
        move.l selbutt,d0
        btst #29,d0                ; A: a new one
        bne mknew
        btst #25,d0                ; B: play it
        bne mkplay
        btst #13,d0                ; C: keep it, or not any longer
        beq mkloop
        move mkcur,d1
        lea mkkept,a0
        moveq #0,d2                ; is it kept?
mkk1:   cmp (a0)+,d1
        beq mkk3
        addq #1,d2
        cmp #4,d2
        blt mkk1
        lea mkkept,a0              ; no: the first free place
        moveq #0,d2
mkk2:   tst (a0)+
        beq mkk4
        addq #1,d2
        cmp #4,d2
        blt mkk2
        move #mkfullt-mkmsgs+1,mkmsg
        bra mkloop
mkk3:   moveq #0,d1                ; yes: remove it
        move #mkremt-mkmsgs+1,mkmsg
        bra mkk5
mkk4:   move #mkkeept-mkmsgs+1,mkmsg
mkk5:   move d1,-(a0)
        move d1,d0
        moveq #EEKEPT,d1
        add d2,d1
        jsr eewrite
        bra mkloop
mkplay: move #4,newlev
        bra mkstart
; "my levels": the kept ones in the four places, again from the first when there are fewer
mkmine: moveq #0,d3                ; place
        moveq #0,d2                ; look here next
        moveq #0,d4                ; empty ones in a row
mkmi1:  lea mkkept,a0
        move d2,d0
        add d0,d0
        move 0(a0,d0.w),d1
        addq #1,d2
        and #3,d2
        tst d1
        beq mkmi2
        move d3,d0
        bsr mkbuild
        bne mkmi2
        moveq #0,d4
        addq #1,d3
        cmp #4,d3
        blt mkmi1
        move #3,newlev
mkstart:move #1,mapjump            ; as from the level map: practice, from level 1
        move #1,mapgam
        move #1,mkback
        move.l t2k_max,mapkeep
        move #2,selected
        move #1,players
        move #$1c,bulland
        move #7,bullmax
        move #1,entities
        move #-1,keyplay
        move #1,sf_on
        jmp opling
mkmi2:  addq #1,d4
        cmp #4,d4
        blt mkmi1
        move #mkemptt-mkmsgs+1,mkmsg
        bra mkloop
mkout:  clr newlev
        move #1,sf_on
        jsr fade
        bra scrout
; every field
mknav:  bsr aboutnav
        lea _web,a0
        addq #1,mktick
        btst.b #0,mktick+1         ; it turns slowly
        beq mkn1
        addq #1,28(a0)
mkn1:
    .if SPINNER
        bsr navkeys
        and.l #$c0,d0
        swap d0                    ; bits 22 and 23, as in pad_now
        move.l pad_now,d1
        and.l #$100e00fe,d1
        or.l d1,d0
    .else
        move.l pad_now,d0
        and.l #$10ce00fe,d0        ; left, right, pause, 0 to 9
    .endif
        tst mkact
        bne pgx
        tst.l d0
        bne mkn2
        clr mkheld
        rts
mkn2:   tst mkheld
        bne pgx
        move #1,mkheld
        btst #28,d0                ; pause: play my levels
        beq mkn3
        move #2,mkact
        move #1,e_attract
        rts
mkn3:   btst #22,d0                ; left and right: through the kept ones
        bne mkleft
        btst #23,d0
        bne mkright
        lea mkkeys,a0
        moveq #0,d1
mkn4:   move.b (a0)+,d2
        btst d2,d0
        bne mkn5
        addq #1,d1
        cmp #10,d1
        blt mkn4
        rts
mkn5:   clr mkmsg                  ; digit d1
        tst mktyped
        bne mkn6
        clr.l mkval
mkn6:   move.l mkval,d2
        mulu #10,d2
        add.l d1,d2
        move.l d2,mkval
        addq #1,mktyped
        cmp #5,mktyped
        blt pgx
        clr mktyped
        tst.l d2
        beq mkn7
        cmp.l #65535,d2
        bls mkn8
mkn7:   move #mknonet-mkmsgs+1,mkmsg
        rts
mkn8:   move d2,mkwant
        move d2,mktried
mkn9:   move #1,mkact
        move #1,e_attract
        rts
mkleft: moveq #-1,d1
        bra mklr
mkright:moveq #1,d1
mklr:   clr mktyped
        clr mkmsg
        moveq #4,d2                ; the next place with a level in it
        lea mkkept,a0
        move mkplace,d0            ; 0: none seen yet, 1 to 4
        bne mklr0
        tst d1
        bpl mklr0
        moveq #1,d0
mklr0:  subq #1,d0
mklr1:  add d1,d0
        and #3,d0
        move d0,d3
        add d3,d3
        tst 0(a0,d3.w)
        bne mklr2
        subq #1,d2
        bne mklr1
        move #mkemptt-mkmsgs+1,mkmsg
        rts
mklr2:  move 0(a0,d3.w),mkwant
        addq #1,d0
        move d0,mkplace
        bra mkn9
mkkeys: dc.b 4,19,7,3,18,6,2,17,5,1    ; the bits of the keys 0 to 9
        .even
; every picture
mkdraw: jsr draw_objects
        lea mkt_a,a0
        moveq #8,d0
        bsr mksmall
        lea mkline,a0              ; "code 12345", or as far as it is typed
        lea mkcodeu,a1
mkd1:   move.b (a1)+,(a0)+
        bne mkd1
        subq.l #1,a0
        move mktyped,d2
        beq mkd3
        move.l a0,a2
        move.l mkval,d0
        bsr mkdig
        lea 5(a2),a1               ; the last mktyped digits, then dots
        sub d2,a1
        move d2,d1
        subq #1,d1
mkd2:   move.b (a1)+,(a2)+
        dbra d1,mkd2
        moveq #5,d1
        sub d2,d1
        subq #1,d1
        bmi mkd2c
mkd2b:  move.b #'.',(a2)+
        dbra d1,mkd2b
mkd2c:  clr.b (a2)
        bra mkd4
mkd3:   move mkcur,d0
        bsr mkdig
mkd4:   lea mkline,a0
        lea afont,a1
        moveq #20,d0
        bsr mktext
        move mkmsg,d0              ; a message, or the four kept numbers
        beq mkd5
        lea mkmsgs-1,a0
        add d0,a0
        bra mkd8
mkd5:   lea mkline,a0
        lea mkkept,a2
        moveq #3,d3
mkd6:   move (a2)+,d0
        bne mkd7
        move.b #'.',(a0)+
        move.b #'.',(a0)+
        move.b #'.',(a0)+
        move.b #'.',(a0)+
        move.b #'.',(a0)+
        bra mkd7b
mkd7:   bsr mkdig
mkd7b:  move.b #' ',(a0)+
        dbra d3,mkd6
        clr.b -(a0)
        lea mkline,a0
mkd8:   move #180,d0
        bsr mksmall
        lea mkt_b,a0
        move #191,d0
        bsr mksmall
        lea mkt_c,a0
        move #200,d0
        bsr mksmall
        lea mkt_e,a0
        move #209,d0
        bsr mksmall
        lea mkt_d,a0
        move #218,d0
mksmall:lea cfont,a1
mktext: tst pal
        beq mktx
        add #10,d0
mktx:   jmp centext
mkt_a:  dc.b "LEVEL MAKER",0
mkcodet:dc.b "  code ",0
mkcodeu:dc.b "CODE ",0
mkt_b:  dc.b "A new  B play  C keep",0
mkt_c:  dc.b "LEFT RIGHT see kept ones",0
mkt_e:  dc.b "PAUSE play kept levels",0
mkt_d:  dc.b "0-9 code   OPTION back",0
mkmsgs:
mknonet:dc.b "NO LEVEL WITH THIS CODE",0
mkfullt:dc.b "FULL: REMOVE ONE WITH C",0
mkremt: dc.b "REMOVED FROM MY LEVELS",0
mkkeept:dc.b "KEPT IN MY LEVELS",0
mkemptt:dc.b "NO LEVELS KEPT YET",0
        .even
; "clear cartridge memory": the four kept numbers too
mkclear:moveq #EEKEPT,d2
mkcl1:  move d2,d1
        moveq #0,d0
        move.l d2,-(a7)
        jsr eewrite
        move.l (a7)+,d2
        addq #1,d2
        cmp #EEKEPT+4,d2
        blt mkcl1
        jmp eepromsave
; ------------------------------------------------------------------- the camera "tempest 3026"
; A third switch on the "display setup" screen, bit 0 of the second byte of sysflags (saved with the first).
setopt3:clr.l camang               ; and camrot
        lea optcam,a0              ; sopt3 has set its lines 1 and 2
        move.l #o3t1,(a0)
        move.l #o3t2,4(a0)
        move.l #o3s3,20(a0)
        clr.l 24(a0)
        move.l a0,the_option
camstr: move.l #camt0,optcam+16
        btst.b #0,sysflags+1
        beq pgx
        move.l #camt1,optcam+16
        rts
camt0:  dc.b "normal camera",0
camt1:  dc.b "tempest 3026",0
        .even
dcc3n:  tst z
        bne dc3s
        cmp #2,selected
        bne dc3s
        bchg.b #0,sysflags+1
        bsr camstr
        addq.l #4,a7
        jmp voe
dc3s:   jmp eepromsave
; Once for each picture: the camera turns after the claw. camang: 256 for each of the 256 steps of a turn.
camupd: movem.l d0-d1/a0-a1,-(a7)
        btst.b #0,sysflags+1
        beq camoff
        tst h2h
        bne camoff
        tst auto
        bne camoff
        cmp #1,players
        bne camoff
        cmp.l #rotate_web,routine  ; a new web comes: level again
        beq camoff
        cmp.l #tunrun,routine      ; nor in the bonus games
        beq camoff
        cmp.l #m7run,routine
        beq camoff
        cmp.l #vicrun,routine
        beq camoff
        cmp.l #moveclaw,routine
        bne camset                 ; zooms and explosions: as it is
        move.l _claw,a0
        cmp.l #-1,a0
        beq camset
        move.l web_ptab,d1
        cmp.l camptab,d1
        beq camkn1
        bsr camforg                ; another web
        move.l d1,camptab
camkn1: move 16(a0),d1             ; the average is worked out once for each lane of a web
        cmp #CAMTABN,d1
        bhs camkn2
        add d1,d1
        lea camtab,a1
        add d1,a1
        move (a1),d0
        cmp #1,d0                  ; the angles are multiples of 16
        bne camkn3
        bsr camavg
        move d0,(a1)
        move #1,camknow
        bra camkn3
camkn2: bsr camavg
camkn3: neg d0
        sub camang,d0              ; the shorter way round, by itself
    .if FEEDBACK
; Half of the way for each picture, and never more than 1/16 of a turn behind: a fast spinner left the claw far from the bottom.
        asr #1,d0
        move d0,d1                 ; what stays behind is as much again
        bpl camlg1
        neg d1
camlg1: sub #CAMLAG,d1
        bls camlg3
        tst d0
        bpl camlg2
        neg d1
camlg2: add d1,d0
camlg3:
    .else
        asr #2,d0
    .endif
        add d0,camang
camset: move camang,d0
        add #$80,d0
        lsr #8,d0
        move d0,camrot
        add d0,d0
        lea camsint,a0
        move 0(a0,d0.w),camsin-camrs+CAMRAM
        lea 128(a0),a0             ; a quarter turn on
        move 0(a0,d0.w),camcos-camrs+CAMRAM
        bra camup2
camoff: clr camang
        clr camrot
        tst camknow
        beq camup2
        bsr camforg
camup2: movem.l (a7)+,d0-d1/a0-a1
        move.l vp_x,d3             ; the instruction the jsr replaced
        rts
camforg:movem.l d0/a0,-(a7)
        lea camtab,a0
        moveq #CAMTABN/2-1,d0
camfo1: move.l #$10001,(a0)+
        dbra d0,camfo1
        clr camknow
        movem.l (a7)+,d0/a0
        rts
; the angle to follow (claw a0) in d0, 256 for each of the 256 steps of a turn: an average over the claw's lane and those
; beside it, the near ones counting more. One lane alone swings the picture at every corner. camws has, for the 1st to 4th
; lane to each side, the sum of the weights from there outward: with 6,3,1 the lanes count 1 2 3 4 3 2 1, sixteenths.
camavg: movem.l d1-d7/a0-a1,-(a7)
        move 16(a0),d4
        move d4,d0
        bsr camlane
        move d0,d5
        moveq #0,d7
        moveq #1,d3                ; first to the right, then to the left
cama1:  lea camws(pc),a1
        add camsm,a1
        move d4,d6
        move d5,d2                 ; the lane before
cama2:  move.b (a1)+,d1
        beq cama6                  ; no more weights
        ext d1
        add d3,d6
        bpl cama3
        tst connect                ; past the end: on round the web, or no more lanes
        beq cama6
        move web_max,d6
        subq #1,d6
cama3:  cmp web_max,d6
        blt cama4
        tst connect
        beq cama6
        moveq #0,d6
cama4:  move d6,d0
        bsr camlane
        exg d0,d2                  ; d2 this lane, d0 the one before
        sub d2,d0                  ; always the left one from the right one, so half a turn has the web's own direction
        tst d3
        bmi cama5
        neg d0
cama5:  ext d0
        muls d1,d0
        muls d3,d0
        add d0,d7
        bra cama2
cama6:  neg d3
        bmi cama1
        lsl #8,d5
        lsl #4,d7
        add d7,d5
        move d5,d0
        movem.l (a7)+,d1-d7/a0-a1
        rts
camws:  dc.b 6,3,1,0,0,0           ; camsm 0: seven lanes
        dc.b 7,5,3,1,0,0           ; 6: nine
        dc.b 0,0,0,0,0,0           ; 12: one, as up to 0.12.0
        dc.b 5,1,0,0,0,0           ; 18: five
; the angle of lane d0 in d0 (0 to 255), from its two ends; the game's own angles are only right to 22 degrees
camlane:movem.l d1/a0,-(a7)
        lsl #2,d0
        move.l web_ptab,a0
        add d0,a0
        moveq #0,d0
        move 4(a0),d1
        sub (a0),d1
        addq #4,d1
        cmp #8,d1
        bhi camla2                 ; longer lanes: only in the webs for two players
        mulu #9,d1
        add 6(a0),d1
        sub 2(a0),d1
        addq #4,d1
        cmp #80,d1
        bhi camla2
        move.b camatan(pc,d1.w),d0
camla2: movem.l (a7)+,d1/a0
        rts
camatan:                           ; for steps from -4 to 4, across and down
        dc.b 160,154,147,138,128,118,109,102,96
        dc.b 166,160,152,141,128,115,104,96,90
        dc.b 173,168,160,147,128,109,96,88,83
        dc.b 182,179,173,160,128,96,83,77,74
        dc.b 192,192,192,192,0,64,64,64,64
        dc.b 202,205,211,224,0,32,45,51,54
        dc.b 211,216,224,237,0,19,32,40,45
        dc.b 218,224,232,243,0,13,24,32,38
        dc.b 224,230,237,246,0,10,19,26,32
        .even
camrs:                             ; from here to camre: copied to CAMRAM by ramboot, twice as fast there
; turn d2,d3 (from the middle of the screen, 16:16)
camturn:movem.l d0-d1,-(a7)
        asr.l #8,d2                ; up to 128 with 8 bits of fraction
        asr.l #8,d3
        move d2,d0
        muls camcos(pc),d0
        move d3,d1
        muls camsin(pc),d1
        sub.l d1,d0
        muls camsin(pc),d2
        muls camcos(pc),d3
        add.l d2,d3
        asr.l #6,d3
        move.l d0,d2
        asr.l #6,d2
        movem.l (a7)+,d0-d1
        rts
camsin: dc.w 0                     ; here, so that they are read with short addresses
camcos: dc.w 0
; a turned copy of object a6 in camtmp; a6 is the copy then. Changes d0-d3, a4, a5. All that drawing reads is copied. Written
; out at both places that do it for each object in each picture: this is what the camera costs.
    .macro  CAMCOPY
        lea camtmp,a5
        lea vp_x,a4                ; vp_y follows it
        move.l (a6)+,(a5)+
        move.l (a6)+,d2
        sub.l (a4)+,d2
        move.l (a6)+,d3
        sub.l (a4),d3
        asr.l #8,d2                ; as in camturn
        asr.l #8,d3
        move d2,d0
        muls camcos(pc),d0
        move d3,d1
        muls camsin(pc),d1
        sub.l d1,d0
        muls camsin(pc),d2
        muls camcos(pc),d3
        add.l d2,d3
        asr.l #6,d0
        asr.l #6,d3
        add.l (a4),d3
        add.l -(a4),d0
        move.l d0,(a5)+
        move.l d3,(a5)+
        move.l (a6)+,(a5)+         ; 12
        move.l (a6)+,(a5)+
        move.l (a6)+,(a5)+
        move.l (a6)+,(a5)+
        move (a6)+,d0              ; 28: the angle
        add camrot,d0
        move d0,(a5)+
        move (a6)+,(a5)+
        move.l (a6)+,(a5)+         ; 32
        move.l (a6)+,(a5)+
        move.l (a6)+,(a5)+
        move.l (a6)+,(a5)+
        move.l (a6)+,(a5)+
        move.l (a6)+,(a5)+         ; 52
        lea camtmp,a6
    .endm
camwebr: lea _web,a6
        tst camrot
        beq camrts
        movem.l d0-d3/a4-a5,-(a7)
        CAMCOPY
        movem.l (a7)+,d0-d3/a4-a5
camrts: rts
; d_obj: next object on the stack, then the drawing routine a0; d0 is its place in draw_vex times 4, or less than 0 for draw_pel
camobjr: move.l (a7),a1
        move.l 60(a6),(a7)
        move.l a1,-(a7)
        tst camrot
        beq camreal
        tst warped                 ; the bonus games have their own view
        bne camreal
        tst d0
        bmi camob2
        jmp camkind(pc,d0.w)
camkind:bra.w camreal              ; rrts
        bra.w camob1               ; draw: solid ones only go on the list here
        bra.w camob1               ; draw_z
        bra.w camob1               ; draw_vxc
        bra.w camob2               ; draw_spike
        bra.w camob2               ; draw_pixex
        bra.w camob2               ; draw_mpixex
        bra.w camob2               ; draw_oneup
        bra.w camob2               ; draw_pel
        bra.w camreal              ; changex: this one changes the object
        bra.w camob2               ; draw_pring
        bra.w camob2               ; draw_prex
        bra.w camob2               ; dxshot
        bra.w camob2               ; drawsphere
        bra.w camreal              ; draw_fw
        bra.w camob2               ; dmpix
        bra.w camob2               ; dsclaw
        cmp #21,46(a6)             ; dsclaw2, the claw: its frame and angle first, on the real one (not the droid)
        beq camob3
        jsr nutargg
camob3: move.l #draw_z,a0
camob1: tst.l (a6)
        bmi camreal
camob2: movem.l d1-d3,-(a7)
        CAMCOPY
        movem.l (a7)+,d1-d3
camreal:jmp (a0)
; drawpolyos: the next solid object. podraw sets d0-d5 and a4 itself
camsolr: move.l (a7),a1
        move.l a0,(a7)
        move.l (a0),a6
        tst camrot
        beq camso1
        tst warped
        bne camso1
        CAMCOPY
camso1: move.l (a6),d0
        jmp (a1)
; the superzapper's bolt: both ends
camboltr:tst camrot
        beq cambo1
        movem.l d2-d3,-(a7)
        lea IN_BUF,a0
        bsr cambo2
        lea IN_BUF+12,a0
        bsr cambo2
        movem.l (a7)+,d2-d3
cambo1: move.l #bovine,a0
        rts
cambo2: move.l (a0),d2
        move.l 4(a0),d3
        bsr camturn
        move.l d2,(a0)
        move.l d3,4(a0)
        rts
        .even
        .long
camre:
camweb  equ camwebr-camrs+CAMRAM
camobj  equ camobjr-camrs+CAMRAM
camsol  equ camsolr-camrs+CAMRAM
cambolt equ camboltr-camrs+CAMRAM
camsint:
        dc.w 0,402,804,1205,1606,2006,2404,2801,3196,3590,3981,4370,4756,5139,5520,5897
        dc.w 6270,6639,7005,7366,7723,8076,8423,8765,9102,9434,9760,10080,10394,10702,11003,11297
        dc.w 11585,11866,12140,12406,12665,12916,13160,13395,13623,13842,14053,14256,14449,14635,14811,14978
        dc.w 15137,15286,15426,15557,15679,15791,15893,15986,16069,16143,16207,16261,16305,16340,16364,16379
        dc.w 16384,16379,16364,16340,16305,16261,16207,16143,16069,15986,15893,15791,15679,15557,15426,15286
        dc.w 15137,14978,14811,14635,14449,14256,14053,13842,13623,13395,13160,12916,12665,12406,12140,11866
        dc.w 11585,11297,11003,10702,10394,10080,9760,9434,9102,8765,8423,8076,7723,7366,7005,6639
        dc.w 6270,5897,5520,5139,4756,4370,3981,3590,3196,2801,2404,2006,1606,1205,804,402
        dc.w 0,-402,-804,-1205,-1606,-2006,-2404,-2801,-3196,-3590,-3981,-4370,-4756,-5139,-5520,-5897
        dc.w -6270,-6639,-7005,-7366,-7723,-8076,-8423,-8765,-9102,-9434,-9760,-10080,-10394,-10702,-11003,-11297
        dc.w -11585,-11866,-12140,-12406,-12665,-12916,-13160,-13395,-13623,-13842,-14053,-14256,-14449,-14635,-14811,-14978
        dc.w -15137,-15286,-15426,-15557,-15679,-15791,-15893,-15986,-16069,-16143,-16207,-16261,-16305,-16340,-16364,-16379
        dc.w -16384,-16379,-16364,-16340,-16305,-16261,-16207,-16143,-16069,-15986,-15893,-15791,-15679,-15557,-15426,-15286
        dc.w -15137,-14978,-14811,-14635,-14449,-14256,-14053,-13842,-13623,-13395,-13160,-12916,-12665,-12406,-12140,-11866
        dc.w -11585,-11297,-11003,-10702,-10394,-10080,-9760,-9434,-9102,-8765,-8423,-8076,-7723,-7366,-7005,-6639
        dc.w -6270,-5897,-5520,-5139,-4756,-4370,-3981,-3590,-3196,-2801,-2404,-2006,-1606,-1205,-804,-402
        dc.w 0,402,804,1205,1606,2006,2404,2801,3196,3590,3981,4370,4756,5139,5520,5897
        dc.w 6270,6639,7005,7366,7723,8076,8423,8765,9102,9434,9760,10080,10394,10702,11003,11297
        dc.w 11585,11866,12140,12406,12665,12916,13160,13395,13623,13842,14053,14256,14449,14635,14811,14978
        dc.w 15137,15286,15426,15557,15679,15791,15893,15986,16069,16143,16207,16261,16305,16340,16364,16379
