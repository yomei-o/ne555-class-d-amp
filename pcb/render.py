"""Rasterise kicad-cli SVG exports into a board preview (top / bottom) with resvg. usage: python render.py NAME DIR"""
import sys, re, io
import resvg_py
from PIL import Image, ImageDraw, ImageFont
name, d = sys.argv[1], sys.argv[2]
def ras(path, zoom=4, recolor=False):
    s = open(path, encoding='utf-8').read()
    if recolor:
        s = s.replace('#AFAFAF', '#202020').replace('#F2EDA1', '#202020').replace('#D0D2CD', '#606060')
    s = re.sub(r'<!DOCTYPE[^>]*>', '', s)
    s = re.sub(r'width="([\d.]+)mm" height="([\d.]+)mm"', lambda m: f'width="{float(m.group(1))*4:.1f}" height="{float(m.group(2))*4:.1f}"', s, count=1)
    png = resvg_py.svg_to_bytes(svg_string=s, zoom=zoom, font_dirs=['C:/Windows/Fonts'], background='#ffffff')
    return Image.open(io.BytesIO(bytes(png))).convert('RGB')
top, bot = ras(f'{d}/{name}_top.svg'), ras(f'{d}/{name}_bot.svg')
import os
if os.path.exists(f'{d}/{name}_asm.svg'):
    asm = ras(f'{d}/{name}_asm.svg', zoom=5, recolor=True)
    asm.save(f'{d}/{name}_asm.png')
w, h = top.size
f = ImageFont.truetype('C:/Windows/Fonts/YuGothB.ttc', 28)
sheet = Image.new('RGB', (w * 2 + 60, h + 70), 'white')
dr = ImageDraw.Draw(sheet)
sheet.paste(top, (20, 55)); sheet.paste(bot, (w + 40, 55))
dr.text((20, 12), '表（部品面）', fill='black', font=f); dr.text((w + 40, 12), '裏（はんだ面・左右反転して見た図）', fill='black', font=f)
sheet.save(f'{d}/{name}_preview.png')
print(sheet.size)
