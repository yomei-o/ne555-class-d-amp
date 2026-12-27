"""Build the multi-page site into ./site from the drawings, breadboard layouts and sim results.

  python draw.py .            # schematics  (half/full/article/hifi .svg)
  python breadboard.py .      # breadboard layouts (bb_article / bb_proposal .svg + .json)
  python charts.py            # sim charts from sim/results.json (optional)
  python build.py             # writes docs/*.html
"""
import json
import pathlib
import re
from html import escape

here = pathlib.Path(__file__).parent
site = here / 'docs'
site.mkdir(exist_ok=True)

PAGES = [
    ('index.html', 'トップ'),
    ('reference.html', 'リファレンス'),
    ('hifi.html', '高音質（帰還付き）'),
    ('half.html', 'ハーフブリッジ'),
    ('full.html', 'フルブリッジ'),
    ('zunda_reference.html', 'ずんだもん解説'),
]


def svg(name, aria):
    s = (here / name).read_text(encoding='utf-8')
    s = s[s.index('<svg'):]
    s = re.sub(r'<metadata>.*?</metadata>', '', s, flags=re.S)
    s = re.sub(r'<style type="text/css">.*?</style>', '', s, flags=re.S)
    s = re.sub(r'<svg [^>]*viewBox="([^"]+)"[^>]*>',
               lambda m: f'<svg class="sch" viewBox="{m.group(1)}" role="img" aria-label="{escape(aria)}" xmlns="http://www.w3.org/2000/svg">', s, count=1)
    s = s.replace("font-family: 'Yu Gothic'", "font-family: 'Yu Gothic','Noto Sans JP','Hiragino Sans',sans-serif")
    pre = name.split('.')[0] + '_'
    s = re.sub(r'id="([^"]+)"', lambda m: f'id="{pre}{m.group(1)}"', s)
    s = re.sub(r'url\(#([^)]+)\)', lambda m: f'url(#{pre}{m.group(1)})', s)
    s = re.sub(r'href="#([^"]+)"', lambda m: f'href="#{pre}{m.group(1)}"', s)
    return s


def raw(name):
    p = here / name
    return p.read_text(encoding='utf-8') if p.exists() else ''


def placement(name):
    rows = json.loads((here / f'{name}.json').read_text(encoding='utf-8'))
    body = ''.join(f'<tr><td>{escape(r[0])}</td><td>{escape(r[1])}</td><td>{escape(r[2])}</td></tr>' for r in rows)
    return ('<div class="scroll"><table class="stack"><thead><tr><th>記号</th><th>値・型番</th><th>足を挿す穴</th></tr></thead>'
            f'<tbody>{body}</tbody></table></div>')


def parts(rows):
    body = ''.join('<tr>' + ''.join(f'<td>{c}</td>' for c in r) + '</tr>' for r in rows)
    return ('<div class="scroll"><table class="stack"><thead><tr><th>記号</th><th>部品</th><th>値・型番</th><th>数</th><th>メモ</th></tr></thead>'
            f'<tbody>{body}</tbody></table></div>')


ZLINK = {f: f'<p class="zlink"><a href="zunda_{f}">ずんだもんと学ぶ解説ページへ →</a></p>' for f in ('reference.html', 'hifi.html', 'half.html', 'full.html')}


def page(fname, title, search, body):
    nav = ''.join(f'<a href="{f}"{" aria-current=\"page\"" if f == fname else ""}>{escape(t)}</a>' for f, t in PAGES)
    html = f'''<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(title)}</title>
<meta name="claude:search" content="{escape(search)}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Noto+Sans+JP:wght@400;700&family=Source+Serif+4:opsz,wght@8..60,600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="style.css">
<script>new MutationObserver(()=>{{for(const c of document.querySelectorAll('.stack td:not([data-l])')){{let i=0,p=c;while(p=p.previousElementSibling)i+=p.colSpan;c.dataset.l=c.closest('table').rows[0].cells[i]?.textContent||''}}}}).observe(document,{{childList:true,subtree:true}})</script>
</head>
<body>
<div class="wrap">
<nav class="site"><b>NE555 D級アンプ</b>{nav}</nav>
{ZLINK.get(fname, '')}
{body}
<footer>参考：pooq.biz「NE555でd級アンプを作る ‒ 設計・シミュレーション」（2024年1月12日）。部品値は設計式とシミュレーションで決めたもので、実機での確認はまだです。</footer>
</div>
</body>
</html>
'''
    (site / fname).write_text(html, encoding='utf-8')


R = json.loads((here / 'sim' / 'results.json').read_text()) if (here / 'sim' / 'results.json').exists() else []
SIM = json.loads((here / 'sim' / 'summary.json').read_text(encoding='utf-8')) if (here / 'sim' / 'summary.json').exists() else {}


def simv(key, fmt='{:.2f}', dflt='—'):
    v = SIM.get(key)
    return fmt.format(v) if v is not None else dflt


# ------------------------------------------------------------------ pages
from pages import build_all  # noqa: E402  (page bodies live in pages.py)

build_all(page, svg, raw, placement, parts, simv, SIM)
import bb30  # noqa: E402,F401  (writes docs/reference_30.html)
import bb30_hifi  # noqa: E402,F401  (writes docs/hifi_30.html)
import zunda  # noqa: E402
print('built', list(dict.fromkeys([p for p, _ in PAGES] + zunda.build(svg, raw, SIM))))
