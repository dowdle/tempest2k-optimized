"""Packing without loss for the level map's cards (16 bit pixels); mapun in src/extras.s unpacks them.

A word literals * 256 + match, then the literals, then (if match is not 0) how far back the match is, in bytes.
"""
import struct


def pack(v):
    n = len(v); heads = {}; best = [(0, 0)] * n
    for i in range(n - 1):
        L = heads.setdefault((v[i], v[i + 1]), []); b = (0, 0)
        for j in reversed(L[-400:]):
            if i - j > 32767: break
            m = 2
            while m < 255 and i + m < n and v[j + m] == v[i + m]: m += 1
            if m > b[0]:
                b = (m, i - j)
                if m == 255: break
        best[i] = b; L.append(i)
    cost = [0] * (n + 1); step = [0] * n                 # the cheapest way on from each word
    for i in range(n - 1, -1, -1):
        cost[i] = cost[i + 1] + 1; m = best[i][0]
        for l in ({m, m - 1, m // 2, 3, 2} if m >= 2 else ()):
            if 2 <= l <= m and cost[i + l] + 2 < cost[i]: cost[i] = cost[i + l] + 2; step[i] = l
    out = []; i = 0
    while i < n:
        s = i
        while i < n and not step[i] and i - s < 255: i += 1
        m = step[i] if i < n else 0
        out.append((i - s) << 8 | m); out += v[s:i]
        if m: out.append(best[i][1] * 2); i += m
    return struct.pack(f'>{len(out)}H', *out)


def unpack(d, n):
    w = struct.unpack(f'>{len(d) // 2}H', d); o = []; p = 0
    while len(o) < n:
        t = w[p]; l = t >> 8; o += w[p + 1:p + 1 + l]; p += 1 + l
        if t & 255:
            q = w[p] // 2; p += 1
            for _ in range(t & 255): o.append(o[-q])
    return o
