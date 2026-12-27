"""30列ブレッドボードの上半分に収めた、リファレンス回路の配置図ページ。

  python bb30.py      # 接続チェックをしてから docs/reference_30.html を書く

build.py からも呼ばれる。配置は common_w / wA / wB / P0 / PA / PB、回路図のネットは NET。
"""
import pathlib,re,sys
sys.stdout.reconfigure(encoding='utf8')
# ---- 配置 (穴は "a17" / "+4" / "-8") ----
common_w=[('GND','c1','c2'),('GND','d2','d5'),('GND','b5','b9'),
 ('+6V','a26','+26'),('-6V','a29','-29'),('+6V','h27','h29'),('+6V','i29','+30')]
wA=[('+6V','a17','+17'),('-6V','a22','-22'),('E','c19','c20'),('B','e18','e21'),('B','d21','d27')]
wB=[('+6V','a18','+18'),('-6V','a21','-21'),('B','c19','c20'),('E','e17','e22'),('B','d20','d27')]
U1={'4':'e26','3':'e27','2':'e28','1':'e29','5':'f26','6':'f27','7':'f28','8':'f29'}
P0={'U1':U1,'R1':{'1':'+1','2':'a1'},'R2':{'1':'a2','2':'-2'},'C1':{'+':'+4','-':'a5'},'C2':{'+':'a9','-':'-8'},
 'R4':{'1':'j29','2':'j28'},'R3':{'1':'g28','2':'d28'},'C3':{'1':'b28','2':'b29'},'R5':{'1':'a27','2':'-27'},
 'C5':{'1':'c14','2':'c9'},'C4':{'+':'a14','-':'a12'},
 'EXT':{'V+':'+11','V-':'-12','SP+':'e12','SP-':'e9','IN':'j26','INGND':'e5'}}
PA=dict(P0,Q1={'C':'b17','B':'b18','E':'b19'},Q2={'E':'b20','B':'b21','C':'b22'},R6={'1':'d19','2':'d14'})
PB=dict(P0,Q1={'E':'b17','C':'b18','B':'b19'},Q2={'B':'b20','C':'b21','E':'b22'},R6={'1':'d17','2':'d14'})
# ---- 回路図のネット ----
NET={'+6V':'R1.1 C1.+ R4.1 U1.4 U1.8 U1.6 Q1.C EXT.V+','-6V':'R2.2 C2.- C3.2 U1.1 R5.2 Q2.C EXT.V-',
 'GND':'R1.2 R2.1 C1.- C2.+ C5.2 EXT.SP- EXT.INGND','DIS':'U1.7 R4.2 R3.1','TRIG':'U1.2 R3.2 C3.1','CV':'U1.5 EXT.IN',
 'OUT':'U1.3 R5.1 Q1.B Q2.B','EMIT':'Q1.E Q2.E R6.1','FILT':'R6.2 C5.1 C4.+','SPK':'C4.- EXT.SP+'}
def strip(h):
    if h[0] in '+-': return h[0]
    return ('U' if h[0] in 'abcde' else 'L')+h[1:]
def check(P,W):
    holes=[h for p in P.values() for h in p.values()]+[h for w in W for h in w[1:]]
    dup={h for h in holes if holes.count(h)>1}; assert not dup,dup
    for h in holes:
        m=re.fullmatch(r'([a-j+-])(\d+)',h); assert m and 1<=int(m[2])<=30,h
        if h[0] in 'fghij': assert 26<=int(m[2])<=29,h
    par={}
    def f(x):
        par.setdefault(x,x)
        while par[x]!=x:x=par[x]
        return x
    for _,a,b in W: par[f(strip(a))]=f(strip(b))
    got={}
    for p,d in P.items():
        for k,h in d.items(): got.setdefault(f(strip(h)),set()).add(p+'.'+k)
    a=sorted(map(sorted,got.values())); b=sorted(sorted(v.split()) for v in NET.values())
    assert a==b,(a,b); return len(holes)
