#!/usr/bin/env python3
"""The songs of Tempest 2026 (switch NEWMUSIC, 4 MB cartridge).

usage: music2026.py --asm         writes ../../src/music2026.s: where each song is, and the song of each level
       music2026.py --bin OUT [--pictures]   writes the second 2 MB of the cartridge ($A00000 on), with the pictures of cards2026.py
"""
import os, sys
HERE = os.path.dirname(os.path.realpath(__file__)); SRC = os.path.join(HERE, '../../src/')
BASE, SIZE, FIRST = 0xA00000, 0x200000, 9          # FIRST: modnum of the first new song (the game's own are 1 to 7)
# file, levels it plays in; no song is heard twice in the 64 levels
SONGS = [('06-drozerix-neon_techno', 8), ('12-evil_minded', 8), ('09-drozerix-may_is_4_her', 8), ('10-drozerix-stardust_jam', 8),
         ('07-drozerix-ai_renaissance', 7), ('15-potajoe-bitcrushed_boogie', 7), ('01-11thhour', 6), ('02-k0w-rsnd', 6), ('14-icebreaker', 6)]


def layout():
    out, a = [], BASE
    for n, l in SONGS:
        d = open(f'{SRC}sounds/new/{n}.mod', 'rb').read(); assert d[1080:1084] == b'M.K.', n
        out.append((n, l, a, d)); a += len(d) + 4; a = (a + 255) & ~255
    assert a <= BASE + SIZE
    return out


PICS, PICSIZE = ['card1', 'card2', 'card3', 'about', 'credits', 'made'], 320 * 224 * 2


def pictures():
    """the addresses of the pictures of cards2026.py, behind the songs"""
    n, _, a, d = layout()[-1]; a = (a + len(d) + 4 + 255) & ~255
    assert a + len(PICS) * PICSIZE <= BASE + SIZE
    return [a + i * PICSIZE for i in range(len(PICS))]


def main():
    L = layout(); assert sum(l for _, l, _, _ in L) == 64
    if sys.argv[1] == '--asm':
        t = ['; The songs of Tempest 2026, written by optimized/tools/music2026.py --asm', 'newsongs:']
        t += [f'        dc.l ${a:X}               ; {n}' for n, _, a, _ in L]
        lev = [FIRST + i for i, (_, l, _, _) in enumerate(L) for _ in range(l)]
        t += ['levsongs:                              ; the song (modnum) of level 1 to 64'] + ['        dc.b ' + ','.join(map(str, lev[i:i+16])) for i in range(0, 64, 16)] + ['        .even', '']
        open(SRC + 'music2026.s', 'w').write('\n'.join(t)); k = 1
        for n, l, a, d in L: print(f'levels {k:2}-{k+l-1:2}  {n:32} ${a:X} {len(d):7}'); k += l
    else:
        pics = '--pictures' in sys.argv; end = pictures()[-1] + PICSIZE if pics else L[-1][2] + len(L[-1][3]) + 4
        b = bytearray(b'\xff' * (end - BASE))
        for _, _, a, d in L: b[a-BASE:a-BASE+len(d)+4] = d + bytes(4)
        for n, a in zip(PICS, pictures()) if pics else ():
            d = open(f'{SRC}images/cards/{n}.cry', 'rb').read(); assert len(d) == PICSIZE; b[a-BASE:a-BASE+len(d)] = d
        open(sys.argv[2], 'wb').write(b)


if __name__ == '__main__': main()
