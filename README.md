# NE555 D級アンプ回路図

NE555（TLC555）でPWMを作り、MOSFETでスピーカーを駆動するD級アンプの回路図集です。

- フルブリッジ（BTL）版：IR2104 ×2 + IRFZ44N ×4、12V・8Ωで約9W（理論値）
- ハーフブリッジ版：IR2104 + IRFZ44N ×2、12V・8Ωで約2W（理論値）
- 参考記事の回路：NE555 + BC547B/BC557B、約0.1W

ページ: https://yomei-o.github.io/ne555-class-d-amp/

参考: pooq.biz「NE555でd級アンプを作る ‒ 設計・シミュレーション」（2024年1月12日）

部品値は設計式から決めたもので、実機での確認はまだです。

## 作り直し方

```sh
pip install schemdraw matplotlib
python draw.py .    # half / full / article の .svg と .png を出力
python build.py     # page.html に SVG を埋め込んで index.html を生成
```