print('A OK holes',check(PA,wA+common_w)); print('B OK holes',check(PB,wB+common_w))
# 検査自体の確認: 配線を1本抜くと必ず失敗する
for P,W in((PA,wA+common_w),(PB,wB+common_w)):
    for i in range(len(W)):
        try: check(P,W[:i]+W[i+1:])
        except AssertionError: continue
        raise SystemExit(f'missed {W[i]}')
print('mutation OK')
# ---- 描画 ----
S=28
K2=('#d62828','#111','#d62828')
X=lambda c:64+S*(c-1)
Y={'+':78,'-':78+S,**{r:78+S*3+i*S for i,r in enumerate('abcde')}}
Y.update({r:Y['e']+S*3+i*S for i,r in enumerate('fghij')})
xy=lambda h:(X(int(h[1:])),Y[h[0]])
COL={'+6V':'#d62828','-6V':'#1d4ed8','GND':'#222','E':'#a21caf','B':'#15803d'}
def draw(P,W,alt=False):
    o=[];A=o.append
    H=Y['j']+130; WW=X(30)+64
    A(f'<svg viewBox="0 0 {WW} {H}" role="img" aria-label="30列ブレッドボードの配置図。部品は上半分、NE555だけ中央の溝をまたぐ">')
    A(f'<rect x="20" y="52" width="{WW-40}" height="{Y["j"]-52+26}" rx="10" fill="#f6f3ea"/>')
    A(f'<rect x="20" y="{Y["e"]+S}" width="{WW-40}" height="{S}" fill="#dcd6c6"/>')
    A(f'<path d="M36 62H{WW-36}" stroke="#d62828" stroke-width="2"/><path d="M36 {Y["-"]+15}H{WW-36}" stroke="#1d4ed8" stroke-width="2"/>')
    for r in Y:
        for c in range(1,31):
            A(f'<rect x="{X(c)-3.5}" y="{Y[r]-3.5}" width="7" height="7" rx="1" fill="#55503f"/>')
        A(f'<text x="38" y="{Y[r]+4}" class="s">{r.replace("-","−")}</text>')
    A(f'<path d="M20 {Y["e"]+2*S}H{X(26)-14}V{Y["j"]+26}H30a10 10 0 0 1 -10 -10z" fill="#f6f3ea" opacity=".72"/><rect x="{X(29)+14}" y="{Y["e"]+2*S}" width="{WW-20-X(29)-14}" height="{Y["j"]-Y["e"]-2*S+26}" fill="#f6f3ea" opacity=".72"/>')
    for c in range(1,31): A(f'<text x="{X(c)}" y="{Y["a"]-22}" class="s">{c}</text>')
    A(f'<text x="{X(17)}" y="{Y["h"]+5}" class="l" opacity=".6">下半分は使わない</text>')
    def wire(a,b,col,bow=0):
        (x1,y1),(x2,y2)=xy(a),xy(b); mx,my=(x1+x2)/2,(y1+y2)/2
        if y1!=y2: mx+=bow
        else: my+=bow
        A(f'<path d="M{x1} {y1}Q{mx} {my} {x2} {y2}" class="w" stroke="{col}"/><circle cx="{x1}" cy="{y1}" r="4.5" fill="{col}"/><circle cx="{x2}" cy="{y2}" r="4.5" fill="{col}"/>')
    def lead(a,b,via=None):
        (x1,y1),(x2,y2)=xy(a),xy(b); A(f'<path d="M{x1} {y1}L{x2} {y2}" stroke="#8b8b8b" stroke-width="2.5"/>')
        for x,y in((x1,y1),(x2,y2)):A(f'<circle cx="{x}" cy="{y}" r="4" fill="#8b8b8b"/>')
    def lab(x,y,t,a='middle'): A(f'<text x="{x}" y="{y}" class="l h" text-anchor="{a}">{t}</text>')
    def res(a,b,L=46,vert=False,bands=('#d62828','#111','#f08a00')):
        import math
        lead(a,b);(x1,y1),(x2,y2)=xy(a),xy(b);an=math.degrees(math.atan2(y2-y1,x2-x1))
        g=''.join(f'<rect x="{-L/2+7+i*8}" y="-7" width="4" height="14" fill="{c}"/>' for i,c in enumerate(bands))
        A(f'<g transform="translate({(x1+x2)/2} {(y1+y2)/2}) rotate({an})"><rect x="{-L/2}" y="-7" width="{L}" height="14" rx="5" fill="#e3c48f" stroke="#8a6a35"/>{g}</g>')
    def cap(a,b,r,plus,cx=None,cy=None):
        (x1,y1),(x2,y2)=xy(a),xy(b);cx=cx or (x1+x2)/2;cy=cy or (y1+y2)/2
        A(f'<path d="M{x1} {y1}L{cx} {cy}L{x2} {y2}" fill="none" stroke="#8b8b8b" stroke-width="2.5"/><circle cx="{x1}" cy="{y1}" r="4" fill="#8b8b8b"/><circle cx="{x2}" cy="{y2}" r="4" fill="#8b8b8b"/><circle cx="{cx}" cy="{cy}" r="{r}" fill="#25408f" opacity=".9"/><circle cx="{cx}" cy="{cy}" r="{r*.72}" fill="#c9d2e4" opacity=".9"/>')
        px,py=xy(plus); A(f'<text x="{px+(12 if plus[0]=="a" else -14)}" y="{py+(16 if plus[0]=="a" else 5)}" class="p">＋</text>')
    def ext(h,x2,y2,col,mid=None):
        x,y=xy(h); d=f'M{x} {y}'+(mid or 'L')+f'{x2} {y2}'
        A(f'<path d="{d}" class="w" stroke="{col}"/><circle cx="{x}" cy="{y}" r="4.5" fill="{col}"/>')
    def box(x,y,w,t): A(f'<rect x="{x}" y="{y}" width="{w}" height="30" rx="5" fill="#fff"/><text x="{x+w/2}" y="{y+20}" class="l">{t}</text>')
    # 外部
    yb=Y['j']+72
    ext('+11',X(11),32,'#d62828');ext('-12',X(12),32,'#1d4ed8')
    box(X(9),4,S*5+20,'電源 12V（左＋／右−）')
    ext('e9',X(9),yb,'#222');ext('e12',X(12),yb,'#c98a00');box(X(8),yb,S*5,'スピーカー')
    A(f'<text x="{X(9)-8}" y="{yb-8}" class="x" text-anchor="end">−</text><text x="{X(12)+8}" y="{yb-8}" class="x" text-anchor="start">＋</text>')
    ext('j26',X(26),yb,'#0e7490')
    ext('e5',X(23),yb,'#222',f'C{X(5)} {yb+10} {X(20)} {Y["f"]+70} ')
    box(X(22),yb,S*5+10,'音声入力');A(f'<text x="{X(23)-10}" y="{yb-8}" class="x" text-anchor="end">GND</text><text x="{X(26)+8}" y="{yb-8}" class="x" text-anchor="start">信号</text>')
    for n,a,b in W: wire(a,b,COL[n],{('i29','+30'):34,('h27','h29'):10}.get((a,b),0))
    # IC
    x0,y0=X(26)-12,Y['e']+8
    for h in P['U1'].values(): x,y=xy(h);A(f'<rect x="{x-4}" y="{min(y,y+(9 if h[0]=="e" else -9))-4}" width="8" height="17" fill="#a9a9a9"/>')
    A(f'<rect x="{x0}" y="{y0}" width="{S*3+24}" height="{S*3-16}" rx="3" fill="#1c1c1c"/><path d="M{x0+S*3+24} {y0+S*1.5-16}a8 8 0 0 0 0 16z" fill="#777"/><circle cx="{X(29)}" cy="{y0+11}" r="3.5" fill="#ddd"/>')
    for k,h in P['U1'].items():
        x,y=xy(h);A(f'<text x="{x-(9 if k=="1" else 0)}" y="{y0+15 if h[0]=="e" else y0+S*3-22}" class="n">{k}</text>')
    A(f'<text x="{X(26)-6}" y="{y0+S*1.5-4}" class="n" text-anchor="start" style="text-anchor:start">NE555</text>')
    res('+1','a1',bands=K2);res('a2','-2',34,bands=K2);lab(X(1)-8,Y['a']+28 if 0 else 46,'R1 2k');lab(X(3)-14,Y['a']+22,'R2 2k','start')
    cap('+4','a5',38,'+4',X(4.6),Y['-']+6);lab(X(4.6),Y['-']+4,'C1');lab(X(4.6),Y['-']+20,'1000µ')
    cap('a9','-8',38,'a9',X(8.4),Y['-']+6);lab(X(8.4),Y['-']+4,'C2');lab(X(8.4),Y['-']+20,'1000µ')
    lead('c9','c14');A(f'<rect x="{X(9.6)}" y="{Y["c"]-13}" width="{S*3.8}" height="26" rx="4" fill="#b83227"/><text x="{X(11.5)}" y="{Y["c"]+5}" class="n">C5 4.7µ</text>')
    cap('a14','a12',27,'a14',X(13),Y['a']-20);lab(X(13),Y['a']-24,'C4');lab(X(13),Y['a']-9,'220µ')
    res(P['R6']['2'],P['R6']['1'],52 if not alt else 44,bands=('#d62828','#111','#111'));lab(X(15.7),Y['d']+23,'R6 20Ω')
    for q,flat in(('Q1',1),('Q2',-1)):
        hs=sorted(P[q].values(),key=lambda h:int(h[1:]));x,y=xy(hs[1])
        A(f'<path d="M{x-24} {y+9*flat}A25 25 0 0 {1 if flat==1 else 0} {x+24} {y+9*flat}z" fill="#222"/>')
        for k,h in P[q].items():hx,hy=xy(h);A(f'<text x="{hx}" y="{hy+(22 if flat==1 else -12)}" class="k">{k}</text>')
        lab(x,Y['-']+32 if 0 else Y['b']-(33 if flat==1 else 17),'') 
    lab(X(17)-20,Y['b']+4,'Q1','end');lab(X(22)+20,Y['b']+4,'Q2','start')
    res('a27','-27',34,bands=('#7a4a1e','#111','#f08a00'));lab(X(27)+4,46,'R5 10k')
    x,y=X(28.5),Y['b'];lead('b28','b29');A(f'<ellipse cx="{x}" cy="{y}" rx="13" ry="9" fill="#e08a1e"/>');lab(x,y+25,'C3 22n')
    res('d28','g28',50);lab(X(26)-20,Y['e']+S*1.5+4,'R3 20k（ICの上）','end')
    res('j28','j29',24,bands=('#d62828','#111'));lab(X(29)+14,Y['j']+6,'R4 20k','start')
    A('</svg>');return re.sub(r'<text[^>]*></text>','',''.join(o))
