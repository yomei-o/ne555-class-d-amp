"""ずんだもん風の技術解説ページ 4枚（docs/zunda_*.html）。build.py から呼ぶ。

Character art: official Tohoku Zunko / Zundamon project assets (docs/img), used under its guideline.
"""
import pathlib
from html import escape

here = pathlib.Path(__file__).parent
site = here / 'docs'

CSS = r'''
:root{color-scheme:light dark;
--bg:light-dark(#ffffff,#0f1a0c);--ink:light-dark(#1c2418,#eaf3e4);--sub:light-dark(#56604f,#a9b8a0);
--z:light-dark(#8bc34a,#7cb342);--zd:light-dark(#3f6d1c,#b5e08a);--zp:light-dark(#eef7e2,#18280f);
--acc:#e8476b;--line:light-dark(#d7e3cc,#2c4020);--card:light-dark(#ffffff,#142210);
--s1:light-dark(#257de0,#338ced);--s2:light-dark(#f47230,#e76624);--s3:light-dark(#00b894,#00a383)}
*{box-sizing:border-box;min-width:0}
html{scroll-padding-top:24px}
body{margin:0;background:var(--bg);color:var(--ink);font:16.5px/1.75 "M PLUS Rounded 1c","Hiragino Maru Gothic ProN","Yu Gothic",sans-serif;overflow-x:clip}
.band{padding-block:clamp(28px,4vw,60px);padding-left:max(5vw,16px);padding-right:max(5vw,16px)}
.in{max-width:1180px;margin:0 auto}
h1{font-size:clamp(30px,4.6vw,48px);line-height:1.15;margin:0 0 .4em;font-weight:800;text-wrap:balance}
h2{font-size:clamp(23px,3vw,32px);line-height:1.25;margin:0 0 .6em;font-weight:800;text-wrap:balance}
h3{font-size:19px;margin:1.2em 0 .3em}
p{margin:.5em 0}
a{color:var(--zd)}
code{font-family:ui-monospace,Consolas,monospace;font-size:.92em;background:var(--zp);padding:1px 5px;border-radius:5px;overflow-wrap:anywhere}
.top{display:flex;gap:6px 14px;flex-wrap:wrap;align-items:center;font-size:14px;padding:10px max(5vw,16px);background:#14200c;color:#e9f6dc}
.top a{color:#e9f6dc;text-decoration:none;padding:4px 2px;border-bottom:2px solid transparent}
.top a[aria-current]{border-bottom-color:var(--z);font-weight:700}
.top b{margin-right:6px}
.hero{background:var(--z);color:#14200c}
.hero a{color:#14200c}
.hero .in{display:grid;grid-template-columns:minmax(0,5fr) auto minmax(0,6fr);gap:clamp(16px,2.5vw,36px);align-items:center}
.figs{display:flex;align-items:flex-end;align-self:end}
.figs img{height:clamp(240px,28vw,380px);width:auto;filter:drop-shadow(0 6px 0 rgba(20,32,12,.18))}
.figs img+img{height:clamp(220px,25vw,340px);margin-left:-18px}
@media(max-width:1060px){.hero .in{grid-template-columns:minmax(0,1fr) auto}.hero .in>svg{grid-column:1/-1}}
@media(max-width:560px){.hero .in{grid-template-columns:minmax(0,1fr)}.figs{justify-content:center}.figs img{height:230px}.figs img+img{height:205px}}
.hero p.lead{font-size:18px;max-width:34em}
.nav{display:flex;gap:8px;flex-wrap:wrap;margin-top:18px}
.nav a{flex:none;background:#14200c;color:#e9f6dc;text-decoration:none;padding:9px 14px;border-radius:99px;font-size:14px;font-weight:700}
.nav a:focus-visible,.top a:focus-visible{outline:3px solid #fff;outline-offset:2px}
svg text{font-family:inherit}
.say{display:grid;grid-template-columns:64px minmax(0,1fr);gap:12px;margin:18px 0;align-items:start;break-inside:avoid}
.say.me{grid-template-columns:minmax(0,1fr) 64px}
.say.me .who{order:2}
.who{width:64px;text-align:center;font-size:12px;color:var(--sub);line-height:1.3}
.who img{width:56px;height:56px;display:block;margin:0 auto 2px;border-radius:50%;border:2px solid var(--z)}
.say.me .who img{border-color:#e87fb0}
.bub{background:var(--zp);border-radius:18px;padding:12px 16px;max-width:46em}
.say.me .bub{background:light-dark(#f1f1ee,#1f241c);justify-self:end}
.bub b{color:var(--zd)}
.alt{background:var(--zp)}
.alt .bub{background:var(--card)}
.two{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:clamp(18px,3vw,40px);align-items:start}
.two:has(>figure .sch){grid-template-columns:minmax(0,1fr)}
@media(max-width:820px){.two{grid-template-columns:minmax(0,1fr)}}
.panel{background:var(--card);border:1px solid var(--line);border-radius:18px;padding:18px;break-inside:avoid}
.alt .panel{border-color:transparent}
label,.lab{font-weight:700;font-size:14px;display:block;margin-top:8px}
input[type=range]{width:100%;accent-color:var(--zd);min-height:32px}
.chips{display:flex;flex-wrap:wrap;gap:6px;margin:6px 0 10px}
button{font:inherit;font-size:14px;font-weight:700;min-height:40px;padding:6px 14px;border-radius:99px;border:2px solid var(--z);background:var(--bg);color:var(--ink);cursor:pointer}
button[aria-pressed=true]{background:var(--z);color:#14200c}
button:focus-visible,input:focus-visible{outline:3px solid var(--acc);outline-offset:2px}
.row{display:grid;grid-template-columns:9em minmax(0,1fr) 5.5em;gap:8px;align-items:center;font-size:14px;margin:5px 0}
.bar{height:16px;background:light-dark(#edf1e8,#1c2a15);border-radius:6px;overflow:hidden}
.bar span{display:block;height:100%;background:var(--z);border-radius:6px}
.num{text-align:right;font-variant-numeric:tabular-nums}
.small{font-size:13.5px;color:var(--sub)}
.big{font-size:clamp(32px,4.6vw,48px);font-weight:800;line-height:1;color:var(--zd);font-variant-numeric:tabular-nums}
.stats{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:14px;margin:18px 0}
.stats div{padding:14px 0;border-top:3px solid var(--z)}
.stats div.bad{border-top-color:var(--acc)}
.readout{display:grid;grid-template-columns:repeat(auto-fit,minmax(120px,1fr));gap:10px;margin-top:10px}
.readout div{font-size:13px;color:var(--sub)}
.readout b{display:block;font-size:22px;color:var(--ink);font-variant-numeric:tabular-nums}
.msg{margin-top:8px;padding:10px 14px;border-radius:12px;background:var(--zp);font-size:14.5px}
.msg.bad{background:light-dark(#fde8ec,#3a1820)}
.steps{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:14px;margin-top:14px}
.steps>div{background:var(--card);border-radius:16px;padding:16px;border:1px solid var(--line);break-inside:avoid}
.steps b.t{display:block;font-size:18px;margin-bottom:4px}
.paper{background:#fff;border-radius:14px;padding:10px;border:1px solid var(--line)}
.paper svg,.chart svg{display:block;width:100%;height:auto}
.chart{background:#fff;border-radius:14px;padding:6px;border:1px solid var(--line)}
.scroll{overflow-x:auto}
.paper.scroll svg.sch{min-width:760px}
figure{margin:14px 0;break-inside:avoid}
figcaption{font-size:13.5px;color:var(--sub);margin-top:6px}
.legend{display:flex;gap:16px;flex-wrap:wrap;font-size:13.5px;margin:8px 0}
.legend span::before{content:"";display:inline-block;width:18px;height:3px;border-radius:2px;background:var(--c);vertical-align:middle;margin-right:6px}
table{border-collapse:collapse;width:100%;font-size:14.5px}
th,td{padding:8px 10px;border-bottom:1px solid var(--line);text-align:right;white-space:nowrap}
th:first-child,td:first-child{text-align:left;white-space:normal}
th{font-size:13px;color:var(--sub);font-weight:700}
.hl{color:var(--acc);font-weight:800}
ul.lim{padding-left:1.2em}ul.lim li{margin:.4em 0}
footer{font-size:13.5px;color:var(--sub)}
@media(prefers-reduced-motion:reduce){*{transition:none!important;animation:none!important}}
@media print{
 @page{size:A4;margin:12mm}
 :root{color-scheme:light}
 body{font-size:11.5pt}
 *{-webkit-print-color-adjust:exact;print-color-adjust:exact}
 .top,.nav{display:none}
 .band{padding:14px 0}
 .hero .in{grid-template-columns:minmax(0,1fr) auto}.hero .in>svg{grid-column:1/-1;max-height:80mm}
 .figs img{height:60mm}.figs img+img{height:54mm}
 .two:not(:has(>figure .sch)){grid-template-columns:minmax(0,1fr) minmax(0,1fr)}
 .paper.scroll svg.sch{min-width:0}
 .scroll{overflow:visible}
 svg{max-height:170mm}
 h2{break-after:avoid}
 input[type=range],.chips{display:none}
}
'''

