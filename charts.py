"""Static SVG charts + summary from sim/results.json (light surface, print friendly).

Colours: dataviz default categorical slots 1-3 (blue, orange, aqua), fixed per circuit.
"""
import csv
import json
import math
import pathlib
from html import escape

here = pathlib.Path(__file__).parent
R = json.loads((here / 'sim' / 'results.json').read_text())
INK, MUTE, GRID = '#191919', '#666666', '#e3e3e3'
NAMES = {'hys': '高音質版（帰還付き）', 'art': '参考記事の回路', 'imp': '記事の改良版（帰還なし）'}
COL = {'hys': '#257de0', 'art': '#f47230', 'imp': '#00b894'}


def get(name):
    return [r for r in R if r['name'] == name][0]


def chart(series, xlog, ylog, xr, yr, xlab, ylab, xticks, yticks, fname, w=560, h=340, marker=True, aria='', labels=True):
    L, Rr, T, B = 62, 150 if labels else 20, 16, 46
    pw, ph = w - L - Rr, h - T - B

    def sx(x):
        if xlog:
            return L + (math.log10(x) - math.log10(xr[0])) / (math.log10(xr[1]) - math.log10(xr[0])) * pw
        return L + (x - xr[0]) / (xr[1] - xr[0]) * pw

    def sy(y):
        y = min(max(y, yr[0]), yr[1])
        if ylog:
            return T + ph - (math.log10(y) - math.log10(yr[0])) / (math.log10(yr[1]) - math.log10(yr[0])) * ph
        return T + ph - (y - yr[0]) / (yr[1] - yr[0]) * ph

    o = [f'<svg viewBox="0 0 {w} {h}" role="img" aria-label="{escape(aria)}" xmlns="http://www.w3.org/2000/svg" font-family="Noto Sans JP,Yu Gothic,sans-serif">',
         f'<rect width="{w}" height="{h}" fill="#fff"/>']
    for v, t in yticks:
        y = sy(v)
        o.append(f'<line x1="{L}" y1="{y:.1f}" x2="{L+pw}" y2="{y:.1f}" stroke="{GRID}" stroke-width="1"/>')
        o.append(f'<text x="{L-8}" y="{y+4:.1f}" font-size="12" text-anchor="end" fill="{MUTE}">{t}</text>')
    for v, t in xticks:
        x = sx(v)
        o.append(f'<line x1="{x:.1f}" y1="{T+ph}" x2="{x:.1f}" y2="{T+ph+4}" stroke="{MUTE}"/>')
        o.append(f'<text x="{x:.1f}" y="{T+ph+18}" font-size="12" text-anchor="middle" fill="{MUTE}">{t}</text>')
    o.append(f'<line x1="{L}" y1="{T+ph}" x2="{L+pw}" y2="{T+ph}" stroke="{MUTE}" stroke-width="1"/>')
    o.append(f'<text x="{L+pw/2}" y="{h-6}" font-size="12" text-anchor="middle" fill="{MUTE}">{escape(xlab)}</text>')
    o.append(f'<text x="14" y="{T+ph/2}" font-size="12" text-anchor="middle" fill="{MUTE}" transform="rotate(-90 14 {T+ph/2})">{escape(ylab)}</text>')
    ends = []
    for kind, pts, tip in series:
        c = COL[kind]
        path = ' '.join(f'{"M" if i == 0 else "L"}{sx(x):.1f},{sy(y):.1f}' for i, (x, y) in enumerate(pts))
        o.append(f'<path d="{path}" fill="none" stroke="{c}" stroke-width="2" stroke-linejoin="round"/>')
        if marker:
            for (x, y), t in zip(pts, tip):
                o.append(f'<circle cx="{sx(x):.1f}" cy="{sy(y):.1f}" r="4.5" fill="{c}" stroke="#fff" stroke-width="2"><title>{escape(t)}</title></circle>')
        ends.append([sy(pts[-1][1]), sx(pts[-1][0]), kind])
    if labels:
        ends.sort()
        for i in range(1, len(ends)):
            if ends[i][0] - ends[i - 1][0] < 16:
                ends[i][0] = ends[i - 1][0] + 16
        for y, x, kind in ends:
            o.append(f'<text x="{x+8:.1f}" y="{y+4:.1f}" font-size="12" fill="{INK}">{NAMES[kind]}</text>')
    o.append('</svg>')
    (here / fname).write_text('\n'.join(o), encoding='utf-8')


def amps(kind):
    return sorted([r for r in R if r['kind'] == kind and '_a' in r['name']], key=lambda r: r['amp_in'])


summary = {}
# ---------------------------------------------------------------- THD vs output power
series = []
for kind in ('hys', 'imp', 'art'):
    rs = [r for r in amps(kind) if r['thd_pct'] < 12]     # beyond ~10 % the stage is clipping / stalling
    pts = [(r['p_w'], max(r['thd_pct'], 0.01)) for r in rs]
    tips = [f"{NAMES[kind]}：入力{r['amp_in']:g}V → {r['p_w']:.3f}W、THD {r['thd_pct']:.2f}%" for r in rs]
    series.append((kind, pts, tips))
    ok = [r for r in amps(kind) if r['thd_pct'] < 10]
    summary[kind + '_p_max'] = max(r['p_w'] for r in ok)
    one = get(f'{kind}_a1.00')
    summary[kind + '_thd_1v'] = one['thd_pct']
    summary[kind + '_p_1v'] = one['p_w']
    summary[kind + '_ripple_1v'] = one.get('ripple_vrms')