name=lambda h:('＋レール ' if h[0]=='+' else '−レール ')+h[1:]+'付近' if h[0] in '+-' else h
CN={'+6V':'赤','-6V':'青','GND':'黒','E':'紫','B':'緑'}
def wt(W): return ''.join(f'<tr><td><i style="background:{COL[n]}"></i>{CN[n]}</td><td>{name(a)}</td><td>{name(b)}</td><td>{m}</td></tr>' for (n,a,b),m in W)
order=list(zip(common_w[:3],['中点GNDをつなぐ']*3))+list(zip(wA,['Q1のコレクタへ＋','Q2のコレクタへ−','エミッタどうし','ベースどうし','555の出力（3番）→ベース']))+list(zip(common_w[3:],['4番（RST）へ＋','1番（GND）へ−','6番と8番をつなぐ','8番へ＋。ICの右側を回す']))
parts=[('U1','NE555','切り欠きを右。1番 e29、2番 e28、3番 e27、4番 e26、5番 f26、6番 f27、7番 f28、8番 f29'),
('R4','20kΩ','j28 と j29（隣どうしなので立てる）'),('R3','20kΩ','d28 と g28（ICの上をまたぐ）'),('R5','10kΩ','a27 と −レール 27付近'),('R6','20Ω 1/2W','d14 と d19'),
('R1','2kΩ','＋レール 1付近 と a1'),('R2','2kΩ','a2 と −レール 2付近'),('C3','22nF','b28 と b29'),
('Q1','BC547B','平らな面を手前。C b17、B b18、E b19'),('Q2','BC557B','平らな面を奥。E b20、B b21、C b22'),
('C5','4.7µF','c9 と c14。背が高ければC4を奥へ傾ける（電解なら＋を c14）'),('C4','220µF','＋側は a14、−側は a12'),('C1','1000µF','＋側は＋レール 4付近、−側は a5'),('C2','1000µF','＋側は a9、−側は−レール 8付近')]
exts=[('電源 12V','＋は＋レール、−は−レール'),('スピーカー','＋ e12、− e9'),('音声入力','信号 j26、GND e5')]
pt=''.join(f'<tr><td><b>{a}</b></td><td>{b}</td><td>{c}</td></tr>' for a,b,c in parts)
et=''.join(f'<tr><td><b>{a}</b></td><td>{b}</td></tr>' for a,b in exts)
html=f'''<!DOCTYPE html><html lang="ja"><head><meta charset="utf-8"><title>30列ボード配置図</title>
<meta name="claude:search" content="NE555 D級アンプを横30列のブレッドボードの上半分に収める配置図。青い作業マットの上にボードの絵があり、ジャンパー線と部品を挿す穴の表、通電前の確認が続く。電子工作の実体配線図。">
<meta name="viewport" content="width=device-width,initial-scale=1">
<link href="https://fonts.googleapis.com/css2?family=Noto+Sans+JP:wght@400;700&display=swap" rel="stylesheet">
<style>
:root{{color-scheme:light dark;--bg:light-dark(#fff,#12202c);--ink:light-dark(#15212b,#e9eef2);--line:light-dark(#c9d3da,#3a4c5a)}}
:root[data-theme=light]{{color-scheme:light}}:root[data-theme=dark]{{color-scheme:dark}}
*{{box-sizing:border-box;min-width:0}}
body{{margin:0;background:var(--bg);color:var(--ink);font:16px/1.65 "Noto Sans JP","Yu Gothic",sans-serif;overflow-x:clip}}
header{{background:#174a6e;color:#fff}}
header,main{{padding:clamp(24px,3vw,44px) max(16px,calc((100vw - 1160px)/2))}}
h1{{font-size:clamp(28px,4vw,42px);line-height:1.15;margin:0 0 10px}}h2{{font-size:23px;margin:40px 0 10px;line-height:1.3}}main>h2:first-child{{margin-top:0}}
p{{margin:0 0 14px;max-width:44em}}
.scroll{{overflow-x:auto}}svg{{display:block;width:100%;min-width:820px;height:auto;font-family:"Noto Sans JP","Yu Gothic",sans-serif}}
main .scroll{{background:#174a6e;padding:14px}}
.s{{font-size:11px;fill:#6b6552;text-anchor:middle}}.l{{font-size:13px;font-weight:700;fill:#111;text-anchor:middle}}.l[text-anchor=start]{{text-anchor:start}}.l[text-anchor=end]{{text-anchor:end}}
.h{{paint-order:stroke;stroke:#fff;stroke-width:3.5px;stroke-linejoin:round}}.k{{font-size:12px;font-weight:700;fill:#111;text-anchor:middle;paint-order:stroke;stroke:#f6f3ea;stroke-width:3px}}.n{{font-size:12px;font-weight:700;fill:#fff;text-anchor:middle}}.p{{font-size:14px;font-weight:700;fill:#b91c1c;text-anchor:middle}}.x{{font-size:13px;font-weight:700;fill:#fff}}
.w{{fill:none;stroke-width:5;stroke-linecap:round}}
table{{border-collapse:collapse;width:100%}}th,td{{text-align:left;padding:7px 10px 7px 0;border-bottom:1px solid var(--line);vertical-align:top}}
td i{{display:inline-block;width:22px;height:7px;border-radius:4px;margin-right:7px;vertical-align:middle;outline:1px solid #8888}}
.two{{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,440px),1fr));gap:0 48px}}
li{{margin-bottom:8px;max-width:46em}}ol,ul{{padding-left:1.4em}}
@media(max-width:600px){{table{{font-size:14px}}}}
</style></head><body>
<header><p><a href="reference.html" style="color:#fff">← リファレンス回路に戻る</a></p><h1>30列ボードの上半分に収める配置</h1>
<p>NE555を180°回し、切り欠きを右にして右端に置きます。出力の3番が上半分に出るので、信号は右から左へ流れ、下半分で使うのはICの足がある26〜29列だけです。</p>
<div class="scroll">{draw(PA,wA+common_w)}</div></header>
<main>
<div class="two"><section><h2>1. ジャンパー線（12本）</h2><table><tr><th>色</th><th>から</th><th>まで</th><th>役目</th></tr>{wt(order)}</table></section>
<section><h2>2. 部品（背の低い順）</h2><table>{pt}</table><h2>3. 外につなぐ線</h2><table>{et}</table></section></div>
<h2>元の配置図とレールの意味が違います</h2>
<p>元の図では上レールの−がGND（中点）でしたが、ここでは−レールが−6V、つまり電源のマイナスです。中点のGNDはレールではなく1・2・5・9列にあります。レールの穴は縦の列と揃わないボードが多いので、近い穴で構いません。</p>
<h2>通電前と通電直後の確認</h2>
<ol><li>電源をつなぐ前に、＋レールと−レールがショートしていないかテスターで見る。</li>
<li>C1・C2・C4の向きと、ICの切り欠きが右にあることを見る。</li>
<li>スピーカーと音声入力を外して通電し、−レールから測って＋レールが約12V、e5（GND）が約6Vならよい。</li>
<li>入力のGNDとスピーカーの−は−レールにつながない。12V電源と音源の機器がアース経由でつながっていると中点が短絡するので、電池か絶縁されたACアダプターを使う。</li></ol>
<h2>足がE・C・B順のトランジスタを使うとき</h2>
<p>BD139／BD140や2SC1815／2SA1015の場合です。元のページは、BC547Bでは出力ピークが定格100mAを超えるのでBD139／BD140が安全としています。17〜22列だけ次のように変えます。型番の印字面（平らな面）は、Q1が手前、Q2が奥です。BD139／BD140は幅が約7.8mmあり隣とほぼ触れるので、少し傾けて離します。</p>
<div class="scroll">{draw(PB,wB+common_w,True)}</div>
<table><tr><th>変える所</th><th>挿す穴</th></tr>
<tr><td>Q1</td><td>E b17、C b18、B b19</td></tr><tr><td>Q2</td><td>B b20、C b21、E b22</td></tr><tr><td>R6</td><td>d14 と d17（立て気味に）</td></tr>
<tr><td>赤・青</td><td>a18 → ＋レール、a21 → −レール</td></tr><tr><td>緑（ベース）</td><td>c19 → c20、d20 → d27</td></tr><tr><td>紫（エミッタ）</td><td>e17 → e22</td></tr></table>
<h2>元の回路から引き継ぐ注意</h2>
<ul><li>回路は元のページのままで、配置だけを変えました。どちらの配置も、つながりが回路図と一致することはスクリプトで確認済みですが、実機では試していません。</li>
<li>5番ピンは中点より約2V高い電圧を自分で作るので、信号源を直結すると計算上およそ0.6mAの直流が信号源へ流れます。スマホなどをいきなりつながず、まず壊れてもよい音源で試してください。</li></ul>
</main></body></html>'''
(pathlib.Path(__file__).parent/'docs'/'reference_30.html').write_text(html,encoding='utf-8')
