#!/usr/bin/env python3
"""Time each gpuwait call in the busy level-59 window and group by caller.
usage: gpuwaits.py ROM OUT [--level 59] [--start-slice 12] [--fields 60]"""
import argparse, collections, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from play import Session, T2K_MAX, LIVES
T = os.environ.get('T2K_WORK') or os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.realpath(__file__)))))  # work folder
a = argparse.ArgumentParser(); a.add_argument('rom'); a.add_argument('out')
a.add_argument('--level', type=int, default=59)
a.add_argument('--start-slice', type=int, default=12); a.add_argument('--fields', type=int, default=60)
o = a.parse_args(); os.makedirs(o.out, exist_ok=True)
s = Session(o.rom, open(os.path.join(o.out, 'waits.log'), 'w'), ['--sym', os.path.join(T, 'build-jag/t2000.sym')])
s.cmd('run 880'); s.tap('b', after=300)
if o.level > 1: s.cmd(f'write {T2K_MAX} {o.level - 1:04X}')
s.tap('b', after=180); s.cmd('run 60'); s.tap('b', after=420)
keys = ['b+left', 'b+right']
for i in range(o.start_slice):
    s.cmd(f'write {LIVES} 0009'); s.cmd(f'pad {keys[(i // 2) % 2]}'); s.cmd('run 60')
s.cmd(f'pad {keys[(o.start_slice // 2) % 2]}')
st = s.cmd('state'); f0 = st['field']; t0 = st['tick']
s.cmd('break 68k 81A50E'); s.cmd('break 68k 81A520')
tot = collections.Counter(); cnt = collections.Counter(); names = {}
caller = None; tin = None
while True:
    r = s.cmd(f'continue {o.fields}')
    st = s.cmd('state')
    if st['field'] - f0 >= o.fields or not r.get('stopped'): break
    pc = r.get('stop_pc')
    if pc == '81A50E':
        a7 = s.cmd('regs 68k')
        a7 = a7.get('a7') or a7['regs']['a7']
        ret = int(s.cmd(f'mem {a7} 4')['hex'], 16)
        if ret not in names:
            w = s.cmd(f'where {ret - 6:X}'); names[ret] = w.get('label') or f'{ret:X}'
        caller = names[ret]; tin = st['tick']
    elif pc == '81A520' and caller:
        tot[caller] += st['tick'] - tin; cnt[caller] += 1; caller = None
    s.cmd('step 68k 1')
s.close()
fld = o.fields; T_FIELD = 442800
allt = sum(tot.values())
print(f'gpuwait: {allt / fld:.0f} ticks per field ({allt / fld / T_FIELD * 100:.1f} % of the 68000), by caller:')
for k, v in tot.most_common(20):
    print(f'  {k:28s} {cnt[k] / fld:5.2f} calls/field  {v / cnt[k] / 26590:6.3f} ms each  {v / fld / T_FIELD * 100:5.1f} % of a field')
