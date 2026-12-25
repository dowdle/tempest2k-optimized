#!/usr/bin/env python3
"""The level map and the about pages (switch BIGMENU), and the printed level chart.

usage: cards2026.py JAGUAR_TOOLS_SOURCE [PREVIEW_DIR]
writes ../../src/images/cards/*.cry (320x224, 16 bit CRY), card*.lz (the level cards, packed: the cartridge has these), ../../src/cards2026.s and ../doc/Level-chart.pdf
"""
import os, re, struct, sys
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.realpath(__file__)); sys.path[:0] = [HERE, os.path.join(sys.argv[1], 'tools')]
from jagimg import cry16, cry16_to_rgb
import webs2026 as W
import music2026 as M
from lz16 import pack, unpack
OUT = os.path.join(HERE, '../../src/images/cards/'); A = 8
URL = 'https://github.com/dowdle/tempest2k-optimized/issues'
# the address as a QR code (version 3, level L), made with segno and read back with OpenCV
QR = '''11111110001101110011001111111 10000010110111110110101000001 10111010100100100111101011101 10111010001110100011101011101
10111010101101010110001011101 10000010100011111011001000001 11111110101010101010101111111 00000000110000001101100000000
11010011001101111001001110110 00000100110011101100101001001 00110110100001000001110011110 01111000010101100011000010110
10000011101001000110111001011 11001101111011001001110000000 01100011001100001000101111111 10100101011101111110111001010
01100011101110001100100100010 00000100100110101010111101001 10001111010000000000010110011 00111101101010101100110110011
10100111111011100001111110100 00000000110000001101100010111 11111110101011101000101010010 10000010011011011010100011110
10111010010011001100111110011 10111010101011100001101111100 10111010001101001101100011101 10000010111111010111110010010
11111110100010001100111111010'''.split()
assert len(QR) == 29 and all(len(r) == 29 for r in QR)
GOLD, WHITE, CYAN, GREY = (255, 215, 90), (255, 255, 255), (90, 220, 255), (170, 170, 190)


def font(s, bold=1):
    for f in (f'/usr/share/fonts/google-noto/NotoSans-{"Bold" if bold else "Regular"}.ttf', '/usr/share/fonts/dejavu-sans-fonts/DejaVuSans-Bold.ttf'):
        if os.path.exists(f): return ImageFont.truetype(f, round(s))
    return ImageFont.load_default(round(s))


def shape(g, p, c, box, col, w, paper=False):
    """one level seen from above, in box (pixels), like the game's perspective"""
    x0, y0, x1, y1 = box; xs = [x for x, _ in p]; ys = [y for _, y in p]
    flat = max(ys) - min(ys) < 9 and not c; h = (y1 - y0) * (.62 if flat else 1)
    s = min((x1 - x0) / (max(xs) - min(xs)), h / max(1, max(ys) - min(ys)), (x1 - x0) / 13)
    cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2; mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    ny = y1 - (max(ys) - cy) * s if flat else my; vy = y0 + (y1 - y0) * .12 if flat else my
    near = lambda q: (mx + (q[0] - cx) * s, ny + (q[1] - cy) * s)
    far = lambda q: (mx + (q[0] - cx) * s * .16, vy + (q[1] - cy) * s * .16)
    S = W.segs(p, c); N = len(S); a, b = col
    for i, (q, r) in enumerate(S):
        t = .35 + .65 * abs(((2 * i / N) + .3) % 2 - 1)
        g.polygon([near(q), near(r), far(r), far(q)], fill=tuple(int(255 - (255 - z) * .35 * t) for z in a) if paper else tuple(int(z * t * .8) for z in a))
    for q, r in S:
        g.line([far(q), near(q)], fill=b, width=w); g.line([far(q), far(r)], fill=b, width=w)
    if not c: g.line([far(p[-1]), near(p[-1])], fill=b, width=w)
    for q, r in S: g.line([near(q), near(r)], fill=b, width=2 * w)


ORG = {n: (p, c) for n, p, c in W.originals()}; NEW = {n: (p, c) for n, p, c in W.SHAPES + W.SHAPES2}
ONAMES = [n.replace('"', '') for _, n in W.ORIGINAL[:32]]
CARDS = [('Tempest 2000', 'the original levels', 0, [(n, *ORG[f'web{k}']) for (k, _), n in zip(W.ORIGINAL[:32], ONAMES)]),
         ('Tempest 2026 A', '32 new levels', 1, [(n, *NEW[n]) for n in W.LEVELS]), ('Tempest 2026 B', '32 more', 2, [(n, *NEW[n]) for n in W.LEVELS2])]
