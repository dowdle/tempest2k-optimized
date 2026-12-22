#!/usr/bin/env python3
"""Side-by-side video: original vs optimized Tempest 2000, same inputs, from the jagrun frames."""
import json, subprocess, sys
from PIL import Image, ImageDraw, ImageFont
F0, F1 = 1150, 3000                     # game menu .. just before the original is zapped
PLAY = 1858                             # level 59 starts (frame-rate readout from here)
RATE = '60054/1000'
ch = json.load(open('changes.json'))
B = ImageFont.truetype('/usr/share/fonts/google-noto/NotoSans-Bold.ttf', 40)
R = ImageFont.truetype('/usr/share/fonts/google-noto/NotoSans-Regular.ttf', 28)
FPS = ImageFont.truetype('/usr/share/fonts/google-noto/NotoSans-Bold.ttf', 56)
def col(f):
    return (64*4-1, 64*4-1, 64*4-1) if f is None else \
        (60, 220, 60) if f >= 45 else (240, 230, 50) if f >= 26 else (250, 150, 40) if f >= 18 else (240, 60, 50)
base = Image.new('RGB', (1920, 1080), (12, 12, 16))
d = ImageDraw.Draw(base)
for x, t, s in ((0, 'Original (1994)', 'retail code'), (960, 'Optimized', 'code from RAM, GPU programs from RAM')):
    d.text((x + 480, 60), t, font=B, fill=(235, 235, 240), anchor='mm')
    d.text((x + 480, 108), s, font=R, fill=(150, 150, 160), anchor='mm')
d.text((960, 1050), 'Tempest 2000, level 59, same controller input frame by frame (jagemu exact timing). '
       'Ends where the two games start to play out differently.', font=ImageFont.truetype(
       '/usr/share/fonts/google-noto/NotoSans-Regular.ttf', 22), fill=(140, 140, 150), anchor='mm')
enc = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24',
                        '-s', '1920x1080', '-r', RATE, '-i', '-', '-c:v', 'libx264', '-preset', 'slow',
                        '-crf', '16', '-pix_fmt', 'yuv420p', 'video-only.mp4'], stdin=subprocess.PIPE)
for f in range(F0, F1 + 1):
    im = base.copy(); dr = ImageDraw.Draw(im)
    for k, (v, x) in enumerate((('orig', 0), ('plus', 960))):
        fr = Image.open(f'{v}/f_{f:05d}.png').convert('RGB').resize((960, 720), Image.NEAREST)
        im.paste(fr, (x, 150))
        if f >= PLAY + 60:
            fps = sum(ch[v][f - 60:f])          # pictures shown in the last second
            dr.text((x + 480, 950), f'{fps} fps', font=FPS, fill=col(fps), anchor='mm')
    enc.stdin.write(im.tobytes())
    if f % 500 == 0: print(f, flush=True)
enc.stdin.close(); enc.wait()
ss = (F0 - 1) / 60.054; dur = (F1 - F0 + 1) / 60.054
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', 'video-only.mp4',
                '-ss', f'{ss:.4f}', '-t', f'{dur:.4f}', '-i', 'plus.wav',
                '-ss', f'{ss:.4f}', '-t', f'{dur:.4f}', '-i', 'orig.wav',
                '-map', '0:v', '-map', '1:a', '-map', '2:a', '-c:v', 'copy',
                '-c:a', 'aac', '-b:a', '192k', '-ar', '48000',
                '-metadata:s:a:0', 'title=Optimized', '-metadata:s:a:1', 'title=Original',
                '-disposition:a:0', 'default', '-disposition:a:1', '0',
                't2k-original-vs-optimized-L59.mp4'], check=True)
print('done')
