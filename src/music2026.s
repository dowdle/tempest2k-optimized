; The songs of Tempest 2026, written by optimized/tools/music2026.py --asm
newsongs:
        dc.l $A00000               ; tune6
        dc.l $A24D00               ; tune8
        dc.l $A4D500               ; tune2
        dc.l $A74700               ; 06-drozerix-neon_techno
        dc.l $A83600               ; 12-evil_minded
        dc.l $AA0B00               ; 09-drozerix-may_is_4_her
        dc.l $ABAA00               ; tune10
        dc.l $AE5700               ; tune11
        dc.l $AFF600               ; tune9
        dc.l $B1F800               ; 15-potajoe-bitcrushed_boogie
        dc.l $B2EC00               ; 01-11thhour
        dc.l $B36A00               ; 02-k0w-rsnd
levsongs:                              ; the song (modnum) of level 1 to 64
        dc.b 9,9,9,9,9,9,10,10,10,10,10,10,11,11,11,11
        dc.b 11,11,12,12,12,12,12,13,13,13,13,13,14,14,14,14
        dc.b 15,15,15,15,15,15,16,16,16,16,16,16,17,17,17,17
        dc.b 17,17,18,18,18,18,18,19,19,19,19,19,20,20,20,20
latesong:                              ; tempest 2000 from level 65 on
        dc.b 9,10,15,16
        .even
