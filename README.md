# NE555 D級アンプ回路集

NE555でPWMを作るD級アンプ4種類の回路図、ブレッドボード配置図、部品表、シミュレーション結果です。

ページ: https://yomei-o.github.io/ne555-class-d-amp/

| 回路 | 構成 | 出力の目安（12V） | 技術ページ | ずんだもんと学ぶ解説 |
|---|---|---|---|---|
| リファレンス | 参考記事の回路（NE555 + BC547B/BC557B） | 約0.1W（22Ω） | [reference](https://yomei-o.github.io/ne555-class-d-amp/reference.html) | [PWMと555の一人二役](https://yomei-o.github.io/ne555-class-d-amp/zunda_reference.html) |
| 高音質 | NE555を自励発振させて帰還をかける（BD139/BD140） | 約0.3W（8Ω、歪み率0.37%） | [hifi](https://yomei-o.github.io/ne555-class-d-amp/hifi.html) | [帰還と自励発振](https://yomei-o.github.io/ne555-class-d-amp/zunda_hifi.html) |
| ハーフブリッジ | IR2104 + IRFZ44N ×2 | 約2W（8Ω、理論値） | [half](https://yomei-o.github.io/ne555-class-d-amp/half.html) | [ブートストラップとデッドタイム](https://yomei-o.github.io/ne555-class-d-amp/zunda_half.html) |
| フルブリッジ | IR2104 ×2 + IRFZ44N ×4 | 約9W（8Ω、理論値） | [full](https://yomei-o.github.io/ne555-class-d-amp/full.html) | [BTLで4倍になる理由](https://yomei-o.github.io/ne555-class-d-amp/zunda_full.html) |

解説ページは、ずんだもんと四国めたんの会話で回路のしくみを説明し、触って動かせる模型（PWM、自励発振、デッドタイム、BTLの出力計算）が付いています。

リファレンス回路は、横30列のブレッドボードの上半分に収める配置図もあります: [reference_30](https://yomei-o.github.io/ne555-class-d-amp/reference_30.html)（`bb30.py` が接続チェックをして生成）。高音質版は [hifi_30](https://yomei-o.github.io/ne555-class-d-amp/hifi_30.html)（`bb30_hifi.py`）

参考: pooq.biz「NE555でd級アンプを作る ‒ 設計・シミュレーション」（2024年1月12日）

部品値は設計式とシミュレーションで決めたもので、実機での確認はまだです。

## 作り直し方

```sh
pip install schemdraw matplotlib numpy
python draw.py .          # 回路図 half / full / article / hifi の .svg と .png
python breadboard.py .    # ブレッドボード配置図（回路図との接続チェック付き）
python sim/run_sim.py <ngspice_con.exe> sim/out   # ngspice で比較シミュレーション
cp sim/out/results.json sim/out/*_wave.csv sim/
python charts.py          # グラフと sim/summary.json
python build.py           # docs/*.html（技術ページ＋ずんだもん解説 zunda_*.html）を生成。GitHub Pages は docs/ を配信
```

## 基板（KiCad 10、80×50mm・両面2層・リード部品のみ）

基板ごとのフォルダに、Seeed Fusion 用のガーバーzip、配線図、部品配置図、部品表、KiCadデータがあります。

| 基板 | フォルダ |
|---|---|
| 記事の回路 | [pcb/reference](pcb/reference) |
| 高音質版 | [pcb/hifi](pcb/hifi) |
| ハーフブリッジ | [pcb/half](pcb/half) |
| フルブリッジ | [pcb/full](pcb/full) |

作り方：`pcb/boards.py` に部品の位置と結線、`pcb/mkpcb.py` が KiCad の Python で基板を組み立て、Freerouting で配線してGNDベタを敷きます（`run.bat`、`fab.bat`）。図は `render.py`・`wiring.py`。
