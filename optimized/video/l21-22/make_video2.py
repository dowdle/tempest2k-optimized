#!/usr/bin/env python3
"""Side-by-side video, levels 21 and 22: each version played by the same bot (tools/bot.py),
recorded by replaying the bot's own key schedule in jagrun (exact timing, every field).
The games differ after the first few seconds (see the caption); each segment starts both
sides at the same moment of their own game."""
import json, os, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont

RATE = 60054 / 1000
# (label, original first field, optimized first field, fields)
SEGS = [('Level 21', 1900, 1900, 2660),
        ('Level 22', 4560, 4932, 2560)]
NOTE = {'Level 21': 'Both start level 21 on the same field, same bot, same reaction time.',
        'Level 22': 'Original cleared 21; optimized skipped to 22 with the built-in cheat.'}
OUT = 't2k-original-vs-optimized-L21-22.mp4'


def changes(v, last):
    """1 for each field whose picture differs from the field before (a new picture on screen)."""
    cache = f'{v}-changes.json'
    if os.path.exists(cache):
        c = json.load(open(cache))
        if len(c) > last:
            return c
    c = [0, 0]; prev = None
    for f in range(1, last + 1):
        a = np.asarray(Image.open(f'{v}/f_{f:05d}.png').convert('RGB'))
        if prev is not None:
            c.append(int(not np.array_equal(a, prev)))
        prev = a
    json.dump(c, open(cache, 'w'))
    return c


B = ImageFont.truetype('/usr/share/fonts/google-noto/NotoSans-Bold.ttf', 40)
R = ImageFont.truetype('/usr/share/fonts/google-noto/NotoSans-Regular.ttf', 28)
S = ImageFont.truetype('/usr/share/fonts/google-noto/NotoSans-Regular.ttf', 22)
FPS = ImageFont.truetype('/usr/share/fonts/google-noto/NotoSans-Bold.ttf', 56)


def col(f):
    return (60, 220, 60) if f >= 45 else (240, 230, 50) if f >= 26 else (250, 150, 40) if f >= 18 else (240, 60, 50)


last = {'orig': max(o + n for _, o, p, n in SEGS), 'plus': max(p + n for _, o, p, n in SEGS)}
ch = {v: changes(v, last[v]) for v in ('orig', 'plus')}
enc = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24',
                        '-s', '1920x1080', '-r', '60054/1000', '-i', '-', '-c:v', 'libx264', '-preset', 'slow',
                        '-crf', '16', '-pix_fmt', 'yuv420p', 'video-only.mp4'], stdin=subprocess.PIPE)
for label, fo, fp, n in SEGS:
    base = Image.new('RGB', (1920, 1080), (12, 12, 16))
    d = ImageDraw.Draw(base)
    for x, t, s in ((0, 'Original (1994)', 'retail code'), (960, 'Optimized', 'code from RAM, GPU programs from RAM')):
        d.text((x + 480, 60), t, font=B, fill=(235, 235, 240), anchor='mm')
        d.text((x + 480, 108), s, font=R, fill=(150, 150, 160), anchor='mm')
    d.text((960, 1050), f'Tempest 2000, {label.lower()}. ' + NOTE[label] + ' Budfolk\'s jagemu, exact timing.',
           font=S, fill=(140, 140, 150), anchor='mm')
    for i in range(n):
        im = base.copy(); dr = ImageDraw.Draw(im)
        for v, f, x in (('orig', fo + i, 0), ('plus', fp + i, 960)):
            im.paste(Image.open(f'{v}/f_{f:05d}.png').convert('RGB').resize((960, 720), Image.NEAREST), (x, 150))
            if f >= 2098 + 60:                        # from level 21's start
                fps = sum(ch[v][f - 59:f + 1])        # new pictures in the last second
                dr.text((x + 480, 950), f'{fps} fps', font=FPS, fill=col(fps), anchor='mm')
        enc.stdin.write(im.tobytes())
    print(label, 'done', flush=True)
enc.stdin.close(); enc.wait()

# audio: the same segments cut from each side's recording, joined
def cut(wav, out, side):
    parts = []
    for k, (_, fo, fp, n) in enumerate(SEGS):
        f = fo if side == 'orig' else fp
        parts.append(f'[0:a]atrim=start={(f - 1) / RATE:.5f}:duration={n / RATE:.5f},asetpts=PTS-STARTPTS[a{k}]')
    filt = ';'.join(parts) + ';' + ''.join(f'[a{k}]' for k in range(len(SEGS))) + f'concat=n={len(SEGS)}:v=0:a=1[o]'
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', wav, '-filter_complex', filt, '-map', '[o]',
                    '-ar', '48000', out], check=True)
cut('orig.wav', 'orig-cut.wav', 'orig'); cut('plus.wav', 'plus-cut.wav', 'plus')
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', 'video-only.mp4', '-i', 'plus-cut.wav', '-i', 'orig-cut.wav',
                '-map', '0:v', '-map', '1:a', '-map', '2:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k',
                '-metadata:s:a:0', 'title=Optimized', '-metadata:s:a:1', 'title=Original',
                '-disposition:a:0', 'default', '-disposition:a:1', '0', '-shortest', OUT], check=True)
json.dump(ch, open('changes2.json', 'w'))
print('done', OUT)
