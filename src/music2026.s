; The songs of Tempest 2026, written by optimized/tools/music2026.py --asm
newsongs:
        dc.l $A00000               ; 06-drozerix-neon_techno
        dc.l $A0EF00               ; 12-evil_minded
        dc.l $A2C400               ; 09-drozerix-may_is_4_her
        dc.l $A46300               ; 10-drozerix-stardust_jam
        dc.l $A86000               ; 07-drozerix-ai_renaissance
        dc.l $A9E600               ; 15-potajoe-bitcrushed_boogie
        dc.l $AADA00               ; 01-11thhour
        dc.l $AB5800               ; 02-k0w-rsnd
        dc.l $ABC300               ; 14-icebreaker
levsongs:                              ; the song (modnum) of level 1 to 64
        dc.b 9,9,9,9,9,9,9,9,10,10,10,10,10,10,10,10
        dc.b 11,11,11,11,11,11,11,11,12,12,12,12,12,12,12,12
        dc.b 13,13,13,13,13,13,13,14,14,14,14,14,14,14,15,15
        dc.b 15,15,15,15,16,16,16,16,16,16,17,17,17,17,17,17
        .even