CARDROWS = 204                                          # nothing below it: the level's name and the keys are printed there
CX, CY, CW, CH = 8, 16, 38, 47                          # the cells; the same numbers are in extras.s


def page():
    im = Image.new('RGB', (320 * A, 224 * A)); return im, ImageDraw.Draw(im)


def text(g, x, y, s, size, col, bold=1, right=False, mid=False):
    f = font(size * A, bold); l = g.textlength(s, font=f); g.text((x * A - (l if right else l / 2 if mid else 0), y * A), s, font=f, fill=col); return l / A


def card(k):
    title, sub, sch, L = CARDS[k]; im, g = page()
    x = text(g, 9, -1, title, 11, GOLD); text(g, 14 + x, 1, sub, 9, WHITE); text(g, 311, 1, f'< {k + 1} of 3 >', 9, CYAN, right=True)
    for i, (n, p, c) in enumerate(L):
        x, y = CX + i % 8 * CW, CY + i // 8 * CH
        g.rectangle([(x + 1) * A, (y + 1) * A, (x + CW - 1) * A, (y + CH - 1) * A], fill=(0, 0, 0), outline=(40, 40, 60), width=A // 2)
        shape(g, p, c, ((x + 5) * A, (y + 13) * A, (x + CW - 5) * A, (y + CH - 4) * A), W.SCHEMES[(i // 8 + (sch == 2)) % 5], A * 3 // 5)
        text(g, x + 4, y + 1, str(1 + i), 8.5, WHITE)
    return im


def about():
    im, g = page()
    text(g, 160, 0, 'About Tempest 2026', 17, GOLD, mid=True)
    m = 4; q = (29 + 8) * m; x, y = 8, 30                                # 4 pixels a module, quiet zone of 4 modules
    g.rectangle([x * A, y * A, (x + q) * A - 1, (y + q) * A - 1], fill=WHITE)
    for r, l in enumerate(QR):
        for c, b in enumerate(l):
            if b == '1': X, Y = x + (c + 4) * m, y + (r + 4) * m; g.rectangle([X * A, Y * A, (X + m) * A - 1, (Y + m) * A - 1], fill=(0, 0, 0))
    for i, s in enumerate(('Two new games, A and B:', '32 levels each, all with', 'names, and nine songs.')): text(g, 166, 30 + i * 14, s, 11, WHITE)
    for i, s in enumerate(('To try any level, press', 'Pause on the game type', 'screen: the level map.')): text(g, 166, 80 + i * 14, s, 11, CYAN)
    for i, s in enumerate(('Bugs, ideas, questions?', 'Scan the code, or open', 'the address below.')): text(g, 166, 130 + i * 14, s, 11, WHITE)
    text(g, 160, 182, URL.replace('https://', ''), 10, GOLD, mid=True)
    text(g, 160, 204, 'Fire: credits     Option: back', 10, GREY, mid=True)
    return im


CREDITS = {'06': ('Neon Techno', 'Drozerix'), '12': ('evil-minded', 'Zilly Mike, CC BY'), '09': ('May is 4 Her', 'Drozerix'), '10': ('Stardust Jam', 'Drozerix'), '07': ('AI Renaissance', 'Drozerix'),
           '15': ('Bitcrushed Boogie', 'potajoe, CC BY'), '01': ('11th-hour', 'Mark Knight, CC BY'), '02': ('robotsound', 'k0wax'), '14': ('ice-breaker', 'Zilly Mike, CC BY')}


def credit(f):
    return (f'Tempest 2000 tune {f[4:]}', 'Imagitec Design, 1993') if f.startswith('tune') else CREDITS[f[:2]]


def credits():
    im, g = page(); text(g, 160, 0, 'Credits', 17, GOLD, mid=True)
    text(g, 160, 26, 'Tempest 2000: Jeff Minter, Atari 1994', 11, WHITE, mid=True)
    text(g, 160, 41, 'Tempest 2026 is an unofficial, optimized version of it', 10, WHITE, mid=True)
    text(g, 160, 62, 'Songs in Tempest 2026', 12, CYAN, mid=True); k = 1
    for i, (f, l) in enumerate(M.SONGS):
        t, a = credit(f); y = 77 + i * 10.4; text(g, 48, y, f'{"AB"[k > 32]} {(k - 1) % 32 + 1}-{(k + l - 2) % 32 + 1}', 9.5, GREY, right=True); text(g, 56, y, t, 9.5, WHITE); text(g, 196, y, a, 9.5, GOLD); k += l
    text(g, 160, 204, 'Fire: how it was made     Option: back', 10, GREY, mid=True)
    return im


def made():
    im, g = page(); text(g, 160, 0, 'How it was made', 17, GOLD, mid=True); y = 27
    for h, L in (('Budfolk', ('Atari Jaguar Almanac: hardware measurements', 'jaguar-tools: jagemu, jagrun and jagcart', 'atari-jaguar.com')),
                 ('mwenge', ('the cleaned-up Tempest 2000 source code',)),
                 ('Reboot and Friends', ('the assembler rmac and the linker rln, after', 'Landon Dyer and Allan K. Pratt',)),
                 ('Claude, an AI assistant by Anthropic', ('programming, level shapes and testing with bots',)),
                 ('MiSTer FPGA, Jaguar core', ('playtesting on real screens and controllers',))):
        text(g, 14, y, h, 11, CYAN); y += 13
        for l in L: text(g, 24, y, l, 10, WHITE); y += 11.5
        y += 5
    text(g, 160, 208, 'Fire: back', 10, GREY, mid=True)
    return im


def save(im, n):
    im = im.resize((320, 224), Image.LANCZOS); v = [cry16(*(z & 0xFC for z in q)) for q in im.getdata()]
    open(f'{OUT}{n}.cry', 'wb').write(struct.pack(f'>{len(v)}H', *v))
    if n.startswith('card'):
        k = CARDROWS * 320; assert not any(v[k:]); d = pack(v[:k]); assert unpack(d, k) == v[:k]; open(f'{OUT}{n}.lz', 'wb').write(d); print(n, len(d), 'bytes packed')
    if len(sys.argv) > 2: b = Image.new('RGB', im.size); b.putdata([cry16_to_rgb(z) for z in v]); b.save(f'{sys.argv[2]}/{n}.png')


def chart(out):
    D = 300; im = Image.new('RGB', (2550, 3300), 'white'); g = ImageDraw.Draw(im); L = CARDS[1][3] + CARDS[2][3]
    def t(x, y, s, z, c=(0, 0, 0), b=1, mid=0): f = font(z, b); g.text((x - (g.textlength(s, font=f) / 2 if mid else 0), y), s, font=f, fill=c)
    t(130, 90, 'The levels of Tempest 2026', 84); t(130, 205, 'Tempest 2026 A and Tempest 2026 B: two games of 32 levels. To try any of them, press Pause on the', 36, b=0)
    t(130, 262, 'game type screen for the level map.', 36, b=0)
    m = 7; X0, Y0 = 2550 - 130 - 29 * m, 90
    for r, l in enumerate(QR):
        for c, b in enumerate(l):
            if b == '1': g.rectangle([X0 + c * m, Y0 + r * m, X0 + c * m + m - 1, Y0 + r * m + m - 1], fill=(0, 0, 0))
    w, h = 2290 // 8, 350
    for i, (n, p, c) in enumerate(L):
        x, y = 130 + i % 8 * w, 345 + i // 8 * h; g.rectangle([x, y, x + w, y + h], outline=(150, 150, 150), width=2)
        a, b = W.SCHEMES[i // 8 % 5]; shape(g, p, c, (x + 40, y + 72, x + w - 40, y + 318), (a, tuple(z // 2 for z in b)), 2, paper=True)
        t(x + 10, y + 8, f'{"AB"[i // 32]}{i % 32 + 1}', 40); t(x + 92, y + 17, n, 27, b=0)
    t(130, 3165, 'Bugs, ideas and questions: ' + URL.replace('https://', ''), 36, b=0)
    im.save(out, resolution=D); im.resize((850, 1100), Image.LANCZOS).save(out.replace('.pdf', '.png'))


if __name__ == '__main__':                               # help2026.py uses the drawing functions above
    P = [('card1', card(0)), ('card2', card(1)), ('card3', card(2)), ('about', about()), ('credits', credits()), ('made', made())]
    for n, im in P: save(im, n)
    s = ['; Written by optimized/tools/cards2026.py: where the pictures are, and the names of the original levels']
    s += [f'pic{n}:  equ ${a:X}' .replace(':  equ', ' equ') for (n, _), a in zip(P, M.pictures())]
    s += ['orgnames:'] + [f'        dc.l onam{i}' for i in range(32)] + [f'onam{i}:   dc.b "{n.lower()}",0' for i, n in enumerate(ONAMES)] + ['        .even', '']
    open(os.path.join(HERE, '../../src/cards2026.s'), 'w').write('\n'.join(s)); chart(os.path.join(HERE, '../doc/Level-chart.pdf'))
