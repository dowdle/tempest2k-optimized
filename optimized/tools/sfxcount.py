#!/usr/bin/env python3
"""Count Tempest 2000 sound-effect triggers (calls of 'fox') per second of play.

usage: sfxcount.py ROM [--level-select-start] [--fields N] [--fox ADDR] [--sfx ADDR]
Drives the menus like play.py (the ROM must start its level select on the wanted level,
e.g. test-L59.j64), holds fire and sweeps, and breaks on fox to read 'sfx'.
"""
import argparse, collections, json, os, subprocess

T = os.environ.get('T2K_WORK') or os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.realpath(__file__)))))  # work folder
JAGRUN = os.environ.get('JAGRUN') or os.path.join(T, 'jt-linux/jaguar-tools/bin/jagrun')
NAMES = {}


def load_names(rom):
    d = open(rom, 'rb').read(); o = 0x9ac800 - 0x800000
    for i in range(40):
        n = d[o + i * 40:o + i * 40 + 20].split(b'\0')[0]
        if not n or not all(32 <= c < 127 for c in n):
            break
        NAMES[i] = n.decode()


def main():
    a = argparse.ArgumentParser()
    a.add_argument('rom')
    a.add_argument('--fields', type=int, default=1200, help='fields of play to count')
    a.add_argument('--fox', default='810EAE'); a.add_argument('--sfx', default='00EA0C')
    a.add_argument('--pitch', default='00EA12', help="sfx_pitch (long)")
    o = a.parse_args()
    load_names(o.rom)
    p = subprocess.Popen([JAGRUN, o.rom, '--agent'], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                         stderr=subprocess.DEVNULL, text=True)
    p.stdout.readline()

    def c(line):
        p.stdin.write(line + '\n'); p.stdin.flush()
        return json.loads(p.stdout.readline())

    def tap(k, after):
        c(f'pad {k}'); c('run 6'); c('pad none'); c(f'run {after}')

    c('run 880'); tap('b', 300); tap('b', 180); c('run 60'); tap('b', 420)
    start = c('state')['field']
    end = start + o.fields
    c(f'break 68k {o.fox}')
    per = collections.defaultdict(collections.Counter)
    pitches = collections.defaultdict(list)
    keys = ['b+left', 'b+right']; nextkey = start; ki = 0
    while True:
        f = c('state')['field']
        if f >= nextkey:
            c(f'pad {keys[ki % 2]}'); ki += 1; nextkey += 120
        r = c(f'continue {max(1, min(end, nextkey) - f)}')
        f = r.get('field', c('state')['field'])
        if f >= end:
            break
        if r.get('stopped'):
            n = int(c(f'mem {o.sfx} 2')['hex'], 16)
            per[(f - start) // 60][n] += 1
            if n == 13:
                pitches[(f - start) // 60].append(int(c(f'mem {o.pitch} 4')['hex'], 16))
            c('step 68k 1')                # move off the breakpoint
    c('quit')
    tot = collections.Counter()
    for s in sorted(per):
        tot.update(per[s])
        print(f'second {s:2d}: ' + ', '.join(f'{NAMES.get(k, k)} {v}' for k, v in per[s].most_common()))
    secs = max(1, o.fields / 60)
    print('per second on average: ' + ', '.join(f'{NAMES.get(k, k)} {v / secs:.1f}' for k, v in tot.most_common()))
    if pitches:
        allp = [x for v in pitches.values() for x in v]
        print(f'Tink For Spike pitch values: {min(allp)}..{max(allp)}, {len(set(allp))} different')


if __name__ == '__main__':
    main()
