#!/usr/bin/env python3
"""The help pages in the game (switch HELP): drawn here, packed, and unpacked on the Jaguar by helpdraw in extras.s.

usage: help2026.py JAGUAR_TOOLS_SOURCE [PREVIEW_DIR]
writes ../../src/images/cards/help.bin (all pages; build-rom.sh puts them behind the level cards) and ../../src/help2026.s
A page: 16 colors (CRY words, the first is black), then runs, row by row: a byte color * 16 + pixels - 1 for up to
15 pixels, or color * 16 + 15 and a byte pixels - 16. To change the text, edit PAGES and run this again.
"""
import os, struct, sys
from PIL import Image
from cards2026 import A, credit, CYAN, GOLD, GREY, HERE, OUT, QR, URL, WHITE, cry16, cry16_to_rgb, font, page, text
import music2026 as M

TESTSET = 24
RED = (255, 90, 80)
CASE = (45, 45, 60)                                      # the controller
PALETTE = [(0, 0, 0)] + [tuple(int(z * f) for z in c) for c, F in ((WHITE, (1, .66, .33)), (GOLD, (1, .66, .33)), (CYAN, (1, .66, .33)), (GREY, (1, .5)), (RED, (1, .6))) for f in F] + [CASE, (110, 110, 125)]
TOP, LX, LH = 19, 22, 10                                  # the contents: first line, left edge, pixels a line
PODCAST = 'atarijaguargamebygame.libsyn.com'
# https:// and that address, as in cards2026.py: version 3, level L, made with segno and read back with OpenCV
QRPOD = '''11111110111100101110001111111 10000010100101100010101000001 10111010010001100101001011101 10111010000111110111001011101
10111010100111100110001011101 10000010111011001100101000001 11111110101010101010101111111 00000000110000100000000000000
11100110110110000001111110011 11110101000011011111101100011 11100110111010010111010101101 10101100001110110011110001000
10110111111000010001101000001 00101001011001011001101100011 11110110101101011001110010001 10110100111000110011001000000
10101010100111111001001100001 00010001101010011001101100111 11010110101011110111011111001 00000100010110000010010100000
11011110011001101001111111010 00000000110001011100100011101 11111110011100011100101010001 10000010111001001011100010000
10111010000111001001111111010 10111010011010011001010111101 10111010101011111100110010011 10000010101110111011110101000
11111110100001101010100111001'''.split()
FOOT, LAST = 209, 207                                    # the footer; nothing of the page below LAST


def wrap(g, s, size, bold, width):
    f = font(size * A, bold); out = ['']
    for w in s.split():
        t = (out[-1] + ' ' + w).strip()
        if g.textlength(t, font=f) <= width * A: out[-1] = t
        else: out.append(w)
    return out


def body(g, items, y=22, x=10, right=312, size=10, key=70):
    """items: ('h', heading), ('p', text), ('k', key, text), ('gap', pixels), ('w', width of the keys)"""
    lh = size + 2
    for it in items:
        if it[0] == 'gap': y += it[1]
        elif it[0] == 'w': key = it[1]
        elif it[0] == 'h': y += 2; text(g, x, y, it[1], size + 1, CYAN); y += lh + 2
        elif it[0] == 'p':
            for l in wrap(g, it[1], size, 1, right - x): text(g, x, y, l, size, WHITE); y += lh
            y += 2
        else:
            assert g.textlength(it[1], font=font(size * A)) <= (key - 2) * A, it[1]
            text(g, x, y, it[1], size, GOLD)
            for l in wrap(g, it[2], size, 1, right - x - key): text(g, x + key, y, l, size, WHITE); y += lh
            y += 1.5
    assert y <= LAST + 3, ('page too long', items[0], y)
    return y


