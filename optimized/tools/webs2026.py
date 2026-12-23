#!/usr/bin/env python3
"""Candidate level shapes for Tempest 2026, on the game's own web grid, and a picture of them.

usage: webs2026.py OUT.png [--originals]     (reads ../../src/yak.s for the original webs)
       webs2026.py OUT.png --levels          (the new shapes in level order)
       webs2026.py OUT.png --second          (candidates for the second set)
       webs2026.py --asm                     (writes ../../src/webs2026*.s, for the switch NEWWEBS)
A shape is a list of whole-number points (x to the right, y down, as in yak.s web1..web37);
each step between two points is one lane. The game's limit seen in the originals: 18 lanes.
"""
import math, os, re, sys
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.realpath(__file__))
SRC = os.path.join(HERE, '../../src/yak.s')


def originals():
    t = open(SRC, encoding='latin-1').read(); i = t.index('\nweb1:'); out = []
    for n in range(1, 38):
        a = t.index(f'\nweb{n}:', i); v = []
        for l in t[a:a + 6000].split('\n')[1:]:
            m = re.search(r'dc\.w\s+(.*)', l.split(';')[0])
            if m:
                v += [int(x[1:], 16) if x[0] == '$' else int(x) for x in m[1].replace(' ', '').split(',') if x]
        k = v[0] + 1; p = [(v[2 + 2 * j], v[3 + 2 * j]) for j in range(k + 1)]
        closed = v[2 + 2 * (k + 1)] != 0
        out.append((f'web{n}', p[:k], closed))
    return out


# Every lane of the original webs is 2.0 to 2.8 units long (the claw and the enemies are drawn to that
# size), which leaves 16 steps. They are named like the hours of a clock, with a b c d between them.
STEP = {12: (0,-2), 1: (1,-2), 'a': (2,-2), 2: (2,-1), 3: (2,0), 4: (2,1), 'b': (2,2), 5: (1,2),
        6: (0,2), 7: (-1,2), 'c': (-2,2), 8: (-2,1), 9: (-2,0), 10: (-2,-1), 'd': (-2,-2), 11: (-1,-2)}


def walk(s, x=0, y=0):
    p = [(x, y)]
    for k in s.split():
        dx, dy = STEP[int(k) if k.isdigit() else k]; x += dx; y += dy; p.append((x, y))
    return p


def place(p):
    """the middle of the shape at y 8, and at x 8 unless it is symmetric about x 0 already"""
    xs = [x for x, _ in p]; ys = [y for _, y in p]
    dx = 8 - (min(xs) + max(xs)) // 2; dy = 8 - (min(ys) + max(ys)) // 2
    return [(x + dx, y + dy) for x, y in p]


def ring(s):
    p = walk(s); assert p[-1] == p[0], ('does not close', s, p[-1])
    return place(p[:-1])


def line(s):
    return place(walk(s))


def sym(s, first, closed):
    """right half of a shape; first 0: starts in a point on the axis, 1: in a lane across it"""
    h = walk(s, first); l = [(-x, y) for x, y in reversed(h)]
    if closed: assert h[-1][0] in (0, 1), ('does not close', s, h[-1])
    if closed and h[-1][0] == 0: l = l[1:]
    if not first: l = l[:-1]
    return place(h + l if closed else l + h)