summary['art_p_peak'] = max(r['p_w'] for r in amps('art'))
summary['hys_thd_3v'] = get('hys_a3.00')['thd_pct']
summary['hys_p_1pct'] = max(r['p_w'] for r in amps('hys') if r['thd_pct'] < 1)
chart(series, True, True, (1e-4, 1), (0.01, 100), '出力（W）', '歪み率 THD（%）',
      [(1e-4, '0.0001'), (1e-3, '0.001'), (1e-2, '0.01'), (0.1, '0.1'), (1, '1')],
      [(0.01, '0.01'), (0.1, '0.1'), (1, '1'), (10, '10'), (100, '100')],
      'chart_thd.svg', aria='出力と歪み率のグラフ。高音質版は同じ出力で参考記事の回路より歪み率が1桁以上低い')

# ---------------------------------------------------------------- frequency response (input 1 V, 0 dB at 1 kHz)
series = []
for kind in ('hys', 'art'):
    ref = get(f'{kind}_a1.00')
    rs = sorted([r for r in R if r['kind'] == kind and '_f' in r['name']] + [ref], key=lambda r: r['freq'])
    pts = [(r['freq'], 20 * math.log10(r['a1'] / ref['a1'])) for r in rs]
    tips = [f"{NAMES[kind]}：{r['freq']:g}Hz {y:+.1f}dB" for r, (_, y) in zip(rs, pts)]
    series.append((kind, pts, tips))
    summary[kind + '_f20k_db'] = [y for x, y in pts if x == 20000][0]
    summary[kind + '_f500_db'] = [y for x, y in pts if x == 500][0]
chart(series, True, False, (500, 20000), (-18, 12), '周波数（Hz）', '出力（dB、1kHz＝0）',
      [(500, '500'), (1000, '1k'), (2000, '2k'), (5000, '5k'), (10000, '10k'), (20000, '20k')],
      [(v, f'{v:+d}' if v else '0') for v in range(-18, 13, 6)],
      'chart_freq.svg', aria='周波数特性のグラフ。高音質版は500Hzから20kHzまでほぼ平ら、参考記事の回路は2〜5kHzに山があり低音と高音が下がる')

# ---------------------------------------------------------------- waveforms: small multiples, own scale each
for kind, name, fname, lab in (('hys', 'hys_a2.00', 'chart_wave_hys.svg', '入力2V'), ('art', 'art_a1.00', 'chart_wave_art.svg', '入力1V')):
    rows = [list(map(float, r)) for r in csv.reader(open(here / 'sim' / f'{name}_wave.csv'))]
    t0 = rows[0][0]
    pts = [((r[0] - t0) * 1000, r[1]) for r in rows]
    m = sum(v for _, v in pts) / len(pts)
    pts = [(t, v - m) for t, v in pts if t <= 3.0]
    step = max(1, len(pts) // 1500)
    pts = pts[::step]
    vmax = max(abs(v) for _, v in pts)
    vm = max(0.1, math.ceil(vmax * 5) / 5) if vmax < 1 else math.ceil(vmax * 2) / 2
    ticks = [(-vm, f'{-vm:g}'), (0, '0'), (vm, f'{vm:g}')]
    chart([(kind, pts, [])], False, False, (0, 3), (-vm * 1.05, vm * 1.05), '時間（ms）', '電圧（V）',
          [(x, f'{x:g}') for x in (0, 0.5, 1, 1.5, 2, 2.5, 3)], ticks, fname, w=560, h=220, marker=False, labels=False,
          aria=f'{NAMES[kind]}のスピーカー端の波形（1kHz、{lab}）')

# ---------------------------------------------------------------- data table
rows = ''
for kind in ('art', 'imp', 'hys'):
    for r in amps(kind):
        rows += f"<tr><td>{NAMES[kind]}</td><td class=\"n\">{r['amp_in']:g}</td><td class=\"n\">{r['p_w']:.3f}</td><td class=\"n\">{r['thd_pct']:.2f}</td><td class=\"n\">{r.get('ripple_vrms', 0):.2f}</td></tr>"
(here / 'sim_table.html').write_text(
    '<h3>計算結果の一覧（1kHz）</h3><div class="scroll"><table class="stack"><thead><tr><th>回路</th><th>入力（V）</th><th>出力（W）</th><th>THD（%）</th><th>キャリアの残り（Vrms）</th></tr></thead>'
    f'<tbody>{rows}</tbody></table></div>', encoding='utf-8')
(here / 'sim' / 'summary.json').write_text(json.dumps(summary, ensure_ascii=False, indent=1), encoding='utf-8')
print(json.dumps(summary, ensure_ascii=False, indent=1))
