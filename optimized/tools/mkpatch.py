#!/usr/bin/env python3
"""Make BPS and IPS patches that turn the retail Tempest 2000 ROM into a built one,
and check them by applying them again.

usage: mkpatch.py SOURCE.j64 TARGET.j64 OUT_BASENAME
writes OUT_BASENAME.bps and OUT_BASENAME.ips
"""
import struct, sys, zlib


def bps_num(n):
    out = bytearray()
    while True:
        x = n & 0x7f
        n >>= 7
        if n == 0:
            out.append(0x80 | x)
            return out
        out.append(x)
        n -= 1


def runs(src, tgt, gap=8):
    """(start, end) ranges where tgt differs from src; ranges closer than gap are merged."""
    r = []
    i, n = 0, len(tgt)
    while i < n:
        if i < len(src) and src[i] == tgt[i]:
            i += 1
            continue
        j = i
        while j < n and not (j < len(src) and src[j] == tgt[j]):
            j += 1
        if r and i - r[-1][1] < gap:
            r[-1] = (r[-1][0], j)
        else:
            r.append((i, j))
        i = j
    return r


def pieces(tgt, a, b, least=64):
    """tgt[a:b] split into (start, end, same): same is True for a run of one byte value"""
    i = lit = a
    while i < b:
        j = i + 1
        while j < b and tgt[j] == tgt[i]:
            j += 1
        if j - i >= least:
            if i > lit:
                yield lit, i, False
            yield i, j, True
            lit = j
        i = j
    if lit < b:
        yield lit, b, False


def make_bps(src, tgt, meta=b''):
    p = bytearray(b'BPS1') + bps_num(len(src)) + bps_num(len(tgt)) + bps_num(len(meta)) + meta
    pos = tr = 0
    for a, b in runs(src, tgt):
        if a > pos:
            p += bps_num(((a - pos - 1) << 2) | 0)          # SourceRead
        for s, e, same in pieces(tgt, a, b):
            n = 1 if same else e - s
            p += bps_num(((n - 1) << 2) | 1) + tgt[s:s + n]  # TargetRead
            if same:                                         # TargetCopy of the byte just written
                d = s - tr
                p += bps_num(((e - s - 2) << 2) | 3) + bps_num(abs(d) << 1 | (d < 0))
                tr = e - 1
        pos = b
    if pos < len(tgt):
        p += bps_num(((len(tgt) - pos - 1) << 2) | 0)
    p += struct.pack('<II', zlib.crc32(src), zlib.crc32(tgt))
    p += struct.pack('<I', zlib.crc32(p))
    return bytes(p)


def apply_bps(src, p):
    assert p[:4] == b'BPS1'
    i = 4

    def num():
        nonlocal i
        d, s = 0, 1
        while True:
            x = p[i]; i += 1
            d += (x & 0x7f) * s
            if x & 0x80:
                return d
            s <<= 7
            d += s
    ss, ts, ms = num(), num(), num()
    i += ms
    assert ss == len(src) and struct.unpack('<I', p[-12:-8])[0] == zlib.crc32(src)
    assert struct.unpack('<I', p[-4:])[0] == zlib.crc32(p[:-4])
    out = bytearray()
    sr = tr = 0
    while i < len(p) - 12:
        d = num(); act, ln = d & 3, (d >> 2) + 1
        if act == 0:
            out += src[len(out):len(out) + ln]
        elif act == 1:
            out += p[i:i + ln]; i += ln
        elif act == 2:
            d2 = num(); sr += (-1 if d2 & 1 else 1) * (d2 >> 1)
            out += src[sr:sr + ln]; sr += ln
        else:
            d2 = num(); tr += (-1 if d2 & 1 else 1) * (d2 >> 1)
            for _ in range(ln):
                out.append(out[tr]); tr += 1
    assert len(out) == ts and zlib.crc32(out) == struct.unpack('<I', p[-8:-4])[0]
    return bytes(out)


def make_ips(src, tgt):
    assert len(src) <= len(tgt) <= 1 << 24
    p = bytearray(b'PATCH')
    for a, b in runs(src, tgt):
        for s, e, same in pieces(tgt, a, b):
            while s < e:
                if s == 0x454F46:                            # this offset reads as "EOF": start one byte earlier
                    p += (s - 1).to_bytes(3, 'big') + b'\0\2' + tgt[s - 1:s + 1]
                    s += 1
                    continue
                n = min(e - s, 0xFFFF)
                p += s.to_bytes(3, 'big')
                p += b'\0\0' + n.to_bytes(2, 'big') + tgt[s:s + 1] if same else n.to_bytes(2, 'big') + tgt[s:s + n]
                s += n
    return bytes(p + b'EOF')


def apply_ips(src, p):
    out = bytearray(src)
    assert p[:5] == b'PATCH'
    i = 5
    while p[i:i + 3] != b'EOF':
        o = int.from_bytes(p[i:i + 3], 'big'); n = int.from_bytes(p[i + 3:i + 5], 'big'); i += 5
        if n:
            d = p[i:i + n]; i += n
        else:                                                 # a run of one byte
            d = p[i + 2:i + 3] * int.from_bytes(p[i:i + 2], 'big'); i += 3
        out[o:o + len(d)] = d
    return bytes(out)


if __name__ == '__main__':
    src = open(sys.argv[1], 'rb').read(); tgt = open(sys.argv[2], 'rb').read(); base = sys.argv[3]
    bps = make_bps(src, tgt); ips = make_ips(src, tgt)
    assert apply_bps(src, bps) == tgt and apply_ips(src, ips) == tgt
    open(base + '.bps', 'wb').write(bps); open(base + '.ips', 'wb').write(ips)
    print(f'{base}: bps {len(bps)} bytes, ips {len(ips)} bytes; source crc32 {zlib.crc32(src):08x}, '
          f'target crc32 {zlib.crc32(tgt):08x}; both verified')