C, O = True, False
SHAPES = [
 # rings
 ('Heart', sym('1 2 b 6 7 c c', 0, C), C),
 ('Shamrock', sym('b 6 c 3 b 6 c 10', 1, C), C),
 ('Hourglass', sym('3 5 7 c b 5 7 9', 1, C), C),
 ('Crescent', ring('9 8 c 7 6 5 b 4 3 d 11 12 12 1 a'), C),
 ('Fish', ring('a 2 3 4 4 a 6 6 6 d 8 8 9 10 d'), C),
 ('Rocket', sym('5 5 6 6 5 5 10 9', 0, C), C),
 ('Crown', sym('5 5 1 1 6 6 6 8 9', 0, C), C),
 ('Bat', sym('1 5 2 2 5 7 10 8 8', 0, C), C),
 ('Hexagon', sym('3 5 5 5 7 7 7 9', 1, C), C),
 ('Gem', sym('3 3 b c c c', 0, C), C),
 ('Keyhole', sym('b 6 c 5 5 5 9 9', 1, C), C),
 ('Bell', sym('b 6 6 b 9 9 7', 1, C), C),
 ('Butterfly', sym('1 2 4 6 c 5 7 10 11', 0, C), C),
 ('Lightning', ring('9 9 7 7 3 7 7 3 3 1 1 9 1 1'), C),
 ('Saw blade', ring('12 12 b 3 3 3 c 6 6 6 d 9 9 9 a 12'), C),
 ('Six points', sym('5 3 7 5 9 7', 0, C), C),
 ('Mushroom', sym('4 b 6 10 7 6 5 9', 1, C), C),
 ('Saucer', sym('b 4 4 8 8 9', 1, C), C),
 ('Hungry', ring('2 a d 10 8 c 7 6 5 b 4 2 a d 10'), C),
 ('Bean', sym('4 b 6 7 9 d', 1, C), C),
 ('House', sym('b b b 9 6 6 9 9', 0, C), C),
 ('Slant', ring('3 3 3 3 7 7 7 7 9 9 9 9 1 1 1 1'), C),
 ('Goblet', sym('3 3 6 c 7 6 b 9', 0, C), C),
 # the year
 ('Two', line('1 2 3 4 5 7 c c c 3 3 3 3'), O),
 ('Zero', sym('b 5 6 6 6 7 c', 1, C), C),
 ('Six', line('8 c 7 7 6 5 4 3 2 1 11 10 9'), O),
 # open
 ('Three valleys', sym('2 1 5 4 2 1', 1, O), O),
 ('Stairs', line('3 6 3 6 3 6 3 6 3 6 3 6 3'), O),
 ('Pyramid steps', sym('6 3 6 3 6 3 6', 1, O), O),
 ('Gull', sym('a 2 3 4 b 5', 0, O), O),
 ('Omega', sym('4 b 6 7 7 3 3', 1, O), O),
 ('Question', line('1 2 3 4 5 7 c 7 6 6 6'), O),
 ('Snake', line('10 9 8 7 5 4 4 5 7 8 9 10'), O),
 ('Zed', line('3 3 3 3 3 c c c c c 3 3 3 3 3'), O),
 ('Square spiral', line('3 12 12 9 9 9 6 6 6 6 3 3 3 3 3 12 12'), O),
 ('Saw', line('1 5 1 5 1 5 1 5 1 5 1 5 1 5 1 5'), O),
 ('Twin peaks', sym('1 1 3 5 5 5 5', 0, O), O),
 ('Loop', sym('b 6 c 8 8 9 9', 1, O), O),
 ('Ribbon', sym('b 6 c c 7 7 7', 1, O), O),
 ('Bathtub', sym('3 3 3 1 12 12 3', 1, O), O),
]


# candidates for the second set of 32; numbered on from the first picture's 40
SHAPES2 = [
 ('Shield', sym('3 3 6 6 7 c c', 1, C), C),
 ('Arrow', ring('3 3 12 b b c c 12 9 9 12 12'), C),
 ('Apple', sym('1 3 b 6 6 7 8 10', 0, C), C),
 ('Bowler hat', sym('4 6 6 3 7 9 9', 1, C), C),
 ('Bottle', sym('6 6 5 5 6 6 6 9', 1, C), C),
 ('Light bulb', sym('b 5 6 7 c 6 6', 1, C), C),
 ('Star', sym('5 3 3 c 5 5 10 10', 0, C), C),
 ('X', sym('a b c b c d', 0, C), C),
 ('Bow tie', sym('a 2 6 6 6 6 10 d', 0, C), C),
 ('Tooth', sym('2 4 6 6 7 7 11 11', 0, C), C),
 ('Fir tree', sym('5 b 9 b 4 9 9 6', 0, C), C),
 ('Chevron', ring('b b a a 3 c c c d d d 3'), C),
 ('Airplane', sym('6 b b 10 10 6 b 9', 1, C), C),
 ('Spade', sym('b b 5 c 10 6 4 9', 0, C), C),
 ('Pickaxe', sym('4 4 5 10 9 7 6 6', 1, C), C),
 ('Bucket', sym('3 3 7 7 7 7', 1, C), C),
 ('Skull', sym('3 b 6 c 6 9', 1, C), C),
 ('Invader', sym('1 4 6 b 7 10 7 10', 1, C), C),
 ('Flag', ring('2 4 2 4 6 6 6 10 8 10 8 12 12 12'), C),
 ('T', sym('3 3 6 9 9 6 6 6', 1, C), C),
 ('Boot', ring('3 3 6 6 b 6 9 9 9 12 12 12 12'), C),
 ('Ghost', sym('b 5 6 6 6 10 8', 1, C), C),
 ('Umbrella', sym('4 b 5 10 8 6 6', 0, C), C),
 ('Lozenge', sym('4 4 4 8 8 8', 0, C), C),
 ('Ice cream', sym('3 b 6 9 7 7 7', 1, C), C),
 ('Magnet', sym('a 12 3 6 6 c 9', 1, C), C),
 ('Anvil', sym('3 3 c c 6 b 9', 1, C), C),
 ('Ziggurat', sym('6 3 6 3 6 9 9', 1, C), C),
 # open
 ('Three', line('2 4 5 c 4 5 7 8 10'), O),
 ('Battlements', line('3 12 3 6 3 12 3 6 3 12 3 6 3'), O),
 ('Volcano', sym('1 3 5 5 4 4', 1, O), O),
 ('Chalice', sym('2 1 12 12 1 3', 1, O), O),
 ('Vase', sym('2 a 12 11 d 2', 1, O), O),
 ('Spike', sym('5 5 5 5 3 3 3 3', 0, O), O),
 ('Heartbeat', line('3 3 1 1 5 5 5 5 1 1 3 3'), O),
 ('Cane', line('12 a 3 b 6 6 6 6 6'), O),
 ('Sigma', line('9 9 9 b b c c 3 3 3'), O),
 ('Hooks', line('12 1 3 5 6 6 6 5 3 1 12'), O),
 ('Canyon', line('3 3 5 5 5 3 1 1 1 3 3'), O),
 ('Hill', sym('4 5 5 4 3 3', 1, O), O),
]


