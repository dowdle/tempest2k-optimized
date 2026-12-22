#!/usr/bin/env python3
"""Draw the "2026" of the title screen (build switch TITLE2026=1).

The retail "2000" (images/beasty7.cry) has marble spilling over its gold outline, gaps in
the outline and a dark fringe. This draws the digits as clean shapes in the same places and
sizes: one closed gold rim, the marble of the retail digits inside, and nothing (0, which is
transparent) outside. All other pictures in the file stay as they are.

usage: make_2026.py JAGUAR_TOOLS_SOURCE [PREVIEW.png]
JAGUAR_TOOLS_SOURCE: Budfolk's jaguar-tools (for tools/jagimg.py, the CRY conversion)
reads src/images/beasty7.cry, writes src/images/beasty7-2026.cry
"""
import os, struct, sys
import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.join(sys.argv[1], 'tools'))
from jagimg import cry16, cry16_to_rgb

IMG = os.path.join(os.path.dirname(os.path.realpath(__file__)), '../../src/images/')
X0, Y0, W, H = 4, 84, 197, 65          # what 'versionscreen' copies to the screen
S = 8                                  # drawing scale
RIM = 1.6                              # width of the gold rim in pixels
LEFT = (5, 55, 105, 156)               # left edge of each digit in the picture; top = 85
TOP = 85


def curve(pts):
    """[(x, y)] line points and [(c1), (c2), (end)] Bezier curves -> dense points"""
    out = [pts[0]]
    for p in pts[1:]:
        a = np.array(out[-1], float)
        if isinstance(p, list):
            b, c, d = (np.array(q, float) for q in p)
            for t in np.linspace(0, 1, 40)[1:]:
                out.append(tuple((1-t)**3*a + 3*(1-t)**2*t*b + 3*(1-t)*t*t*c + t**3*d))
        else:
            n = max(2, int(np.hypot(*(np.array(p) - a)) * 3))
            out += [tuple(a + (np.array(p) - a) * i / n) for i in range(1, n + 1)]
    return out


def box(x0, y0, x1, y1, r):
    k = r * .4477                       # rounded rectangle, circle arcs as Bezier curves
    return curve([(x0 + r, y0), (x1 - r, y0), [(x1 - k, y0), (x1, y0 + k), (x1, y0 + r)],
                  (x1, y1 - r), [(x1, y1 - k), (x1 - k, y1), (x1 - r, y1)],
                  (x0 + r, y1), [(x0 + k, y1), (x0, y1 - k), (x0, y1 - r)],
                  (x0, y0 + r), [(x0, y0 + k), (x0 + k, y0), (x0 + r, y0)]])


ZERO = (box(0, 0, 44, 63, 20.5), [box(13, 12.5, 31, 51, 8.5)])
SIX = (curve([(20.5, 0), (23.5, 0), [(35.5, 0), (43.5, 8.5), (43.5, 20.5)], (30.5, 20.5),
              [(30.5, 15), (27, 12.5), (22, 12.5)], [(16.5, 12.5), (13, 16), (13, 21)], (13, 27.5),
              [(16, 25), (20, 24), (24, 24)], [(36, 24), (44, 31.5), (44, 42.5)], (44, 43.5),
              [(44, 55), (35.5, 63), (23.5, 63)], (20.5, 63), [(8.5, 63), (0, 54.5), (0, 42.5)],
              (0, 20.5), [(0, 8.5), (8.5, 0), (20.5, 0)]]),
       [box(13, 36, 31, 51, 7.4)])
TWO = (curve([(7.5, 32.5), [(2.5, 29), (0, 24.5), (0, 19.5)], [(0, 8), (8.5, 0), (20.5, 0)],
              [(32.5, 0), (41, 8), (41, 19.5)], [(41, 26), (38, 30.5), (33.5, 34.5)], (20.5, 46.5), (20.5, 50),
              (42, 50), (42, 63), (6, 63), [(2.5, 63), (0, 60.5), (0, 57)], [(0, 53), (1.5, 50.5), (4.5, 47.5)],
              (24, 28.5), [(26.8, 25.8), (28, 23.5), (28, 19.8)], [(28, 15.3), (25, 12.5), (20.5, 12.5)],
              [(16, 12.5), (13.3, 15.3), (13.3, 19.5)], [(13.3, 22), (14.2, 24), (15.5, 25.3)], (7.5, 32.5)]), [])


