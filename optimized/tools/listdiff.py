#!/usr/bin/env python3
"""First lines where two assembler listings disagree on address or bytes."""
import re, sys
pat = re.compile(r'^ +(\d+) +([0-9A-Fa-f]{8}) +([0-9A-Fa-fx]*)\s*(.*)$')
def load(p):
    d = []
    for l in open(p, errors='replace'):
        m = pat.match(l)
        if m: d.append((m[1], m[2].upper(), m[3].upper(), m[4][:60]))
    return d
a, b = load(sys.argv[1]), load(sys.argv[2])
print(len(a), len(b), 'listing lines')
n = 0
for x, y in zip(a, b):
    if x[1:3] != y[1:3]:
        print('rmac  ', *x); print('jagasm', *y); n += 1
        if n >= int(sys.argv[3] if len(sys.argv) > 3 else 5): break
