# Tempest 2000, optimized

A faster build of Jeff Minter's Tempest 2000 for the Atari Jaguar (1994), made from the source in this repository.
The original game is kept: same graphics, same sounds, same rules. The busiest screens run up to half again as fast.

| Busiest stretch of level 59 | Frames per second |
|---|---|
| Original cartridge | 19.5 |
| Optimized | 29.5 |

Measured in Budfolk's jagemu (exact timing), which matched the MiSTer dual-RAM Jaguar core.

The full write-up with screenshots, measurements and a testing guide is
[`doc/Tempest-2026.pdf`](doc/Tempest-2026.pdf).

## What changed

- **The 68000 runs its code from RAM.** A retail cartridge is read at the slowest speed the console offers, and the
  68000 fetched every instruction from it. At power-on a small loader now copies the 120 KB of code into unused RAM
  at `$C0000` and starts the game there. The GPU's drawing programs, which the game swaps in six to eight times a
  frame, are reloaded from that copy too. Pictures, music and samples stay in the cartridge.
- **Level number** in the bottom right corner during play (not in the bonus levels), and on the level select screen.
- **Bonus level rings** can all be reached: the original's controls stopped at height 40, with rings as high as 64 in
  the first course and 112 in later ones.
- **Keypad `#`** turns the spike "tink" sound off and on; **keypad `*`** turns the level number off and on, when
  the key is let go. Both together are still the reset and change neither. While
  paused, the setting is shown under "PAUSED".
- **Tempest 2026 A and B**, two more games of 32 levels each: 64 new level shapes with names and twelve songs
  ([`MUSIC.md`](MUSIC.md)) on a 6 MB cartridge (or 4 MB). "Tempest 2000" beside them keeps the original shapes and music.
- **Level map:** Pause on the game type screen shows all 96 levels, 32 to a card, and starts any of them for practice
  (no high score, no Key). The levels are also on a page to print, the [level chart](doc/Level-chart.pdf).
- **Level maker** (Option on the game type screen): makes a new level at a time, plays it, and keeps four in the
  cartridge's memory. Each level has a five-digit code that makes the same level on every Jaguar.
- **Help in the game:** keypad `#` on the game type screen opens 18 pages: how to play, controls, game types, everything
  new, how to test, credits. Each game has help of its own: Pause, then `C`.
- **Music page** in the help: plays any of the 19 songs.
- **Spinner:** "control setup" on the game options screen. The original supports a spinner but hides it behind a code.
  Tried with a real one by Shinto of the Atari Jaguar Game by Game Podcast.
- **Camera "Tempest 3026"** (display setup, off at first): the claw stays at the bottom and the web turns around it,
  smoothly at corners: it follows the average direction of seven lanes. One-player games only. It costs some speed in busy scenes (about a third less since set 24).
- The original cheat still works: hold **A + 1 + 4 + 7** on the "Select Game Type to Play" screen.

## Getting it

