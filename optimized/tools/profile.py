#!/usr/bin/env python3
"""Play the level-59 route of play.py up to the busy stretch, then profile it.

usage: profile.py ROM OUTDIR [--start-slice 12] [--fields 120] [--compare v1,v2,...]
Writes OUTDIR/{advise,profile-68k,profile-gpu,profile-dsp,timeline,blits,compare-*}.json
"""
import argparse, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from play import Session, CSCREEN, T2K_MAX, LIVES

T = os.environ.get('T2K_WORK') or os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.realpath(__file__)))))  # work folder

def main():
    a = argparse.ArgumentParser()
    a.add_argument('rom'); a.add_argument('out')
    a.add_argument('--start-slice', type=int, default=12)
    a.add_argument('--fields', type=int, default=120)
    a.add_argument('--sym', default=os.path.join(T, 'build-jag/t2000.sym'))
    a.add_argument('--compare', default='')
    o = a.parse_args()
    os.makedirs(o.out, exist_ok=True)
    log = open(os.path.join(o.out, 'session.log'), 'w')
    s = Session(o.rom, log, ['--sym', o.sym])
    print('ready:', s.ready, flush=True)
    s.cmd('run 880'); s.tap('b', after=300)
    s.cmd(f'write {T2K_MAX} {58:04X}')
    s.tap('b', after=180); s.cmd('run 60'); s.tap('b', after=420)
    s.cmd(f'frames done {CSCREEN}')
    keys = ['b+left', 'b+right']
    for i in range(o.start_slice):           # same inputs as play.py, slice by slice
        s.cmd(f'write {LIVES} 0009'); s.cmd(f'pad {keys[(i // 2) % 2]}'); s.cmd('run 60')
    s.cmd(f'write {LIVES} 0009'); s.cmd(f'pad {keys[(o.start_slice // 2) % 2]}')
    s.cmd(f'shot {o.out}/start.png')
    def save(name, r):
        json.dump(r, open(os.path.join(o.out, name + '.json'), 'w'), indent=1)
        return r
    s.cmd('profile reset'); s.cmd('profile start')
    r = save('advise', s.cmd(f'advise {o.fields}'))
    print('fps', r.get('fps'), 'frame_ms', r.get('frame_ms'), '|', r.get('limit'), flush=True)
    s.cmd('profile stop')
    for cpu in ('68k', 'gpu', 'dsp'):
        save('profile-' + cpu, s.cmd(f'profile 40 {cpu}'))
    s.cmd(f'shot {o.out}/end.png')
    save('timeline', s.cmd('timeline 3'))
    save('blits', s.cmd('blits 60'))
    for v in [v for v in o.compare.split(',') if v]:
        # back to the start of the window, then what-if vs measured
        f0 = s.cmd('state')
        r = save('compare-' + v, s.cmd(f'compare {v} {o.fields}'))
        print(v, r.get('text'), flush=True)
    s.close()

if __name__ == '__main__':
    main()
