#!/usr/bin/env python3
"""Build the Tempest 2026 guide: doc/t2k-optimized.html -> PDF via headless Chrome."""
import json, os, subprocess

D = os.path.dirname(os.path.realpath(__file__))
T = os.path.dirname(D)
ch = json.load(open(os.path.join(T, 'video', 'l59', 'changes.json')))

ORIG, NEW = '#c2410c', '#1d4ed8'          # original: burnt orange, optimized: blue
INK, MUTED, GRID = '#1f2328', '#6b7280', '#e5e7eb'


def bar_chart():
    rows = [('Original (1994)', 19.5, ORIG, 'all cartridges'),
            ('GPU programs copied to RAM', 22.5, '#9a6b3c', 'test set 6'),
            ('+ faster cartridge timing', 26.0, '#8b8f98', 'test set 7, MiSTer only'),
            ('68000 code runs from RAM', 29.5, NEW, 'test sets 8 and 9')]
    W, H, L, top, bh, gap = 680, 230, 230, 18, 34, 14
    sx = lambda v: L + v / 32 * (W - L - 70)
    s = [f'<svg viewBox="0 0 {W} {H}" width="100%" role="img" aria-label="Frame rate by version">']
    for v in (0, 10, 20, 30):
        x = sx(v)
        s.append(f'<line x1="{x}" y1="{top - 6}" x2="{x}" y2="{top + 4 * (bh + gap)}" stroke="{GRID}"/>')
        s.append(f'<text x="{x}" y="{top + 4 * (bh + gap) + 16}" font-size="11" fill="{MUTED}" text-anchor="middle">{v}</text>')
    s.append(f'<text x="{sx(16)}" y="{top + 4 * (bh + gap) + 34}" font-size="11" fill="{MUTED}" text-anchor="middle">'
             'frames per second, busiest stretch of level 59 (emulator, exact timing)</text>')
    x30 = sx(30)
    s.append(f'<line x1="{x30}" y1="{top - 10}" x2="{x30}" y2="{top + 4 * (bh + gap) - gap + 4}" stroke="{INK}" '
             'stroke-dasharray="4 3"/>')
    s.append(f'<text x="{x30 + 4}" y="{top - 2}" font-size="11" fill="{INK}">30 fps target</text>')
    for i, (name, v, c, note) in enumerate(rows):
        y = top + 8 + i * (bh + gap)
        s.append(f'<text x="{L - 10}" y="{y + 14}" font-size="13" fill="{INK}" text-anchor="end">{name}</text>')
        s.append(f'<text x="{L - 10}" y="{y + 29}" font-size="10.5" fill="{MUTED}" text-anchor="end">{note}</text>')
        s.append(f'<rect x="{L}" y="{y}" width="{sx(v) - L}" height="{bh - 6}" rx="3" fill="{c}"/>')
        s.append(f'<text x="{sx(v) + 6}" y="{y + 19}" font-size="13" font-weight="700" fill="{INK}">{v:.1f}</text>')
    s.append('</svg>')
    return '\n'.join(s)


def line_chart():
    f0, f1 = 1858, 3000                      # level 59 starts .. the original is zapped
    secs = list(range(f0, f1 - 59, 60))
    o = [sum(ch['orig'][s:s + 60]) for s in secs]
    p = [sum(ch['plus'][s:s + 60]) for s in secs]
    W, H, L, R, top, bot = 680, 250, 44, 120, 14, 40
    sx = lambda i: L + i / (len(secs) - 1) * (W - L - R)
    sy = lambda v: top + (1 - v / 60) * (H - top - bot)
    s = [f'<svg viewBox="0 0 {W} {H}" width="100%" role="img" aria-label="Frame rate second by second">']
    for v in (0, 15, 20, 30, 60):
        y = sy(v)
        s.append(f'<line x1="{L}" y1="{y}" x2="{W - R}" y2="{y}" stroke="{GRID}"/>')
        s.append(f'<text x="{L - 6}" y="{y + 4}" font-size="11" fill="{MUTED}" text-anchor="end">{v}</text>')
    for i in range(0, len(secs), 3):
        s.append(f'<text x="{sx(i)}" y="{H - bot + 16}" font-size="11" fill="{MUTED}" text-anchor="middle">{i}</text>')
    s.append(f'<text x="{(L + W - R) / 2}" y="{H - 6}" font-size="11" fill="{MUTED}" text-anchor="middle">'
             'seconds after level 59 starts (web zooms in at 60 fps first)</text>')
    for vals, c, name in ((o, ORIG, 'Original'), (p, NEW, 'Optimized')):
        pts = ' '.join(f'{sx(i):.1f},{sy(v):.1f}' for i, v in enumerate(vals))
        s.append(f'<polyline points="{pts}" fill="none" stroke="{c}" stroke-width="2.5" stroke-linejoin="round"/>')
        pass
    for k, (c, name) in enumerate(((NEW, 'Optimized'), (ORIG, 'Original'))):
        y = sy(56) + k * 18
        s.append(f'<line x1="{W - R + 10}" y1="{y}" x2="{W - R + 30}" y2="{y}" stroke="{c}" stroke-width="3"/>')
        s.append(f'<text x="{W - R + 36}" y="{y + 4}" font-size="12.5" font-weight="700" fill="{c}">{name}</text>')
    s.append('</svg>')
    return '\n'.join(s)