No ROMs are distributed here. The [`patches`](patches) folder and the Releases page have **patches** (BPS and IPS) for
your own dump of the original cartridge. [`PATCHES.txt`](PATCHES.txt) says which one to use, with the checksums before
and after. Apply them with [ROM Patcher JS](https://www.marcrobledo.com/RomPatcher.js/) in a web browser or with
[Flips](https://github.com/Alcaro/Flips/releases). The patches contain the songs credited in [`MUSIC.md`](MUSIC.md).

## How it is built

Two rules kept the game intact:

- **Nothing moves.** Pictures, music and samples sit at fixed cartridge addresses right after the code, so the code
  can never change size. Every change is a hook exactly as long as the instructions it replaces, jumping to new code
  in [`../src/extras.s`](../src/extras.s), which is linked into the empty space at the very end of the cartridge.
- **Every change is a switch.** Built with no switches, the result is byte for byte the retail cartridge, and
  `build-rom.sh` checks that on every build.

| Switch | What it does | In the release |
|---|---|---|
| `RAMCODE=1` | 68000 code and GPU programs run from a RAM copy | yes |
| `METER=1` | level number in play and on the level select screen (and the speed tint) | yes |
| `NOTINT=1` | leaves out the speed tint of `METER` | yes |
| `TINKKEY=1` | keypad `#` spike tink off/on; with `METER`, keypad `*` level number off/on | yes |
| `EVENSEL=1` | the level select screen offers even levels too (12 bytes changed, none added) | yes |
| `PLAYTIME=1` | time played, without pauses, on the pause and Game Over screens; needs `METER` and `TINKKEY` | yes |
| `RINGFIX=1` | height limit of the flying bonus levels 120 instead of 40, so every ring can be reached (two numbers) | yes |
| `NEWWEBS=1` | a second Tempest 2000 with 64 new level shapes and level names, "tempest 2026", as a fifth line on the game type screen; the original shapes stay in "tempest 2000". Needs `RAMCODE=1`. Wipes leftovers the game never reads: 39 KB free (`src/webs2026.s`, written by `tools/webs2026.py --asm`) | yes (not `t2k-plus`) |
| `NEWMUSIC=1` | twelve songs in Tempest 2026 (`MUSIC.md`), makes a 6 MB cartridge (4 MB with `CART=4` in the environment); needs `NEWWEBS=1` (`src/music2026.s`, written by `tools/music2026.py --asm`) | yes (not `t2k-plus`) |
| `BIGMENU=1` | Tempest 2026 as two games of 32 levels, A and B; level names in Tempest 2000 too; the level map (pause on the game type screen, or the game options): three cards of 32 levels, fire starts one for practice; "about" with QR code and credits; needs `NEWMUSIC=1` (pictures, packed by `tools/lz16.py`, and level chart written by `tools/cards2026.py`) | yes (not `t2k-plus`) |
| `MAKER=1` | the level maker (game options): a web from a number, 1 to 65535, four can be kept in the cartridge's memory and played; the same rules in Python: `tools/jag.py`. And the camera "tempest 3026" (display setup): the view follows the average direction of the lanes around the claw (`camavg`; in test ROMs Option in play compares four settings). `src/maker.s`; needs `BIGMENU=1` | yes (not `t2k-plus`) |
| `HELP=1` | help pages in the game: keypad `#` on the game type screen, or "help" in the game options in place of "about" (text and drawings in `tools/help2026.py`, which writes `src/help2026.s` and `src/images/cards/help.bin`); needs `BIGMENU=1` | yes (not `t2k-plus`) |
| `SPINNER=1` | "spinner setup" always on the game options screen (in the original only after Pause on both controllers); the level map, help and level maker can be used with a spinner; needs `BIGMENU=1` | yes (not `t2k-plus`) |
| `FEEDBACK=1` | set 22, mostly suggested by Shinto: level number at the bottom right; "button setup" and "control setup" (the spinner); a faster "Tempest 3026" camera; other songs in Tempest 2000 from level 65 on; help for each game on the pause screen; the music page. `HELP=1` now needs it, and it needs `MAKER=1`, `SPINNER=1`, `NEWMUSIC=1` | yes (not `t2k-plus`) |
| `TITLE2026=1` | the name Tempest 2026: redrawn title picture and the game type screen. Set by `build-rom.sh` in every build with switches; `-dTITLE2026=0` keeps the original name | yes |
| `TESTROM=1`, `T2KMAX=n` | test aids: infinite lives; level select up to level n+1 | test ROMs |
| `SFXLIM=N` | spike tink at most once per N fields (65535: never) | no |
| `POWERUP=1` | test aid: the Particle Laser on every shot | no |
| `OVLCACHE=1` | GPU programs reloaded from RAM copies (superseded by `RAMCODE`) | no |
| `ROM5=1` | faster cartridge timing in the header; MiSTer only | no |
| `EARLYACK`, `GPWAIT` | experiments, measured slower | no |

### Work folder

The tools expect this repository inside a work folder (set `T2K_WORK` to put it elsewhere):

```
work/
  src-t2k/                       this repository
  rmac/rmac, rln/rln             the assembler and linker (see the build instructions in ../README.md)
  jt-linux/jaguar-tools/bin/     Budfolk's jaguar-tools (jagcart, jagrun, ...) from atari-jaguar.com
  Tempest 2000 (World).j64       your retail ROM, to check the no-switch build against
```

`JAGTOOLS`, `RMAC`, `RLN` and `JAGRUN` override the individual paths.

```sh
optimized/tools/build-rom.sh retail                       # must print "identical to retail"
S="-dMETER=1 -dNOTINT=1 -dRAMCODE=1 -dTINKKEY=1 -dEVENSEL=1 -dPLAYTIME=1 -dRINGFIX=1"
N="-dNEWWEBS=1 -dNEWMUSIC=1 -dBIGMENU=1 -dMAKER=1 -dHELP=1 -dSPINNER=1 -dFEEDBACK=1"
optimized/tools/build-rom.sh tempest-2026-6MB $S $N
optimized/tools/build-rom.sh tempest-2026-6MB-test $S $N -dTESTROM=1 -dT2KMAX=98
CART=4 optimized/tools/build-rom.sh tempest-2026-4MB $S $N   # the same game in 4 MB
optimized/tools/build-rom.sh t2k-plus $S -dTITLE2026=0    # only the faster Tempest 2000, 2 MB
optimized/tools/mkpatch.py "Tempest 2000 (World).j64" roms/tempest-2026-6MB.j64 tempest-2026-6MB   # .bps + .ips
```

Builds land in `work/roms/` with jagcart's signed boot block, so they start on the GameDrive, the MiSTer and
BigPEmu.

## Tools

| Tool | What it does |
|---|---|
| `tools/build-rom.sh` | build a ROM with switches; second link and `rebase.py` for `RAMCODE` |
| `tools/rebase.py` | points every code reference at the RAM copy (found by linking twice and comparing) |
| `tools/jag.py` | the level maker in Python: the level of a code, as the Jaguar makes it |
| `tools/help2026.py` | draws and packs the help pages |
| `tools/lz16.py` | packs the pictures of the level map |
| `tools/mkpatch.py` | BPS and IPS patches, verified by applying them again |
| `tools/make_2026.py` | draws the "2026" title picture from the marble of the original |
| `tools/play.py` | drive `jagrun --agent` through the menus into a level |
| `tools/bot.py` | a memory-reading player: aims at the enemy nearest the rim, logs its buttons for replay |
| `tools/profile.py`, `gpuloads.py`, `gpuwaits.py`, `isrtime.py` | the measurements behind the changes |
| `tools/sfxcount.py` | counts the sound effects the game starts |
| `doc/make_doc.py` | builds the PDF (headless Chrome) |
| `video/l59`, `video/l21-22` | the side-by-side videos: button schedules, frame-change counts, assembly scripts |

## How the comparison videos were made

Budfolk's `jagrun` is deterministic: the same ROM with the same buttons at the same fields gives exactly the same
game. `tools/bot.py` plays through `jagrun --agent`, reading the claw's lane and every active object (lane, depth,
type) from memory, and writes down each button change. The schedule is replayed with
`jagrun ROM --frames N --pad SCHEDULE --wav game.wav --shot-every 1 f` for a picture of every field and the
sound. The fps readout counts how many of the last 60 fields showed a new picture. Python/PIL and ffmpeg lay out and
encode the frames.

The two versions play different games after a few seconds: T2K's random numbers come from a fixed 256-byte table,
and the faster version steps through it at a different rate.

## Rights

Tempest 2000 is © 1994 Atari Corp.; the game is by Jeff Minter (Llamasoft). This repository builds on the source
published at [github.com/mwenge/tempest2k](https://github.com/mwenge/tempest2k), which carries no license, and no
rights are granted here either. The changes are shared as source and as patches, never as ROMs.

## Credits

- Tempest 2000 by Jeff Minter (Llamasoft), Atari 1994; Tempest by Dave Theurer, Atari 1981.
- Source and build: mwenge (Robert Hogan), [github.com/mwenge/tempest2k](https://github.com/mwenge/tempest2k).
- Bus, cartridge and blitter measurements, the jagemu emulator, and the jagasm/jaglink/jagcart/jagrun tools:
  Budfolk's Atari Jaguar Almanac, [atari-jaguar.com](https://atari-jaguar.com), used under CC BY 4.0.
- Finding the faults of the camera "Tempest 3026" at corners and on zigzags, suggesting the fix, and
  asking for more speed: Duke Mookem.
- Enhancement ideas and testing: Scott Dowdle, Claude wrangler. Programming, level shapes and tests with bots: Claude,
  an AI assistant by Anthropic.