ZUN = '<div class="say"><div class="who"><img src="img/zun_face.webp" alt="" width="56" height="56">ずんだもん</div><div class="bub">{}</div></div>'
MET = '<div class="say me"><div class="bub">{}</div><div class="who"><img src="img/metan_face.webp" alt="" width="56" height="56">めたん</div></div>'
TABS = [('zunda_reference.html', '記事の回路'), ('zunda_hifi.html', '高音質版'), ('zunda_half.html', 'ハーフブリッジ'), ('zunda_full.html', 'フルブリッジ')]


def talk(*lines):
    """lines: ('z', text) / ('m', text)"""
    return '\n'.join((ZUN if who == 'z' else MET).format(t) for who, t in lines)


def chain(boxes, aria, note=''):
    """Hero block diagram: a row of rounded boxes with arrows, in two rows if long."""
    n = len(boxes)
    per = (n + 1) // 2 if n > 4 else n
    rows = [boxes[:per], boxes[per:]] if n > per else [boxes]
    W, bw, bh, gap = 560, 0, 70, 30
    bw = (W - 40 - gap * (per - 1)) / per
    H = 40 + len(rows) * (bh + 54) + (24 if note else 0)
    o = [f'<svg viewBox="0 0 {W} {H:.0f}" role="img" aria-label="{escape(aria)}" xmlns="http://www.w3.org/2000/svg">',
         f'<rect width="{W}" height="{H:.0f}" rx="22" fill="#e9f6dc"/>']
    pts = []
    for r, row in enumerate(rows):
        y = 30 + r * (bh + 54)
        for i, (t1, t2, hot) in enumerate(row):
            x = 20 + i * (bw + gap) if r == 0 else W - 20 - bw - i * (bw + gap)
            fill = '#ffffff' if not hot else '#14200c'
            ink = '#14200c' if not hot else '#e9f6dc'
            o.append(f'<rect x="{x:.1f}" y="{y}" width="{bw:.1f}" height="{bh}" rx="14" fill="{fill}" stroke="#14200c" stroke-width="3"/>')
            o.append(f'<text x="{x + bw / 2:.1f}" y="{y + 30}" text-anchor="middle" font-size="16" font-weight="800" fill="{ink}">{escape(t1)}</text>')
            o.append(f'<text x="{x + bw / 2:.1f}" y="{y + 52}" text-anchor="middle" font-size="12.5" fill="{ink}">{escape(t2)}</text>')
            pts.append((x, y, r))
    for k in range(len(pts) - 1):
        x, y, r = pts[k]
        x2, y2, r2 = pts[k + 1]
        if r == r2 and r == 0:
            o.append(f'<path d="M{x + bw + 4:.1f} {y + bh / 2} H{x2 - 6:.1f}" stroke="#14200c" stroke-width="3" marker-end="url(#ah)"/>')
        elif r == r2:
            o.append(f'<path d="M{x - 4:.1f} {y + bh / 2} H{x2 + bw + 6:.1f}" stroke="#14200c" stroke-width="3" marker-end="url(#ah)"/>')
        else:
            o.append(f'<path d="M{x + bw / 2:.1f} {y + bh + 4} V{y2 - 6}" stroke="#14200c" stroke-width="3" marker-end="url(#ah)"/>')
    o.insert(2, '<defs><marker id="ah" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="5" markerHeight="5" orient="auto"><path d="M0 0 L10 5 L0 10 Z" fill="#14200c"/></marker></defs>')
    if note:
        o.append(f'<text x="{W / 2}" y="{H - 16:.0f}" text-anchor="middle" font-size="14" font-weight="700" fill="#14200c">{escape(note)}</text>')
    o.append('</svg>')
    return '\n'.join(o)


def page(fname, title, search, h1, lead, nav, diagram, body, script, tech):
    tabs = ''.join(f'<a href="{f}"{" aria-current=\"page\"" if f == fname else ""}>{escape(t)}</a>' for f, t in TABS)
    navs = ''.join(f'<a href="#{a}">{escape(t)}</a>' for a, t in nav)
    html = f'''<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(title)}</title>
<meta name="claude:search" content="{escape(search)}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=M+PLUS+Rounded+1c:wght@400;700;800&display=swap" rel="stylesheet">
<style>{CSS}</style>
</head>
<body>
<nav class="top" aria-label="ページ"><b>ずんだもんと学ぶ555アンプ</b>{tabs}<a href="index.html">回路集のトップ</a><a href="{tech}">この回路の技術ページ</a></nav>
<header class="band hero">
 <div class="in">
  <div>
   <h1>{h1}</h1>
   <p class="lead">{lead}</p>
   <nav class="nav" aria-label="目次">{navs}</nav>
  </div>
  <div class="figs"><img src="img/zun_suit.webp" alt="スーツ姿でクリップボードを持つずんだもん" width="351" height="760"><img src="img/metan.webp" alt="四国めたん" width="284" height="760"></div>
  {diagram}
 </div>
</header>
{body}
<footer class="band">
 <div class="in">
  出典：<a href="https://github.com/yomei-o/ne555-class-d-amp">yomei-o/ne555-class-d-amp</a> の回路図、<code>sim/run_sim.py</code>（ngspice 47）の計算結果、参考記事 pooq.biz「NE555でd級アンプを作る ‒ 設計・シミュレーション」（2024年1月12日）。部品値は設計式とシミュレーションで決めたもので、実機での確認はまだです。ずんだもん・四国めたんのイラストは<a href="https://zunko.jp/con_illust.html">東北ずん子・ずんだもんプロジェクトの公式素材</a>を<a href="https://zunko.jp/guideline.html">ガイドライン</a>に沿って切り抜いて使っています（SSS合同会社）。
 </div>
</footer>
<script>
const $=id=>document.getElementById(id);
const esc=s=>String(s).replace(/[&<>"]/g,c=>({{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}}[c]));
{script}
</script>
</body>
</html>
'''
    (site / fname).write_text(html, encoding='utf-8')