def time_chart():
    parts = [('Game logic (vblank interrupt, 60 times a second)', 30, '#475569'),
             ('Preparing drawing jobs, other work', 24, '#94a3b8'),
             ('Waiting for the GPU to finish a job', 19, ORIG),
             ('Finished early, waiting for the screen refresh', 12, '#cbd5e1'),
             ('Copying GPU programs from the cartridge', 9, '#f59e0b'),
             ('Starting GPU jobs', 6, '#fcd34d')]
    W, L, y0, bh = 680, 0, 6, 30
    s = [f'<svg viewBox="0 0 {W} 150" width="100%" role="img" aria-label="Where the 68000 time goes">']
    x = 0
    for name, v, c in parts:
        w = v / 100 * W
        s.append(f'<rect x="{x}" y="{y0}" width="{w - 1.5}" height="{bh}" fill="{c}"/>')
        if v >= 9:
            tc = INK if c in ('#cbd5e1', '#fcd34d', '#94a3b8') else '#fff'
            s.append(f'<text x="{x + w / 2}" y="{y0 + 20}" font-size="12" font-weight="700" fill="{tc}" '
                     f'text-anchor="middle">{v} %</text>')
        x += w
    for i, (name, v, c) in enumerate(parts):
        col, row = i % 2, i // 2
        lx, ly = col * 345, 66 + row * 26
        s.append(f'<rect x="{lx}" y="{ly - 10}" width="12" height="12" fill="{c}"/>')
        s.append(f'<text x="{lx + 18}" y="{ly}" font-size="12" fill="{INK}">{name} ({v} %)</text>')
    s.append('</svg>')
    return '\n'.join(s)


def song_rows():
    """the table of MUSIC.md without the links"""
    rows = [l.strip('| \n').split(' | ') for l in open(os.path.join(T, 'MUSIC.md')) if l.startswith('| ') and l[2] in 'AB' and l[3] == ' ']
    assert len(rows) == 12
    return '\n'.join('<tr>' + ''.join(f'<td>{c}</td>' for c in x[:4]) + '</tr>' for x in rows)


def img(name, alt, cls='shot'):
    return f'<img class="{cls}" src="img/{name}" alt="{alt}">'


