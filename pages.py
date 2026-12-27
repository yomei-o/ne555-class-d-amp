"""Page bodies for the NE555 class-D site (used by build.py)."""


def build_all(page, svg, raw, placement, parts, simv, SIM):
    # ================================================================ index
    page('index.html', 'NE555 D級アンプ 4種類',
         'NE555タイマICで作るD級アンプ4種類の比較ページ。参考記事のトランジスタ出力版、帰還付きの高音質版、MOSFETのハーフブリッジ版とフルブリッジ版を、出力、部品数、音質で比べ、それぞれの回路図・ブレッドボード配置図・部品表のページへ進める。',
         f'''
<header class="pg">
<div class="tab">回路集</div>
<h1>NE555で作るD級アンプ 4種類</h1>
<p class="lead">どれもNE555でPWMを作り、スイッチングでスピーカーを鳴らすD級アンプです。違いはPWMの作り方と出力段です。作りたいものに合わせて選んでください。</p>
<p class="zbox"><b>ずんだもんと学ぶ解説</b>（会話で読める・模型を動かせる）：<a href="zunda_reference.html">記事の回路</a><a href="zunda_hifi.html">高音質版</a><a href="zunda_half.html">ハーフブリッジ</a><a href="zunda_full.html">フルブリッジ</a></p>
</header>
<section>
<h2>4種類の比較（12V電源）</h2>
<div class="grid">
<a class="card amp" href="reference.html"><span>リファレンス（参考記事の回路）</span><span class="big">約0.1W</span><small>部品14個・ブレッドボード配置図あり</small><p>NE555の5番ピンに音声を入れ、トランジスタ2個で22Ωを鳴らす。部品は一番少ないが、音は小さく高音がこもる。</p></a>
<a class="card amp" href="hifi.html"><span>高音質（帰還付き）</span><span class="big">約{simv("hys_p_max", "{:.1f}", "0.3")}W</span><small>部品16個・ブレッドボード配置図あり</small><p>部品を足して、555を自励発振させ帰還をかける。歪みは記事の回路の約1/20で、高音までまっすぐ出る。音量は大きくない。</p></a>
<a class="card amp" href="half.html"><span>ハーフブリッジ（MOSFET）</span><span class="big">約2W</span><small>部品約22個</small><p>ゲートドライバIR2104とMOSFET 2個。ここから大きな音になる。</p></a>
<a class="card amp" href="full.html"><span>フルブリッジ（MOSFET・BTL）</span><span class="big">約9W</span><small>部品約34個</small><p>IR2104 2個とMOSFET 4個でスピーカーの両端を駆動。4Ωなら約18W。</p></a>
</div>
<p class="hint">出力は8Ω（リファレンスは22Ω）でのおおよその最大値。高音質版はシミュレーション、MOSFET版は理論値の目安です。</p>
</section>
<section>
<h2>ずんだもんと学ぶ（会話で読む技術解説）</h2>
<div class="grid">
<a class="card amp" href="zunda_reference.html"><span>記事の回路</span><small>PWMのしくみと555の一人二役</small><p>三角波と音声からPWMを作る模型を動かせる。</p></a>
<a class="card amp" href="zunda_hifi.html"><span>高音質版</span><small>帰還と自励発振</small><p>入力を変えると発振がどう変わるか、模型で見られる。</p></a>
<a class="card amp" href="zunda_half.html"><span>ハーフブリッジ</span><small>ブートストラップとデッドタイム</small><p>デッドタイムを短くすると何が起きるか試せる。</p></a>
<a class="card amp" href="zunda_full.html"><span>フルブリッジ</span><small>BTLで4倍になる理由</small><p>電源と負荷を選んで出力を計算できる。</p></a>
</div>
</section>
<section>
<h2>どれを作るか</h2>
<div class="bars">
<div class="bar"><span>リファレンス</span><i style="width:1.2%"></i><b>0.1W</b></div>
<div class="bar"><span>高音質（帰還付き）</span><i style="width:{min(100, SIM.get("hys_p_max", 0.3) / 9 * 100):.1f}%"></i><b>{simv("hys_p_max", "{:.1f}", "0.3")}W</b></div>
<div class="bar"><span>ハーフブリッジ</span><i style="width:24%"></i><b>2.2W</b></div>
<div class="bar hi"><span>フルブリッジ</span><i style="width:100%"></i><b>9W</b></div>
</div>
<ul class="warn">
<li><span class="mark">きれいな音で小さく鳴らすなら</span>：高音質版。部品はリファレンスより3個多いだけでブレッドボードに収まり、歪みは約1/20です。ただし最大0.3W程度で、入力も大きめ（3V程度）が要ります。</li>
<li><span class="mark">まず大きな音を出したいなら</span>：ハーフブリッジ。555の出力でゲートドライバを動かすので、トランジスタ版より一桁大きな音が出ます。</li>
<li><span class="mark">記事の回路を確かめたいなら</span>：リファレンス。記事どおりの部品値で配置図を用意しました。</li>
<li><span class="mark">部屋で鳴らす音量が欲しいなら</span>：フルブリッジ。ゲートドライバとMOSFETを使うので、はんだ付けの基板で作るのがおすすめです。</li>
</ul>
</section>
<section>
<h2>D級アンプのしくみ（4種類共通）</h2>
<ol class="steps">
<li><b>PWM</b>：音声の電圧に合わせて、パルスの幅が変わる方形波を作る（NE555）。</li>
<li><b>スイッチング</b>：方形波でトランジスタやMOSFETをオン・オフし、電源電圧のまま大きな電流を流す。中途半端に電流を絞らないので、熱になる損失が少ない。</li>
<li><b>フィルタ</b>：LやCで方形波の高い周波数成分を落とし、平均の電圧、つまり音声だけをスピーカーに出す。</li>
</ol>
</section>
''')

    # ================================================================ reference
    page('reference.html', 'リファレンス：参考記事のNE555 D級アンプ',
         '参考記事のNE555 D級アンプ（トランジスタ出力、約0.1W）の回路図、ブレッドボード配置図、部品表。12Vを±6Vに分け、555の5番ピンに音声を入れてPWM変調し、BC547BとBC557Bで22Ωを駆動する。',
         f'''
<header class="pg">
<div class="tab">リファレンス</div>
<h1>参考記事の回路（約0.1W）</h1>
<p class="lead">参考記事の回路をそのまま描き直したものです。NE555ひとつで発振とPWM変調を兼ね、トランジスタ2個のプッシュプルで22Ωの負荷を駆動します。12V電源を抵抗とコンデンサで分けて±6Vとして使います。</p>
<div class="toc"><a href="#sch">回路図</a><a href="#bb">ブレッドボード配置図</a><a href="#parts">部品表</a><a href="#notes">注意</a></div>
<div class="kpis">
<div class="kpi"><span>出力（22Ω）</span><b>{simv("art_p_max", "{:.2f}", "0.13")}W</b><i>シミュレーションでの最大</i></div>
<div class="kpi"><span>歪み率（1kHz）</span><b>{simv("art_thd_1v", "{:.1f}")}%</b><i>{simv("art_p_1v", "{:.3f}")}W出力時（入力1V）</i></div>
<div class="kpi"><span>20kHzの出力</span><b>{simv("art_f20k_db", "{:+.0f}")}dB</b><i>1kHzに対して</i></div>
<div class="kpi"><span>部品数</span><b>14個</b><i>スピーカーと電源を除く</i></div>
</div>
</header>
<section id="sch" class="fig">
<h2>回路図</h2>
<figure><div class="paper scroll">{svg("article.svg", "参考記事の回路図。12Vを±6Vに分け、NE555の出力でBC547BとBC557Bのプッシュプルを駆動し、RCフィルタと直流カットを通して22Ωの負荷へ出す")}</div>
<figcaption>THR（6番ピン）は+6Vに固定され、TRIG（2番ピン）の電圧がCVの半分を横切るたびに出力が反転する。発振はR3・R4・C3と555の応答速度で決まり、記事のシミュレーションでは約1MHz。</figcaption></figure>
</section>
<section id="bb" class="fig">
<h2>ブレッドボード配置図</h2>
<figure><div class="paper scroll">{raw("bb_article.svg")}</div>
<figcaption>830穴のブレッドボード（横63列）を想定。上のレールは＋が+6V、－がGND（中点）。下のレールは＋がGND（中点）、－が−6V。左端の黒い線で上下のGNDをつなぐ。</figcaption></figure>
<p class="hint">配置図は回路図とつながりが一致することをスクリプトで確かめています。BC547B／BC557Bは平らな面を手前にして左からC・B・E。2SC1815／2SA1015に替えるときは足の順番がE・C・Bになるので注意してください。</p>
<p><a href="reference_30.html">横30列のブレッドボードの上半分に収める配置はこちら →</a></p>
<h3>部品ごとの穴の位置</h3>
{placement("bb_article")}
</section>
<section id="parts">
<h2>部品表</h2>
{parts([
    ['U1', 'タイマIC', 'NE555', '1', '発振とPWM変調'],
    ['Q1', 'NPNトランジスタ', 'BC547B（余裕を見るならBD139）', '1', '出力の上側'],
    ['Q2', 'PNPトランジスタ', 'BC557B（余裕を見るならBD140）', '1', '出力の下側'],
    ['R1, R2', '抵抗', '2kΩ', '2', '電源の中点を作る'],
    ['R3, R4', '抵抗', '20kΩ', '2', '発振'],
    ['R5', '抵抗', '10kΩ', '1', '555出力のプルダウン'],
    ['R6', '抵抗', '20Ω 1/2W', '1', 'RCフィルタ。電流が流れるので1/2W以上'],
    ['C1, C2', '電解', '1000µF 16V', '2', '電源の中点を支える'],
    ['C3', 'セラミック', '22nF', '1', '発振'],
    ['C4', '電解', '220µF 16V', '1', '直流カット'],
    ['C5', 'フィルム', '4.7µF', '1', 'RCフィルタ'],
    ['SP', 'スピーカー', '22Ω（8Ωも可）', '1', '8Ωでも音量はほぼ同じ'],
])}
</section>
<section id="notes">
<h2>注意</h2>
<ul class="warn">
<li><span class="mark">トランジスタの電流</span>：出力のピーク電流は22Ωで約110mA、8Ωで約160mA。BC547B／BC557Bの最大定格100mAを超えるので、Q1・Q2はBD139／BD140にするのが安全です。</li>
<li><span class="mark">高音が落ちる</span>：R6とC5のRCフィルタは、負荷と合わせて約3kHzから高音を削ります。</li>
<li><span class="mark">1MHzのPWM</span>：データシートの上限160kHzを超えています。記事も実機は未検証です。うまく発振しないときはC3・R3・R4を調整します。</li>
<li><span class="mark">入力の基準</span>：信号源の基準（GND）は電源の中点です。−6Vにつながないでください。</li>
</ul>
</section>
''')

    # ================================================================ hifi
    page('hifi.html', '高音質：帰還付き自励発振のNE555 D級アンプ',
         'NE555をヒステリシス付きコンパレータとして自励発振させ、出力から帰還をかける高音質D級アンプ。回路図、動作のしくみ、ngspiceによる参考記事の回路との歪み率・周波数特性の比較グラフ、ブレッドボード配置図、部品表。',
         f'''
<header class="pg">
<div class="tab">高音質</div>
<h1>帰還付きの高音質版（約{simv("hys_p_max", "{:.1f}", "0.3")}W）</h1>
<p class="lead">参考記事の回路と同じくらいの部品数（16個）です。音量ボリュームは付けず、音量は再生機器の側で調整します。555の2・6番ピンをまとめた節点に、音声と出力からの帰還を一緒に入れて自励発振させます。デューティが入力に比例し、出力段の誤差も帰還で打ち消すので、歪みが少なくなります。音量は大きくないので、きれいな音で小さく鳴らす用途向けです。</p>
<div class="toc"><a href="#sch">回路図</a><a href="#how">しくみ</a><a href="#sim">シミュレーション</a><a href="#bb">ブレッドボード配置図</a><a href="#parts">部品表</a></div>
<div class="kpis">
<div class="kpi"><span>出力（8Ω）</span><b>{simv("hys_p_max", "{:.2f}")}W</b><i>歪み率{simv("hys_thd_3v", "{:.1f}", "1.6")}%（入力3V）</i></div>
<div class="kpi"><span>歪み率（1kHz）</span><b>{simv("hys_thd_1v", "{:.2f}")}%</b><i>入力1V・{simv("hys_p_1v", "{:.3f}")}W。記事の回路は{simv("art_thd_1v", "{:.1f}")}%</i></div>
<div class="kpi"><span>20kHzの出力</span><b>{simv("hys_f20k_db", "{:+.1f}")}dB</b><i>1kHzに対して。記事の回路は{simv("art_f20k_db", "{:+.0f}")}dB</i></div>
<div class="kpi"><span>部品数</span><b>16個</b><i>スピーカーと電源を除く</i></div>
</div>
</header>
<section id="sch" class="fig">
<h2>回路図</h2>
<figure><div class="paper scroll">{svg("hifi.svg", "高音質版の回路図。NE555の2番と6番ピンをまとめた節点に、入力抵抗R2と、エミッタからの帰還抵抗R1をつなぎ、BD139とBD140のプッシュプル、LCフィルタ、直流カットを通して8Ωスピーカーを鳴らす")}</div>
<figcaption>R1（帰還）はLCフィルタの手前、トランジスタのエミッタから取る。フィルタの後ろから取ると位相が遅れて発振が不安定になる。D1・D2はL1の逆起電力を電源に逃がすショットキーダイオード、R3はCVの電圧を下げてヒステリシスの窓を出力の振れる範囲に収める。</figcaption></figure>
</section>
<section id="how">
<h2>しくみ：コンデンサに流れ込む電流の釣り合い</h2>
<ol class="steps">
<li><b>自励発振</b>：555の2・6番ピンは、2つのしきい値の間で切り替わるヒステリシス付きのコンパレータです。R3でCVを下げて、しきい値を約3.5Vと約7Vにしています。C1の電圧がこの間を往復して、約170kHz（入力が大きいと約150kHzまで下がる）で発振します。</li>
<li><b>入力と帰還の釣り合い</b>：C1にはR1（出力から）とR2（音声から）の電流が流れ込みます。平均すると0になるように出力のデューティが決まるので、出力の平均電圧は入力に比例します。ゲインは約0.7倍（反転）です。</li>
<li><b>帰還の効果</b>：トランジスタの電圧降下や電源の揺れで出力がずれても、その分C1に流れる電流が変わってデューティが補正されます。</li>
<li><b>復調</b>：L1とC5（遮断周波数 約40kHz）でキャリアを落とし、C6で直流を切ってスピーカーへ。</li>
</ol>
<h3>この方式の限界（正直なところ）</h3>
<ul class="warn">
<li><span class="mark">出力は約0.3Wまで</span>：自励発振を続けるには、出力の平均電圧がヒステリシスの窓（約3.5〜7V）の中に収まっている必要があります。窓を外れると発振が止まって大きく歪むので、振れ幅は±2.5V程度、8Ωで約0.3Wが上限です。最初に「約1W」と書いていたのは誤りでした。</li>
<li><span class="mark">ゲインが1倍より小さい</span>：R1を大きくするとゲインは上がりますが、入力側の電流で発振条件が崩れます。R1/R2はおよそ0.75以下に抑える必要があります。最大出力には3V程度の入力が要るので、スマートフォンのイヤホン出力では音量不足です。小さなプリアンプ（オペアンプ1個）を前に置くと使いやすくなります。</li>
<li><span class="mark">キャリアが少し残る</span>：スピーカー端に約0.2Vrmsの高周波（約170kHz）が残ります。耳には聞こえませんが、C1を大きくして周波数を下げるとここが増えます（330pFで約1.2Vrms）。</li>
<li><span class="mark">電源を入れた直後</span>：C2とC6が充電されるまでの一瞬、発振が始まらないことがあります。シミュレーションでも初期条件によっては止まりました。鳴らないときは電源を入れ直してください。</li>
</ul>
</section>
<section id="sim" class="fig">
<h2>シミュレーション：参考記事の回路との比較</h2>
<p class="lead">ngspice 47で3つの回路に1kHzの正弦波を入れ、スピーカー端の波形をFFTして比べました。参考記事の回路（22Ω負荷）、高音質版（8Ω）、それと比較用に「記事の回路の出力段をBD139/BD140とLCフィルタに替え、帰還はかけないもの」（8Ω）です。帰還の効き目がわかります。</p>
<div class="legend"><span style="--c:var(--s1)">高音質版（帰還付き）</span><span style="--c:var(--s3)">記事の改良版（帰還なし）</span><span style="--c:var(--s2)">参考記事の回路</span></div>
<div class="grid">
<figure><div class="chart">{raw("chart_thd.svg")}</div><figcaption>出力と歪み率（THD、2〜10次高調波）。下・右にあるほど良い。歪み率10%を超えた点は省いた。</figcaption></figure>
<figure><div class="chart">{raw("chart_freq.svg")}</div><figcaption>周波数特性（入力1V、1kHzを0dBとした出力）。高音質版は500Hz〜20kHzで±1.1dB以内。記事の回路は2〜5kHzが持ち上がり、低音と高音が5dBほど下がる。</figcaption></figure>
</div>
<div class="grid" style="margin-top:14px">
<figure><div class="chart">{raw("chart_wave_hys.svg")}</div><figcaption>高音質版のスピーカー端（入力2V、0.12W）。太く見えるのは残ったキャリア（約0.2Vrms）。</figcaption></figure>
<figure><div class="chart">{raw("chart_wave_art.svg")}</div><figcaption>参考記事の回路の負荷端（入力1V、0.015W）。下側がつぶれた形になっている。</figcaption></figure>
</div>
{raw("sim_table.html")}
<p class="hint">555は内部の分圧抵抗・コンパレータ・ラッチ・出力段を動作レベルで再現した自作モデル、トランジスタとダイオードは一般的なモデルです。実機の歪み率は配線やコイルで変わるので、傾向の比較として見てください。計算のスクリプトはリポジトリの sim/run_sim.py にあります。</p>
</section>
<section id="bb" class="fig">
<h2>ブレッドボード配置図</h2>
<figure><div class="paper scroll">{raw("bb_proposal.svg")}</div>
<figcaption>830穴のブレッドボードを想定。上下のレールとも＋が+12V、－がGND。左端の赤と黒の線で上下のレールをつなぐ。入力ジャックとスピーカー、電源はボードの外から線でつなぐ。音量ボリュームは付けていないので、音量は再生機器の側で調整する。</figcaption></figure>
<p class="hint">配置図は回路図とつながりが一致することをスクリプトで確かめています。BD139／BD140は文字の面を手前にして左からE・C・B。</p>
<p><a href="hifi_30.html">横30列のブレッドボードの上半分に収める配置（2SC2655／2SA1020）はこちら →</a></p>
<h3>部品ごとの穴の位置</h3>
{placement("bb_proposal")}
</section>
<section id="parts">
<h2>部品表</h2>
{parts([
    ['U1', 'タイマIC', 'NE555', '1', 'バイポーラ版（出力電流が大きい）'],
    ['Q1', 'NPNトランジスタ', 'BD139', '1', '1.5A。熱くなるなら小さな放熱板'],
    ['Q2', 'PNPトランジスタ', 'BD140', '1', '同上'],
    ['R1', '抵抗', '22kΩ', '1', '帰還'],
    ['R2', '抵抗', '47kΩ', '1', '入力'],
    ['R3', '抵抗', '22kΩ', '1', 'CVを下げてしきい値を調整'],
    ['C1', 'セラミック（C0G）', '150pF', '1', '発振（約170kHz）。温度で値が変わりにくいもの'],
    ['C2', '電解', '1µF 25V', '1', '入力の直流カット。＋をR2側に'],
    ['C3', 'セラミック', '10nF', '1', 'CV（5番ピン）の安定化'],
    ['C4', 'セラミック', '0.1µF', '1', '電源のパスコン'],
    ['C5', 'フィルム', '0.47µF', '1', 'LCフィルタ'],
    ['C6', '電解', '1000µF 16V', '1', 'スピーカーの直流カット'],
    ['C7', '電解', '470µF 25V', '1', '電源'],
    ['L1', 'インダクタ', '33µH 1A以上', '1', 'ドラム型やトロイダル'],
    ['D1, D2', 'ショットキーダイオード', 'SS14（1N5819でも可）', '2', 'L1の逆起電力を逃がす。帯の側（K）に注意'],
])}
</section>
''')

    # ================================================================ half
    page('half.html', 'ハーフブリッジ：MOSFETのNE555 D級アンプ',
         'NE555のPWMをゲートドライバIR2104とMOSFET 2個で増幅するハーフブリッジD級アンプ（12V・8Ωで約2W）の回路図、動作、部品表、注意。',
         f'''
<header class="pg">
<div class="tab">ハーフブリッジ</div>
<h1>ハーフブリッジ版（約2W）</h1>
<p class="lead">555で約100kHzのPWMを作り、ゲートドライバIR2104でMOSFET 2個を交互にオン・オフします。出力の中心が6Vになるので、スピーカーとの間に大容量のコンデンサ（C6）を入れて直流を止めます。</p>
<div class="kpis">
<div class="kpi"><span>出力（8Ω）</span><b>2.2W</b><i>理論値</i></div>
<div class="kpi"><span>出力（4Ω）</span><b>4.5W</b><i>理論値</i></div>
<div class="kpi"><span>部品数</span><b>約22個</b><i>スピーカーと電源を除く</i></div>
</div>
</header>
<section class="fig">
<h2>回路図</h2>
<figure><div class="paper scroll">{svg("half.svg", "ハーフブリッジ版の回路図。TLC555のPWMをIR2104に入れ、2個のMOSFETとLCフィルタ、直流カットのコンデンサを通してスピーカーを鳴らす")}</div>
<figcaption>MOSFETの中点からL1とC5のローパスフィルタで100kHzのキャリアを落とし、C6で直流を切ってスピーカーへ出す。線が交差していて黒丸がない所はつながっていない（C_BとHOの線など）。</figcaption></figure>
</section>
<section>
<h2>しくみ</h2>
<ol class="steps">
<li><b>PWM発振（U1）</b>：R1とC1で約220kHz（f ≈ 1 / (1.39 × R1 × C1)）、デューティ約50%の方形波。音声は5番ピン（CV）に入れて変調する。キャリアをLCフィルタの遮断周波数（約40kHz）より十分高くして、スピーカーに高周波が残らないようにする。</li>
<li><b>ゲート駆動（U2）</b>：IR2104が上下のMOSFETを交互にオンにする。内部に約0.5µsのデッドタイムがあり、上下の同時オンを防ぐ。上側のゲート電圧はD1とC_Bのブートストラップで作る。</li>
<li><b>復調</b>：L1・C5（遮断周波数 約40kHz）で平均電圧だけを取り出す。</li>
</ol>
<p class="hint">前段を<a href="hifi.html">高音質版</a>と同じ自励発振にして、MOSFETの中点から帰還をかけると、歪みをさらに下げられます。</p>
</section>
<section>
<h2>部品表</h2>
{parts([
    ['U1', 'タイマIC', 'TLC555（NE555でも可）', '1', ''],
    ['U2', 'ハーフブリッジドライバ', 'IR2104', '1', 'VCCは10〜20V'],
    ['Q1, Q2', 'Nch MOSFET', 'IRFZ44N', '2', '55V、17.5mΩ'],
    ['D1', '高速ダイオード', 'UF4007', '1', 'ブートストラップ。1N4007は不可'],
    ['R1', '抵抗', '6.8kΩ', '1', '発振周波数'],
    ['R2', '抵抗', '10kΩ', '1', '音声入力'],
    ['ゲート抵抗', '抵抗', '10Ω', '2', ''],
    ['C1', 'C0Gセラミック', '470pF', '1', '発振（約220kHz）'],
    ['C2', '電解', '1µF', '1', '入力の直流カット'],
    ['C3', 'セラミック', '0.1µF', '1', 'U1の電源'],
    ['C4', '電解', '100µF 25V', '1', 'U1の電源'],
    ['C_B, 1µF', 'セラミック', '1µF 25V', '2', 'ブートストラップとIR2104の電源'],
    ['C_bulk', '電解（低ESR）', '470µF 25V', '1', 'MOSFETのそば'],
    ['0.1µF', 'セラミック', '0.1µF', '1', 'MOSFETのそば'],
    ['L1', 'インダクタ', '33µH 3A以上', '1', ''],
    ['C5', 'フィルム', '0.47µF', '1', 'LCフィルタ'],
    ['C6', '電解', '2200µF 25V', '1', '直流カット'],
])}
</section>
<section>
<h2>注意</h2>
<ul class="warn">
<li><span class="mark">最初は電流制限</span>：安定化電源の電流制限を0.3A程度にして、無音で電流が増えないことを確かめてから上げる。</li>
<li><span class="mark">ポップ音</span>：電源オン時にC6の充電で「ボッ」と鳴る。気になる場合は遅延リレーを追加する。</li>
<li><span class="mark">配線</span>：C_bulk、MOSFET、GNDのループを小さく。ブレッドボードより基板向き。</li>
</ul>
</section>
''')

    # ================================================================ full
    page('full.html', 'フルブリッジ：MOSFETのNE555 D級アンプ',
         'NE555のPWMを2個のIR2104とMOSFET 4個で増幅するフルブリッジ（BTL）D級アンプ（12V・8Ωで約9W、4Ωで約18W）の回路図、動作、部品表、注意。',
         f'''
<header class="pg">
<div class="tab">フルブリッジ</div>
<h1>フルブリッジ（BTL）版（約9W）</h1>
<p class="lead">2組のハーフブリッジを正相と反転のPWMで逆向きに動かし、スピーカーの両端を交互に+12VとGNDに振ります。スピーカーにかかる電圧振幅が2倍になるので、出力はハーフブリッジの4倍です。</p>
<div class="kpis">
<div class="kpi"><span>出力（8Ω）</span><b>9W</b><i>理論値</i></div>
<div class="kpi"><span>出力（4Ω）</span><b>18W</b><i>理論値。フィルタは10µH＋1.5µFに</i></div>
<div class="kpi"><span>部品数</span><b>約34個</b><i>スピーカーと電源を除く</i></div>
</div>
</header>
<section class="fig">
<h2>回路図</h2>
<figure><div class="paper scroll">{svg("full.svg", "フルブリッジ版の回路図。TLC555のPWMを2個のIR2104に正相と反転で入れ、4個のMOSFETでスピーカーの両端を駆動する")}</div>
<figcaption>PWMをU2にそのまま入れ、Q5で反転したPWMをU3に入れる。OUT AとOUT Bは静止時どちらも6Vなので、直流カットのコンデンサは要らない。</figcaption></figure>
</section>
<section>
<h2>部品表</h2>
{parts([
    ['U1', 'タイマIC', 'TLC555（NE555でも可）', '1', ''],
    ['U2, U3', 'ハーフブリッジドライバ', 'IR2104', '2', 'VCCは10〜20V'],
    ['Q1〜Q4', 'Nch MOSFET', 'IRFZ44N', '4', '小さな放熱板を付ける'],
    ['Q5', 'NPNトランジスタ', '2SC1815（2N3904でも可）', '1', 'B側用のPWM反転'],
    ['D1, D2', '高速ダイオード', 'UF4007', '2', 'ブートストラップ'],
    ['R1, R2', '抵抗', '6.8kΩ、10kΩ', '各1', '発振と音声入力'],
    ['ゲート抵抗', '抵抗', '10Ω', '4', ''],
    ['Q5周り', '抵抗', '10kΩ、4.7kΩ', '各1', 'ベース抵抗とプルアップ'],
    ['C1〜C4', '', '470pF（C0G）、1µF、0.1µF、100µF', '各1', 'U1まわり'],
    ['C_B, 1µF', 'セラミック', '1µF 25V', '4', 'ブートストラップとIR2104の電源'],
    ['C_bulk', '電解（低ESR）', '470µF 25V', '1', 'MOSFETのそば'],
    ['L1, L2', 'インダクタ', '22µH 3A以上', '2', ''],
    ['C5, C7', 'フィルム', '0.68µF', '2', 'LCフィルタ'],
])}
</section>
<section>
<h2>注意</h2>
<ul class="warn">
<li><span class="mark">スピーカーをGNDにつながない</span>：両端がどちらも6Vを中心に振れる。片側をGNDにつなぐとMOSFETがショート状態になる。</li>
<li><span class="mark">24Vで使うとき</span>：MOSFETとC_bulkは24Vにつなげるが、IR2104と555は12V（7812で作る）。コンデンサの耐圧は35V以上。</li>
<li><span class="mark">最初は電流制限</span>：0.3A程度から始める。</li>
</ul>
</section>
''')