def sec(id_, h2, inner, alt=False):
    return f'<section class="band{" alt" if alt else ""}" id="{id_}">\n <div class="in">\n  <h2>{h2}</h2>\n{inner}\n </div>\n</section>\n'


# ------------------------------------------------------------------ shared PWM widget
PWM_PANEL = '''<div class="panel">
 <div class="small">説明用の模型：三角波（キャリア）と音声を比べて、音声のほうが高い間だけ出力をHにする。</div>
 <label for="pa">音の大きさ（変調の深さ）<span id="pav"></span></label>
 <input type="range" id="pa" min="0" max="100" value="60">
 <label for="pk">キャリアの速さ（音1周期あたりのパルス数）<span id="pkv"></span></label>
 <input type="range" id="pk" min="4" max="40" value="12">
 <svg id="pwmsvg" viewBox="0 0 520 260" role="img" aria-label="三角波と音声の比較で作られるPWM波形と、それをならした波形"></svg>
 <div class="legend"><span style="--c:#9aa58f">三角波</span><span style="--c:var(--s1)">音声</span><span style="--c:#14200c">PWM出力</span><span style="--c:var(--s2)">LCでならしたもの</span></div>
 <div class="msg" id="pmsg"></div>
</div>'''

PWM_JS = r'''
function drawPWM(){
 const a=$('pa').value/100,k=+$('pk').value,W=520,N=1040;
 $('pav').textContent='：'+Math.round(a*100)+'%';$('pkv').textContent='：'+k+'個';
 let tri='',sig='',pw='',av='',y=0,y2=0,prev=null;const al=1/(0.6*N/k);
 // warm-up one audio period so the filter starts settled
 for(let i=0;i<N;i++){const t=i/N,s=a*Math.sin(2*Math.PI*t),ph=(t*k)%1,c=ph<.5?-1+4*ph:3-4*ph;y+=((s>c?1:-1)-y)*al;y2+=(y-y2)*al}
 const Y1=v=>70-v*55, Y2=v=>205-v*55;
 for(let i=0;i<=N;i++){const t=i/N,x=10+t*500;
  const s=a*Math.sin(2*Math.PI*t);const ph=(t*k)%1;const c=ph<.5?-1+4*ph:3-4*ph;
  const o=s>c?1:-1;y+=(o-y)*al;y2+=(y-y2)*al;
  tri+=(i?'L':'M')+x.toFixed(1)+' '+Y1(c).toFixed(1);sig+=(i?'L':'M')+x.toFixed(1)+' '+Y1(s).toFixed(1);
  if(prev!==null&&prev!==o)pw+='L'+x.toFixed(1)+' '+Y2(prev*.9).toFixed(1);
  pw+=(i?'L':'M')+x.toFixed(1)+' '+Y2(o*.9).toFixed(1);prev=o;
  av+=(i?'L':'M')+x.toFixed(1)+' '+Y2(y2*.9).toFixed(1);}
 $('pwmsvg').innerHTML=`<rect width="520" height="260" rx="12" fill="#fff"/>
 <line x1="10" x2="510" y1="70" y2="70" stroke="#e3e3e3"/><line x1="10" x2="510" y1="205" y2="205" stroke="#e3e3e3"/>
 <path d="${tri}" fill="none" stroke="#9aa58f" stroke-width="1.5"/><path d="${sig}" fill="none" stroke="#257de0" stroke-width="2.5"/>
 <path d="${pw}" fill="none" stroke="#14200c" stroke-width="1.5"/><path d="${av}" fill="none" stroke="#f47230" stroke-width="2.5"/>
 <text x="12" y="14" font-size="12" fill="#666">比べるところ</text><text x="12" y="146" font-size="12" fill="#666">出力（H/L）とならしたもの</text>`;
 $('pmsg').textContent=k<8?'パルスが少ないと、ならした波形がガタガタになるのだ。キャリアは音の最高周波数（20kHz）の5倍以上は欲しいのだ。':a>.95?'音声が三角波からはみ出すと、パルスが消えて頭が平らにつぶれるのだ（クリップ）。':'音声が高いところほどHの幅が広い。幅を平均すると、元の音声の形に戻るのだ。';}
['pa','pk'].forEach(id=>$(id).addEventListener('input',drawPWM));drawPWM();
'''


