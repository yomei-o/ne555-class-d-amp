"""Assemble index.html from half.svg / full.svg."""
import re
import pathlib

here = pathlib.Path(__file__).parent


def clean(name, aria):
    s = (here / name).read_text(encoding='utf-8')
    s = s[s.index('<svg'):]
    s = re.sub(r'<metadata>.*?</metadata>', '', s, flags=re.S)
    s = re.sub(r'<style type="text/css">.*?</style>', '', s, flags=re.S)
    s = re.sub(r'<svg [^>]*viewBox="([^"]+)"[^>]*>',
               lambda m: f'<svg class="sch" viewBox="{m.group(1)}" role="img" aria-label="{aria}" xmlns="http://www.w3.org/2000/svg">', s, count=1)
    s = s.replace("font-family: 'Yu Gothic'", "font-family: 'Yu Gothic','Noto Sans JP','Hiragino Sans',sans-serif")
    # ids must be unique per page
    pre = name.split('.')[0] + '_'
    s = re.sub(r'id="([^"]+)"', lambda m: f'id="{pre}{m.group(1)}"', s)
    s = re.sub(r'url\(#([^)]+)\)', lambda m: f'url(#{pre}{m.group(1)})', s)
    s = re.sub(r'href="#([^"]+)"', lambda m: f'href="#{pre}{m.group(1)}"', s)
    return s


tpl = (here / 'page.html').read_text(encoding='utf-8')
out = tpl.replace('{{FULL}}', clean('full.svg', 'フルブリッジ版の回路図。TLC555のPWMを2個のIR2104に正相と反転で入れ、4個のMOSFETでスピーカーの両端を駆動する'))
out = out.replace('{{HALF}}', clean('half.svg', 'ハーフブリッジ版の回路図。TLC555のPWMをIR2104に入れ、2個のMOSFETとLCフィルタ、直流カットのコンデンサを通してスピーカーを鳴らす'))
out = out.replace('{{ARTICLE}}', clean('article.svg', '参考記事の回路図。12Vを±6Vに分け、NE555の出力でBC547BとBC557Bのプッシュプルを駆動し、RCフィルタと直流カットを通して22Ωの負荷へ出す'))
(here / 'index.html').write_text(out, encoding='utf-8')
print(len(out))
