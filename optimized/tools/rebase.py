#!/usr/bin/env python3
"""Rebase the 68000 code region of a Tempest 2000 build to run from RAM.

usage: rebase.py ROM.TX RAM.TX OUT.TX START END RAMBASE
ROM.TX: text linked at $802000 (the cartridge). RAM.TX: the same objects linked at RAMBASE.
Every longword (at even offsets) where RAM.TX - ROM.TX == RAMBASE - $802000 is a reference
to a text label; those pointing into [START, END) are rebased to RAMBASE, all others (pictures,
sounds, the extras after them) keep their cartridge address. The loader copies [START, END).
"""
import struct, sys
a = bytearray(open(sys.argv[1], 'rb').read()); b = open(sys.argv[2], 'rb').read()
start, end, ram = (int(x, 16) for x in sys.argv[4:7])
assert len(a) == len(b)
D = (ram - 0x802000) & 0xffffffff
n_code = n_kept = 0; i = 0
while i + 4 <= len(a):
    va, = struct.unpack_from('>I', a, i); vb, = struct.unpack_from('>I', b, i)
    if va != vb and (vb - va) & 0xffffffff == D:
        if start <= va < end:
            struct.pack_into('>I', a, i, va - 0x802000 + ram); n_code += 1
        else:
            n_kept += 1
        i += 4
    else:
        i += 2
# every other difference must be explained: compare the remaining bytes
left = sum(1 for k in range(len(a)) if a[k] != b[k])
open(sys.argv[3], 'wb').write(a)
print(f'rebase: {n_code} references into the code region moved to RAM, {n_kept} kept in the cartridge; '
      f'{left} bytes still differ from the RAM link (references to cartridge data)')
