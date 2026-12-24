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
helptab:
        dc.l $BA6500,$BA67FE,$BA8F94
        dc.l $BA8FD4,$BA934C,$BAC1EC
        dc.l $BAC59C,$BAC7D2,$BAC1EC
        dc.l $BAFBCA,$BAFE74,$BAC1EC
        dc.l $BB2058,$BB2392,$BAC1EC
        dc.l $BB45F6,$BB4810,$BAC1EC
        dc.l $BB7468,$BB76CA,$BAC1EC
        dc.l $BBA3E8,$BBA5D6,$BAC1EC
        dc.l $BBC7A8,$BBC9E8,$BAC1EC
        dc.l $BBEF1E,$BBF0D2,$BC2DD8
        dc.l $BC31DE,$BC33D2,$BAC1EC
        dc.l $BC6494,$BC6814,$BAC1EC
        dc.l $BC8A36,$BC8D66,$BAC1EC
        dc.l $BCAE62,$BCB23C,$BAC1EC
        dc.l $BCE3C6,$BCE726,$BAC1EC
        dc.l $BD14DE,$BD1882,$BAC1EC
        dc.l $BD4518,$BD49E6,$BAC1EC
        dc.l $BD7416,$BD75BA,$BAC1EC
        dc.l $BDA9FC,$BDACF8,$BAC1EC
        dc.l $BDD7DA,$BDDB2A,$BE0600
        dc.l $BE0A6A,$BE0C94,$BE0600
        dc.l $BE39FC,$BB2392,$BE0600
        dc.l $BE3D22,$BE3F4A,$BE0600
        dc.l $BE0A6A,$BE0C94,$BE0600
        dc.l $BE39FC,$BB2392,$BE0600
        dc.l $BE6540,$BE679C,$BE0600
        dc.l $BE933C,$BE9528,$BE0600
        dc.l $BEBEB2,$BEC27C,$BE0600
        dc.l $BEE702,$BE0C94,$BE0600
        dc.l $BEE922,$BEEBF4,$BE0600
        dc.l $BF1050,$BF140E,$BE0600
        dc.l $BF3D76,$BB2392,$BE0600
        dc.l $BF4090,$BF42EE,$BE0600
        dc.l $BF69E2,$BE9528,$BE0600
        dc.l $BF6BDC,$BEC27C,$BE0600
        dc.l $BF6FB4,$BE0C94,$BE0600
        dc.l $BF71E0,$BEEBF4,$BE0600
        dc.l $BF74C0,$BF779C,$BE0600
        dc.l $BF9A3A,$BF140E,$BE0600
        dc.l $BF9DFC,$BB2392,$BE0600
        dc.l $BFA130,$BFA388,$BE0600
        dc.l $BFCA48,$BB2392,$BE0600
mustab: dc.b 1,5,2,6,7,3,4,9,10,11,12,13,14,15,16,17,18,19,20
        .even
