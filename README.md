# NE555 D級アンプ回路集

NE555でPWMを作るD級アンプ4種類の回路図、ブレッドボード配置図、部品表、シミュレーション結果です。

ページ: https://yomei-o.github.io/ne555-class-d-amp/

| ページ | 回路 | 出力の目安（12V） |
|---|---|---|
| [リファレンス](https://yomei-o.github.io/ne555-class-d-amp/reference.html) | 参考記事の回路（NE555 + BC547B/BC557B） | 約0.1W（22Ω） |
| [高音質](https://yomei-o.github.io/ne555-class-d-amp/hifi.html) | NE555を自励発振させて帰還をかける（BD139/BD140） | 約1W（8Ω） |
| [ハーフブリッジ](https://yomei-o.github.io/ne555-class-d-amp/half.html) | IR2104 + IRFZ44N ×2 | 約2W（8Ω、理論値） |
| [フルブリッジ](https://yomei-o.github.io/ne555-class-d-amp/full.html) | IR2104 ×2 + IRFZ44N ×4 | 約9W（8Ω、理論値） |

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
python build.py           # docs/*.html を生成（GitHub Pages は docs/ を配信）
```
