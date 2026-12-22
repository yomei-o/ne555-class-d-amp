# 記事の回路の基板（80×50mm・両面2層・リード部品のみ）

| ファイル | 内容 |
|---|---|
| `reference_seeed_gerber.zip` | Seeed Fusion にそのまま上げる製造データ（ガーバー7層＋ドリル） |
| `reference_wiring.png` | 配線図（部品面から見た図。赤＝表、青＝裏、GNDは両面のベタ） |
| `reference_asm.png` | 部品配置図（記号と値） |
| `reference_preview.png` | 表と裏の銅箔（ベタ込み） |
| `reference_bom.csv` | 部品表 |
| `reference.kicad_pcb` | KiCad 10 の基板データ |
| `fab/` | zip の中身と穴の位置図（drl_map.pdf） |

- 四隅にM3スペーサー用の穴（φ3.2mm、角から3.5mm）。
- 電源はDCジャック12V（センタープラス）。基板上で±6Vに分けるので、**DCジャックの−はGNDではなく−6V**。入力ジャックとスピーカー端子の−側が中点（GND）。
- 記事の回路に対して、入力の直流カット C6（1µF、＋が555側）を追加。C5は無極性の電解コンデンサ。
- 配線はFreeroutingの自動配線、DRCで未配線0（警告はシルクが基板端にかかるものだけ）。

Seeed Fusion の注文時の設定の目安：層数2、80×50mm、板厚1.6mm、銅箔1oz、最小穴0.4mm、最小線幅/間隔 0.3mm/0.25mm 以上。
