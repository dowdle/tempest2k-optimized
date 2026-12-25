#!/usr/bin/env python3
"""The songs of Tempest 2026 (switch NEWMUSIC, 6 MB cartridge).

usage: music2026.py --asm         writes ../../src/music2026.s: where each song is, and the song of each level
       music2026.py --bin OUT [--pictures [--help-pages]]   writes the cartridge from $A00000 on, with the pictures of cards2026.py;
                                                    --help-pages: help2026.py's pages in place of the about pictures
"""
import os, sys
HERE = os.path.dirname(os.path.realpath(__file__)); SRC = os.path.join(HERE, '../../src/')
BASE, SIZE, FIRST = 0xA00000, 0x3FFF00, 9          # SIZE: to the end of 6 MB, but for the CD unit's registers at $DFFF00; FIRST: modnum of the first new song (the game's own are 1 to 7)
# file, levels it plays in; no song is heard twice in the 64 levels. tune*: Tempest 2000's own, made in 1993 and left out of the
# cartridge (unused/t2kmusic94, also sent by Shinto); each game starts with three of them. Left out since set 22 for their room:
# Stardust Jam and AI Renaissance (both change the tempo with commands the game's player ignores) and ice-breaker.
SONGS = [('tune6', 6), ('tune8', 6), ('tune2', 6), ('06-drozerix-neon_techno', 5), ('12-evil_minded', 5), ('09-drozerix-may_is_4_her', 4),
         ('tune10', 6), ('tune11', 6), ('tune9', 6), ('15-potajoe-bitcrushed_boogie', 5), ('01-11thhour', 5), ('02-k0w-rsnd', 4)]
LATE = ['tune6', 'tune8', 'tune10', 'tune11']      # Tempest 2000 from level 65 on, Shinto's choice and order


def path(n): return f'{SRC}../unused/t2kmusic94/TEMPEST/MOD/{n.upper()}.MOD' if n.startswith('tune') else f'{SRC}sounds/new/{n}.mod'


def layout():
    out, a = [], BASE
    for n, l in SONGS:
        d = open(path(n), 'rb').read(); assert d[1080:1084] == b'M.K.', n
        out.append((n, l, a, d)); a += len(d) + 4; a = (a + 255) & ~255
    assert a <= BASE + SIZE
    return out


PICS = ['card1', 'card2', 'card3', 'about', 'credits', 'made']


def picfile(n): return f'{SRC}images/cards/{n}.{"lz" if n.startswith("card") else "cry"}'


def pictures():
    """the addresses of the pictures of cards2026.py, behind the songs"""
    n, _, a, d = layout()[-1]; a = (a + len(d) + 4 + 255) & ~255
    out = []
    for n in PICS:                                     # the level cards are packed; main checks that all fits
        out.append(a); a += os.path.getsize(picfile(n))
    return out


def main():
    L = layout(); assert sum(l for _, l, _, _ in L) == 64
    if sys.argv[1] == '--asm':
        t = ['; The songs of Tempest 2026, written by optimized/tools/music2026.py --asm', 'newsongs:']
        t += [f'        dc.l ${a:X}               ; {n}' for n, _, a, _ in L]
        lev = [FIRST + i for i, (_, l, _, _) in enumerate(L) for _ in range(l)]
        t += ['levsongs:                              ; the song (modnum) of level 1 to 64'] + ['        dc.b ' + ','.join(map(str, lev[i:i+16])) for i in range(0, 64, 16)]
        t += ['latesong:                              ; tempest 2000 from level 65 on', '        dc.b ' + ','.join(str(FIRST + [n for n, *_ in L].index(x)) for x in LATE), '        .even', '']
        open(SRC + 'music2026.s', 'w').write('\n'.join(t)); k = 1
        for n, l, a, d in L: print(f'levels {k:2}-{k+l-1:2}  {n:32} ${a:X} {len(d):7}'); k += l
    else:
        pics = '--pictures' in sys.argv; end = pictures()[-1] + os.path.getsize(picfile(PICS[-1])) if pics else L[-1][2] + len(L[-1][3]) + 4
        b = bytearray(b'\xff' * (end - BASE))
        for _, _, a, d in L: b[a-BASE:a-BASE+len(d)+4] = d + bytes(4)
        for n, a in zip(PICS, pictures()) if pics else ():
            d = open(picfile(n), 'rb').read(); b[a-BASE:a-BASE+len(d)] = d
        if '--help-pages' in sys.argv:
            a = pictures()[3] - BASE; b[a:] = open(f'{SRC}images/cards/help.bin', 'rb').read()
        assert len(b) <= SIZE, len(b); open(sys.argv[2], 'wb').write(b)


if __name__ == '__main__': main()
