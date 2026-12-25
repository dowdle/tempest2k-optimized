; Written by optimized/tools/help2026.py: the help pages behind the level cards
NHELP   equ 19
HLPX    equ 12
HLPY    equ 19
HLPH    equ 10
HLPR1   equ 18
HLPR2   equ 190
HLPR3   equ 16
MUSPG   equ 9
NMUS    equ 19
MUSX    equ 0
MUSY    equ 20
MUSH    equ 9
helppal: dc.w $0000,$78FC,$78A8,$7854,$CAFC,$CAA8,$C954,$3AFC,$3AA8,$3A54,$77BC,$775C,$D3FC,$D398,$563C,$677C
helpsets:                              ; first page and number of pages: menu, Traditional, Plus, Tempest 2000, Tempest 2026, Duel
        dc.w 0,19
        dc.w 19,3
        dc.w 22,3
        dc.w 25,7
        dc.w 32,8
        dc.w 40,2
helptab equ $BAB4D4               ; the three parts of each page
mustab: dc.b 1,5,2,6,7,3,4,9,10,11,12,13,14,15,16,17,18,19,20
        .even
