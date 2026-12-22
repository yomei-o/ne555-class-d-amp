"""Wiring picture: top copper (red) + bottom copper (blue) seen from the component side, part outlines on top."""
import sys, io, re
import numpy as np
import resvg_py
from PIL import Image, ImageDraw, ImageFont
name, d = sys.argv[1], sys.argv[2]
Z = 20  # px per mm
def ras(path):
    s = open(path, encoding='utf-8').read()
    s = re.sub(r'<!DOCTYPE[^>]*>', '', s)
    s = re.sub(r'width="([\d.]+)mm" height="([\d.]+)mm"', lambda m: f'width="{float(m.group(1))*Z/5:.1f}" height="{float(m.group(2))*Z/5:.1f}"', s, count=1)
    png = resvg_py.svg_to_bytes(svg_string=s, zoom=5, font_dirs=['C:/Windows/Fonts'], background='#ffffff')
    return np.asarray(Image.open(io.BytesIO(bytes(png))).convert('L')).astype(float) / 255
top, bot, asm = ras(f'{d}/{name}_wire_top.svg'), ras(f'{d}/{name}_wire_bot.svg'), ras(f'{d}/{name}_asm.svg')
h = min(top.shape[0], bot.shape[0], asm.shape[0]); w = min(top.shape[1], bot.shape[1], asm.shape[1])
top, bot, asm = top[:h, :w], bot[:h, :w], asm[:h, :w]
img = np.ones((h, w, 3))
def paint(mask, rgb, a):
    m = (mask < 0.93).astype(float)[..., None] * a
    img[:] = img * (1 - m) + np.array(rgb)[None, None, :] / 255 * m
paint(bot, (46, 111, 216), 0.85)
paint(top, (214, 48, 49), 0.85)
paint(asm, (30, 30, 30), 0.9)
out = Image.fromarray((img * 255).astype('uint8'))
pad = 70
sheet = Image.new('RGB', (w + 40, h + pad + 20), 'white'); sheet.paste(out, (20, pad))
dr = ImageDraw.Draw(sheet); f = ImageFont.truetype('C:/Windows/Fonts/YuGothB.ttc', 26)
dr.text((20, 10), '配線図（部品面から見た図）', fill='black', font=f)
dr.rectangle((520, 18, 560, 30), fill=(214, 48, 49)); dr.text((568, 8), '表の配線', fill='black', font=f)
dr.rectangle((720, 18, 760, 30), fill=(46, 111, 216)); dr.text((768, 8), '裏の配線', fill='black', font=f)
dr.text((930, 8), '黒：部品の外形と値　GNDは両面のベタでつながる', fill=(80, 80, 80), font=f)
sheet.save(f'{d}/{name}_wiring.png'); print(sheet.size)