def shape(digit, left):
    """coverage of the whole digit and of its inside (without the rim), W x H"""
    full = Image.new('L', (W * S, H * S)); inner = None
    d = ImageDraw.Draw(full)
    def tr(c): return [((x + left - X0) * S, (y + TOP - Y0) * S) for x, y in c]
    d.polygon(tr(digit[0]), fill=255)
    for h in digit[1]:
        d.polygon(tr(h), fill=0)
    inner = full.copy(); d = ImageDraw.Draw(inner); r = RIM * S
    for c in [digit[0]] + digit[1]:
        for x, y in tr(c):
            d.ellipse((x - r, y - r, x + r, y + r), fill=0)
    return [np.asarray(i.resize((W, H), Image.BOX), float) / 255 for i in (full, inner)]


raw = open(IMG + 'beasty7.cry', 'rb').read()
px = list(struct.unpack(f'>{len(raw)//2}H', raw))
src = np.array([[cry16_to_rgb(px[(Y0 + y) * 320 + X0 + x]) for x in range(W)] for y in range(H)], float)


def marble(old, left):
    """the retail digit's marble, continued smoothly under its rim, into its holes and around it"""
    full, _ = shape(old, left)
    m = Image.fromarray((full > .99).astype('uint8') * 255)
    from PIL import ImageFilter
    good = np.asarray(m.filter(ImageFilter.MinFilter(7))) > 0      # 3 pixels inside: no old outline
    t = np.where(good[..., None], src, 0.); t[~good] = src[good].mean(0)
    for _ in range(600):
        p = np.pad(t, ((1, 1), (1, 1), (0, 0)), 'edge')
        t[~good] = ((p[:-2, 1:-1] + p[2:, 1:-1] + p[1:-1, :-2] + p[1:-1, 2:]) / 4)[~good]
    return t


out = np.zeros((H, W, 3))
gy, gx = np.mgrid[0:H, 0:W]
for new, old, left in zip((TWO, ZERO, TWO, SIX), (TWO, ZERO, ZERO, ZERO), LEFT):
    full, inside = shape(new, left)
    t = marble(old, left)
    t = np.clip(t * 1.08 + 6, 0, 255)
    # rim: cream at the top left to gold at the bottom right
    f = np.clip(((gx + X0 - left) / 44 + (gy + Y0 - TOP) / 63) / 2, 0, 1)[..., None]
    gold = np.array([255, 243, 214]) * (1 - f) + np.array([232, 176, 104]) * f
    a = np.divide(inside, np.maximum(full, 1e-6))[..., None]
    c = t * a + gold * (1 - a)
    on = full >= .5                    # an edge pixel is the rim's colour or nothing: no dark fringe
    c = c * (.72 + .28 * np.clip((full - .5) * 2, 0, 1))[..., None]
    out[on] = c[on]
for y in range(H):
    for x in range(W):
        px[(Y0 + y) * 320 + X0 + x] = cry16(*(int(v) for v in np.clip(out[y, x], 0, 255)))
open(IMG + 'beasty7-2026.cry', 'wb').write(struct.pack(f'>{len(px)}H', *px))
if len(sys.argv) > 2:
    p = Image.new('RGB', (W, H * 2 + 4), (0, 40, 90))
    for k, im in enumerate((src, None)):
        for y in range(H):
            for x in range(W):
                v = tuple(int(c) for c in src[y, x]) if k == 0 else cry16_to_rgb(px[(Y0 + y) * 320 + X0 + x])
                if any(v): p.putpixel((x, y + k * (H + 4)), v)
    p.resize((W * 8, (H * 2 + 4) * 8), 0).save(sys.argv[2])
