#!/usr/bin/env python3
"""The level maker as the Jaguar runs it: level(num) -> the web data words (as web1 in yak.s) or None. src/maker.s follows this line by line."""
import sys
ST = [(0,-2),(1,-2),(2,-2),(2,-1),(2,0),(2,1),(2,2),(1,2),(0,2),(-1,2),(-2,2),(-2,1),(-2,0),(-2,-1),(-2,-2),(-1,-2)]
ANG = [-64,-48,-32,-16,0,16,32,48,64,80,96,112,128,-112,-96,-80]     # the game's angle for each step
MIX = [0]*5 + [1]*5 + [2]*2 + [3] + [4]*3
LIMIT = 1500


class R:
    def __init__(s, n):
        s.x = n << 16 | n ^ 0x5a5a
        for i in range(4): s(1)
    def __call__(s, n): s.x = (s.x & 0xffff) * 36969 + (s.x >> 16); return (s.x & 0xffff) * n >> 16


def steps(r, n, d, bend, clamp):
    out = [d]; run = turn = 0
    while len(out) < n:
        if run == 0:
            if turn == 0 or r(3) == 0:
                run = 1 + r(2); turn = 1 + r(bend)
                if r(3) == 0: turn = -turn
            else: run = 1 + r(4); turn = 0
        d += turn; run -= 1
        if clamp: d = max(0, min(clamp, d))
        out.append(d)
    return out