def segs(p, closed):
    return list(zip(p, p[1:] + p[:1] if closed else p[1:]))


def crossings(p, closed):
    s = segs(p, closed); n = 0
    o = lambda a, b, c: (b[0]-a[0])*(c[1]-a[1]) - (b[1]-a[1])*(c[0]-a[0])
    for i in range(len(s)):
        for j in range(i + 2, len(s)):
            if closed and i == 0 and j == len(s) - 1: continue
            (a, b), (c, d) = s[i], s[j]
            if o(a,b,c)*o(a,b,d) < 0 and o(c,d,a)*o(c,d,b) < 0: n += 1
    return n


def dense(p, closed):
    q = []
    for a, b in segs(p, closed):
        q += [(a[0]+(b[0]-a[0])*k/6, a[1]+(b[1]-a[1])*k/6) for k in range(6)]
    if not closed: q.append(p[-1])
    x0, x1 = min(x for x,_ in q), max(x for x,_ in q); y0, y1 = min(y for _,y in q), max(y for _,y in q)
    s = max(x1-x0, y1-y0)
    return [((x-(x0+x1)/2)/s, (y-(y0+y1)/2)/s) for x, y in q]


def apart(a, b):
    """how different two shapes look: mean distance between outlines, in % of their size"""
    m = 9
    for f in (1, -1):
        c = [(f*x, y) for x, y in b]
        m = min(m, max(sum(min(math.dist(p, q) for q in c) for p in a)/len(a), sum(min(math.dist(p, q) for q in a) for p in c)/len(c)))
    return 100 * m


def check(shapes, also=()):
    org = [(n, dense(p, c)) for n, p, c in originals() + list(also)]; seen = []
    for k, (n, p, c) in enumerate(shapes, 1):
        L = [math.dist(a, b) for a, b in segs(p, c)]; d = dense(p, c); bad = []
        near = min((apart(d, e), m) for m, e in org + seen); seen.append((n, d))
        if len(L) > 18: bad.append(f'{len(L)} lanes')
        if min(L) < 1.9 or max(L) > 2.9: bad.append(f'lanes {min(L):.1f}..{max(L):.1f}')
        if not all(-4 <= x <= 20 and -3 <= y <= 18 for x, y in p): bad.append('off the grid')
        if len(set(p)) < len(p): bad.append('repeated point')
        x = crossings(p, c)
        if len(shapes) > 1 and x != (n in ('Loop', 'Ribbon')): bad.append(f'crosses {x}')
        if near[0] < 3.6: bad.append('like ' + near[1])
        print(f'{k:2} {n:14} {len(L):2} lanes {"ring" if c else "open"} {min(L):.1f}..{max(L):.1f} nearest {near[1]} {near[0]:.1f}', '  <-- ' + ', '.join(bad) if bad else '')