def pad(g, x, y):
    """the Jaguar controller, about 150 x 170"""
    s = lambda *v: [round(z * A) for z in v]
    def key(cx, cy, w, h, t, col, tc=(0, 0, 0), z=8, r=2):
        g.rounded_rectangle(s(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), radius=r * A, fill=col); text(g, cx, cy - z * .75, t, z, tc, mid=True)
    g.rounded_rectangle(s(x, y, x + 150, y + 78), radius=26 * A, fill=CASE, outline=GREY, width=A)
    g.rounded_rectangle(s(x + 33, y + 60, x + 117, y + 166), radius=12 * A, fill=CASE, outline=GREY, width=A)
    g.rectangle(s(x + 34.5, y + 58, x + 115.5, y + 76), fill=CASE)
    cx, cy = x + 34, y + 36
    g.rectangle(s(cx - 6, cy - 19, cx + 6, cy + 19), fill=GREY); g.rectangle(s(cx - 19, cy - 6, cx + 19, cy + 6), fill=GREY)
    key(x + 66, y + 58, 19, 9, 'PAUSE', GOLD, z=5); key(x + 88, y + 58, 21, 9, 'OPTION', GOLD, z=5)
    for i, n in enumerate('CBA'):
        X, Y = x + 98 + i * 18, y + 45 - i * 11
        g.ellipse(s(X - 8, Y - 8, X + 8, Y + 8), fill=RED); text(g, X, Y - 7.5, n, 10, WHITE, mid=True)
    for i, n in enumerate('123456789*0#'): key(x + 51 + i % 3 * 24, y + 82 + i // 3 * 21, 18, 14, n, CYAN if n in '*0#' else WHITE, z=10)


def controller(g):
    pad(g, 6, 22); f = lambda y, k, *t: ([text(g, 166, y, k, 10, GOLD)], [text(g, 166, y + 11.5 + i * 11.5, l, 10, WHITE) for i, l in enumerate(t)])
    f(20, 'Left, Right', 'move around the rim')
    f(46, 'B', 'fire (hold it down)')
    f(72, 'A', 'jump, once you have', 'the jump power-up')
    f(109, 'C', 'Superzapper')
    f(135, 'Pause', 'pause')
    f(161, '* and # together', 'back to the title screen')
    text(g, 160, 195, 'To swap A, B and C: Option on the game type screen, "button setup".', 8.6, CYAN, mid=True)


def qrcode(g, Q, x=10, y=24, m=3):
    q = (29 + 8) * m
    g.rectangle([x * A, y * A, (x + q) * A - 1, (y + q) * A - 1], fill=WHITE)
    for r, l in enumerate(Q):
        for c, b in enumerate(l):
            if b == '1': X, Y = x + (c + 4) * m, y + (r + 4) * m; g.rectangle([X * A, Y * A, (X + m) * A - 1, (Y + m) * A - 1], fill=(0, 0, 0))


def github(g):
    qrcode(g, QR)
    body(g, [('h', 'The project page'), ('p', 'has the source code, the patches, a guide to print with pictures, and all level shapes.'),
             ('h', 'Bugs, ideas, questions'), ('p', 'Scan the code with a phone to open the issues page.')], x=132)
    text(g, 160, 141, URL.replace('https://', '').replace('/issues', ''), 11, GOLD, mid=True)
    body(g, [('p', f'This is test set {TESTSET}. When you write, please say so, and what you play on: Jaguar, GameDrive, MiSTer or an emulator.')], y=160)
    text(g, 160, 190, 'Tempest 2026 is free and unofficial.', 10, GREY, mid=True)


def podcast(g):
    qrcode(g, QRPOD)
    body(g, [('h', 'Hosted by Shinto'), ('p', 'The podcast covers Atari\'s last home console and its library, one game at a time.'),
             ('p', 'A fine show for anyone who likes the Jaguar.'), ('p', 'Scan the code with a phone to listen.')], x=132)
    text(g, 160, 141, PODCAST, 11, GOLD, mid=True)
    body(g, [('p', 'Shinto asked for the spinner setup, tested it on a real Jaguar, and found six forgotten songs of 1993 for this version. Thank you!')], y=160)


def credits(g):
    text(g, 160, 18, 'Tempest 2000: Jeff Minter, Atari 1994', 10.5, WHITE, mid=True)
    text(g, 160, 31, 'Its music: Imagitec Design. Tempest: Dave Theurer, Atari 1981', 9.5, WHITE, mid=True)
    body(g, [('h', 'Suggested by Shinto'), ('p', 'of the Atari Jaguar Game by Game Podcast, who tests on a real Jaguar:'), ('w', 12),
             ('k', '+', 'The spinner on the options menu'), ('k', '+', 'The level number at the bottom right, away from the warp pyramids'),
             ('k', '+', 'Clearer menu names, and a faster camera "Tempest 3026"'),
             ('k', '+', 'The six unused songs of 1993'),
             ('h', 'Suggested by Duke Mookem'), ('p', 'who found where the camera "Tempest 3026" snapped and shook, and where it was slow.')], y=43)
    text(g, 160, 189, 'The artists of the other songs are on the page "Music".', 9.5, GREY, mid=True)


MUSX, MUSY, MUSH = 10, 20, 9                              # the marker of the music page: left edge, first line, pixels a line
OLD = [(1, 'title song'), (5, 'levels 1-16'), (2, 'levels 17-32'), (6, 'levels 33-48'), (7, 'levels 49-64'), (3, 'bonus level: rings'), (4, 'bonus level: track')]  # modnum


def music():
    """the songs of the music page: modnum, where it plays, title, by"""
    out = [(m, '2000', w[0].upper() + w[1:], 'Imagitec Design') for m, w in OLD]; k = 1
    for i, (f, l) in enumerate(M.SONGS):
        t, a = credit(f); out.append((M.FIRST + i, f'{"AB"[k > 32]} {(k - 1) % 32 + 1}-{(k + l - 2) % 32 + 1}', t, a.replace(' Design, 1993', ', 1993'))); k += l
    return out


def songs(g):
    for i, (_, w, t, a) in enumerate(music()):
        y = MUSY + i * MUSH - 2; text(g, 62, y, w, 8.8, GREY, right=True); text(g, 70, y, t, 8.8, WHITE); text(g, 200, y, a, 8.8, GOLD)
    text(g, 160, 192, 'CC BY: creativecommons.org/licenses/by/4.0', 8.8, GREY, mid=True)


KEYPAD = [
    ('h', 'While you play'), ('w', 58), ('k', '1 4 7', 'the normal view'), ('k', '2 5 8', 'the whole web, the view stands still'), ('k', '3 6 9', 'closer to the web'),
    ('k', '0', 'music off and on'), ('k', '#', 'spike "tink" sound off and on'), ('k', '*', 'level number off and on'),
    ('h', 'While paused'), ('k', 'C', 'help for the game you are playing'), ('k', 'A', 'music volume, with Up and Down'), ('k', 'B', 'sound effects volume, the same way'), ('k', '7 or 3', 'hides "PAUSED" for a clear view')]
ENEMIES = [
    ('w', 62), ('k', 'Flipper', 'flips from lane to lane and drags you off the rim. 150 points'), ('k', 'Tanker', 'opens when shot or at the rim: flippers, fuseballs or pulsars come out. 100'),
    ('k', 'Spiker', 'spins a spike up the lane, then tries another lane. 50'), ('k', 'Spike', 'deadly when you fly down the web. Takes several shots, 10 each'),
    ('k', 'Fuseball', 'runs along the edges between lanes. You can only hit it while it crosses a lane. 250, 500 or 750'), ('k', 'Pulsar', 'harmless while flat. When it flashes, its whole lane kills. 200')]
ENEMIES2 = [
    ('w', 72), ('k', 'Mutant', 'a flipper that is faster and meaner. 150 points'), ('k', 'Mirror', 'sends your shots back. Fire and step aside: it is open to hits while it shoots. 250, 500 or 750'),
    ('k', 'Demon head', 'keeps coming. When hit, its horns fly at you. Use the Particle Laser. 150'), ('k', 'UFO', 'flies above the web and throws lightning. Jump to shoot it. 250, 500 or 750'),
    ('gap', 3), ('p', 'These four are not in Traditional and Plus.')]
POWERUPS = [
    ('p', 'Shot enemies sometimes leave a power-up that comes up the lane. Be there to collect it. In each level they come in this order:'),
    ('w', 22), ('k', '1', 'Particle Laser: faster shots'), ('k', '2', '2,000 points, or with luck a free way out'), ('k', '3', 'Jump: leap off the web with A'), ('k', '4', 'the same as 2'),
    ('k', '5', 'A.I. Droid: a helper that shoots'), ('k', '6', 'a free zap, and one step to a warp'), ('k', '7', 'and up: the same as 2'),
    ('gap', 3), ('p', 'Collected on the way down: "Yes! Yes! Yes!" and the droid comes first in the next level.')]
WARPS = [
    ('p', 'Three warp power-ups (small pyramids at the top right count them) take you to a bonus level. Finish it for 20,000 points and a warp 5 levels ahead.'),
    ('w', 72), ('k', 'Rings', 'fly through every ring'), ('k', 'Green track', 'stay on it by turning left and right'),
    ('gap', 3), ('p', 'Every ring can be reached. Some need Up or Down held longer than in the original.'), ('p', 'The level number is hidden in bonus levels.')]
KEYS = [
    ('h', 'Keys'), ('p', 'Get past level 16 in Tempest 2000 or 2026 and the game can give you a Key with your initials. Next time it lets you start that far. There is room for four.'),
    ('h', 'Without a Key'), ('p', 'In Traditional and Plus, start again right after the game ends to go on near where you were. The title demo or a reset forgets it.'),
    ('h', 'Beastly Mode'), ('p', 'Finish level 99 to earn it: Option on the level select screen. Harder, and all points count double.')]
CAMERA = [
    ('p', 'The camera "Tempest 3026" keeps the claw at the bottom and turns the web around it. It is for one player and not used in bonus levels. Some levels run slower with it.'),
    ('p', 'To switch it: Option on the game type screen, then "display setup".'),
    ('h', 'Keypad views'), ('w', 58), ('k', '1 4 7', 'the normal view'), ('k', '2 5 8', 'the whole web, the view stands still'), ('k', '3 6 9', 'closer to the web')]

PAGES = [
    ('Welcome to the web', [
        ('p', 'In 1981 Tempest put a claw on the rim of a web and sent the enemy up from its core. In 1994 Tempest 2000 brought it to the Jaguar with solid 3D shapes, techno and a droid to help you.'),
        ('p', 'Tempest 2026 keeps all of that, makes it faster and adds 64 levels.'),
        ('h', 'Words used here'), ('w', 52), ('k', 'Claw', 'your ship, on the rim'), ('k', 'Rim', 'the near edge, where you fire from'), ('k', 'Lane', 'one strip of the web, from core to rim'), ('k', 'Core', 'the far end, where enemies start'),
        ('gap', 3), ('p', 'Each game has help of its own: pause it, then press C.')]),
    ('How to play', [
        ('p', 'You are the claw on the rim of a web. Enemies climb up its lanes. Shoot them before they reach you.'),
        ('p', 'When all are gone you fly down the web to the next level. Spikes left in your lane will kill you on the way: shoot them short, or move to a clear lane.'),
        ('h', 'Superzapper'), ('p', 'Destroys everything in sight, once in each level. A second press gets just one enemy.'),
        ('h', 'Starting'), ('p', 'Choose a game type, then a level with Up and Down. Fire starts. A higher level gives a start bonus. You have three claws in reserve, and one more every 20,000 points.')]),
    ('The controller', controller),
    ('Keypad and Pause', KEYPAD),
    ('Game types', [
        ('w', 92), ('k', 'Traditional', 'the arcade game of 1981'), ('k', 'Tempest Plus', 'alone, with a droid, or two players as a team. A good place to start'), ('k', 'Tempest 2000', 'the 1994 game with power-ups, warps, its own levels and songs'),
        ('k', 'Tempest 2026 A', '32 new levels, new songs'), ('k', 'Tempest 2026 B', '32 more'), ('k', 'Tempest Duel', 'two players against each other'),
        ('gap', 3), ('p', 'Both 2026 games play by the rules of Tempest 2000 and start gently at level 1.'), ('p', 'For enemies, points and hints, pause a game and press C.')]),
    ('What is new', [
        ('w', 16), ('k', '+', 'Faster: busy screens run up to half again as fast as on the 1994 cartridge'), ('k', '+', 'Tempest 2026 A and B: 64 levels, 12 songs, six of them made for Tempest 2000 in 1993'),
        ('k', '+', 'Level map and level maker'), ('k', '+', 'Help for each game, and a music page'), ('k', '+', 'Spinner without a secret code'), ('k', '+', 'The camera "Tempest 3026"'),
        ('k', '+', 'Every level can be selected, not only odd ones'), ('k', '+', 'Level number, level names, time played'),
        ('k', '+', 'Every bonus level ring can be reached'), ('k', '+', 'The spike sound can be switched off')]),
    ('Level map', [
        ('p', 'Press Pause on the game type screen to see all 96 levels, and start any of them.'),
        ('w', 82), ('k', 'Direction pad', 'chooses a level; past the left or right edge is the next card'), ('k', 'Fire', 'starts it'), ('k', 'Option', 'goes back'),
        ('h', 'This is practice'), ('p', 'You have the usual lives and go on to the next levels, but high scores, Keys and the highest level you have reached stay as they were.')]),
    ('Level maker', [
        ('p', 'Press Option on the game type screen, then choose "level maker".'),
        ('w', 72), ('k', 'A', 'makes a new level'), ('k', 'B', 'plays it'), ('k', 'C', 'keeps it, or removes a kept one'), ('k', 'Left, Right', 'your kept levels, up to four'),
        ('k', 'Pause', 'plays the kept ones in turn'), ('k', '0 to 9', 'types a code, always five digits'), ('gap', 3),
        ('p', 'The code makes the same level on every Jaguar, so you can share it: 00001 to 65535. Try 12345 or 40306. Games here are practice.')]),
    ('Music', songs),
    ('Spinner', [
        ('p', 'The 1994 game could already use a spinner (rotary controller), but hid it behind a code. Now it is on the menu:'),
        ('w', 16), ('k', '1', 'Press Option on the game type screen'), ('k', '2', 'Choose "control setup"'), ('k', '3', 'Fire on "p1 joypad" makes it "p1 rotary"'), ('k', '4', 'Choose "exit". The setting is saved.'),
        ('gap', 2), ('p', 'Turn to move, also in the menus, the level map and this help. On the level select screen A and C change the level, B starts.'),
        ('p', 'For a high score, enter your initials with controller 2 (as in the original).'), ('p', 'With a normal controller leave it on "joypad".')]),
    ('Display and camera', [
        ('p', 'Press Option on the game type screen, then choose "display setup". Fire changes a line.'),
        ('w', 92), ('k', 'Interlace', 'finer picture, may flicker'), ('k', 'Fat vectors', 'thicker lines'), ('k', 'Normal camera', 'or "Tempest 3026"'),
        ('h', 'Camera "Tempest 3026"'), ('p', 'The claw stays at the bottom and the web turns around it, gently at corners. For one player, not in bonus levels. Some levels run slower with it.')]),
    ('Saved scores, cheat', [
        ('h', 'What is kept'), ('p', 'High scores, Keys, volume and settings stay in the cartridge when the Jaguar is off.'),
        ('p', 'To clear all of it, hold * + # + Option on the title screen. The game asks before it does.'),
        ('h', 'The 1994 cheat'), ('p', 'On the game type screen hold A + 1 + 4 + 7 until you hear "Excellent!". In play, Option then skips a level and 6 turns on the warp.')]),
    ('Testing: what you need', [
        ('w', 16), ('k', '+', 'A Jaguar with a cartridge that takes 6 MB games, a MiSTer, or an emulator'), ('k', '+', 'A second controller for the two-player games'),
        ('k', '+', 'A spinner, if you have one, and a controller in port 2 to enter initials'), ('k', '+', 'A phone, to try the QR codes'),
        ('h', 'Which file'), ('p', 'The normal ROM for real games. The test ROM has infinite lives and offers all levels, from 99 down, but never reaches Game Over.'),
        ('h', 'Tested so far'), ('p', f'Set 23 works on a MiSTer, set 22 on a real Jaguar. You have set {TESTSET}: please look at what changed since.')]),
    ('Testing: what to try', [
        ('w', 16), ('k', '1', 'Level map: are all three cards complete and quick to change?'), ('k', '2', 'Pause each game and press C. Is it the right help? Does the game go on well?'),
        ('k', '3', 'Do all songs on the music page sound right?'), ('k', '4', 'Camera "Tempest 3026": smooth at corners? Fast enough with a spinner? In the test ROM, Option changes it in play.'),
        ('k', '5', 'Are scores and kept levels still there after switching off?'), ('k', '6', 'Two players: Plus as a team, and Duel'), ('k', '7', 'Does a phone read the codes on the next two pages?'),
        ('gap', 3), ('p', 'The next page says where to report.')]),
    ('GitHub and feedback', github),
    ('Jaguar Game by Game Podcast', podcast),
    ('Credits', credits),
    ('How it was made', [
        ('h', 'Budfolk'), ('p', 'Atari Jaguar Almanac: hardware measurements; jaguar-tools: jagemu, jagrun, jagcart (atari-jaguar.com)'),
        ('h', 'mwenge'), ('p', 'the cleaned-up Tempest 2000 source code'),
        ('h', 'Reboot and Friends'), ('p', 'the assembler rmac and the linker rln, after Landon Dyer and Allan K. Pratt'),
        ('h', 'Scott Dowdle, Claude wrangler'), ('p', 'enhancement ideas and testing'),
        ('h', 'Claude, an AI assistant by Anthropic'), ('p', 'programming, level shapes, testing with bots')]),
]
# the help of each game, C on the pause screen; the order is that of phdraw in extras.s
GAMES = [
    ('Traditional', [
        ('Traditional Tempest', [
            ('p', 'The arcade game of 1981: no power-ups, no droid, no jump. Your claw, your aim and one Superzapper a level.'),
            ('h', 'Hints'), ('w', 12), ('k', '+', 'On the easy webs of the early levels you can stay in one place and keep firing. Later you have to move.'),
            ('k', '+', 'Shoot the most dangerous first: fuseballs and pulsars.'), ('k', '+', 'Cut the spikes down before the level ends.'), ('k', '+', 'Save the Superzapper for when the rim fills up.'),
            ('h', 'Lives'), ('p', 'Three claws in reserve, one more every 20,000 points.')]),
        ('The enemies', ENEMIES), ('Keypad and Pause', KEYPAD)]),
    ('Plus', [
        ('Tempest Plus', [
            ('p', 'Between Traditional and Tempest 2000, and a good place to learn.'),
            ('w', 62), ('k', '1 player', 'you against the web'), ('k', 'A.I. Droid', 'a droid moves and shoots with you'), ('k', 'Team', 'two players on one web, with shared lives'),
            ('h', 'Hints'), ('w', 12), ('k', '+', 'Let the droid take one side and look after the other.'), ('k', '+', 'As a team, agree on who takes which half. One life lost is lost for both.'),
            ('k', '+', 'There are no power-ups here: aim and movement count.')]),
        ('The enemies', ENEMIES), ('Keypad and Pause', KEYPAD)]),
    ('Tempest 2000', [
        ('Tempest 2000', [
            ('p', 'The 1994 game: 99 levels, power-ups, bonus levels, and four enemies the arcade never had.'),
            ('h', 'Hints'), ('w', 12), ('k', '+', 'Collect the first power-up of each level, the Particle Laser, early. It is the best answer to demon heads.'),
            ('k', '+', 'With the jump you can leave the rim when flippers close in. You can steer and shoot in the air.'), ('k', '+', 'Never fire at a mirror and stay there.'),
            ('k', '+', 'The third warp power-up also clears the screen.'),
            ('h', 'Lives'), ('p', 'Three claws in reserve, one more every 20,000 points.')]),
        ('Power-ups', POWERUPS), ('Warps and bonus levels', WARPS), ('The enemies', ENEMIES), ('Four more enemies', ENEMIES2), ('Keys and Beastly Mode', KEYS), ('Keypad and Pause', KEYPAD)]),
    ('Tempest 2026', [
        ('Tempest 2026', [
            ('p', 'Two games, A and B, with 32 new levels each. They play by the rules of Tempest 2000 and both start gently at level 1.'),
            ('p', 'After level 32 the shapes come again, harder, up to level 99.'),
            ('h', 'Practice'), ('p', 'Games from the level map and the level maker are practice: no high scores, no Keys.'),
            ('h', 'Hint'), ('p', 'The level names often tell you what is coming. Learn where a web is narrow: flippers cross it fastest there.')]),
        ('Power-ups', POWERUPS), ('Warps and bonus levels', WARPS), ('The enemies', ENEMIES), ('Four more enemies', ENEMIES2), ('Camera and views', CAMERA), ('Keys and Beastly Mode', KEYS), ('Keypad and Pause', KEYPAD)]),
    ('Duel', [
        ('Tempest Duel', [
            ('p', 'Two claws on one web, one against the other.'),
            ('h', 'Your mirror'), ('p', 'Each claw carries a mirror that sends shots back. It is gone for a moment after you fire: shoot, then move.'),
            ('h', 'Hints'), ('w', 12), ('k', '+', 'Flippers attack both of you. Step into a lane with flippers, and your opponent may shoot them for you.'),
            ('k', '+', 'The purple generator and the cube can upset your opponent\'s plan. Use them.'), ('k', '+', 'Do not stand still after a shot.')]),
        ('Keypad and Pause', KEYPAD)]),
]
R1, R2, R3 = 18, 190, 16                                  # rows of the three parts: title, text, keys


def frame(t, b, i, n, keys):
    im, g = page(); text(g, 10, -1, t, 13.5, GOLD); text(g, 312, 2, f'{i} of {n}', 9, GREY, right=True)
    b(g) if callable(b) else body(g, b)
    text(g, 160, FOOT, keys, 9.5, GREY, mid=True); return im


def draw():
    """all pages, one set after the other, and the number of pages of each set"""
    n = len(PAGES); im, g = page(); text(g, 160, -1, 'Tempest 2026 Help', 14, GOLD, mid=True); assert TOP + n * LH <= FOOT
    for i, (t, _) in enumerate(PAGES): text(g, LX + 16, TOP + i * LH - 1, str(i + 1), 9.5, GREY, right=True); text(g, LX + 22, TOP + i * LH - 1, t, 9.5, WHITE)
    for i, s in enumerate(('Up, Down', 'Fire', 'Left, Right', 'Option', 'In a game')): text(g, 206, 34 + i * 31, s, 10, GOLD); text(g, 206, 45.5 + i * 31, ('choose a page', 'opens it', 'turn the pages', 'back', 'Pause, then C')[i], 10, WHITE)
    out = [im]; count = [n + 1]
    for i, (t, b) in enumerate(PAGES):
        out.append(frame(t, b, i + 1, n, 'Up, Down: choose    Fire: play it    Option: contents' if b is songs else 'Left, Right: turn the page     Option: contents'))
    for _, P in GAMES:
        count.append(len(P)); out += [frame(t, b, i + 1, len(P), 'Left, Right: turn the page     C: back to the pause screen') for i, (t, b) in enumerate(P)]
    return out, count


COL = [cry16(*(z & 0xFC for z in c)) for c in PALETTE]; assert COL[0] == 0
NEAR = {}                                                 # colors under 64 become black: a tenth smaller, and it can't be seen


def pixels(im):
    im = im.resize((320, 224), Image.LANCZOS); b = im.tobytes()
    def index(c):
        if c not in NEAR: NEAR[c] = 0 if max(c) < 64 else min(range(16), key=lambda i: sum((a - b) ** 2 for a, b in zip(c, PALETTE[i])))
        return NEAR[c]
    return [index((b[i], b[i + 1], b[i + 2])) for i in range(0, len(b), 3)]


def pack(px, y0, rows):
    out = bytearray()
    for y in range(y0, y0 + rows):
        r = px[y * 320:y * 320 + 320]; i = 0
        while i < 320:
            j = i
            while j < 320 and r[j] == r[i] and j - i < 271: j += 1
            k = j - i; out += bytes([r[i] << 4 | k - 1]) if k < 16 else bytes([r[i] << 4 | 15, k - 16]); i = j
    return bytes(out + bytes(len(out) & 1))


def main():
    base = M.pictures()[3]; data = b''; seen = {}; tab = []             # in place of the about pictures
    pages, count = draw(); assert R1 + R2 + R3 == 224
    for i, im in enumerate(pages):
        px = pixels(im); row = []
        for y, h in ((0, R1), (R1, R2), (R1 + R2, R3)):
            d = pack(px, y, h)
            if d not in seen: seen[d] = base + len(data); data += d
            row.append(seen[d])
        tab.append(row)
        if len(sys.argv) > 2: b = Image.new('RGB', (320, 224)); b.putdata([cry16_to_rgb(COL[v]) for v in px]); b.save(f'{sys.argv[2]}/help{i:02}.png')
    data += bytes(-(base + len(data)) % 4); where = base + len(data); data += b''.join(struct.pack('>3I', *w) for w in tab)   # helptab, here as extras.s has little room
    print(len(pages), 'pages,', len(data), 'bytes,', M.BASE + M.SIZE - base - len(data), 'free'); open(OUT + 'help.bin', 'wb').write(data)
    mus = music(); first = [sum(count[:i]) for i in range(len(count))]
    s = ['; Written by optimized/tools/help2026.py: the help pages behind the level cards', f'NHELP   equ {count[0]}', f'HLPX    equ {LX - 10}', f'HLPY    equ {TOP}', f'HLPH    equ {LH}',
         f'HLPR1   equ {R1}', f'HLPR2   equ {R2}', f'HLPR3   equ {R3}', f'MUSPG   equ {1 + [b for _, b in PAGES].index(songs)}', f'NMUS    equ {len(mus)}', f'MUSX    equ {MUSX - 10}', f'MUSY    equ {MUSY}', f'MUSH    equ {MUSH}',
         'helppal: dc.w ' + ','.join(f'${c:04X}' for c in COL), 'helpsets:                              ; first page and number of pages: menu, ' + ', '.join(n for n, _ in GAMES)]
    s += [f'        dc.w {a},{c}' for a, c in zip(first, count)] + [f'helptab equ ${where:X}               ; the three parts of each page']
    s += ['mustab: dc.b ' + ','.join(str(m[0]) for m in mus), '        .even', '']
    open(os.path.join(HERE, '../../src/help2026.s'), 'w').write('\n'.join(s))


if __name__ == '__main__': main()
