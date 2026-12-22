#!/usr/bin/env python3
"""Time the parts of the vblank interrupt 'Frame' in the busy level-59 window.
usage: isrtime.py ROM OUT [--level 59] [--start-slice 12] [--fields 30]"""
import argparse, collections, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from play import Session, T2K_MAX, LIVES
T = os.environ.get('T2K_WORK') or os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.realpath(__file__)))))  # work folder
P = [('Frame', '80D772', 'entry'), ('xlst', '80D798', 'copy object list + RunBeasties'),
     ('setdb', '80D7A2', 'buffer swap, screen pointer'), ('no_db', '80D806', 'dowf (warp flash / meter)'),
     ('dtoon', '80D83C', 'NT_VBL (sound)'), ('ntoon', '80D84A', 'fx'), ('zial', '80D864', 'lock test'),
     ('doframe', '80D872', 'routine (game logic)'), ('loseframe', '80D880', 'checkpause + domod (music)'),
     ('chit', '80D8AE', 'restore'), ('CheckTimer', '80D8B2', 'dopad (joypad)'), ('exxit', '80D8F2', 'end')]
a = argparse.ArgumentParser(); a.add_argument('rom'); a.add_argument('out')
a.add_argument('--level', type=int, default=59)
a.add_argument('--start-slice', type=int, default=12); a.add_argument('--fields', type=int, default=30)
o = a.parse_args(); os.makedirs(o.out, exist_ok=True)
s = Session(o.rom, open(os.path.join(o.out, 'isr.log'), 'w'), ['--sym', os.path.join(T, 'build-jag/t2000.sym')])
s.cmd('run 880'); s.tap('b', after=300)
if o.level > 1: s.cmd(f'write {T2K_MAX} {o.level - 1:04X}')
s.tap('b', after=180); s.cmd('run 60'); s.tap('b', after=420)
keys = ['b+left', 'b+right']
for i in range(o.start_slice):
    s.cmd(f'write {LIVES} 0009'); s.cmd(f'pad {keys[(i // 2) % 2]}'); s.cmd('run 60')
s.cmd(f'pad {keys[(o.start_slice // 2) % 2]}')
f0 = s.cmd('state')['field']
by = {addr: name for name, addr, _ in P}
for _, addr, _ in P: s.cmd(f'break 68k {addr}')
tot = collections.Counter(); prev = None; tprev = 0; entries = 0
while True:
    r = s.cmd(f'continue {o.fields}')
    st = s.cmd('state')
    if st['field'] - f0 >= o.fields or not r.get('stopped'): break
    name = by.get(r.get('stop_pc'))
    if name == 'Frame': entries += 1
    if prev and prev != 'exxit' and name != 'Frame': tot[prev] += st['tick'] - tprev
    prev, tprev = name, st['tick']
    s.cmd('step 68k 1')
s.close()
F = o.fields; TF = 442800
print(f'{entries / F:.2f} interrupt entries per field; time per field in each part:')
for name, addr, what in P[:-1]:
    v = tot[name] / F
    print(f'  {name:11s} {v / 26590:6.3f} ms  {v / TF * 100:5.1f} %   {what}')
print(f'  total      {sum(tot.values()) / F / 26590:6.3f} ms  {sum(tot.values()) / F / TF * 100:5.1f} %')