DROPPED = {'Crown', 'Bat', 'Mushroom', 'Hungry', 'Goblet', 'Saw', 'Twin peaks', 'Ribbon'}
# levels 1 to 32 (and again 33 to 64, 65 to 96): easy ones first, few lanes or crossing lanes last
LEVELS = ['Heart', 'Butterfly', 'Two', 'Zero', 'Six', 'Bathtub', 'Hexagon', 'Bell',
          'Slant', 'Three valleys', 'House', 'Shamrock', 'Fish', 'Omega', 'Crescent', 'Rocket',
          'Bean', 'Stairs', 'Saucer', 'Keyhole', 'Snake', 'Hourglass', 'Gull', 'Lightning',
          'Zed', 'Saw blade', 'Pyramid steps', 'Loop', 'Question', 'Square spiral', 'Gem', 'Six points']
DROPPED2 = {'X', 'Fir tree', 'Chevron', 'Airplane', 'T', 'Three', 'Battlements', 'Cane'}
# levels 33 to 64
LEVELS2 = ['Shield', 'Apple', 'Light bulb', 'Bow tie', 'Skull', 'Volcano', 'Tooth', 'Ice cream',
           'Flag', 'Ghost', 'Bucket', 'Chalice', 'Spade', 'Bowler hat', 'Vase', 'Bottle',
           'Umbrella', 'Magnet', 'Star', 'Canyon', 'Arrow', 'Anvil', 'Invader', 'Hill',
           'Ziggurat', 'Heartbeat', 'Pickaxe', 'Sigma', 'Boot', 'Spike', 'Hooks', 'Lozenge']
# the original list (slots 0 to 47), as the game copies it to RAM; the new webs are slots 48 to 111
SLOTS = [5,11,1,2,9,3,12,7,13,4,14,10,15,6,16,8, 5,11,1,2,9,3,18,19,20,4,14,10,17,6,16,22,
         24,23,27,25,21,28,29,30,32,33,34,35,36,37,26,31]
GAPSIZE = 37322                            # images_sounds.s: leftover pieces of an old tune


def area(p):
    return sum(a[0]*b[1] - b[0]*a[1] for a, b in zip(p, p[1:] + p[:1]))


def asm(names, first=1):
    """the shapes as the game's web data: lanes, start lane, points, ring or open, lane angles, lane colors"""
    byname = {n: (p, c) for n, p, c in SHAPES + SHAPES2}
    circle = next(p for n, p, c in originals() if n == 'web5')
    out = ['; Level shapes of Tempest 2026, written by optimized/tools/webs2026.py --asm. Same format as web1 in yak.s.', '']
    for k, n in enumerate(names, first):
        p, c = byname[n]
        if c and area(p) * area(circle) < 0: p = p[::-1]             # rings run counter-clockwise
        ys = [y for _, y in p]
        if not c and max(ys) - min(ys) < 9: p = [(x, y + 14 - max(ys)) for x, y in p]   # low ones sit low, as web1 and web12
        S = segs(p, c); N = len(S)
        # start in the lowest lane, the one nearest the middle
        start = max(range(N), key=lambda i: (S[i][0][1] + S[i][1][1], -abs(S[i][0][0] + S[i][1][0] - 16)))
        # multiples of 16: a flipper turns in steps until it is exactly at this angle
        ang = [round(math.atan2(b[1]-a[1], b[0]-a[0]) * 128 / math.pi / 16) * 16 for a, b in S]
        up = [round(7 * (1 - abs(2*i/(N-1) - 1))) for i in range(N)]
        col = [(u << 4, u, u * 17, (u << 4) | (7 - u))[k % 4] for u in up]
        w = lambda v: [f'        dc.w {",".join(map(str, v[i:i+16]))}' for i in range(0, len(v), 16)]
        q = [z for xy in p + [p[0]] for z in xy] + [-1 if c else 0]
        out += [f'webn{k}:  dc.w {len(p)-1},{start}          ;{n.lower()}', *w(q), *w(ang), *w(col), '']
    return '\n'.join(out)


MAKERWEBS = ['    .if ^^defined MAKER', '    .else', 'MAKER equ 0', '    .endif', '    .if MAKER', '        dc.l $AC000,$AC0A0,$AC140,$AC1E0,$AC280    ; mkraw in maker.s: the webs of the level maker', '    .endif']