def build(svg, raw, SIM):
    s = lambda k, f='{:.2f}': f.format(SIM[k]) if k in SIM else '—'

    # ============================================================ reference
    body = sec('pwm', 'D級アンプは「速いスイッチの平均」で音を作るのだ', f'''
  <div class="two">
   <div>
{talk(('m', 'D級アンプって、デジタルアンプとも呼ぶわよね。音をデジタルにしているの？'),
      ('z', '数字にしているわけではないのだ。出力のトランジスタを<b>全開か全閉のどちらかでしか使わない</b>から「D級」なのだ。開いている時間の割合（デューティ）を音に合わせて変える。これがPWMなのだ。'),
      ('z', '右の模型を触ってみるのだ。三角波と音声を比べて、音声が高い間だけ出力をHにする。黒いパルスの幅を平均すると、オレンジの線になる。<b>スピーカーの前のフィルタがこの「平均」をとってくれる</b>のだ。'),
      ('m', '全開か全閉なら、トランジスタで電力を熱に変えないから効率がいいのね。'),
      ('z', 'そのとおりなのだ。中途半端に開いたトランジスタは電圧と電流が両方かかって熱くなる。全開なら電圧がほぼ0、全閉なら電流が0。理想では損失がないのだ。'))}
   </div>
   {PWM_PANEL}
  </div>''')
    body += sec('trick', '記事の回路は555ひとつで「比べる」と「スイッチ」を兼ねるのだ', f'''
  <div class="two">
   <div>
{talk(('m', 'でも555はタイマICでしょう？三角波を作る部品が見当たらないわ。'),
      ('z', 'そこが記事の工夫なのだ。555の中には<b>コンパレータが2つとラッチ</b>が入っていて、比べる基準の電圧は5番ピン（CV）で決まる。音声をCVに入れると、<b>基準のほうが音で揺れる</b>のだ。'),
      ('z', 'C3がR3とR4で充放電されて、のこぎり波みたいな電圧が2番ピンにできる。それが揺れる基準を横切るたびに出力が反転する。だから出力のパルス幅が音で変わるのだ。発振はとても速くて、記事のシミュレーションで約1MHz、ぼくらのngspiceでは約2MHzだったのだ。'),
      ('m', '電源が±6Vになっているのはなぜ？'),
      ('z', '12Vを2kΩ 2本と大きなコンデンサで半分に分けて、真ん中をGND扱いにしているのだ。そうすると出力が0Vを中心に上下に振れるから、22Ωの負荷を直接つなげる。<b>部品が少なくて済む代わりに、真ん中の電圧は抵抗で作っただけで弱い</b>のだ。'))}
   </div>
   <figure><div class="paper scroll">{svg("article.svg", "参考記事の回路図。12Vを±6Vに分け、NE555の出力でBC547BとBC557Bのプッシュプルを駆動し、RCフィルタと直流カットを通して22Ωの負荷へ出す")}</div>
   <figcaption>参考記事の回路（描き直したもの）。出力はBC547B／BC557Bのプッシュプル、R6とC5のRCフィルタ、C4で直流カット。</figcaption></figure>
  </div>''', alt=True)
    body += sec('meas', 'ngspiceで測ったら、意外と歪んでいたのだ', f'''
  <div class="stats">
   <div><span class="big">{s("art_p_peak", "{:.2f}")} W</span><br><span class="small">最大出力（22Ω、そのとき歪み率約21%）。記事本文の0.13Wとほぼ同じなのだ</span></div>
   <div class="bad"><span class="big">{s("art_thd_1v", "{:.1f}")} %</span><br><span class="small">歪み率（1kHz、入力1V、{s("art_p_1v", "{:.3f}")}W）</span></div>
   <div class="bad"><span class="big">{s("art_f20k_db", "{:+.1f}")} dB</span><br><span class="small">20kHzの出力（1kHz比）。500Hzも{s("art_f500_db", "{:+.1f}")}dB</span></div>
   <div><span class="big">14 個</span><br><span class="small">部品数。4種類でいちばん少ないのだ</span></div>
  </div>
  <div class="two">
   <div>
{talk(('m', '歪み8%って、聞いてわかるくらいかしら。'),
      ('z', 'わかるのだ。だいたい1%を超えると、正弦波を聞き比べて濁りに気づく人が多いのだ。下のグラフは負荷の電圧波形で、<b>下側がつぶれた形</b>になっているのだ。'),
      ('z', '原因はいくつか重なっていると思うのだ。CVの電圧と発振の幅の関係がまっすぐでないこと、帰還がないこと、それとトランジスタのベースを555の出力で直接振っていること。ぼくらの模型ではどれが一番効いているかまでは切り分けていないのだ。'),
      ('m', '部品の無理はないの？'),
      ('z', 'BC547Bは最大100mAなのに、22Ωで流れる電流のピークは計算で約110mAなのだ。<b>8Ωのスピーカーをつなぐと約160mA</b>で完全にオーバー。つなぐならBD139／BD140に替えるのだ。'))}
   </div>
   <figure><div class="chart">{raw("chart_wave_art.svg")}</div><figcaption>負荷端の波形（1kHz、入力1V）。ngspice 47、555は自作の動作モデル。</figcaption></figure>
  </div>''')
    body += sec('next', 'ここから先は3つの道があるのだ', '''
  <div class="steps">
   <div><b class="t"><a href="zunda_hifi.html">高音質版</a></b>部品を3個足して帰還をかける。歪みは約1/20。音量は最大0.3Wくらいのまま。</div>
   <div><b class="t"><a href="zunda_half.html">ハーフブリッジ</a></b>MOSFETとゲートドライバで約2W。ここから部屋で聞ける音量なのだ。</div>
   <div><b class="t"><a href="zunda_full.html">フルブリッジ</a></b>スピーカーの両端を逆向きに振って約9W。4Ωなら約18W。</div>
  </div>''', alt=True)
    page('zunda_reference.html', 'ずんだもんと学ぶ：記事のNE555 D級アンプ',
         'NE555ひとつとトランジスタ2個で作る参考記事のD級アンプ（約0.1W）を、ずんだもんと四国めたんの会話で解説するページ。三角波と音声からPWMを作る様子を動かせる模型、555のCVピンで変調するしくみ、ngspiceで測った歪み率8%と周波数特性の弱点を説明する。',
         '555ひとつでD級アンプになるのだ。ただし、ちょっと歪むのだ',
         '参考記事の回路は、NE555が<b>発振</b>と<b>PWM変調</b>を一人二役でこなして、トランジスタ2個で22Ωを鳴らすのだ。部品14個でD級アンプになるしくみと、ngspiceで測ってわかった弱点を、ぼくと一緒に見ていくのだ。',
         [('pwm', 'PWMって何'), ('trick', '555の一人二役'), ('meas', '測ってみた'), ('next', 'この先')],
         chain([('音声', 'ライン入力', False), ('NE555', 'CVで変調', True), ('BC547/557', 'プッシュプル', False), ('RCフィルタ', 'R6・C5', False), ('22Ω', '負荷', False)],
               '記事の回路の流れ：音声をNE555のCVに入れてPWMにし、トランジスタで増幅、RCフィルタを通して22Ωの負荷へ', '±6V電源・部品14個・約0.1W'),
         body, PWM_JS, 'reference.html')

    # ============================================================ hifi
    HYS_PANEL = '''<div class="panel">
 <div class="small">説明用の模型：C1=150pF、R1=22kΩ、R2=47kΩ、しきい値3.47V／6.95V、出力は0.5Vか11Vのどちらか、として計算。本物（ngspice）は約170kHzで、模型は少し速めに出るのだ。</div>
 <label for="hv">入力電圧（いまの瞬間の音声の値）<span id="hvv"></span></label>
 <input type="range" id="hv" min="-60" max="60" value="0">
 <svg id="hys" viewBox="0 0 520 250" role="img" aria-label="C1の電圧が2つのしきい値の間を往復し、出力がH/Lを繰り返す波形"></svg>
 <div class="legend"><span style="--c:var(--s1)">C1の電圧（2・6番ピン）</span><span style="--c:#14200c">出力（エミッタ）</span><span style="--c:var(--acc)">しきい値</span></div>
 <div class="readout"><div>発振周波数<b id="hf"></b></div><div>デューティ<b id="hd"></b></div><div>出力の平均<b id="ha"></b></div></div>
 <div class="msg" id="hmsg"></div>
</div>'''
    HYS_JS = r'''
function simHys(v){const R1=22e3,R2=47e3,C=150e-12,lo=3.47,hi=6.95,eh=11,el=.5,vin=5.21+v,dt=5e-9;
 let x=lo,e=eh,t=0,tr=[],xs=[],es=[],ts=[],acc=0,n=0;
 while(t<300e-6){const i=(e-x)/R1+(vin-x)/R2;x+=i/C*dt;t+=dt;
  if(e==eh&&x>=hi){e=el}else if(e==el&&x<=lo){e=eh;tr.push(t)}
  if(t>100e-6){acc+=e;n++;if(t<130e-6&&((t/dt)|0)%4==0){xs.push(x);es.push(e);ts.push(t-100e-6)}}
  if(tr.length==0&&t>60e-6)break;}
 const r=tr.filter(q=>q>100e-6);const f=r.length>2?(r.length-1)/(r[r.length-1]-r[0]):0;
 return {f,avg:n?acc/n:e,xs,es,ts,stuck:f<1e3};}
function drawHys(){const v=$('hv').value/10;$('hvv').textContent='：'+(v>0?'+':'')+v.toFixed(1)+' V';
 const r=simHys(v),Yx=u=>20+(9-u)/7*110,Ye=u=>235-u/12*80,X=t=>10+t/30e-6*500;
 let px='',pe='';r.ts.forEach((t,i)=>{px+=(i?'L':'M')+X(t).toFixed(1)+' '+Yx(Math.max(2,Math.min(9,r.xs[i]))).toFixed(1);pe+=(i?'L':'M')+X(t).toFixed(1)+' '+Ye(r.es[i]).toFixed(1)});
 $('hys').innerHTML=`<rect width="520" height="250" rx="12" fill="#fff"/>
 <line x1="10" x2="510" y1="${Yx(6.95)}" y2="${Yx(6.95)}" stroke="#e8476b" stroke-dasharray="5 4"/><line x1="10" x2="510" y1="${Yx(3.47)}" y2="${Yx(3.47)}" stroke="#e8476b" stroke-dasharray="5 4"/>
 <text x="512" y="${Yx(6.95)-4}" text-anchor="end" font-size="11" fill="#e8476b">6.95V</text><text x="512" y="${Yx(3.47)+13}" text-anchor="end" font-size="11" fill="#e8476b">3.47V</text>
 <path d="${px}" fill="none" stroke="#257de0" stroke-width="2"/><path d="${pe}" fill="none" stroke="#14200c" stroke-width="1.5"/>
 <text x="12" y="245" font-size="11" fill="#666">30µs ぶん</text>`;
 const d=(r.avg-.5)/10.5;
 $('hf').textContent=r.stuck?'止まった':(r.f/1e3).toFixed(0)+' kHz';$('hd').textContent=r.stuck?'—':(d*100).toFixed(0)+' %';$('ha').textContent=r.avg.toFixed(2)+' V';
 const m=$('hmsg');m.className='msg'+(r.stuck||r.f<80e3?' bad':'');
 m.textContent=r.stuck?'しきい値まで届かなくなって発振が止まったのだ。こうなると出力が張り付いて、音は大きく歪むのだ。':r.f<80e3?'入力が大きいと片側の傾きが寝て、周波数がどんどん下がるのだ。LCフィルタ（約40kHz）に近づくと、キャリアがスピーカーに漏れるのだ。':'入力を＋にすると、C1に流れ込む電流が増えて上りが速く、下りが遅くなる。だから出力のLの時間が長くなって、平均が下がるのだ（反転増幅）。';}
$('hv').addEventListener('input',drawHys);drawHys();
'''
    body = sec('idea', '出力を見張りながらスイッチするから、歪みが減るのだ', f'''
  <div class="two">
   <div>
{talk(('m', '記事の回路と部品の数はほとんど同じなのに、何が違うの？'),
      ('z', '記事の回路は、555が作ったPWMを<b>出しっぱなし</b>なのだ。トランジスタの電圧降下や電源の揺れで出力がずれても、誰も気づかない。高音質版は出力からR1で<b>帰還</b>をかけて、ずれをその場で直すのだ。'),
      ('m', '三角波はどこで作るのかしら。'),
      ('z', '作らないのだ！555の2番と6番ピンをつないでC1に乗せると、<b>2つのしきい値をもつコンパレータ</b>になる。C1にはR2から音声の電流、R1から出力の電流が流れ込む。C1の電圧が上のしきい値に届くと出力がLに、下に届くとHに切り替わって、ひとりでに発振するのだ。'),
      ('z', '右の模型で入力を動かしてみるのだ。入力を＋にすると上りが速く下りが遅くなって、出力の平均が下がる。<b>C1に流れ込む電流の平均が0になるように、デューティが勝手に決まる</b>のだ。だから出力の平均は入力にまっすぐ比例するのだ。'))}
   </div>
   {HYS_PANEL}
  </div>''')
    body += sec('sch', '足した部品は3個。どれも理由があるのだ', f'''
  <figure><div class="paper scroll">{svg("hifi.svg", "高音質版の回路図。NE555の2番と6番ピンをまとめた節点に、入力抵抗R2と、エミッタからの帰還抵抗R1をつなぎ、BD139とBD140のプッシュプル、LCフィルタ、直流カットを通して8Ωスピーカーを鳴らす")}</div>
  <figcaption>高音質版の回路図。帰還R1はLCフィルタの手前（エミッタ）から取る。</figcaption></figure>
  <div class="two">
   <div>
{talk(('m', 'R3がCVからGNDにつながっているのはなぜ？'),
      ('z', 'しきい値をそのままにすると3.33V（下）と8V（上）なのだ。出力は0.5Vくらいから11Vくらいまでしか振れないから、上が高すぎて届きにくい。<b>R3 22kΩでCVを引き下げて、窓を3.47V〜6.95Vにずらした</b>のだ。'),
      ('m', 'ダイオードの2本は？'),
      ('z', 'コイルL1は電流を急に止められると高い電圧を出すのだ。トランジスタが切れた瞬間の逃げ道がないと、エミッタの電圧が跳ね上がる。<b>SS14で電源とGNDに逃がす</b>のだ。ngspiceでも、これがないと計算が止まったのだ。'))}
   </div>
   <div>
{talk(('m', 'C1が150pFなのは？'),
      ('z', 'これも計算で決めたのだ。最初は330pF（約76kHz）にしていたけど、スピーカー端に残るキャリアが<b>約1.2Vrms</b>もあったのだ。150pFにして約170kHzまで上げたら<b>約0.2Vrms</b>に減った。100pFだと歪みが増えたから、150pFにしたのだ。'),
      ('z', 'R1は帰還だから、LCフィルタの<b>手前</b>のエミッタから取るのだ。フィルタの後ろから取ると、位相が遅れて発振が乱れるのだ。'))}
   </div>
  </div>''', alt=True)
    body += sec('meas', '歪みは記事の回路の約1/20になったのだ', f'''
  <div class="stats">
   <div><span class="big">{s("hys_thd_1v", "{:.2f}")} %</span><br><span class="small">歪み率（1kHz、入力1V）。記事の回路は{s("art_thd_1v", "{:.1f}")}%</span></div>
   <div><span class="big">{s("hys_f20k_db", "{:+.1f}")} dB</span><br><span class="small">20kHzの出力（1kHz比）。記事の回路は{s("art_f20k_db", "{:+.1f}")}dB</span></div>
   <div><span class="big">{s("hys_p_max", "{:.2f}")} W</span><br><span class="small">最大出力（8Ω、歪み率{s("hys_thd_3v", "{:.1f}")}%、入力3V）</span></div>
   <div><span class="big">16 個</span><br><span class="small">部品数。音量ボリュームは付けず、再生機器の側で調整するのだ</span></div>
  </div>
  <div class="legend"><span style="--c:var(--s1)">高音質版（帰還付き）</span><span style="--c:var(--s3)">記事の改良版（帰還なし）</span><span style="--c:var(--s2)">参考記事の回路</span></div>
  <div class="two">
   <figure><div class="chart">{raw("chart_thd.svg")}</div><figcaption>出力と歪み率。下・右ほど良い。歪み率10%を超えた点は省いた。</figcaption></figure>
   <figure><div class="chart">{raw("chart_freq.svg")}</div><figcaption>周波数特性（入力1V、1kHz=0dB）。</figcaption></figure>
  </div>
{talk(('m', '緑の線は何？'),
      ('z', '「記事の回路の出力段だけBD139／BD140とLCフィルタに替えて、帰還はかけない」ものなのだ。出力段を強くしただけでは3.7%までしか下がらない。<b>帰還をかけて初めて0.37%</b>になる。効いているのは帰還のほうだとわかるのだ。'))}
''')
    body += sec('limit', 'できないこと：音量は大きくならないのだ', f'''
  <div class="two">
   <div>
{talk(('m', '音質がいいなら、もっと大きな音にもできるのかしら。'),
      ('z', 'ぼく、最初は「約1W出る」と言っていたのだ。でもngspiceで計算したら、それは<b>間違い</b>だったのだ。自励発振が続くには、出力の平均がしきい値の窓（約3.5〜7V）の中にいないといけない。上の模型で入力を大きくすると、周波数が下がって最後に止まるのが見えるのだ。'),
      ('z', 'だから振れ幅は±2.5Vくらい、8Ωで<b>約0.3Wが上限</b>なのだ。ゲインも約0.7倍で、最大まで出すには3Vくらいの入力が要る。スマホのイヤホン出力だと音量が足りないのだ。'),
      ('m', 'じゃあ大きな音が欲しいときは？'),
      ('z', '<a href="zunda_half.html">ハーフブリッジ</a>か<a href="zunda_full.html">フルブリッジ</a>なのだ。帰還のアイデアはそっちにも使えるのだ。'))}
   </div>
   <div class="panel">
    <h3 style="margin-top:0">気をつけること</h3>
    <ul class="lim">
     <li><b>前にプリアンプを置く</b>：オペアンプ1個で3倍くらいにすると使いやすいのだ。</li>
     <li><b>キャリアが少し残る</b>：スピーカー端に約0.2Vrms（約170kHz）。耳には聞こえないのだ。</li>
     <li><b>電源投入時</b>：C2とC6が充電されるまで、発振が始まらないことがあるのだ。計算でも初期条件しだいで止まった。鳴らないときは電源を入れ直すのだ。</li>
     <li><b>数字はシミュレーション</b>：555は自作の動作モデルなのだ。実機は配線やコイルで変わるのだ。</li>
    </ul>
   </div>
  </div>''', alt=True)
    page('zunda_hifi.html', 'ずんだもんと学ぶ：帰還付き高音質555アンプ',
         'NE555をヒステリシス付きコンパレータとして自励発振させ、出力から帰還をかける高音質D級アンプを、ずんだもんと四国めたんの会話で解説するページ。入力電圧を動かすとC1の電圧と出力の波形、発振周波数、デューティが変わる模型、追加部品R3・D1・D2・C1の理由、ngspiceで測った歪み率0.37%と周波数特性、出力約0.3Wの限界を説明する。',
         '帰還をかけたら、歪みが1/20になったのだ',
         '記事の回路に部品を<b>3個</b>足して、555を自励発振させながら出力を見張らせるのだ。ngspiceで測ると歪み率は8.4%から0.37%に。代わりに、音量は大きくならないのだ。なんでそうなるのか、ぼくと一緒に分解するのだ。',
         [('idea', '帰還のしくみ'), ('sch', '足した部品'), ('meas', '測ってみた'), ('limit', 'できないこと')],
         chain([('音声', 'R2 47kΩ', False), ('C1', '電流を足し算', True), ('NE555', 'しきい値で反転', True), ('BD139/140', 'プッシュプル', False), ('LC', '33µH・0.47µF', False), ('8Ω', 'スピーカー', False)],
               '高音質版の流れ：音声と出力からの帰還をC1で足し合わせ、NE555が切り替え、トランジスタとLCフィルタを通してスピーカーへ。出力はR1でC1に戻る', 'エミッタ → R1 22kΩ → C1 に戻す（帰還）'),
         body, HYS_JS, 'hifi.html')

    # ============================================================ half
    DT_PANEL = '''<div class="panel">
 <div class="small">説明用の模型：キャリア220kHz（1周期4.5µs）、MOSFETが切れるまでの遅れ0.15µs、デッドタイムは自由に変えられることにした。本物のIR2104は約0.52µsで固定なのだ。</div>
 <label for="dt">デッドタイム<span id="dtv"></span></label>
 <input type="range" id="dt" min="0" max="100" value="52">
 <svg id="dts" viewBox="0 0 520 230" role="img" aria-label="上側と下側のMOSFETのゲート信号のタイミング図。デッドタイムと貫通電流の区間を示す"></svg>
 <div class="readout"><div>同時オン<b id="dto"></b></div><div>デューティのずれ<b id="dte"></b></div></div>
 <div class="msg" id="dtm"></div>
</div>'''
    DT_JS = r'''
function drawDT(){const dt=$('dt').value/100,T=4.545,off=.15,D=.5,X=t=>20+t/T*480*1.0;
 $('dtv').textContent='：'+dt.toFixed(2)+' µs';
 const hiOn=dt,hiOff=D*T,loOn=D*T+dt,loOff=T;
 const ov=Math.max(0,off-dt);
 const wave=(y,segs)=>{let p='M20 '+y;for(const [a,b] of segs){p+=` L${X(a).toFixed(1)} ${y} L${X(a).toFixed(1)} ${y-36} L${X(b).toFixed(1)} ${y-36} L${X(b).toFixed(1)} ${y}`}return p+' L500 '+y;};
 const hi=wave(80,[[hiOn,hiOff+off]]),lo=wave(170,[[0,off],[loOn,loOff]]);
 let red='';if(ov>0){red=`<rect x="${X(D*T+dt).toFixed(1)}" y="30" width="${(X(ov)-20).toFixed(1)}" height="150" fill="#e8476b" opacity=".3"/><rect x="${X(0).toFixed(1)}" y="30" width="${(X(ov)-20).toFixed(1)}" height="150" fill="#e8476b" opacity=".3"/>`}
 $('dts').innerHTML=`<rect width="520" height="230" rx="12" fill="#fff"/>${red}
 <rect x="${X(D*T).toFixed(1)}" y="30" width="${(X(dt)-20).toFixed(1)}" height="150" fill="#8bc34a" opacity=".25"/>
 <path d="${hi}" fill="none" stroke="#257de0" stroke-width="2.5"/><path d="${lo}" fill="none" stroke="#f47230" stroke-width="2.5"/>
 <text x="22" y="20" font-size="12" fill="#257de0">上側MOSFET（Q1）のオン</text><text x="22" y="112" font-size="12" fill="#f47230">下側MOSFET（Q2）のオン</text>
 <text x="${X(D*T).toFixed(1)}" y="198" font-size="11" fill="#3f6d1c">デッドタイム</text><text x="20" y="222" font-size="11" fill="#666">1周期 4.5µs（遅れ0.15µsを含めて描画）</text>`;
 $('dto').textContent=ov>0?(ov*1000).toFixed(0)+' ns':'なし';$('dte').textContent=(dt/T*100).toFixed(1)+' %';
 const m=$('dtm');m.className='msg'+(ov>0?' bad':'');
 m.textContent=ov>0?'上と下が同時にオンする瞬間があるのだ。電源からGNDへMOSFET 2個を通って大電流（貫通電流）が流れて、MOSFETが焼けるのだ！':dt>.8?'安全だけど、両方オフの時間が長いと、その間の出力はコイルの電流の向きで決まって、デューティがずれる。これが歪みになるのだ。':'同時オンはないのだ。ただし両方オフの間もデューティに少しずれが出る。キャリアを速くするほど、このずれの割合が大きくなるのだ。';}
$('dt').addEventListener('input',drawDT);drawDT();
'''
    body = sec('why', 'トランジスタをMOSFETに替えると、一気に大きな音になるのだ', f'''
  <div class="two">
   <div>
{talk(('m', '記事の回路と何が違うの？555はそのままよね。'),
      ('z', '555は「音をPWMにする係」だけにして、スピーカーを押す仕事は<b>MOSFET 2個</b>に任せるのだ。IRFZ44Nはオンのときの抵抗が17.5mΩ。BC547の代わりに、何アンペアでも平気で流せるのだ。'),
      ('z', '電源は12Vそのまま。出力は0Vと12Vの間で切り替わって、真ん中の6Vを中心に振れる。だからスピーカーとの間に<b>2200µFのコンデンサ</b>を入れて直流を止めるのだ。8Ωなら理論で<b>約2.2W</b>、4Ωなら約4.5Wなのだ。'),
      ('m', '記事の回路の20倍近いわね。'))}
   </div>
   <figure><div class="paper scroll">{svg("half.svg", "ハーフブリッジ版の回路図。TLC555のPWMをIR2104に入れ、2個のMOSFETとLCフィルタ、直流カットのコンデンサを通してスピーカーを鳴らす")}</div>
   <figcaption>ハーフブリッジ版。U1（555）→U2（IR2104）→Q1・Q2→L1・C5→C6→スピーカー。</figcaption></figure>
  </div>''')
    body += sec('boot', '上側のMOSFETは、ゲートを電源より高くしないと開かないのだ', f'''
  <div class="two">
   <div>
{talk(('m', 'MOSFETを2つとも同じNチャネルにしているのはなぜ？上はPチャネルのほうが楽そうだけど。'),
      ('z', 'Nチャネルのほうがオン抵抗が小さくて安いのだ。でも上側のNチャネルを開くには、<b>ゲートをソースより10Vくらい高く</b>しないといけない。ソースは出力につながっていて12Vまで上がるから、ゲートは22Vくらい要るのだ。'),
      ('m', '12Vの電源しかないのに？'),
      ('z', 'そこで<b>ブートストラップ</b>なのだ。下側がオンで出力が0Vのあいだに、D1を通してC_Bを12V近くまで充電しておく。上側をオンにして出力が12Vに上がると、C_Bも一緒に持ち上がって、上の端は約24Vになる。それをゲートに使うのだ。'),
      ('z', 'D1は<b>UF4007みたいな速いダイオード</b>にするのだ。普通の1N4007は戻るのが遅くて、220kHzだとC_Bの電荷が逃げてしまうのだ。'))}
   </div>
   <div class="steps" style="grid-template-columns:1fr">
    <div><b class="t">① 下側オン（出力0V）</b>12V → D1 → C_B → 出力（0V）。C_Bが約11.3Vに充電される。</div>
    <div><b class="t">② 上側オン（出力12V）</b>C_Bの下の端が12Vに持ち上がり、上の端は約23V。これでゲートをソースより約11V高くできる。D1は逆向きになって電源を守る。</div>
    <div><b class="t">③ くり返し</b>毎周期①で充電し直す。だから上側をずっとオンにはできない（デューティ100%は不可）。</div>
   </div>
  </div>''', alt=True)
    body += sec('dead', '上下が同時にオンしたら、ショートなのだ', f'''
  <div class="two">
   <div>
{talk(('m', '上と下を交互に開け閉めするなら、切り替えの瞬間が怖いわね。'),
      ('z', 'そうなのだ。MOSFETはゲートを切ってもすぐには閉じない。その間に反対側が開くと、<b>12Vから0Vへ直結</b>になってしまう。これを貫通電流というのだ。'),
      ('z', 'IR2104は、片方を切ってから<b>約0.52µs待ってから</b>もう片方を開く。この待ち時間がデッドタイムなのだ。右の模型で短くしてみるのだ。0.15µsより短いと赤い区間が出るのだ。'),
      ('m', '長ければ長いほど安全なのね。'),
      ('z', '安全だけど、両方オフの間は出力が思いどおりにならないから、デューティがずれて歪むのだ。220kHzだと1周期が4.5µsしかないから、0.52µsは<b>11%</b>にもなる。<b>キャリアを上げるとLCフィルタは楽になるけど、デッドタイムの歪みは増える</b>。ここは綱引きなのだ。'))}
   </div>
   {DT_PANEL}
  </div>''')
    body += sec('limit', '作る前に知っておくこと', '''
  <div class="two">
   <div>
''' + talk(('m', 'この回路はシミュレーションしたの？'),
           ('z', '正直に言うと、ハーフブリッジとフルブリッジは<b>まだngspiceで回していない</b>のだ。2.2Wは「6Vの振れ幅が全部スピーカーにかかったら」という理論値なのだ。歪み率は、帰還がないから記事の改良版（3.7%）に近いと思うけど、測るまではわからないのだ。'),
                ('z', '前段を<a href="zunda_hifi.html">高音質版</a>と同じ自励発振にして、MOSFETの中点から帰還をかけると歪みを下げられる。でもその場合もしきい値の窓の問題は残るから、窓を広げる工夫が要るのだ。')) + '''
   </div>
   <div class="panel">
    <h3 style="margin-top:0">気をつけること</h3>
    <ul class="lim">
     <li><b>最初は電流制限</b>：安定化電源を0.3Aくらいに絞って、無音で電流が増えないのを確かめてから上げるのだ。</li>
     <li><b>ポップ音</b>：電源を入れるとC6の充電で「ボッ」と鳴るのだ。</li>
     <li><b>配線は短く</b>：C_bulk、MOSFET、GNDのループを小さく。ブレッドボードより基板向きなのだ。</li>
    </ul>
   </div>
  </div>'''
                       , alt=True)
    page('zunda_half.html', 'ずんだもんと学ぶ：MOSFETハーフブリッジ555アンプ',
         'NE555のPWMをゲートドライバIR2104とMOSFET 2個で増幅するハーフブリッジD級アンプ（12V・8Ωで約2.2W）を、ずんだもんと四国めたんの会話で解説するページ。ブートストラップで上側MOSFETを駆動するしくみ、デッドタイムを変えると貫通電流とデューティのずれが変わる模型、キャリア周波数とのかね合いを説明する。',
         'MOSFETに任せたら、音量が20倍になるのだ',
         '555はPWMを作る係に専念して、スピーカーを押す仕事はMOSFET 2個とゲートドライバIR2104に任せるのだ。8Ωで約2.2W。その代わり、<b>ブートストラップ</b>と<b>デッドタイム</b>という2つの山を越えないといけないのだ。',
         [('why', 'MOSFETにする理由'), ('boot', 'ブートストラップ'), ('dead', 'デッドタイム'), ('limit', '作る前に')],
         chain([('音声', 'VR1・C2', False), ('555', 'PWM 220kHz', False), ('IR2104', 'ゲート駆動', True), ('MOSFET×2', 'IRFZ44N', True), ('LC', '33µH・0.47µF', False), ('C6→8Ω', '直流カット', False)],
               'ハーフブリッジ版の流れ：555のPWMをIR2104で上下のMOSFETに振り分け、LCフィルタと直流カットを通してスピーカーへ', '12V・8Ωで約2.2W（理論値）'),
         body, DT_JS, 'half.html')

    # ============================================================ full
    BTL_PANEL = '''<div class="panel">
 <div class="small">LCでならしたあとの電圧（平均）を描いた模型。損失は無視した理論値なのだ。</div>
 <span class="lab">電源</span><div class="chips" id="bv"></div>
 <span class="lab">スピーカー</span><div class="chips" id="br"></div>
 <label for="bm">音の大きさ（変調の深さ）<span id="bmv"></span></label>
 <input type="range" id="bm" min="0" max="100" value="100">
 <svg id="btlsvg" viewBox="0 0 520 240" role="img" aria-label="フルブリッジのOUT AとOUT Bの電圧と、スピーカーにかかる差の電圧"></svg>
 <div class="legend"><span style="--c:var(--s1)">OUT A</span><span style="--c:var(--s2)">OUT B</span><span style="--c:#14200c">スピーカーにかかる電圧（A−B）</span></div>
 <table style="margin-top:8px"><thead><tr><th></th><th>振れ幅（片側）</th><th>出力</th><th>ピーク電流</th></tr></thead><tbody id="btab"></tbody></table>
</div>'''
    BTL_JS = r'''
let V=12,RL=8;
const chips=(el,arr,cur,fn)=>{$(el).innerHTML=arr.map(a=>`<button type="button" aria-pressed="${a[0]==cur}" data-v="${a[0]}">${a[1]}</button>`).join('');
 $(el).onclick=e=>{const b=e.target.closest('button');if(b){fn(+b.dataset.v);drawBTL()}}};
function drawBTL(){chips('bv',[[12,'12V'],[24,'24V']],V,v=>V=v);chips('br',[[8,'8Ω'],[4,'4Ω']],RL,v=>RL=v);
 const m=$('bm').value/100;$('bmv').textContent='：'+Math.round(m*100)+'%';
 const Y=u=>120-u/24*95;let a='',b='',d='';
 for(let i=0;i<=200;i++){const t=i/200,x=20+t*480,s=Math.sin(2*Math.PI*t)*m*V/2;
  a+=(i?'L':'M')+x.toFixed(1)+' '+Y(V/2+s).toFixed(1);b+=(i?'L':'M')+x.toFixed(1)+' '+Y(V/2-s).toFixed(1);d+=(i?'L':'M')+x.toFixed(1)+' '+Y(2*s).toFixed(1);}
 $('btlsvg').innerHTML=`<rect width="520" height="240" rx="12" fill="#fff"/>
 ${[24,12,0,-12,-24].map(u=>`<line x1="20" x2="500" y1="${Y(u)}" y2="${Y(u)}" stroke="#e3e3e3"/><text x="18" y="${Y(u)+4}" text-anchor="end" font-size="10" fill="#666">${u}</text>`).join('')}
 <path d="${a}" fill="none" stroke="#257de0" stroke-width="2.5"/><path d="${b}" fill="none" stroke="#f47230" stroke-width="2.5"/><path d="${d}" fill="none" stroke="#14200c" stroke-width="2"/>
 <text x="500" y="232" text-anchor="end" font-size="11" fill="#666">音1周期ぶん（V）</text>`;
 const vh=m*V/2,vf=m*V,ph=vh*vh/2/RL,pf=vf*vf/2/RL;
 $('btab').innerHTML=`<tr><td>ハーフブリッジ</td><td>±${vh.toFixed(1)} V</td><td>${ph.toFixed(1)} W</td><td>${(vh/RL).toFixed(2)} A</td></tr>
 <tr><td><b>フルブリッジ</b></td><td>±${vf.toFixed(1)} V</td><td class="hl">${pf.toFixed(1)} W</td><td>${(vf/RL).toFixed(2)} A</td></tr>`;}
$('bm').addEventListener('input',drawBTL);drawBTL();
'''
    body = sec('btl', 'スピーカーの両端を逆向きに振ると、4倍になるのだ', f'''
  <div class="two">
   <div>
{talk(('m', 'ハーフブリッジをもう1組足しただけで、なんで4倍になるの？2倍ではなくて？'),
      ('z', 'ハーフブリッジは片方の端を0Vに固定して、もう片方を6V中心に±6V振っていたのだ。フルブリッジは<b>両方の端を逆向きに</b>振る。Aが+6Vのとき、Bは−6V。スピーカーから見ると±12Vなのだ。'),
      ('z', '電圧が2倍なら、電流も2倍。電力は電圧×電流だから<b>2×2で4倍</b>なのだ。12V・8Ωで約9W、4Ωなら約18W。右の表で確かめるのだ。'),
      ('m', 'BTL（Bridge-Tied Load）って呼ぶのはこれね。'),
      ('z', 'そうなのだ。もうひとついいことがあって、AもBも静かなときは6Vだから、<b>差は0V</b>。直流カットの大きなコンデンサが要らないのだ。'))}
   </div>
   {BTL_PANEL}
  </div>''')
    body += sec('inv', 'B側には、ひっくり返したPWMを入れるのだ', f'''
  <figure><div class="paper scroll">{svg("full.svg", "フルブリッジ版の回路図。TLC555のPWMを2個のIR2104に正相と反転で入れ、4個のMOSFETでスピーカーの両端を駆動する")}</div>
  <figcaption>フルブリッジ版。U2にはPWMをそのまま、U3にはQ5で反転したPWMを入れる。</figcaption></figure>
  <div class="two">
   <div>
{talk(('m', '逆向きに振るには、どうするの？'),
      ('z', '555のPWMを、A側のIR2104（U2）にはそのまま、B側（U3）には<b>トランジスタQ5で反転して</b>入れるのだ。AがHのときBはL、AがLのときBはH。デューティ70%のとき、Aの平均は8.4V、Bは3.6Vになって、差は+4.8Vなのだ。'),
      ('z', 'Q5は2SC1815で、ベースに10kΩ、コレクタに4.7kΩのプルアップ。それぞれのIR2104がブートストラップとデッドタイムを持っているのは<a href="zunda_half.html">ハーフブリッジ</a>と同じなのだ。'))}
   </div>
   <div>
{talk(('m', 'Q5で反転すると、時間が少し遅れたりしないかしら？'),
      ('z', 'するのだ。トランジスタが切れるのは少し遅いから、AとBの切り替わりがずれる。ずれた分は両方Hや両方Lになって、その間はスピーカーに電圧がかからない。<b>小さな歪みとノイズの元</b>なのだ。気になるなら、IR2104の代わりに入力が2本ある<b>IR2110</b>を使ったり、74HC04で反転したりすると速くなるのだ。'))}
   </div>
  </div>''', alt=True)
    body += sec('limit', '大きな音には、大きな責任があるのだ', '''
  <div class="two">
   <div>
''' + talk(('m', '24Vにしたら、もっと大きくなるのよね？'),
           ('z', 'なるのだ。8Ωで約36W、4Ωなら約72Wの計算なのだ。でも<b>IR2104と555は12Vのまま</b>にして（7812で作る）、MOSFETとC_bulkだけを24Vにつなぐのだ。コンデンサの耐圧は35V以上なのだ。'),
           ('z', 'それと、この回路も<b>まだngspiceで回していない</b>のだ。9Wは損失を無視した理論値。実際はMOSFETのオン抵抗とコイルの抵抗、デッドタイムで少し減るのだ。'),
           ('m', 'スピーカーの片側をGNDにつないだらどうなるの？'),
           ('z', '<b>絶対ダメ</b>なのだ。BTLは両端とも6Vを中心に振れているから、片側をGNDにつなぐとMOSFETがショート状態になるのだ。ヘッドホンジャックのGNDとも共有しちゃダメなのだ。')) + '''
   </div>
   <div class="panel">
    <h3 style="margin-top:0">気をつけること</h3>
    <ul class="lim">
     <li><b>スピーカーはGNDから浮かせる</b>：両端ともアンプの出力なのだ。</li>
     <li><b>4Ωで使うとき</b>：LCフィルタを10µH＋1.5µFに替えるのだ（遮断周波数を保つため）。</li>
     <li><b>放熱</b>：MOSFETに小さな放熱板。9Wの効率90%でも、約1Wは熱になるのだ。</li>
     <li><b>最初は電流制限</b>：0.3Aくらいから始めるのだ。</li>
    </ul>
   </div>
  </div>''', alt=True)
    page('zunda_full.html', 'ずんだもんと学ぶ：MOSFETフルブリッジ（BTL）555アンプ',
         'NE555のPWMを2個のIR2104とMOSFET 4個で増幅するフルブリッジ（BTL）D級アンプ（12V・8Ωで約9W、4Ωで約18W）を、ずんだもんと四国めたんの会話で解説するページ。電源と負荷を選ぶとOUT A・OUT Bと差の電圧、出力とピーク電流が変わる模型、反転PWMの作り方、24V化とスピーカー配線の注意を説明する。',
         'スピーカーを両側から押したら、4倍になるのだ',
         'ハーフブリッジをもう1組足して、スピーカーの両端を<b>逆向き</b>に振るのだ。電圧が2倍、電力は4倍で、12V・8Ωで約9W。4Ωなら約18W。なんで4倍なのか、どこに気をつけるのか、ぼくと一緒に見ていくのだ。',
         [('btl', '4倍になる理由'), ('inv', '反転PWM'), ('limit', '注意')],
         chain([('555', 'PWM 220kHz', False), ('Q5', 'B側だけ反転', False), ('IR2104×2', 'A：正相 B：反転', True), ('MOSFET×4', 'IRFZ44N', True), ('LC×2', '22µH・0.68µF', False), ('8Ω', 'AとBの間', False)],
               'フルブリッジ版の流れ：555のPWMをA側はそのまま、B側はQ5で反転してそれぞれIR2104とMOSFET 2個で駆動し、スピーカーの両端につなぐ', 'スピーカーは OUT A と OUT B の間（GNDにつながない）'),
         body, BTL_JS, 'full.html')
    return [f for f, _ in TABS]
