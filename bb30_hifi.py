"""30列ブレッドボードの上半分に収めた、高音質版の配置図ページ。

  python bb30_hifi.py      # 接続チェックをしてから docs/hifi_30.html を書く

穴の書き方は bb30.py と同じ（"a17"、"+4" は＋レール4列付近）。
"""
import math,pathlib,re
from bb30 import S,X,Y,xy,strip,name,html as REF
IC=range(22,26)   # 下半分で使ってよい列
P={'U1':{'4':'e22','3':'e23','2':'e24','1':'e25','5':'f22','6':'f23','7':'f24','8':'f25'},
 'C4':{'1':'g25','2':'d25'},'C1':{'1':'a24','2':'a25'},'R1':{'1':'b24','2':'b19'},'R2':{'1':'c28','2':'c24'},
 'C2':{'+':'d28','-':'d29'},'C3':{'1':'a21','2':'-21'},'R3':{'1':'a20','2':'-20'},
 'Q1':{'E':'d13','C':'d14','B':'d15'},'Q2':{'B':'d17','C':'d18','E':'d19'},
 'D1':{'A':'a13','K':'+13'},'D2':{'A':'-11','K':'b13'},'L1':{'1':'c13','2':'c10'},'C5':{'1':'a10','2':'-9'},
 'C6':{'+':'d10','-':'d6'},'C7':{'+':'+1','-':'-3'},
 'EXT':{'V+':'+16','V-':'-17','SP+':'a6','SP-':'-7','IN':'a29','INGND':'-30'}}
W=[('CV','d20','d21','R3の列とCVの列をつなぐ'),('CV','h22','e21','5番（CV）を上半分へ。ICの左側を通す'),
 ('X','g23','d24','6番と2番をつなぐ。ICの上を通す'),('OUT','c23','c17','555の出力（3番）→ベース'),('OUT','b15','b17','ベースどうし'),
 ('E','e13','e19','エミッタどうし'),('V','a14','+14','Q1のコレクタへ＋'),('G','a18','-18','Q2のコレクタへ−'),
 ('V','a22','+22','4番（RST）へ＋'),('G','b25','-26','1番（GND）へ−'),('V','i25','+27','8番へ＋。ICの右側を回す')]
NET={'V':'U1.4 U1.8 C4.1 C7.+ Q1.C D1.K EXT.V+','G':'U1.1 C4.2 C7.- C1.2 C3.2 R3.2 Q2.C D2.A C5.2 EXT.V- EXT.SP- EXT.INGND',
 'X':'U1.2 U1.6 C1.1 R1.1 R2.2','A':'R2.1 C2.+','IN':'C2.- EXT.IN','CV':'U1.5 C3.1 R3.1','NC':'U1.7','OUT':'U1.3 Q1.B Q2.B',
 'E':'Q1.E Q2.E D1.A D2.K R1.2 L1.1','F':'L1.2 C5.1 C6.+','SPK':'C6.- EXT.SP+'}
def ok(W):
    par={}
    def f(x):
        while par.setdefault(x,x)!=x:x=par[x]
        return x
    for w in W: par[f(strip(w[1]))]=f(strip(w[2]))
    got={}
    for p,d in P.items():
        for k,h in d.items(): got.setdefault(f(strip(h)),[]).append(p+'.'+k)
    return sorted(map(sorted,got.values()))==sorted(sorted(v.split()) for v in NET.values())
H=[h for d in P.values() for h in d.values()]+[h for w in W for h in w[1:3]]
assert len(H)==len(set(H)),{h for h in H if H.count(h)>1}
for h in H:
    c=int(h[1:]);assert 1<=c<=30 and (h[0] not in 'fghij' or c in IC),h
assert ok(W),'回路図と不一致'
assert not any(ok(W[:i]+W[i+1:]) for i in range(len(W))),'線を抜いても検出できない'
print('hifi_30 ok holes',len(H))