def write_asm():
    assert len(set(LEVELS)) == 32 and not DROPPED & set(LEVELS) and {n for n, _, _ in SHAPES} == DROPPED | set(LEVELS)
    assert len(set(LEVELS2)) == 32 and not DROPPED2 & set(LEVELS2) and {n for n, _, _ in SHAPES2} == DROPPED2 | set(LEVELS2)
    src = open(SRC, encoding='latin-1').read(); a = src.index('romstart:')
    lst = [int(x) for l in src[a:].split('\n') if 'dc.l web' in l for x in re.findall(r'web(\d+)', l)][:48]
    assert lst == SLOTS, lst
    body = asm(LEVELS + LEVELS2); words = sum(l.split(';')[0].count(',') + 1 for l in body.split('\n') if 'dc.w' in l)
    slots = [f'web{n}' for n in SLOTS] + [f'webn{i}' for i in range(1, 65)]; used = sorted(set(SLOTS))
    names = [n.lower() for n in LEVELS + LEVELS2]; size = words * 2 + 4 * 113 + 4 * 64 + sum(len(n) + 1 for n in names); size += size & 1; rest = GAPSIZE - size
    out = [f'        .extern web{n}' for n in used] + ['        .globl webs26', '        .globl webnames', 'webs26top:', body, '; the webs by slot: 0 Traditional and Plus, 16 Tempest 2000, 48 Tempest 2026', 'webs26:']
    out += ['        dc.l ' + ','.join(slots[i:i+8]) for i in range(0, 112, 8)] + MAKERWEBS + ['        dc.l 0', 'webnames:'] + [f'        dc.l wnam{i}' for i in range(1, 65)]
    out += [f'wnam{i}:  dc.b "{n}",0' for i, n in enumerate(names, 1)] + ['        .even',
            f'webs26end:', f'        dcb.b {GAPSIZE}-(webs26end-webs26top),$ff    ; free: nothing reads it', '']
    d = os.path.join(HERE, '../../src/')
    open(d + 'webs2026.s', 'w').write('\n'.join(out))
    open(d + 'webs2026g.s', 'w').write('; for webs2026.s, written by webs2026.py\n' + ''.join(f'        .globl web{n}\n' for n in used))
    print(f'64 webs, their names and the list: {size} bytes of the gap, {rest} left')


# original levels 1 to 32 (slots 16 to 47 of the list the game copies to RAM), then those only the other modes use.
# In quotes: the names in the comments of yak.s.
ORIGINAL = [(5,'"circle"'),(11,'"square"'),(1,'Flat'),(2,'"v"'),(9,'"triangle"'),(3,'U'),(18,'"lemon"'),(19,'"long wide v"'),
            (20,'"giraffe\'s neck"'),(4,'"clover"'),(14,'Arch'),(10,'"cross"'),(17,'"wobbly u"'),(6,'Crooked v'),(16,'Yak\'s head'),(22,'"tiny star"'),
            (24,'"big oval"'),(23,'"spiraloid"'),(27,'"pentagon"'),(25,'"hook"'),(21,'"tiny nut"'),(28,'"inverted bird"'),(29,'"D"'),(30,'"curved L"'),
            (32,'"diagonal"'),(33,'"cat\'s head"'),(34,'"teardrop"'),(35,'"crinkly L"'),(36,'"kiss of death"'),(37,'"backwards C"'),(26,'"diffy tiny star"'),(31,'"mouse pointer"'),
            (12,'"w"'),(7,'Peanut'),(13,'"sine wave"'),(15,'"arrowhead"'),(8,'Figure eight')]


SCHEMES = [((20,40,190),(60,110,255)), ((110,15,150),(255,60,60)), ((150,20,20),(255,170,40)), ((15,110,40),(90,255,120)), ((0,95,120),(70,230,255))]


