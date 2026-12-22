#!/usr/bin/env python3
"""Drive jagrun --agent through Tempest 2000's menus into a chosen level, play it
(hold fire, sweep the rim) and record speed with the game's own buffer swap.

usage: play.py ROM LEVEL OUTDIR [--measure N] [--shots K] [--fire KEY]
LEVEL = 1, or an odd level from 17 to 99: t2k_max is set to LEVEL-1, and the level
select screen then starts on LEVEL (the game offers only odd levels above 15).
"""
import argparse, json, os, subprocess, sys

T = os.environ.get('T2K_WORK') or os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.realpath(__file__)))))  # work folder
JAGRUN = os.environ.get('JAGRUN') or os.path.join(T, 'jt-linux/jaguar-tools/bin/jagrun')
CSCREEN = '7FAC'      # written once per buffer swap (setdb)
T2K_MAX = 'E9EE'      # highest selectable level (word)
LIVES = '7D3C'        # lives left (word)


class Session:
    def __init__(self, rom, log, extra=()):
        self.p = subprocess.Popen([JAGRUN, rom, '--agent', *extra], stdin=subprocess.PIPE,
                                  stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True)
        self.log = log
        self.ready = json.loads(self.p.stdout.readline())

    def cmd(self, line):
        self.p.stdin.write(line + '\n'); self.p.stdin.flush()
        out = self.p.stdout.readline()
        self.log.write(f'> {line}\n{out}')
        r = json.loads(out)
        if not r.get('ok'):
            raise SystemExit(f'{line}: {r}')
        return r

    def tap(self, key, hold=6, after=40):
        self.cmd(f'pad {key}'); self.cmd(f'run {hold}')
        self.cmd('pad none'); self.cmd(f'run {after}')

    def close(self):
        self.p.stdin.write('quit\n'); self.p.stdin.close(); self.p.wait()


def main():
    a = argparse.ArgumentParser()
    a.add_argument('rom'); a.add_argument('level', type=int); a.add_argument('out')
    a.add_argument('--measure', type=int, default=600, help='fields to measure in the level')
    a.add_argument('--slice', type=int, default=60, help='fields per measurement and screenshot')
    a.add_argument('--fire', default='b')
    a.add_argument('--wav', help='record Jerry\'s audio output to this WAV file')
    o = a.parse_args()
    os.makedirs(o.out, exist_ok=True)
    log = open(os.path.join(o.out, 'session.log'), 'w')
    s = Session(o.rom, log, ['--wav', o.wav] if o.wav else [])
    s.cmd('run 880')                       # attract mode
    s.tap('b', after=300)                  # title -> game type menu
    if o.level > 1:                        # level select starts on (t2k_max & ~1) + 1 when above 15
        if o.level < 17 or o.level % 2 == 0 or o.level > 99:
            raise SystemExit('LEVEL must be 1 or odd 17..99')
        s.cmd(f'write {T2K_MAX} {o.level - 1:04X}')
    s.tap('b', after=180)                  # Tempest 2000 -> level select
    s.cmd('run 60'); s.cmd(f'shot {o.out}/select.png')
    s.tap('b', after=420)                  # start; the web zooms in
    s.cmd(f'frames done {CSCREEN}')
    # play: fire held, sweep left and right; keep the player alive; one slice per shot
    keys = [f'{o.fire}+left', f'{o.fire}+right']
    per = o.slice
    rep = []
    for i in range(o.measure // per):
        s.cmd(f'write {LIVES} 0009')
        s.cmd(f'pad {keys[(i // 2) % 2]}')
        r = s.cmd(f'advise {per}')
        r['slice'] = i
        rep.append(r)
        s.cmd(f'shot {o.out}/s{i:02d}.png')
    s.cmd('pad none')
    json.dump(rep, open(os.path.join(o.out, 'advise.json'), 'w'), indent=1)
    fps = [r.get('fps', 0) for r in rep]
    print(f'level {o.level}: ' + ' '.join(f'{f:4.1f}' for f in fps))
    srt = sorted(fps)
    print(f'level {o.level}: median {srt[len(srt)//2]:.1f}  min {srt[0]:.1f}  '
          f'slices under 55 fps: {sum(f < 55 for f in fps)}/{len(fps)}')
    s.close()


if __name__ == '__main__':
    main()
