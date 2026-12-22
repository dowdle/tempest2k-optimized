#!/usr/bin/env python3
"""Record the GPU module reloads (gpuload past its 'already loaded' check) in the busy
level-59 window: field, module, and the 68000 routine that asked for it."""
import argparse, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from play import Session, CSCREEN, T2K_MAX, LIVES
T = os.environ.get('T2K_WORK') or os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.realpath(__file__)))))  # work folder
MODS = {0x81A526:'fastvector(llama)',0x81AFAE:'xvector(goat)',0x81BBFA:'demons(antelope)',
        0x81CA4A:'parrot(camel)',0x81D0DA:'xparrot(xcamel)',0x81DE12:'texter(stoat)',
        0x81E10E:'bovine(ox)',0x81EB52:'equine(horse)',0x81F6A2:'equine2(donky)'}
a = argparse.ArgumentParser(); a.add_argument('rom'); a.add_argument('out')
a.add_argument('--start-slice', type=int, default=12); a.add_argument('--fields', type=int, default=30)
o = a.parse_args(); os.makedirs(o.out, exist_ok=True)
s = Session(o.rom, open(os.path.join(o.out, 'loads.log'), 'w'), ['--sym', os.path.join(T, 'build-jag/t2000.sym')])
s.cmd('run 880'); s.tap('b', after=300); s.cmd(f'write {T2K_MAX} {58:04X}')
s.tap('b', after=180); s.cmd('run 60'); s.tap('b', after=420)
keys = ['b+left', 'b+right']
for i in range(o.start_slice):
    s.cmd(f'write {LIVES} 0009'); s.cmd(f'pad {keys[(i // 2) % 2]}'); s.cmd('run 60')
s.cmd(f'pad {keys[(o.start_slice // 2) % 2]}')
f0 = s.cmd('state')['field']
s.cmd('break 68k 81A462')          # gpuload: move.l d1,lastloaded (a real reload)

rows = []
while True:
    r = s.cmd(f'continue {o.fields}')
    st = s.cmd('state'); fld = st['field']
    if fld - f0 >= o.fields or not r.get('stopped'): break
    if False:
        rows.append((fld, 'SWAP', '')); s.cmd('step 68k 1'); continue
    regs = s.cmd('regs 68k'); d1 = int(regs['d1'], 16) if 'd1' in regs else int(regs['regs']['d1'], 16)
    a7 = regs.get('a7') or regs['regs']['a7']
    stk = s.cmd(f'mem {a7} 64')['hex']
    rets = []
    for k in range(0, 128, 8):            # longwords on the stack that look like ROM code addresses
        v = int(stk[k:k+8], 16)
        if 0x802000 <= v < 0x820000:
            w = s.cmd(f'where {v:X}'); rets.append(w.get('label') or w.get('name') or f'{v:X}')
    rows.append((fld, MODS.get(d1, f'{d1:X}'), ' < '.join(rets[:3])))
    s.cmd('step 68k 1')
s.close()
for r in rows: print(*r, sep='\t')