def draw(shapes, out, title, cols=8, label=lambda k: str(k)):
    W, H, A = 300, 312, 2; rows = -(-len(shapes) // cols); top = 92
    im = Image.new('RGB', (W * cols * A, (H * rows + top) * A), (6, 6, 12)); g = ImageDraw.Draw(im)
    def font(s, bold=1):
        for f in (f'/usr/share/fonts/google-noto/NotoSans-{"Bold" if bold else "Regular"}.ttf', '/usr/share/fonts/dejavu-sans-fonts/DejaVuSans-Bold.ttf'):
            if os.path.exists(f): return ImageFont.truetype(f, s * A)
        return ImageFont.load_default(s * A)
    g.text((18*A, 12*A), title[0], font=font(30), fill=(255,225,120)); g.text((18*A, 54*A), title[1], font=font(16, 0), fill=(190,190,205))
    for k, (n, p, c) in enumerate(shapes):
        ox, oy = k % cols * W, k // cols * H + top
        g.rectangle([(ox+5)*A, (oy+5)*A, (ox+W-5)*A, (oy+H-5)*A], fill=(0,0,0), outline=(45,45,62), width=A)
        s = min(13, 262/(max(x for x,_ in p)-min(x for x,_ in p)), 222/max(1, max(y for _,y in p)-min(y for _,y in p)))
        cx = (min(x for x,_ in p)+max(x for x,_ in p))/2; cy = (min(y for _,y in p)+max(y for _,y in p))/2
        flat = max(y for _,y in p)-min(y for _,y in p) < 9 and not c
        near = lambda q: ((ox+W/2+(q[0]-cx)*s)*A, (oy+168+(q[1]-cy)*s+(26 if flat else 0))*A)
        v = (ox+W/2, oy+168-(40 if flat else 0))
        far = lambda q: ((v[0]+(q[0]-cx)*s*.16)*A, (v[1]+(q[1]-cy)*s*.16)*A)
        a, b = SCHEMES[k // cols % len(SCHEMES)]; S = segs(p, c); N = len(S)
        for i, (q, r) in enumerate(S):
            t = .35 + .65 * abs(((2*i/N)+.3) % 2 - 1)
            g.polygon([near(q), near(r), far(r), far(q)], fill=tuple(int(z*t*.75) for z in a))
        for q, r in S:
            g.line([far(q), near(q)], fill=b, width=A); g.line([near(q), near(r)], fill=b, width=2*A); g.line([far(q), far(r)], fill=b, width=A)
        if not c: g.line([far(p[-1]), near(p[-1])], fill=b, width=A)
        g.text(((ox+14)*A, (oy+9)*A), label(k+1), font=font(22), fill=(255,255,255))
        g.text(((ox+50)*A, (oy+13)*A), n, font=font(16), fill=(255,225,120))
        l = f'{N} lanes, {"ring" if c else "open"}'; f = font(13, 0)
        g.text(((ox+W-14)*A - g.textlength(l, font=f), (oy+15)*A), l, font=f, fill=(165,165,185))
    im.resize((im.width//A, im.height//A), Image.LANCZOS).save(out)


if __name__ == '__main__':
    if '--asm' in sys.argv:
        write_asm()
    elif '--originals' in sys.argv:
        o = originals(); L = [math.dist(a, b) for _, p, c in o for a, b in segs(p, c)]; L.sort()
        print('original lanes: count', min(len(segs(p, c)) for _, p, c in o), '..', max(len(segs(p, c)) for _, p, c in o), 'length', [round(L[int(len(L)*q)], 1) for q in (0, .02, .5, .98, .999)])
        w = {n: (p, c) for n, p, c in o}
        draw([(name, *w[f'web{n}']) for n, name in ORIGINAL], sys.argv[1], ('Tempest 2000: the original levels',
             'Numbers are the levels in Tempest 2000 mode; from 33 on they repeat. The last five (*) appear only in Traditional, Plus or Duel. '
             'Names in quotes are from the comments in the original source.'), label=lambda k: str(k) if k <= 32 else '*')
    elif '--levels' in sys.argv:
        w = {n: (p, c) for n, p, c in SHAPES + SHAPES2}
        draw([(n, *w[n]) for n in LEVELS + LEVELS2], sys.argv[1], ('Tempest 2026: the new levels', 'In level order; from 65 on they repeat.'))
    elif '--second' in sys.argv:
        check(SHAPES2, [s for s in SHAPES if s[0] not in DROPPED])
        draw(SHAPES2, sys.argv[1], ('Tempest 2026: 40 candidates for the second set of levels', 'Numbers for picking (41 to 80, so they cannot be mixed up with the first picture). Drawn from the exact points the game would use; the colors are only for this picture.'), label=lambda k: str(k + 40))
    else:
        check(SHAPES)
        draw(SHAPES, sys.argv[1], ('Tempest 2026: 40 candidate level shapes', 'Numbers for picking. Drawn from the exact points the game would use; the colors are only for this picture.'))