def attempt(r, k, bend):
    """-> points, closed; or None"""
    if k <= 1:
        first = r(2); n = 4 + r(5)
        ds = steps(r, n, r(8), bend, 0) if k == 0 else steps(r, n, 1 + r(7), bend, 9)
        x, y = first, 0; h = [(x, y)]
        for i, d in enumerate(ds):
            x += ST[d & 15][0]; y += ST[d & 15][1]; h.append((x, y))
            if x < 1 and (k == 1 or i < n - 1): return None
        if k == 0 and x not in (0, 1): return None
        m = [(-x, y) for x, y in reversed(h)]            # left half, from the end back to the start
        if k == 1: return (m if first else m[:-1]) + h, 0
        if h[-1][0] == 0: m = m[1:]
        if first == 0: m = m[:-1]
        return h + m, 1
    if k <= 3:
        q = 4 if k == 2 else 2; s = steps(r, 2 + r(3) if k == 2 else 4 + r(5), r(16), 5, 0)
        ds = [d + 16 // q * i for i in range(q) for d in s]
    else: ds = steps(r, 9 + r(9), 1 + r(7), bend, 8)
    x = y = 0; p = [(0, 0)]
    for d in ds: x += ST[d & 15][0]; y += ST[d & 15][1]; p.append((x, y))
    return (p[:-1], 1) if k <= 3 else (p, 0)


def good(p, closed):
    n = len(p) if closed else len(p) - 1
    if not 8 <= n <= 18: return False
    xs = [x for x, _ in p]; ys = [y for _, y in p]; W = max(xs) - min(xs); H = max(ys) - min(ys)
    if W > 22 or H > 20 or W < 6 or closed and H < 6 or W + H < 18: return False
    if n < 12 and W < 16 or closed and n < 14: return False
    e = p + [p[0]]; v = [(e[i+1][0] - e[i][0], e[i+1][1] - e[i][1]) for i in range(n)]; m = n if closed else n - 1
    # corners: straight on, sharp, folded back; bends that change side
    straight = sharp = bends = change = last = 0
    for i in range(m):
        a = v[i]; b = v[i+1 if i+1 < n else 0]; dot = a[0]*b[0] + a[1]*b[1]; c = a[0]*b[1] - a[1]*b[0]
        if dot < -2: return False
        sharp += dot <= 0; straight += c == 0
        if c and i < n - 1:
            bends += 1; change += last * c < 0; last = 1 if c > 0 else -1
    if bends < 3 or change > 9: return False
    if straight < (2 if closed else 4): return False
    # lanes seen edge-on, from the middle of the screen
    cx = max(xs) + min(xs); cy = max(ys) + min(ys)
    if not closed and H < 9: cy -= 12
    thin = edge = pos = neg = 0; tot = 0
    for i in range(n):
        dx, dy = v[i]; d = (2*p[i][0] - cx)*dy - (2*p[i][1] - cy)*dx; q = 4*(dx*dx + dy*dy); tot += d
        thin += 4*d*d < 9*q; edge += 4*d*d < q; pos += d > 0; neg += d < 0
    back = neg if tot >= 0 else pos
    if edge > 2 or thin > (4 if closed else 2) or back > 4: return False
    # ends and middles of lanes that are not neighbours keep apart
    q = []
    for i in range(n): q += [(2*p[i][0], 2*p[i][1]), (2*p[i][0] + v[i][0], 2*p[i][1] + v[i][1])]
    if not closed: q.append((2*p[n][0], 2*p[n][1]))
    for i in range(3, len(q)):
        for j in range(i - 2):
            if closed and j + 2*n - i < 3: continue
            if (q[i][0]-q[j][0])**2 + (q[i][1]-q[j][1])**2 < 14: return False
    if not closed: return True
    A = abs(sum(e[i][0]*e[i+1][1] - e[i+1][0]*e[i][1] for i in range(n)))
    if A < 100: return False
    # the area inside a rubber band around it
    s = 0
    for i in range(1, n):
        if p[i][0] < p[s][0] or p[i][0] == p[s][0] and p[i][1] < p[s][1]: s = i
    h = 0; c = s
    while True:
        b = 0 if c else 1
        for i in range(n):
            if i == c: continue
            z = (p[b][0]-p[c][0])*(p[i][1]-p[c][1]) - (p[b][1]-p[c][1])*(p[i][0]-p[c][0])
            if z < 0 or z == 0 and abs(p[i][0]-p[c][0]) + abs(p[i][1]-p[c][1]) > abs(p[b][0]-p[c][0]) + abs(p[b][1]-p[c][1]): b = i
        h += p[c][0]*p[b][1] - p[b][0]*p[c][1]; c = b
        if c == s: break
    h = abs(h); notch = 100*(h - A)
    if notch < 6*h: return straight >= 8 and n >= 16 and 2*W < 3*H and 2*H < 3*W
    return sharp >= 3 or sharp == 2 and notch >= 9*h


def level(num):
    """-> (lanes, closed, words, tries) or None"""
    r = R(num); k = MIX[r(16)]; bend = 2 + r(4)
    for t in range(1, LIMIT + 1):
        a = attempt(r, k, bend)
        if a and good(*a): break
    else: return None
    p, closed = a; n = len(p) if closed else len(p) - 1
    if closed and sum(p[i][0]*p[(i+1) % n][1] - p[(i+1) % n][0]*p[i][1] for i in range(n)) > 0: p = p[::-1]
    xs = [x for x, _ in p]; ys = [y for _, y in p]; H = max(ys) - min(ys)
    dx = 8 - (min(xs) + max(xs) >> 1); dy = 14 - max(ys) if not closed and H < 9 else 8 - (min(ys) + max(ys) >> 1)
    p = [(x + dx, y + dy) for x, y in p]; e = p + [p[0]]
    best = None
    for i in range(n):
        v = (e[i][1] + e[i+1][1])*64 - abs(e[i][0] + e[i+1][0] - 16)
        if best is None or v > best: best = v; start = i
    ang = [ANG[ST.index((e[i+1][0]-e[i][0], e[i+1][1]-e[i][1]))] for i in range(n)]
    col = []
    for i in range(n):
        u = (28 * min(i, n-1-i) + n-1) // (2*(n-1)); c = num & 3
        col.append([u << 4, u, u * 17, u << 4 | 7 - u][c])
    return n, closed, [len(p) - 1, start] + [z for q in e for z in q] + [-1 if closed else 0] + ang + col, t


if __name__ == '__main__':
    import collections, webs2026 as w
    first, count, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]; S = []; T = []; no = 0
    for num in range(first, first + count):
        l = level(num)
        if not l: no += 1; continue
        n, c, d, t = l; T.append(t); k = d[0] + 1; p = [(d[2+2*i], d[3+2*i]) for i in range(k)]; assert not w.crossings(p, bool(c)), num; S.append((str(num), p, bool(c)))
    T.sort(); print('numbers', count, 'none', no, 'tries middle', T[len(T)//2], '9 of 10 under', T[len(T)*9//10], 'most', T[-1])
    w.draw(S[:60], out, ('Level maker as in the game: numbers %d on' % first, 'One after the other, nothing left out.'), cols=10)