COL={'V':'#d62828','G':'#222','CV':'#0e7490','X':'#e07b00','OUT':'#15803d','E':'#a21caf'}
CN={'V':'赤','G':'黒','CV':'青緑','X':'橙','OUT':'緑','E':'紫'}
def draw():
    o=[];A=o.append;WW=X(30)+64;HH=Y['j']+48;yl=Y['e']+2*S
    A(f'<svg viewBox="0 0 {WW} {HH}" role="img" aria-label="高音質版の30列ブレッドボード配置図。部品は上半分、NE555だけ中央の溝をまたぐ">')
    A(f'<rect x="20" y="52" width="{WW-40}" height="{Y["j"]-26}" rx="10" fill="#f6f3ea"/><rect x="20" y="{Y["e"]+S}" width="{WW-40}" height="{S}" fill="#dcd6c6"/>')
    A(f'<path d="M36 62H{WW-36}" stroke="#d62828" stroke-width="2"/><path d="M36 {Y["-"]+15}H{WW-36}" stroke="#222" stroke-width="2"/>')
    for r in Y:
        for c in range(1,31):
            op=.25 if r in "fghij" and c not in IC else 1
            A(f'<rect x="{X(c)-3.5}" y="{Y[r]-3.5}" width="7" height="7" rx="1" fill="#55503f" opacity="{op}"/>')
        A(f'<text x="38" y="{Y[r]+4}" class="s">{r.replace("-","−")}</text>')
    for c in range(1,31): A(f'<text x="{X(c)}" y="{Y["a"]-22}" class="s">{c}</text>')
    A(f'<text x="{X(11)}" y="{Y["h"]+S/2+5}" class="l h" opacity=".7">下半分は使わない</text>')
    dot=lambda x,y,c:A(f'<circle cx="{x}" cy="{y}" r="4.2" fill="{c}"/>')
    def lab(x,y,t,a='middle'): A(f'<text x="{x}" y="{y}" class="l h" text-anchor="{a}">{t}</text>')
    def legs(p,cx=None,cy=None):
        (x1,y1),(x2,y2)=map(xy,P[p].values());cx=(x1+x2)/2 if cx is None else cx;cy=(y1+y2)/2 if cy is None else cy
        A(f'<path d="M{x1} {y1}L{cx} {cy}L{x2} {y2}" fill="none" stroke="#8b8b8b" stroke-width="2.5"/>');dot(x1,y1,'#8b8b8b');dot(x2,y2,'#8b8b8b')
        return cx,cy,math.degrees(math.atan2(y2-y1,x2-x1))
    def res(p,L,bands):
        x,y,a=legs(p);g=''.join(f'<rect x="{-L/2+6+i*8}" y="-7" width="4" height="14" fill="{c}"/>' for i,c in enumerate(bands))
        A(f'<g transform="translate({x} {y}) rotate({a})"><rect x="{-L/2}" y="-7" width="{L}" height="14" rx="5" fill="#e3c48f" stroke="#8a6a35"/>{g}</g>')
    def elec(p,r,t,v,cx,cy,pdx,pdy):
        legs(p,cx,cy);A(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#25408f" opacity=".9"/><circle cx="{cx}" cy="{cy}" r="{r*.72}" fill="#c9d2e4" opacity=".95"/>')
        if v: lab(cx,cy-3,t);lab(cx,cy+13,v)
        x,y=xy(P[p]['+']);A(f'<text x="{x+pdx}" y="{y+pdy}" class="p">＋</text>')
    def cer(p):
        x,y,a=legs(p);A(f'<ellipse transform="translate({x} {y}) rotate({a})" rx="12" ry="9" fill="#e08a1e"/>');return x,y
    def ext(h,c): x,y=xy(h);A(f'<path d="M{x} {y}V32" class="w" stroke="{c}"/>');dot(x,y,c)
    def box(c,w,t): A(f'<rect x="{X(c)-w/2}" y="4" width="{w}" height="30" rx="5" fill="#fff"/><text x="{X(c)}" y="24" class="l">{t}</text>')
    legs('L1');legs('C5')
    for h,c in(('a6','#c98a00'),('-7','#222'),('+16','#d62828'),('-17','#222'),('a29','#0369a1'),('-30','#222')): ext(h,c)
    box(6.5,176,'スピーカー（左＋／右−）');box(16.5,160,'電源 12V（左＋／右−）');box(28.4,166,'音声入力（信号／GND）')
    x0,y0=X(22)-12,Y['e']+8
    for h in P['U1'].values():
        x,y=xy(h);A(f'<rect x="{x-4}" y="{y-4 if h[0]=="e" else y-13}" width="8" height="17" fill="#a9a9a9"/>')
    A(f'<rect x="{x0}" y="{y0}" width="{S*3+24}" height="{S*3-16}" rx="3" fill="#1c1c1c"/><path d="M{x0+S*3+24} {y0+S*1.5-16}a8 8 0 0 0 0 16z" fill="#777"/>')
    for k,h in P['U1'].items(): x,y=xy(h);A(f'<text x="{x-(10 if k in "18" else 0)}" y="{y0+15 if h[0]=="e" else y0+S*3-22}" class="n">{k}</text>')
    A(f'<text x="{X(22)-7}" y="{y0+S*1.5-4}" class="n" style="text-anchor:start">555</text>')
    for n,a,b,_ in W:
        (x1,y1),(x2,y2)=xy(a),xy(b);m=(x1+x2)/2+(40 if a=='i25' else 0)
        A(f'<path d="M{x1} {y1}Q{m} {(y1+y2)/2} {x2} {y2}" class="w" stroke="{COL[n]}"/>');dot(x1,y1,COL[n]);dot(x2,y2,COL[n])
    R,K,O,B='#d62828','#111','#f08a00','#7a4a1e'
    res('R1',46,(R,R,O));lab(X(20.6),Y['b']+22,'R1 22k')
    res('R2',46,('#facc15','#7c3aed',O));lab(X(26.4),Y['c']+23,'R2 47k')
    res('R3',34,(R,R,O));lab(X(20)-10,Y['a']+4,'R3 22k','end')
    x,y=cer('C3');lab(X(21),46,'C3 10n')
    x,y=cer('C1');lab(x,Y['a']-14,'C1 150p')
    x,y=cer('C4');lab(X(25)+20,y+4,'C4 0.1µ','start')
    x,y=X(28.5),Y['d'];elec('C2',13,'','',x,y,-13,18);lab(x+18,y+26,'C2 1µ')
    for q,s in(('Q1',1),('Q2',-1)):
        x=X(14 if q=='Q1' else 18);y=Y['d']
        A(f'<path d="M{x-30} {y+10*s}A32 30 0 0 {1 if s==1 else 0} {x+30} {y+10*s}z" fill="#222"/>')
        for k,h in P[q].items():A(f'<text x="{xy(h)[0]+(6 if xy(h)[0]<x else -6 if xy(h)[0]>x else 0)}" y="{y+(7 if s==1 else 2)}" class="n">{k}</text>')
    lab(X(14),Y['e']+24,'Q1 2SC2655');lab(X(18),Y['e']+24,'Q2 2SA1020')
    for p,L in(('D1',36),('D2',36)):
        (x1,y1),(x2,y2)=xy(P[p]['A']),xy(P[p]['K']);legs(p);a=math.degrees(math.atan2(y2-y1,x2-x1))
        A(f'<g transform="translate({(x1+x2)/2} {(y1+y2)/2}) rotate({a})"><rect x="{-L/2}" y="-7" width="{L}" height="14" rx="2" fill="#1c1c1c"/><rect x="{L/2-9}" y="-7" width="5" height="14" fill="#e5e5e5"/></g>')
    lab(X(13),46,'D1');lab(X(11)+2,Y['a']+18,'D2')
    x,y=X(11.5),Y['c'];A(f'<rect x="{X(10.5)}" y="{y-13}" width="{S*2}" height="26" rx="12" fill="#6b4a2b"/><text x="{x}" y="{y+5}" class="n">L1</text>');lab(x,y+31,'33µH')
    (x1,y1),(x2,y2)=map(xy,P['C5'].values());A(f'<rect x="{(x1+x2)/2-9}" y="{(y1+y2)/2-20}" width="18" height="40" rx="3" fill="#b83227"/>');lab(X(9)-2,Y['a']+4,'C5 0.47µ')
    elec('C6',38,'C6','1000µ',X(8),Y['d'],12,18)
    elec('C7',38,'C7','470µ',X(2.2),Y['a']+4,-14,5)
    A('</svg>');return ''.join(o)
wt=''.join(f'<tr><td><i style="background:{COL[n]}"></i>{CN[n]}</td><td>{name(a)}</td><td>{name(b)}</td><td>{m}</td></tr>' for n,a,b,m in W)
g=lambda p,k:name(P[p][k])
parts=[('U1','NE555','切り欠きを右。1番 e25、2番 e24、3番 e23、4番 e22、5番 f22、6番 f23、7番 f24（つながない）、8番 f25'),
 ('C4','0.1µF',f'{g("C4","1")} と {g("C4","2")}（ICの上をまたぐ）'),('R1','22kΩ','b19 と b24'),('R2','47kΩ','c24 と c28'),('R3','22kΩ',f'a20 と {g("R3","2")}'),
 ('D1','1N5819',f'帯の側（K）は{g("D1","K")}、反対側は a13'),('D2','1N5819',f'帯の側（K）は b13、反対側は{g("D2","A")}'),
 ('C1','150pF','a24 と a25'),('C3','10nF',f'a21 と {g("C3","2")}'),('L1','33µH','c10 と c13'),('C5','0.47µF',f'a10 と {g("C5","2")}'),
 ('C2','1µF','＋側は d28、−側は d29'),('Q1','2SC2655','平らな面（印字面）を手前。E d13、C d14、B d15'),('Q2','2SA1020','平らな面（印字面）を奥。B d17、C d18、E d19'),
 ('C6','1000µF','＋側は d10、−側は d6'),('C7','470µF',f'＋側は{g("C7","+")}、−側は{g("C7","-")}')]
pt=''.join(f'<tr><td><b>{a}</b></td><td>{b}</td><td>{c}</td></tr>' for a,b,c in parts)
css=re.search(r'<style>.*?</style>',REF,re.S)[0]
html=f'''<!DOCTYPE html><html lang="ja"><head><meta charset="utf-8"><title>高音質版の30列配置図</title>
<meta name="claude:search" content="帰還付きNE555 D級アンプ（高音質版）を横30列のブレッドボードの上半分に収める配置図。青い作業マットの上にボードの絵があり、ジャンパー線と部品を挿す穴の表、通電前の確認が続く。電子工作の実体配線図。">
<meta name="viewport" content="width=device-width,initial-scale=1">
<link href="https://fonts.googleapis.com/css2?family=Noto+Sans+JP:wght@400;700&display=swap" rel="stylesheet">
{css}</head><body>
<header><p><a href="hifi.html" style="color:#fff">← 高音質版に戻る</a></p><h1>高音質版を30列の上半分に収める</h1>
<p>NE555を180°回し、切り欠きを右にして22〜25列に置きます。音声は右端から入り、左へ流れてスピーカーに出ます。下半分で使うのはICの足がある4列だけです。</p>
<div class="scroll">{draw()}</div></header>
<main><div class="two"><section><h2>1. ジャンパー線（{len(W)}本）</h2><table><tr><th>色</th><th>から</th><th>まで</th><th>役目</th></tr>{wt}</table>
<h2>3. 外につなぐ線</h2><table><tr><td><b>電源 12V</b></td><td>＋は＋レール、−は−レール</td></tr><tr><td><b>スピーカー 8Ω</b></td><td>＋ a6、−は−レール</td></tr><tr><td><b>音声入力</b></td><td>信号 a29、GNDは−レール</td></tr></table></section>
<section><h2>2. 部品（およそ背の低い順）</h2><table>{pt}</table></section></div>
<h2>挿すときの注意</h2>
<ul><li>＋レールは+12V、−レールはGNDです。リファレンス回路の30列版では−レールが−6Vだったので、作り替えるときは気をつけてください。</li>
<li>D1・D2は足の付いた1N5819を使います。SS14は表面実装品なので、そのままではブレッドボードに挿せません。</li>
<li>7番ピンの列（24列の下側）には何も挿しません。橙の線は23列の g から、24列の d へ斜めに渡します。</li>
<li>C1・C3・C4は足を短くします。発振の速さと安定に効く部品なので、ICのすぐ横に置いてあります。</li>
<li>レールの穴は縦の列と揃わないボードが多いので、近い穴で構いません。</li></ul>
<h2>トランジスタは2A級の2SC／2SAを使う</h2>
<p>この回路は、音が出ていなくてもL1に高周波の電流が流れます。12V・33µH・170kHzの計算で片側およそ0.27A、最大音量では音の分の約0.3Aが加わって、合わせて約0.6Aです。</p>
<table><tr><th>組み合わせ</th><th>最大電流</th><th>この回路では</th></tr>
<tr><td><b>2SC2655／2SA1020</b></td><td>2A</td><td>使える。図はこの組み合わせ</td></tr>
<tr><td><b>BD139／BD140</b></td><td>1.5A</td><td>使える。元の部品表の指定で、挿す穴は同じ</td></tr>
<tr><td><b>2SC1815／2SA1015</b></td><td>0.15A</td><td>使えない。無音でも最大電流を超える</td></tr></table>
<p>図は、平らな面を手前にして左からE・C・Bの型番用です。別の型番や互換品では順番が違うことがあるので、挿す前にデータシートで確かめてください。</p>
<h2>通電前と通電直後の確認</h2>
<ol><li>電源をつなぐ前に、＋レールと−レールがショートしていないかテスターで見る。</li><li>C2・C6・C7の向き、D1・D2の帯の向き、ICの切り欠きが右にあることを見る。</li>
<li>スピーカーと音声入力を外して通電し、＋レールが約12V、e10（C6の手前）の平均が5V前後ならよい。0Vか12V近くに張り付いていたら発振していないので、電源を入れ直す。</li></ol>
<p>回路は元のページのままで、配置だけを変えました。つながりが回路図と一致することはスクリプトで確認済みですが、実機では試していません。</p>
</main></body></html>'''
(pathlib.Path(__file__).parent/'docs'/'hifi_30.html').write_text(html,encoding='utf-8')