html = f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<title>Tempest 2026: what changed and how to test it</title>
<style>
@page {{ size: letter; margin: 0.7in 0.75in 0.75in; }}
body {{ font-family: "Noto Sans", "DejaVu Sans", sans-serif; color: {INK}; font-size: 10pt; line-height: 1.45; }}
h1 {{ font-size: 25pt; line-height: 1.15; margin: 0 0 6pt; letter-spacing: -0.01em; }}
h2 {{ font-size: 15pt; margin: 22pt 0 6pt; padding-top: 4pt; border-top: 2px solid {INK}; break-after: avoid; }}
h3 {{ font-size: 11.5pt; margin: 14pt 0 3pt; break-after: avoid; }}
p {{ margin: 0 0 7pt; }}
.lede {{ font-size: 12pt; color: #374151; margin-bottom: 12pt; }}
.meta {{ color: {MUTED}; font-size: 9.5pt; margin-bottom: 14pt; }}
.shot {{ width: 100%; image-rendering: pixelated; border-radius: 3px; display: block; }}
figure {{ margin: 8pt 0 12pt; break-inside: avoid; }}
figcaption {{ font-size: 9pt; color: {MUTED}; margin-top: 4pt; }}
.two {{ display: grid; grid-template-columns: 1fr 1fr; gap: 10pt; }}
.four {{ display: grid; grid-template-columns: 1fr 1fr 1fr 1fr; gap: 6pt; }}
.stats {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 10pt; margin: 10pt 0 14pt; }}
.stat {{ border-left: 3px solid {NEW}; padding: 2pt 0 2pt 9pt; }}
.stat b {{ display: block; font-size: 20pt; line-height: 1.1; }}
.stat span {{ font-size: 9pt; color: {MUTED}; }}
table {{ border-collapse: collapse; width: 100%; font-size: 9.5pt; margin: 6pt 0 10pt; break-inside: avoid; }}
th {{ text-align: left; border-bottom: 1.5px solid {INK}; padding: 3pt 6pt 3pt 0; }}
td {{ border-bottom: 1px solid {GRID}; padding: 3pt 6pt 3pt 0; vertical-align: top; }}
td.n {{ text-align: right; font-variant-numeric: tabular-nums; }}
code {{ font-family: "Noto Sans Mono", "DejaVu Sans Mono", monospace; font-size: 9pt; }}
.note {{ background: #f3f4f6; padding: 7pt 10pt; border-radius: 4px; font-size: 9.5pt; break-inside: avoid; }}
.page {{ break-before: page; }}
ul {{ margin: 0 0 8pt; padding-left: 16pt; }} li {{ margin-bottom: 2pt; }}
</style></head><body>

<h1>Tempest 2026</h1>
<p class="meta">An unofficial, optimized version of Tempest 2000 for the Atari Jaguar. What changed, how it was measured, and how to test it. Test set 24, December 25, 2026.</p>
<p class="lede">The 1994 cartridge slows down whenever the screen gets busy. This version keeps the original game
but runs it faster: the busiest stretch of level 59 goes from 19.5 to 29.5 frames per second. Beside it are two more
games, "Tempest 2026 A" and "Tempest 2026 B", with 64 new levels and twelve songs, six of them written for Tempest 2000 in 1993 and never used. There is a map to try any
level, a level maker, a camera that turns with the claw, spinner support, and help for every game.</p>

<figure>{img('side-by-side.png', 'Original and optimized side by side on level 59')}
<figcaption>The same moment of level 59 with the same controller input: original at 23 fps, optimized at 30.
From the side-by-side video <code>t2k-original-vs-optimized-L59.mp4</code>.</figcaption></figure>

<div class="stats">
<div class="stat"><b>+51 %</b><span>frame rate in the busiest stretch of level 59 (19.5 to 29.5 fps)</span></div>
<div class="stat"><b>64 + 12</b><span>new levels and songs in Tempest 2026 A and B; "Tempest 2000" keeps its own</span></div>
<div class="stat"><b>6 MB</b><span>with 2.4 MB still free; also as a 4 MB file; <code>t2k-plus</code>, without the new games, is still 2 MB</span></div>
</div>

<h2 class="page">New in this version</h2>
<p>Since test set 23 (version 0.13.0):</p>
<ul>
<li><b>Camera "Tempest 3026"</b> takes about a third less of the processor's time, after Duke Mookem asked for more speed.</li>
<li><b>Reset without side effects:</b> * and # together no longer switch the level number or the "tink" on the way. Reported by Shinto.</li>
</ul>
<p>Since test set 22 (version 0.12.0):</p>
<ul>
<li><b>Camera "Tempest 3026"</b> turns smoothly at corners. It used to snap on angular levels and shake on zigzags. Duke Mookem
found this and suggested fixing it. Pictures are in the chapter about the camera.</li>
<li><b>6 MB cartridge,</b> with room for more. The same game also comes as a 4 MB file.</li>
<li><b>Level map:</b> the same pictures in less than a quarter of the space. Going to another card takes about 0.3 seconds.</li>
<li><b>Help pages</b> brought up to date.</li>
</ul>
<p>Since test set 20 (version 0.11.0). Those marked * were suggested by Shinto, host of the Atari Jaguar Game by Game Podcast
(<code>atarijaguargamebygame.libsyn.com</code>), who tests on a real Jaguar.</p>
<ul>
<li><b>Spinner support</b> * on the game options screen, without the secret code of 1994.</li>
<li><b>Six unused songs of 1993</b> * open both new games, and play late in Tempest 2000.</li>
<li><b>Help for every game:</b> Pause, then C. The main help is on keypad #.</li>
<li><b>Music page</b> in the main help: plays any of the 19 songs.</li>
<li><b>Level number</b> * moved to the bottom right, away from the warp tokens.</li>
<li><b>Camera "Tempest 3026"</b> * keeps up with a fast spinner.</li>
<li><b>Clearer names</b> * on the options screen: "button setup" and "control setup".</li>
</ul>

<h2>What a player notices</h2>
<p>Busy screens no longer drag. In play testing on a MiSTer the difference showed most where it hurt most: no more
deaths caused by the game falling behind the controller, enemies can be fought off instead of escaped with the jump
power-up, and the large webs no longer need the keypad zoom to be playable.</p>

<h3>The level number</h3>
<p>The current level is shown in the bottom right corner during play, in the same digits as the score, away from the
warp tokens at the top right. (<code>t2k-plus</code> still has it at the top right.) Tempest Duel and the bonus levels do not show it. The level select screen now names the level above the bonus line, spaced like the line below it.
Keypad <b>*</b> turns the number in play off and on (the level select screen always shows it). Pressing * together with # is
still the game's reset to the title screen. One of the two is always down a moment earlier, so each key acts when it is let go, and
only if the other was not pressed.</p>
<div class="two">
<figure>{img('level-tokens.png', 'Level 1 in play with the level number at the bottom right and two warp tokens at the top right')}
<figcaption>Level number at the bottom right, two warp tokens at the top right.</figcaption></figure>
<figure>{img('select-level.png', 'Level select screen showing LEVEL 17 above the bonus')}
<figcaption>Number and name of the level above "92800 BONUS" on the level select screen.</figcaption></figure>
</div>

<div style="break-inside: avoid"><h3>Every level, even ones too</h3>
<p>The original's level select screen offered only odd levels. It now offers every level up to the highest one you have
reached, and starts there; without a Key or an earlier game that is levels 1 to 16. Even levels have their own start
bonus, from the game's own formula. Keys work as before: they store an odd level, so a Key can offer one level less
than you reached.</p>
<h3>Time played</h3>
<p>The pause screen shows how long the current game has lasted, and the Game Over screen shows the final time (in
Tempest Duel, only the pause screen does). Time spent paused does not count. Hiding "PAUSED" for a clear view of the
screen hides the time as well.</p>
<div class="four" style="grid-template-columns: 1fr 1fr 1fr">
<figure>{img('select-even.png', 'Level select screen showing LEVEL 18')}<figcaption>Level 18 on the level select
screen.</figcaption></figure>
<figure>{img('pause-time.png', 'Pause screen with the time played')}<figcaption>Time played while paused.</figcaption></figure>
<figure>{img('over-time.png', 'Game Over screen with the final time')}<figcaption>The final time at Game
Over.</figcaption></figure>
</div></div>

<div style="break-inside: avoid"><h3>The rings that were out of reach</h3>
<p>In the bonus levels where you fly through rings, you must pass within 8 units of a ring's center. The original's
controls stop climbing (and diving) at 40 units, but the second half of the first course has rings at 48 and 64. The
only way through was to let go of the pad at full speed just below the limit and coast over it. Two later courses have
rings at 96 to 112, which even that cannot reach. The limit is now 120, so every ring can be flown through; speed,
steering and the rings themselves are unchanged.</p>
<div class="two">
<figure>{img('ring-old.png', 'Original controls: the ring is above the crosshair')}<figcaption>Original limit: as high as
holding Up goes, and the ring at 64 passes overhead.</figcaption></figure>
<figure>{img('ring-new.png', 'New limit: the ring is centered')}<figcaption>New limit: a ring at 64, reached.</figcaption></figure>
</div></div>

<h3>The spike sound switch</h3>
<p>Shooting a spike plays a "tink". With the rapid-fire Particle Laser on a spike this reached 19 tinks a second,
each cutting off another sound on the game's four effect channels, which is the clipping-like chatter heard in busy
play. Press keypad <b>#</b> during play to turn the tink off or back on; the game confirms it with its own message
style. It starts on, as in the original, every time the console is switched on. # was the only keypad key the game
does not already use during play (1 to 9 change the view, 0 the music, 6 is the warp cheat). * and # also work
while the game is paused; the pause screen then shows the new setting under "PAUSED".</p>
<div class="four">
<figure>{img('tink-off.png', 'SPIKE TINK OFF message')}<figcaption>Keypad # once: "SPIKE TINK OFF".</figcaption></figure>
<figure>{img('tink-on.png', 'SPIKE TINK ON message')}<figcaption>Keypad # again: "SPIKE TINK ON".</figcaption></figure>
<figure>{img('level-off.png', 'LEVEL NUMBER OFF message')}<figcaption>Keypad *: "LEVEL NUMBER OFF", the number at the bottom
right is gone.</figcaption></figure>
<figure>{img('pause-tink-off.png', 'Pause screen with SPIKE TINK OFF')}<figcaption>While paused, the setting shows under
"PAUSED".</figcaption></figure>
</div>

<div style="break-inside: avoid"><h3>The original cheats still work</h3>
<p>The well-known cheat is unchanged, and was tested on both the original cartridge and this version with the same
result. On the "Select Game Type to Play" screen, hold <b>A + 1 + 4 + 7</b> together until the game says
"Excellent!". Then, during play, <b>Option</b> skips to the next level ("Outta here!", 5,000 points) and keypad
<b>6</b> turns on warp ("Warp enabled"). Option is ignored while the web is still zooming in; press it once play has
begun. The new keys (# and *) do not overlap the cheat keys.</p>
<div class="four">
<figure>{img('cheat-select.png', 'Select Game Type to Play screen')}<figcaption>Hold A+1+4+7 here.</figcaption></figure>
<figure>{img('cheat-warp.png', 'Warp enabled')}<figcaption>Keypad 6: "Warp enabled".</figcaption></figure>
<figure>{img('cheat-outtah.png', 'Outta here')}<figcaption>Option: "Outta here!"</figcaption></figure>
<figure>{img('cheat-next.png', 'On to the next level')}<figcaption>On to level 2.</figcaption></figure>
</div></div>

<h2 class="page">Tempest 2026: the new levels</h2>
<p>The game type screen has two new lines. <b>Tempest 2000</b> is the original game with its own levels and music.
<b>Tempest 2026 A</b> and <b>Tempest 2026 B</b> play by the same rules, each on 32 new webs with names, none of them from
the original. Two games, because Tempest is hard: both start gently at level 1, so nobody has to survive the first 32
new levels to see the others. After level 32 the shapes start again from the first, as in the original. The bonus levels
are the original ones. Traditional, Plus and Duel keep their levels.</p>
<div class="four" style="grid-template-columns: 1fr 1fr 1fr">
<figure>{img('new-a11.png', 'Level 11 in play')}<figcaption>A, level 11: House</figcaption></figure>
<figure>{img('new-a16.png', 'Level 16 in play')}<figcaption>A, level 16: Rocket</figcaption></figure>
<figure>{img('new-27.png', 'Level 27 in play')}<figcaption>A, level 27: Pyramid steps</figcaption></figure>
<figure>{img('new-b11.png', 'Tempest 2026 B, level 11 in play')}<figcaption>B, level 11: Bucket</figcaption></figure>
<figure>{img('new-b16.png', 'Tempest 2026 B, level 16 in play')}<figcaption>B, level 16: Bottle</figcaption></figure>
<figure>{img('new-b23.png', 'Tempest 2026 B, level 23 in play')}<figcaption>B, level 23: Invader</figcaption></figure>
</div>
<p>The name is shown on the level select screen and again on the way to the next level. Tempest 2000 shows names for its
32 original levels in the same places. Most of those come from comments in the game's source, such as "kiss of death"
and "giraffe's neck"; the rest were added. Traditional, Plus and Duel show no names.</p>
<div class="two" style="width: 56%">
<figure>{img('select-name.png', 'Level select screen: LEVEL 30 SQUARE SPIRAL')}<figcaption>Choosing level 30 of A, Square
spiral.</figcaption></figure>
<figure>{img('next-name.png', 'LEVEL 2 BUTTERFLY above SUPERZAPPER RECHARGE')}<figcaption>On the way to level 2 of A,
Butterfly.</figcaption></figure>
</div>

<h2 class="page">The songs</h2>
<p>Each of the two new games starts with three songs that were written for Tempest 2000 in 1993 and left out of the cartridge.
Shinto suggested them. Songs by other artists, offered for free use, follow. None is heard twice in the 64 levels.</p>
<table><tr><th>Levels</th><th>Song</th><th>Author</th><th>License</th></tr>
{song_rows()}
</table>
<p>Tempest 2000 itself plays tunes 6, 8, 10 and 11 from levels 65, 74, 83 and 92 on. The original started its four songs again
there. The title screen, the bonus levels, Traditional, Plus and Duel keep the original music.</p>
<p>The six tunes of 1993 belong to the original game; nobody has licensed them for this project. The licenses of the others were
checked on each song's Mod Archive page; the links are in <code>MUSIC.md</code> (<code>SONGS.txt</code> in the patch download).
All songs are unchanged. Stardust Jam and AI Renaissance are no longer in: they change their tempo in a way the game's player
ignores. Ice-breaker made room for the others.</p>

<h2 class="page">Help in the game</h2>
<p>Press keypad <b>#</b> on the game type screen, or choose "help" in the game options, for the main help: 18 pages on how to play, the
controls, the game types, everything new, testing, and credits. Up and Down choose a page and Fire opens it; Left and Right turn
the pages; Option goes back.</p>
<p><b>Each game has help of its own.</b> Pause it and press <b>C</b>: Traditional, Plus, Tempest 2000, Tempest 2026 and Duel each show
their own pages, with hints, enemies and what they are worth, and power-ups where the game has them. C goes back to the pause screen.</p>
<div class="four">
<figure>{img('help.png', 'Contents of the main help')}<figcaption>The main help.</figcaption></figure>
<figure>{img('pause-time.png', 'Pause screen with the line press C for help')}<figcaption>Pause: "Press C for help".</figcaption></figure>
<figure>{img('help-2000.png', 'First help page of Tempest 2000')}<figcaption>Help of Tempest 2000.</figcaption></figure>
<figure>{img('music.png', 'Music page')}<figcaption>The music page.</figcaption></figure>
</div>
<h3>The music page</h3>
<p>Page 9 of the main help lists all 19 songs in the cartridge. Up and Down choose one, Fire plays it. The title song comes back when you
leave the help.</p>
<h2>Playing with a spinner</h2>
<p>The 1994 game could already read a spinner (rotary controller), but only after Pause was pressed on both controllers at the options
screen. Now it is on the menu: press <b>Option</b> on the game type screen, choose <b>control setup</b>, and press Fire on "p1 joypad" to
make it "p1 rotary". The setting is saved. The spinner also works in the menus, the level map, the level maker and the help.</p>
<ul>
<li>On the level select screen A and C change the level, and B starts.</li>
<li>Initials for a high score are entered with controller 2, as in the original.</li>
<li>With a normal controller, leave it on "joypad".</li>
</ul>
<p>What used to be called "control setup", the choice of buttons for fire, jump and Superzapper, is now "button setup".</p>
<div class="two" style="width: 46%">
<figure>{img('options.png', 'Game options screen')}<figcaption>The game options.</figcaption></figure>
<figure>{img('control-setup.png', 'Control setup with p1 joypad')}<figcaption>Control setup.</figcaption></figure>
</div>

<h2 class="page">The level map</h2>
<p>Press <b>Pause</b> on the game type screen to see every level at once, and start any of them. (The map is also a line of
the game options.) There are three cards of 32 levels: Tempest 2000, Tempest 2026 A and Tempest 2026 B.</p>
<ul>
<li><b>Joypad:</b> moves the frame; the name of the selected level is at the bottom. Hold a direction to keep moving.</li>
<li><b>Past the left or right edge:</b> the next card.</li>
<li><b>Fire:</b> starts that level at once, in the game it belongs to.</li>
<li><b>Option:</b> back to the game type screen.</li>
</ul>
<p>A game started from the map is practice. It has the usual lives and goes on to the next levels, but it leaves the high
scores, the Keys and the highest level reached as they were.</p>
<figure style="width: 52%">{img('map-3.png', 'Level map, card 3')}<figcaption>Card 3: Tempest 2026 B.</figcaption></figure>
<div class="two">
<figure>{img('map-1.png', 'Level map, card 1')}<figcaption>Card 1: the original levels. Their names are now
shown in Tempest 2000 too.</figcaption></figure>
<figure>{img('map-2.png', 'Level map, card 2')}<figcaption>Card 2: Tempest 2026 A.</figcaption></figure>
</div>

<h2 class="page">The level maker</h2>
<p>Press <b>Option</b> on the game type screen and choose <b>level maker</b>. It makes one new level at a time, shows it
turning slowly, and lets you play it. Four levels can be kept; they stay in the cartridge's memory after power off.</p>
<table><tr><th style="width: 22%">Button</th><th>What it does</th></tr>
<tr><td><b>A</b></td><td>Makes a new level</td></tr>
<tr><td><b>B</b></td><td>Plays it</td></tr>
<tr><td><b>C</b></td><td>Keeps it, or removes it if it is already kept</td></tr>
<tr><td><b>Left, Right</b></td><td>Look through the kept levels</td></tr>
<tr><td><b>Pause</b></td><td>Plays the kept levels one after the other</td></tr>
<tr><td><b>0 to 9</b></td><td>Type a five-digit code</td></tr>
<tr><td><b>Option</b></td><td>Back</td></tr>
</table>
<p>Every level has a code, and the same code makes the same level on every Jaguar, so a good one can be passed on as five
digits. The codes go from 00001 to 65535; type all five digits, 00033 for 33. About 2 codes in 100 have no level, and the
screen says so. Most levels appear in a fraction of a second, a few take up to a second and a half.</p>
<p>These games are practice, like those from the level map: no high score, no Key, no levels unlocked. After Game Over
the level maker comes back. "Clear cartridge memory" in the game removes the four kept levels as well.</p>
<div class="four" style="grid-template-columns: 1fr 1fr 1fr">
<figure>{img('maker.png', 'Level maker screen with code 12345')}<figcaption>The level maker with code
12345.</figcaption></figure>
<figure>{img('made-12345.png', 'The level of code 12345 in play')}<figcaption>Code 12345 in play.</figcaption></figure>
<figure>{img('made-40306.png', 'The level of code 40306 in play')}<figcaption>Code 40306 in play.</figcaption></figure>
</div>

<h2 class="page">The camera "Tempest 3026"</h2>
<p>With this camera the claw stays at the bottom of the screen and the web turns around it. A player on Discord asked
for it. Press <b>Option</b> on the game type screen, choose <b>display setup</b>, and switch the third line from "normal
camera" to "tempest 3026". It starts switched off, and the setting is saved.</p>
<div class="four" style="grid-template-columns: 1fr 1fr 1fr">
<figure>{img('display-setup.png', 'Display setup with the line tempest 3026')}<figcaption>Display setup, third
line.</figcaption></figure>
<figure>{img('cam-normal.png', 'Level 12, normal camera')}<figcaption>Level 12 of A, normal camera.</figcaption></figure>
<figure>{img('cam-3026.png', 'Level 12, camera Tempest 3026')}<figcaption>The same moment with Tempest
3026.</figcaption></figure>
</div>
<ul>
<li>It works in all one-player games, on made levels too. Games for two players and the bonus levels keep the normal
view.</li>
<li>It costs some speed. In the emulator, on four busy levels, its share of the processor's time fell from 1.2 to 1.4 thousandths of a
second per 1/60 second in test set 23 to 0.8 to 0.9 now. The picture is the same. Where a level only just reaches a frame rate, it can still
drop to the next step. With the normal camera the speed is unchanged. A MiSTer with one RAM module runs the Jaguar core slower than one with two;
the gain there has not been measured.</li>
</ul>
<h3>Smooth at corners</h3>
<p>Up to version 0.12.0 the camera kept the claw's own lane level. On round webs that is fine, but at a corner the next lane
points somewhere else entirely, and the whole picture snapped around, as Duke Mookem reported. Now it follows the average direction of seven lanes, the
claw's and three to each side, with the near ones counting more. It starts to turn before a corner and ends after it, and the
steps of a zigzag cancel out. The price: at a corner the claw's lane is tilted for a moment, and at the ends of Stairs the web
hangs at a slight slant.</p>
<figure style="width: 64%">{img('cam-strip-49.png', 'Stairs: four steps with the old camera above and the new one below')}<figcaption>"Stairs" (level 18
of A), the claw one lane further in each picture. Above, version 0.12.0: the web flips at every step. Below, this version.</figcaption></figure>
<p>How far the picture turned in the emulator, with the same buttons, in 0.12.0 and now: Stairs 697 and 45 degrees, the cat's head
(level 26) 3,086 and 1,910, the circle (level 1) 1,952 and 1,929.</p>

<h2 class="page">The new name</h2>
<p>The game calls itself Tempest 2026 on the title screen, and the game type screen offers it, as A and B, beside Tempest 2000. Anyone who
wants only the faster original game, with its name and picture, can use <code>t2k-plus.j64</code>. It is an unofficial version of Tempest 2000 either
way, and the Llamasoft credit and the Atari copyright lines stay as they were.</p>
<h3>Title screen</h3>
<div class="two" style="width: 74%">
<figure>{img('title-2000.png', 'Original title screen: Tempest 2000')}<figcaption><b>Original</b> (1994)</figcaption></figure>
<figure>{img('title-2026.png', 'Altered title screen: Tempest 2026')}<figcaption><b>Altered</b>, at the same
moment</figcaption></figure>
</div>
<p>The digits were redrawn, not just swapped. In the original picture the marble spills over the gold outline, the
outline has gaps, and a dark ragged fringe around each digit blots out the moving background. The new digits have one
closed rim and nothing outside it. Their marble comes from the original digits.</p>
<div class="two" style="width: 74%">
<figure>{img('title-2000-zoom.png', 'The original 2000 enlarged')}<figcaption>Original, enlarged: spill, gaps and dark
fringe.</figcaption></figure>
<figure>{img('title-2026-zoom.png', 'The new 2026 enlarged')}<figcaption>Altered, enlarged: clean to the
rim.</figcaption></figure>
</div>
<h3>Game type screen</h3>
<div class="two" style="width: 74%">
<figure>{img('menu-2000.png', 'Original game type screen')}<figcaption><b>Original:</b> "TEMPEST 2000"</figcaption></figure>
<figure>{img('menu-2026.png', 'Altered game type screen')}<figcaption><b>Altered:</b> "2026 A" and "2026 B" added</figcaption></figure>
</div>

<h2 class="page">The speed-up</h2>
<p>All measurements come from Budfolk's jagemu in exact timing mode, which models the Jaguar's bus and was checked
against the MiSTer's dual-RAM Jaguar core: the speed tint showed the same colors in the same places on both.
The reference point is the busiest stretch of the original level 59 with the same scripted controller input. The figures
are from test sets 6 to 9; the code that makes the game faster has not changed since. The new levels were not measured.</p>
<figure>{bar_chart()}<figcaption>Each step measured on the same two seconds of level 59. The faster cartridge timing
(gray) only works on the MiSTer and adds nothing once the code runs from RAM, so the final version leaves it out.
</figcaption></figure>
<figure>{line_chart()}<figcaption>Frame rate second by second from the side-by-side recording. Both start level 59
together; once the play gets busy the original falls to 20 to 25 fps while the optimized version holds 30.
</figcaption></figure>

<h3>Where the time went</h3>
<p>A profile of one busy second of the original shows that no chip was ever fully busy. The 68000 limited the frame,
and most of its time was waiting: for the GPU, for the bus, and for slow reads from the cartridge. The GPU was idle
three quarters of the time.</p>
<figure>{time_chart()}<figcaption>The original 68000's time in busy level 59 (51 ms per frame). Game logic runs in
the 60 Hz interrupt whatever the frame rate, so the drawing side had to shrink.</figcaption></figure>

<h3>Change 1: GPU programs copied to RAM (19.5 to 22.5 fps)</h3>
<p>The GPU's own memory holds 4 KB, so the game swaps nine drawing programs in and out, six to eight times every
frame. Each swap copied about 3 KB from the cartridge, half a millisecond with the 68000 stopped. Each program is now
copied once into unused RAM and reloaded from there, 3.8 times faster. This step is folded into change 2, which
puts the programs in RAM along with the code.</p>

<h3>Change 2: the 68000 runs its code from RAM (to 29.5 fps)</h3>
<p>A retail cartridge is read at the slowest speed the console offers, and the 68000 fetches every instruction from
it. Setting the cartridge header to the MiSTer's faster timing alone gave 26 fps, which showed how much those fetches
cost. The portable fix: at power-on a small loader copies the 120 KB of code into RAM and starts the game there.
Pictures, music and samples stay in the cartridge.</p>
<ul>
<li>The code is linked twice, once for the cartridge address and once for RAM. Every value that differs between the
two is a reference to code; those references, about 1,500, are pointed at the RAM copy.</li>
<li>The copy sits at <code>$C0000</code>. Filling all RAM with a marker before start-up and playing the attract mode
and level 59 showed <code>$85000-$FFFFF</code> is never touched; nothing in the source points there either.</li>
<li>A write watch on the copy saw no writes in attract mode and 40 seconds of play.</li>
</ul>

<h3>Change 3: the spike tink</h3>
<p>Counting every sound effect the game started showed the tink as the main source of the chatter: up to 19 a second
at different pitches. Limiting it to 5 a second already sounded much cleaner in play testing; turning it off entirely
removed the sound most associated with the slowdown. The keypad switch gives both choices.</p>

<h3>Tried, and left out</h3>
<table><tr><th>Experiment</th><th class="n">Result</th><th>Why</th></tr>
<tr><td>Acknowledge the interrupt at its start, not its end</td><td class="n">22.5 to 21.0</td>
<td>During the interrupt the 68000 outranks the GPU on the bus. That helps here, because the 68000 is the limit.</td></tr>
<tr><td>Poll the GPU less often while waiting</td><td class="n">slower</td>
<td>The GPU jobs are short; noticing their end later cost more than the bus time saved.</td></tr>
<tr><td>Let the 68000 work while the GPU draws</td><td class="n">not built</td>
<td>While the GPU and blitter draw, they outrank the 68000, which can then barely fetch an instruction.</td></tr>
</table>

<h2>How it is built</h2>
<p>The source is the cleaned-up original from <code>github.com/mwenge/tempest2k</code>. Two rules kept the game intact:</p>
<ul>
<li><b>Nothing moves.</b> Pictures, music and samples sit at fixed cartridge addresses right after the code, so the
code can never change size. Every change is a hook exactly as long as the instructions it replaces, jumping to new
code placed in the empty space at the very end of the cartridge. The new levels fill a gap left by unused pieces of old
sounds; the songs, the map and the help pages are behind the first 2 MB.</li>
<li><b>Every change is a switch.</b> Built without switches, the result is byte for byte the retail cartridge; this
is checked on every build. Both rmac/rln and Budfolk's jagasm/jaglink reproduce it.</li>
</ul>
<table><tr><th>Switch</th><th>What it does</th><th>In Tempest 2026</th></tr>
<tr><td><code>RAMCODE=1</code></td><td>68000 code (and the GPU programs) run from a RAM copy</td><td>yes</td></tr>
<tr><td><code>METER=1</code></td><td>Level number in play and on the level select screen</td><td>yes</td></tr>
<tr><td><code>NOTINT=1</code></td><td>Leaves out the speed tint of <code>METER</code></td><td>yes</td></tr>
<tr><td><code>TINKKEY=1</code></td><td>Keypad # turns the spike tink off and on; with <code>METER</code>, keypad * the level number</td><td>yes</td></tr>
<tr><td><code>EVENSEL=1</code></td><td>Even levels on the level select screen (12 bytes changed, none added)</td><td>yes</td></tr>
<tr><td><code>PLAYTIME=1</code></td><td>Time played on the pause and Game Over screens</td><td>yes</td></tr>
<tr><td><code>RINGFIX=1</code></td><td>Every ring of the flying bonus levels can be reached (two numbers changed)</td><td>yes</td></tr>
<tr><td><code>NEWWEBS=1</code></td><td>The new games: 64 new levels with names</td><td>yes</td></tr>
<tr><td><code>NEWMUSIC=1</code></td><td>Twelve songs for it; makes a 6 MB cartridge (4 MB with <code>CART=4</code>)</td><td>yes</td></tr>
<tr><td><code>BIGMENU=1</code></td><td>Tempest 2026 as two games, A and B; level map; level names in Tempest 2000</td><td>yes</td></tr>
<tr><td><code>MAKER=1</code></td><td>The level maker, and the camera "Tempest 3026"</td><td>yes</td></tr>
<tr><td><code>HELP=1</code></td><td>The help pages; needs <code>FEEDBACK</code></td><td>yes</td></tr>
<tr><td><code>SPINNER=1</code></td><td>The spinner on the options screen</td><td>yes</td></tr>
<tr><td><code>FEEDBACK=1</code></td><td>Level number at the bottom right, new option names, faster camera, late songs in Tempest 2000, help for each game, music page</td><td>yes</td></tr>
<tr><td><code>TITLE2026=1</code></td><td>The name Tempest 2026 on the title and game type screens</td><td>yes (0 keeps "2000")</td></tr>
<tr><td><code>SFXLIM=N</code></td><td>Spike tink at most once per N fields (65535: never)</td><td>no</td></tr>
<tr><td><code>OVLCACHE=1</code></td><td>GPU programs reloaded from RAM copies (superseded by <code>RAMCODE</code>)</td><td>no</td></tr>
<tr><td><code>ROM5=1</code></td><td>Faster cartridge timing in the header; MiSTer only</td><td>no</td></tr>
<tr><td><code>TESTROM=1</code>, <code>T2KMAX=n</code></td><td>Test aids: infinite lives; level select up to level n+1</td><td>test ROMs</td></tr>
<tr><td><code>POWERUP=1</code></td><td>Test aid: the Particle Laser on every shot</td><td>no</td></tr>
<tr><td><code>EARLYACK</code>, <code>GPWAIT</code></td><td>The two experiments above, measured slower</td><td>no</td></tr>
</table>

<h2>Testing guide</h2>
<table><tr><th>ROM (test set 24)</th><th>For</th></tr>
<tr><td><code>tempest-2026-6MB.j64</code></td><td>Normal play: real lives, levels unlock as in the original, level map for practice</td></tr>
<tr><td><code>tempest-2026-6MB-test.j64</code></td><td>Infinite lives, level select from 99 down (so it never reaches Game Over); Option in play compares cameras</td></tr>
<tr><td><code>tempest-2026-4MB.j64</code>, <code>-4MB-test.j64</code></td><td>The same two in 4 MB, if a 6 MB file does not start</td></tr>
<tr><td><code>t2k-plus.j64</code></td><td>Only the faster Tempest 2000, 2 MB: no new levels or songs, original name</td></tr>
</table>
<div style="break-inside: avoid"><h3>Reading the speed tint</h3>
<p>A build without <code>NOTINT</code> colors the black background by how long the last picture took
(<code>tempest-2026-tint-test.j64</code> of test set 13 is one; set 24 has none). Colors are judged on dark areas;
the tint also shows through the see-through webs, so judge looks on the ROMs without it.</p>
<div class="four">
<figure>{img('10-meter-green-60fps-zoom.png', 'green')}<figcaption><b>Green</b>: 60 fps</figcaption></figure>
<figure>{img('11-meter-yellow-30fps-early-play.png', 'yellow')}<figcaption><b>Yellow</b>: 30 fps</figcaption></figure>
<figure>{img('12-meter-orange-20fps-particle-laser.png', 'orange')}<figcaption><b>Orange</b>: 20 fps</figcaption></figure>
<figure>{img('13-meter-red-15fps-busy.png', 'red')}<figcaption><b>Red</b>: 15 fps or less</figcaption></figure>
</div></div>
<h3>What to check</h3>
<ul>
<li>Game type screen: six lines and three hints, all readable on your TV. A and B both start at level 1.</li>
<li>New levels: is every lane easy to see and to reach?</li>
<li>Practice: after a game started from the map, no high score or Key is asked for, and the level select screen offers no
more levels than before. After a normal game all of that still works.</li>
<li>Songs: the right one plays on each level, as loud as it should be next to the sound effects, and comes back after a
bonus level.</li>
<li>Does the 6 MB file start? Please say on what: MiSTer, GameDrive or another cartridge.</li>
<li>Level map: all three cards are complete, and the level you choose starts. The map and the help pages stand still, without flicker.</li>
<li>Level maker: the small lines at the bottom are readable on your TV, and kept levels are still there after power
off.</li>
<li>Camera "Tempest 3026", in the test ROM: Option in play goes through "7 lanes" (the normal ROM's), "9 lanes", "1 lane old"
(version 0.12.0) and "5 lanes". Which one feels best on which level? Try levels 1, 26, 27 and 31 of Tempest 2000 and level 18
of A. With the A+1+4+7 cheat on, Option skips the level instead.</li>
<li>The same with a spinner: does the claw stay near the bottom, without jerking?</li>
<li>Help: Pause and C bring up the right pages in each game, and the game goes on as before. All pages are readable up to the edges.</li>
<li>Music page: every song plays and sounds right.</li>
<li>A phone reads both QR codes (pages 15 and 16) from your TV.</li>
<li>Time played: it does not move while paused, agrees with a watch over a long game, and is readable on your TV.</li>
<li>Keypad # (tink) and * (level number): each goes away and comes back when the key is let go. Both together reset to the title, and
in the next game both settings are as before.</li>
<li>The level number is fully visible in the bottom right corner on your screen, above all on a tube TV, and gone during bonus levels.</li>
<li>First bonus level, second half: the high rings can be reached by holding Up.</li>
<li>The A+1+4+7 cheat: "Excellent!", then Option skips a level and 6 turns on warp.</li>
<li>Longer games of Traditional, Plus and Duel, and a long attract mode: only a few seconds of each were checked.</li>
</ul>
<div class="note"><b>Hardware notes.</b> All ROMs carry a signed boot block, made to start on the GameDrive, the MiSTer and
BigPEmu. On the MiSTer test set 24 works: the camera "Tempest 3026" looks right on Stairs and the cat's head, and several resets changed no settings. Set 24 has not been tried on a real Jaguar yet; set 22 works there, where Shinto played it; Shinto had played set 21 there with a spinner. On the GameDrive 6 MB is untested. BigPEmu does not model bus timing, so it shows little difference. The code-from-RAM change does not depend
on cartridge speed, so it should help on a real Jaguar as much as on the MiSTer; the frame rate there has not been measured.</div>

<h2>How the comparison videos were made</h2>
<p>All footage comes from Budfolk's <code>jagrun</code> (the command-line jagemu) in exact timing mode, which was
checked against the MiSTer's dual-RAM Jaguar core. The emulator is deterministic: no clock and no outside input, so
the same ROM with the same buttons at the same fields gives exactly the same game, every pixel and audio sample.</p>
<ul>
<li><b>The player.</b> A small Python bot (<code>tools/bot.py</code>) drives <code>jagrun --agent</code>. Every four
fields it reads the game's memory: the claw's lane, and the lane, depth and type of every active object (the 64-byte
object records the source documents). It moves toward the enemy nearest the rim, always fires, steps out of the lane
of an enemy shot or fuseball about to arrive, and uses the Superzapper when an enemy reaches the rim in another lane.
It writes down every button change with its field number.</li>
<li><b>The recording.</b> That button schedule is replayed with <code>jagrun --frames N --pad SCHEDULE --wav FILE
--shot-every 1</code>: a screenshot of every field (60 a second) and Jerry's sound output. The replay was checked
against the live run: level 21 ends on the same field in both.</li>
<li><b>The frame-rate readout.</b> Counted from the pictures themselves: how many of the last 60 fields showed a
picture different from the field before. Nothing the game reports is used.</li>
<li><b>Why the two games differ.</b> T2K's "random" numbers come from a fixed 256-byte table, stepped once per call.
The faster version draws more pictures, uses the table at a different rate, and after a few seconds of play its
enemies make different choices. Level 21 starts both sides on the same field with the same bot; for level 22 the
optimized side, which had not cleared 21, used the game's cheat to get there.</li>
<li><b>Assembly.</b> Python with PIL lays out the frames side by side; ffmpeg encodes them with two audio tracks,
optimized first and original second. The narrated demo uses a voice clone made with Chatterbox, checked line by line
with a speech recognizer.</li>
</ul>
<p>Emulated footage is exact but is not a camera on a real screen; a capture from a MiSTer or a real Jaguar is the
best confirmation.</p>

<h2>Credits</h2>
<p>Tempest 2000 by Jeff Minter (Llamasoft), published by Atari in 1994; Tempest by Dave Theurer, Atari 1981.
Cleaned-up source and build by mwenge (<code>github.com/mwenge/tempest2k</code>). Bus, cartridge and blitter
measurements, the jagemu emulator and the jagasm/jaglink/jagcart/jagrun tools from Budfolk's Atari Jaguar Almanac
(<code>atari-jaguar.com</code>), used under CC BY 4.0. Assembler rmac and linker rln by Reboot and Friends, after
Landon Dyer and Allan K. Pratt. Programming, level shapes and automated tests with Claude, an AI assistant by Anthropic. The music of Tempest 2000, with the six unused songs, by Imagitec Design. Other songs in Tempest 2026 by Drozerix, Zilly Mike, potajoe, Mark
Knight and k0wax, those marked CC BY under <code>creativecommons.org/licenses/by/4.0</code>. Enhancement ideas and testing on a MiSTer FPGA (dual-RAM Jaguar core): Scott Dowdle, Claude wrangler. Suggestions and testing on a real Jaguar: Shinto, Atari Jaguar Game by Game Podcast. Finding the faults of the camera "Tempest 3026" suggesting the fix, and asking for more speed: Duke Mookem.</p>
</body></html>
'''
out = os.path.join(D, 't2k-optimized.html')
open(out, 'w').write(html)
pdf = os.path.join(D, 'Tempest-2026.pdf')
subprocess.run(['google-chrome', '--headless', '--disable-gpu', '--no-pdf-header-footer',
                f'--print-to-pdf={pdf}', 'file://' + out], check=True,
               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
print(pdf)
