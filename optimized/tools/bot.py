#!/usr/bin/env python3
"""An aiming Tempest 2000 player for jagrun --agent.

Every STEP fields it reads the claw and the active objects from memory, moves toward the
enemy nearest the rim (shortest way round on closed webs), always fires, steps out of the
lane of an enemy shot or fuseball about to reach the rim, and uses the Superzapper (C)
when an enemy sits on the rim in another lane. It writes the key schedule it used, so the
same game can be replayed exactly in jagrun's one-shot mode with full frame capture.

usage: bot.py ROM START_LEVEL LEVELS OUT_PREFIX [--max-fields N] [--after N]
START_LEVEL 0: use the level the ROM's level select starts on (no memory write, replayable).
writes OUT_PREFIX.pad (jagrun --pad schedule) and OUT_PREFIX.json (level start/end fields)
"""
import argparse, json, os, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from play import Session

CLAW, ACTIVE, CONNECT, OBJS, WEBMAX, CWAVE = 0xCB08, 0x847C, 0xDB3E, 0xCB38, 0xC990, 0x83EE
RIM = 30
SHOT, FUSEBALL, SPIKE = 8, 9, 6
STEP = int(os.environ.get("BOT_STEP", "4"))


class Bot:
    def __init__(self, s):
        self.s = s
        self.sched = []                         # (field, keys)
        self.keys = None

    def rd(self, a, n):
        return bytes.fromhex(self.s.cmd(f'mem {a:X} {n}')['hex'])

    def word(self, a):
        return struct.unpack('>h', self.rd(a, 2))[0]

    def field(self):
        return self.s.cmd('run 0')['field']

    def press(self, keys, n):
        if keys != self.keys:
            f = self.field()
            self.sched.append((f, keys))
            self.s.cmd(f'pad {keys}')
            self.keys = keys
        self.s.cmd(f'run {n}')

    def tap(self, key, hold=6, after=40):
        self.press(key, hold); self.press('none', after)

    def objects(self):
        pool = self.rd(OBJS, 4096)
        p = struct.unpack('>i', self.rd(ACTIVE, 4))[0]
        out = []
        while p != -1 and OBJS <= p < OBJS + 4096 and len(out) < 64:
            o = pool[p - OBJS:p - OBJS + 64]
            z, = struct.unpack('>h', o[12:14]); lane, = struct.unpack('>h', o[16:18])
            en, typ = struct.unpack('>hh', o[52:56])
            out.append((p, z, lane, en, typ))
            p = struct.unpack('>i', o[60:64])[0]
        return out

    def step(self):
        claw = struct.unpack('>i', self.rd(CLAW, 4))[0]
        if not OBJS <= claw < OBJS + 4096:
            self.press('b', STEP); return
        objs = self.objects()
        me = next((o for o in objs if o[0] == claw), None)
        if me is None or me[1] != RIM:          # dying, zooming, not on the rim yet
            self.press('b', STEP); return
        lanes = max(self.word(WEBMAX), 1)
        closed = self.word(CONNECT) != 0
        L = me[2]

        def dist(t):
            d = t - L
            if closed:
                d = (d + lanes // 2) % lanes - lanes // 2
            return d
        enemies = [o for o in objs if o[3] == 1 and o[0] != claw and o[4] not in (SHOT, SPIKE)]
        threats = [o for o in objs if o[4] in (SHOT, FUSEBALL) and o[1] <= RIM + 40 and o[2] == L]
        zap = any(o[1] <= RIM + 4 and o[2] != L for o in enemies)
        if threats:                              # step aside
            d = -1 if L > 0 or closed else 1
            keys = 'b+' + ('left' if d < 0 else 'right')
        elif enemies:
            t = min(enemies, key=lambda o: (o[1], abs(dist(o[2]))))
            d = dist(t[2])
            keys = 'b' if d == 0 else 'b+' + ('right' if d > 0 else 'left')
        else:
            keys = 'b'
        if zap:
            keys += '+c'
        self.press(keys, STEP)


def main():
    a = argparse.ArgumentParser()
    a.add_argument('rom'); a.add_argument('level', type=int); a.add_argument('levels', type=int)
    a.add_argument('out'); a.add_argument('--max-fields', type=int, default=40000)
    a.add_argument('--after', type=int, default=600, help='fields to keep playing after the last level')
    a.add_argument('--cheat-skip', type=int, default=0,
                   help='enable the A+1+4+7 cheat in the menu and press Option (next level) at this field')
    o = a.parse_args()
    s = Session(o.rom, open(o.out + '.log', 'w'))
    b = Bot(s)
    b.press('none', 880)                       # attract mode
    if o.cheat_skip:                           # title -> game type, cheat held in the same 300 fields
        b.tap('b', after=250); b.press('a+1+4+7', 20); b.press('none', 30)
    else:
        b.tap('b', after=300)                  # title -> game type
    if o.level:                                # level select starts on LEVEL (else: the ROM's T2KMAX)
        s.cmd(f'write E9EE {o.level - 1:04X}')
    b.tap('b', after=180)                      # Tempest 2000 -> level select
    b.press('none', 300)
    b.tap('b', after=420)                      # start
    start = b.field()
    lv = b.word(CWAVE); first = lv
    marks = [{'level': lv + 1, 'start': start}]
    skipped = 0
    while b.field() - start < o.max_fields:
        if o.cheat_skip and b.word(CWAVE) == first and b.field() >= o.cheat_skip and b.field() >= skipped:
            print('cheat: Option at', b.field(), flush=True)
            b.press('b+option', 8); skipped = b.field() + 52
        b.step()
        c = b.word(CWAVE)
        if c != lv:
            f = b.field()
            marks[-1]['end'] = f
            print(f'level {lv + 1} done in {f - marks[-1]["start"]} fields', flush=True)
            lv = c
            if c - first >= o.levels:
                marks.append({'level': lv + 1, 'start': f})
                while b.field() - f < o.after:
                    b.step()
                break
            marks.append({'level': lv + 1, 'start': f})
    end = b.field()
    b.press('none', 1)
    open(o.out + '.pad', 'w').write(','.join(f'{f}:{k}' for f, k in b.sched))
    json.dump({'marks': marks, 'end': end}, open(o.out + '.json', 'w'), indent=1)
    print('end field', end, 'levels', marks)
    s.close()


if __name__ == '__main__':
    main()
