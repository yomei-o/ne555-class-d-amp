"""Breadboard layout drawings with a connectivity check against the schematic.

usage: python breadboard.py OUTDIR  -> bb_article.svg, bb_proposal.svg (+ .json placement lists)

Board model: 63 columns, rows a-e (upper strip) and f-j (lower strip) per column,
four rails: TP/TN on top, BP/BN at the bottom, each continuous along the board.
"""
import json
import math
import sys
from html import escape

OUT = sys.argv[1] if len(sys.argv) > 1 else '.'
COLS = 63
P = 14            # hole pitch in px
X0, Y0 = 60, 70   # position of column 1, top rail row 1
ROWS = 'abcdefghij'


def hole_xy(h):
    """h = (col, row) with row in 'a'..'j' or 'TP','TN','BP','BN'."""
    c, r = h
    x = X0 + (c - 1) * P
    if r == 'TP':
        y = Y0
    elif r == 'TN':
        y = Y0 + P
    elif r in ROWS[:5]:
        y = Y0 + P * (3.2 + ROWS.index(r))
    elif r in ROWS[5:]:
        y = Y0 + P * (3.2 + 5 + 1.4 + ROWS.index(r) - 5)
    elif r == 'BP':
        y = Y0 + P * (3.2 + 10 + 1.4 + 1.2)
    elif r == 'BN':
        y = Y0 + P * (3.2 + 10 + 1.4 + 2.2)
    else:
        raise ValueError(r)
    return x, y


def strip_of(h):
    c, r = h
    if r in ('TP', 'TN', 'BP', 'BN'):
        return ('rail', r)
    return ('col', c, 'U' if r in 'abcde' else 'L')


class UF:
    def __init__(self):
        self.p = {}

    def f(self, x):
        self.p.setdefault(x, x)
        while self.p[x] != x:
            self.p[x] = self.p[self.p[x]]
            x = self.p[x]
        return x

    def u(self, a, b):
        self.p[self.f(a)] = self.f(b)


# ---------------------------------------------------------------- layout model
class Layout:
    def __init__(self, title, rails):
        self.title = title
        self.rails = rails          # {'TP': '+12V', ...}
        self.parts = []             # dicts
        self.jumpers = []           # (h1, h2, net, color)
        self.offboard = []          # (label, [(hole, net, text)], side)

    def part(self, kind, ref, value, pins, **kw):
        """pins: list of (pin_name, hole, net)."""
        self.parts.append(dict(kind=kind, ref=ref, value=value, pins=pins, **kw))

    def jump(self, h1, h2, net, color=None):
        self.jumpers.append((h1, h2, net, color))

    def off(self, label, wires, x, y):
        self.offboard.append((label, wires, x, y))

    # -- check: every pin/jumper/wire lands on the net it claims, nets don't merge
    def check(self):
        uf = UF()
        used = {}
        claims = []

        def land(h, who):
            if h in used:
                raise SystemExit(f'{self.title}: hole {h} used twice ({used[h]} and {who})')
            c, r = h
            if not (1 <= c <= COLS):
                raise SystemExit(f'{self.title}: bad column {h} ({who})')
            used[h] = who

        for p in self.parts:
            for name, h, net in p['pins']:
                land(h, f"{p['ref']}.{name}")
                claims.append((strip_of(h), net, f"{p['ref']}.{name}"))
        for h1, h2, net, _ in self.jumpers:
            land(h1, 'jumper'); land(h2, 'jumper')
            uf.u(strip_of(h1), strip_of(h2))
            claims.append((strip_of(h1), net, 'jumper'))
        for label, wires, *_ in self.offboard:
            for h, net, _t in wires:
                land(h, label)
                claims.append((strip_of(h), net, label))
        for r, (net, _l) in self.rails.items():
            claims.append((('rail', r), net, 'rail ' + r))
        net_of_root = {}
        for s, net, who in claims:
            root = uf.f(s)
            if root in net_of_root and net_of_root[root] != net:
                raise SystemExit(f'{self.title}: net clash at {s}: {net_of_root[root]} vs {net} ({who})')
            net_of_root[root] = net
        # each net must be a single connected group
        roots = {}
        for root, net in net_of_root.items():
            roots.setdefault(net, set()).add(root)
        for net, rs in roots.items():
            if len(rs) > 1 and net != 'NC':
                raise SystemExit(f'{self.title}: net {net} is split over {len(rs)} groups')
        return roots

    def placement_table(self):
        rows = []

        def nm(h):
            c, r = h
            names = {'TP': '上レール＋', 'TN': '上レール－', 'BP': '下レール＋', 'BN': '下レール－'}
            return names.get(r, f'{r}{c}')

        for p in self.parts:
            rows.append([p['ref'], p['value'], '、'.join(f"{n}:{nm(h)}" for n, h, _ in p['pins'])])
        return rows


# ---------------------------------------------------------------- drawing
NET_COLORS = {}


def jumper_color(net):
    base = {'VCC': '#d62828', 'VP': '#d62828', 'GND': '#222222', 'VN': '#1d4ed8'}
    if net in base:
        return base[net]
    pal = ['#e07b00', '#16a34a', '#a21caf', '#0e7490', '#ca8a04', '#be123c', '#4d7c0f']
    if net not in NET_COLORS:
        NET_COLORS[net] = pal[len(NET_COLORS) % len(pal)]
    return NET_COLORS[net]


RES_COL = {0: '#000', 1: '#7a4a1e', 2: '#d62828', 3: '#f97316', 4: '#facc15', 5: '#16a34a',
           6: '#2563eb', 7: '#7c3aed', 8: '#9ca3af', 9: '#fff'}


def res_bands(ohms):
    e = 0
    v = ohms
    while v >= 100:
        v /= 10; e += 1
    while v < 10:
        v *= 10; e -= 1
    d = int(round(v))
    if d == 100:
        d, e = 10, e + 1
    return [RES_COL[d // 10], RES_COL[d % 10], RES_COL.get(e, '#c9a227'), '#c9a227']


def svg_layout(L):
    W = X0 * 2 + (COLS - 1) * P + 70
    _, ybn = hole_xy((1, 'BN'))
    H = ybn + 120
    o = []
    add = o.append
    add(f'<svg class="bb" viewBox="0 0 {W:.0f} {H:.0f}" role="img" aria-label="{escape(L.title)}" xmlns="http://www.w3.org/2000/svg" font-family="Yu Gothic,Noto Sans JP,sans-serif">')
    add(f'<rect x="0" y="0" width="{W:.0f}" height="{H:.0f}" fill="#ffffff"/>')
    bx0, by0 = X0 - 26, Y0 - 22
    bx1, by1 = X0 + (COLS - 1) * P + 26, ybn + 22
    add(f'<rect x="{bx0}" y="{by0}" width="{bx1-bx0}" height="{by1-by0}" rx="8" fill="#f4f1ea" stroke="#c8c2b4"/>')
    # rails
    for r in ('TP', 'TN', 'BP', 'BN'):
        _, y = hole_xy((1, r))
        col = '#d62828' if r.endswith('P') else '#1d4ed8'
        off = -7 if r in ('TP', 'BP') else 7
        add(f'<line x1="{bx0+12}" y1="{y+off}" x2="{bx1-12}" y2="{y+off}" stroke="{col}" stroke-width="1.5"/>')
        add(f'<text x="{bx0+4}" y="{y+4}" font-size="11" fill="{col}" font-weight="700">{"+" if r.endswith("P") else "−"}</text>')
        add(f'<text x="{bx1+4}" y="{y+4}" font-size="10" fill="{col}">{escape(L.rails[r][1])}</text>')
    # centre gap
    _, ye = hole_xy((1, 'e')); _, yf = hole_xy((1, 'f'))
    add(f'<rect x="{bx0+8}" y="{ye+5}" width="{bx1-bx0-16}" height="{yf-ye-10}" fill="#e6e1d6"/>')
    # holes
    for c in range(1, COLS + 1):
        for r in list(ROWS) + ['TP', 'TN', 'BP', 'BN']:
            x, y = hole_xy((c, r))
            add(f'<rect x="{x-2.3:.1f}" y="{y-2.3:.1f}" width="4.6" height="4.6" rx="0.8" fill="#5b5548"/>')
    for c in range(1, COLS + 1):
        if c == 1 or c % 5 == 0:
            x, _ = hole_xy((c, 'a'))
            add(f'<text x="{x}" y="{hole_xy((c,"a"))[1]-8}" font-size="8" text-anchor="middle" fill="#7a7466">{c}</text>')
            add(f'<text x="{x}" y="{hole_xy((c,"j"))[1]+13}" font-size="8" text-anchor="middle" fill="#7a7466">{c}</text>')
    for r in ROWS:
        x, y = hole_xy((1, r))
        add(f'<text x="{x-12}" y="{y+3}" font-size="8" text-anchor="middle" fill="#7a7466">{r}</text>')

    def lead(h1, xy2, col='#8a8a8a', w=1.6):
        x1, y1 = hole_xy(h1)
        add(f'<line x1="{x1}" y1="{y1}" x2="{xy2[0]:.1f}" y2="{xy2[1]:.1f}" stroke="{col}" stroke-width="{w}" stroke-linecap="round"/>')

    def label(x, y, text, size=10, anchor='middle', col='#111'):
        add(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" text-anchor="{anchor}" fill="{col}" '
            f'paint-order="stroke" stroke="#fff" stroke-width="3" stroke-linejoin="round">{escape(text)}</text>')

    # jumpers (under parts)
    for h1, h2, net, color in L.jumpers:
        x1, y1 = hole_xy(h1); x2, y2 = hole_xy(h2)
        col = color or jumper_color(net)
        dist = math.hypot(x2 - x1, y2 - y1)
        if dist < P * 3:
            add(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{col}" stroke-width="3.2" stroke-linecap="round"/>')
        else:
            mx, my = (x1 + x2) / 2, (y1 + y2) / 2
            nx, ny = -(y2 - y1) / dist, (x2 - x1) / dist
            bow = min(18, dist * 0.12)
            add(f'<path d="M{x1},{y1} Q{mx+nx*bow:.1f},{my+ny*bow:.1f} {x2},{y2}" fill="none" stroke="{col}" stroke-width="3.2" stroke-linecap="round"/>')
        for x, y in ((x1, y1), (x2, y2)):
            add(f'<circle cx="{x}" cy="{y}" r="2.4" fill="{col}" stroke="#fff" stroke-width="0.8"/>')

    # parts
    for p in L.parts:
        k = p['kind']
        pins = p['pins']
        pts = [hole_xy(h) for _, h, _ in pins]
        cx = sum(x for x, _ in pts) / len(pts)
        cy = sum(y for _, y in pts) / len(pts)
        lab = f"{p['ref']} {p['value']}"
        if k == 'ic':
            xs = [x for x, _ in pts]; ys = [y for _, y in pts]
            x0, x1 = min(xs) - 6, max(xs) + 6
            y0, y1 = min(ys) + 1, max(ys) - 1
            add(f'<rect x="{x0}" y="{y0}" width="{x1-x0}" height="{y1-y0}" rx="2" fill="#1f1f1f"/>')
            add(f'<path d="M{x0},{(y0+y1)/2-4} a4,4 0 0 1 0,8" fill="#444"/>')
            add(f'<text x="{(x0+x1)/2}" y="{(y0+y1)/2+3.5}" font-size="9" text-anchor="middle" fill="#fff">{escape(p["ref"] + " " + p["value"])}</text>')
            for (n, h, _), (x, y) in zip(pins, pts):
                add(f'<rect x="{x-2.5}" y="{y-2.5}" width="5" height="5" fill="#c0c0c0"/>')
                dy = -9 if h[1] == 'e' else 15
                label(x, y + dy, n, 8, col='#444')
        elif k == 'res':
            (x1, y1), (x2, y2) = pts
            mx, my = (x1 + x2) / 2, (y1 + y2) / 2
            ang = math.degrees(math.atan2(y2 - y1, x2 - x1))
            lead(pins[0][1], (mx, my)); lead(pins[1][1], (mx, my))
            add(f'<g transform="translate({mx:.1f},{my:.1f}) rotate({ang:.1f})">')
            add('<rect x="-12" y="-4.2" width="24" height="8.4" rx="3.5" fill="#e8d3a6" stroke="#9c8357" stroke-width="0.6"/>')
            for i, bc in enumerate(res_bands(p['ohms'])):
                bxp = -8 + i * 4.2 + (2 if i == 3 else 0)
                add(f'<rect x="{bxp:.1f}" y="-4.2" width="2.2" height="8.4" fill="{bc}"/>')
            add('</g>')
            off = p.get('lab', (0, -10))
            label(mx + off[0], my + off[1], lab, 9.5)
        elif k in ('cer', 'film', 'elec', 'ind'):
            (x1, y1), (x2, y2) = pts[:2]
            bxy = p.get('body', ((x1 + x2) / 2, (y1 + y2) / 2))
            if isinstance(bxy[0], str):
                bxy = hole_xy(bxy)
            bxy = (bxy[0] + p.get('shift', (0, 0))[0], bxy[1] + p.get('shift', (0, 0))[1])
            lead(pins[0][1], bxy); lead(pins[1][1], bxy)
            bx, byy = bxy
            if k == 'cer':
                add(f'<ellipse cx="{bx}" cy="{byy}" rx="6.5" ry="5" fill="#e98a15" stroke="#9a5a0c" stroke-width="0.6"/>')
            elif k == 'film':
                add(f'<rect x="{bx-9}" y="{byy-6}" width="18" height="12" rx="2" fill="#c0392b" stroke="#7d241a" stroke-width="0.6"/>')
            elif k == 'ind':
                add(f'<circle cx="{bx}" cy="{byy}" r="10" fill="#3f3f3f"/><circle cx="{bx}" cy="{byy}" r="4.2" fill="#f4f1ea"/>')
                for a in range(0, 360, 30):
                    xa = bx + 7.2 * math.cos(math.radians(a)); ya = byy + 7.2 * math.sin(math.radians(a))
                    add(f'<circle cx="{xa:.1f}" cy="{ya:.1f}" r="1.6" fill="#b87333"/>')
            else:
                r = p.get('r', 9)
                add(f'<circle cx="{bx}" cy="{byy}" r="{r}" fill="#1e3a8a" stroke="#0f1f4d" stroke-width="0.8"/>')
                # minus stripe toward the '-' pin
                mxp, myp = hole_xy([h for n, h, _ in pins if n == '-'][0])
                a = math.atan2(myp - byy, mxp - bx)
                add(f'<path d="M{bx + r*math.cos(a-0.9):.1f},{byy + r*math.sin(a-0.9):.1f} A{r},{r} 0 0 1 {bx + r*math.cos(a+0.9):.1f},{byy + r*math.sin(a+0.9):.1f} Z" fill="#cbd5e1"/>')
                add(f'<text x="{bx + (r-3.5)*math.cos(a):.1f}" y="{byy + (r-3.5)*math.sin(a) + 3:.1f}" font-size="8" text-anchor="middle" fill="#0f1f4d" font-weight="700">−</text>')
                ppx, ppy = hole_xy([h for n, h, _ in pins if n == '+'][0])
                label(ppx + 6, ppy - 4, '+', 10, col='#b91c1c')
            off = p.get('lab', (0, -14))
            label(bxy[0] + off[0], bxy[1] + off[1], lab, 9.5)
        elif k == 'diode':
            (x1, y1), (x2, y2) = pts
            mx, my = (x1 + x2) / 2, (y1 + y2) / 2
            ang = math.degrees(math.atan2(y2 - y1, x2 - x1))   # pin order: A then K
            lead(pins[0][1], (mx, my)); lead(pins[1][1], (mx, my))
            add(f'<g transform="translate({mx:.1f},{my:.1f}) rotate({ang:.1f})">')
            add('<rect x="-9" y="-4" width="18" height="8" rx="1.5" fill="#1f1f1f"/>')
            add('<rect x="4.5" y="-4" width="2.6" height="8" fill="#d4d4d4"/>')
            add('</g>')
            off = p.get('lab', (12, 0))
            label(mx + off[0], my + off[1], lab, 9.5, anchor='start')
        elif k in ('to92', 'to126'):
            xs = [x for x, _ in pts]
            y = pts[0][1]
            x0, x1 = min(xs) - 5, max(xs) + 5
            up = p.get('face', 'down') == 'down'   # body drawn above the holes
            if k == 'to92':
                yb = y - 10 if up else y + 10
                add(f'<path d="M{x0},{yb} L{x1},{yb} A{(x1-x0)/2},{(x1-x0)/2*0.55} 0 0 {0 if up else 1} {x0},{yb} Z" fill="#1f1f1f"/>')
            else:
                yb = y - 16 if up else y + 4
                add(f'<rect x="{x0}" y="{yb}" width="{x1-x0}" height="12" rx="1.5" fill="#262626"/>')
                add(f'<circle cx="{(x0+x1)/2}" cy="{yb+6}" r="2.6" fill="#777"/>')
            for (n, h, _), (x, yy) in zip(pins, pts):
                add(f'<line x1="{x}" y1="{yy}" x2="{x}" y2="{yb}" stroke="#9a9a9a" stroke-width="1.4"/>')
                label(x, (yy + 12) if up else (yy - 7), n, 8, col='#444')
            hb = 12 if k == 'to126' else 10
            label(x1 + 5, yb + (hb / 2 if not up or k == 'to126' else -hb / 2) + 4, lab, 9.5, anchor='start')

    # off-board items
    for lab, wires, ox, oy in L.offboard:
        add(f'<rect x="{ox-46}" y="{oy-14}" width="92" height="28" rx="5" fill="#fff" stroke="#555"/>')
        label(ox, oy + 4, lab, 10)
        for i, (h, net, t) in enumerate(wires):
            hx, hy = hole_xy(h)
            sx = ox - 30 + i * (60 / max(1, len(wires) - 1)) if len(wires) > 1 else ox
            sy = oy - 14 if hy < oy else oy + 14
            col = jumper_color(net)
            add(f'<path d="M{sx:.1f},{sy} C{sx:.1f},{(sy+hy)/2:.1f} {hx},{(sy+hy)/2:.1f} {hx},{hy}" fill="none" stroke="{col}" stroke-width="2.6" stroke-linecap="round"/>')
            add(f'<circle cx="{hx}" cy="{hy}" r="2.4" fill="{col}" stroke="#fff" stroke-width="0.8"/>')
            label(sx, sy + (-5 if sy < oy else 13) if False else sy + (12 if sy > oy else -4), t, 8.5, col='#333')
    add('</svg>')
    return '\n'.join(o)


# ---------------------------------------------------------------- the two layouts
def ic555(L, c0, nets, value='NE555'):
    """DIP-8, pin 1 at (c0,'f'); nets maps pin number -> net."""
    pins = []
    names = {1: 'GND', 2: 'TRIG', 3: 'OUT', 4: 'RST', 5: 'CV', 6: 'THR', 7: 'DIS', 8: 'VCC'}
    for i in range(4):
        pins.append((f'{i+1}', (c0 + i, 'f'), nets[i + 1]))
    for i in range(4):
        pins.append((f'{8-i}', (c0 + i, 'e'), nets[8 - i]))
    L.part('ic', 'U1', value, pins)


def article_layout():
    L = Layout('参考記事の回路のブレッドボード配置図', {'TP': ('VP', '+6V'), 'TN': ('GND', 'GND（中点）'), 'BP': ('GND', 'GND（中点）'), 'BN': ('VN', '−6V')})
    VP, G, VN = 'VP', 'GND', 'VN'
    # supply split: R1/C1 across top rails, R2/C2 across bottom rails
    L.part('res', 'R1', '2kΩ', [('1', (4, 'TP'), VP), ('2', (8, 'TN'), G)], ohms=2000, lab=(0, -12))
    L.part('elec', 'C1', '1000µF', [('+', (11, 'TP'), VP), ('-', (13, 'TN'), G)], body=(12 * P + X0 - P, Y0 - 16), r=10, lab=(22, -2))
    L.part('res', 'R2', '2kΩ', [('1', (4, 'BP'), G), ('2', (8, 'BN'), VN)], ohms=2000, lab=(0, 18))
    L.part('elec', 'C2', '1000µF', [('+', (11, 'BP'), G), ('-', (13, 'BN'), VN)], body=(12 * P + X0 - P, hole_xy((1, 'BN'))[1] + 16), r=10, lab=(24, 4))
    L.jump((2, 'TN'), (2, 'BP'), G)
    ic555(L, 24, {1: VN, 2: 'TRIG', 3: 'OUT', 4: VP, 5: 'CV', 6: VP, 7: 'DIS', 8: VP})
    L.jump((24, 'a'), (24, 'TP'), VP)            # pin 8
    L.jump((26, 'a'), (26, 'TP'), VP)            # pin 6 THR tied to +6 V
    L.jump((22, 'e'), (22, 'f'), VP)             # VP hub column 22 (both halves)
    L.jump((22, 'a'), (22, 'TP'), VP)
    L.jump((27, 'g'), (22, 'g'), VP)             # pin 4 RST
    L.jump((24, 'j'), (24, 'BN'), VN)            # pin 1
    # timing: +6V -R4- DIS -R3- TRIG -C3- -6V
    L.part('res', 'R4', '20kΩ', [('1', (25, 'TP'), VP), ('2', (25, 'a'), 'DIS')], ohms=20000, lab=(-30, 2))
    L.jump((20, 'e'), (20, 'f'), 'TRIG')
    L.part('res', 'R3', '20kΩ', [('1', (25, 'c'), 'DIS'), ('2', (20, 'c'), 'TRIG')], ohms=20000, lab=(0, -9))
    L.jump((25, 'h'), (20, 'h'), 'TRIG')
    L.part('cer', 'C3', '22nF', [('1', (20, 'j'), 'TRIG'), ('2', (19, 'BN'), VN)], lab=(-20, 4))
    # output
    L.part('res', 'R5', '10kΩ', [('1', (26, 'j'), 'OUT'), ('2', (30, 'BN'), VN)], ohms=10000, lab=(14, 14))
    L.part('to92', 'Q1', 'BC547B', [('C', (31, 'c'), VP), ('B', (32, 'c'), 'OUT'), ('E', (33, 'c'), 'E')], face='up')
    L.part('to92', 'Q2', 'BC557B', [('C', (31, 'h'), VN), ('B', (32, 'h'), 'OUT'), ('E', (33, 'h'), 'E')], face='down')
    L.jump((31, 'a'), (31, 'TP'), VP)
    L.jump((31, 'j'), (31, 'BN'), VN)
    L.jump((32, 'e'), (32, 'f'), 'OUT')
    L.jump((33, 'e'), (33, 'f'), 'E')
    L.jump((26, 'i'), (32, 'i'), 'OUT')
    L.part('res', 'R6', '20Ω', [('1', (33, 'i'), 'E'), ('2', (38, 'i'), 'F')], ohms=20, lab=(0, -9))
    L.part('film', 'C5', '4.7µF', [('1', (38, 'j'), 'F'), ('2', (40, 'BP'), G)], lab=(20, 4), body=(hole_xy((39, 'j'))[0], hole_xy((39, 'j'))[1] + 14))
    L.part('elec', 'C4', '220µF', [('+', (38, 'g'), 'F'), ('-', (42, 'g'), 'SPK')], r=8, body=(hole_xy((40, 'g'))[0], hole_xy((40, 'g'))[1] - 22), lab=(0, -13))
    L.off('入力（信号）', [((27, 'b'), 'CV', 'CV(5番)'), ((28, 'TN'), G, 'GND')], hole_xy((27, 'a'))[0] + 150, Y0 - 52)
    L.off('スピーカー 22Ω', [((42, 'j'), 'SPK', '＋'), ((46, 'BP'), G, '－')], hole_xy((44, 'j'))[0] + 40, hole_xy((1, 'BN'))[1] + 70)
    L.off('電源 12V', [((58, 'TP'), VP, '＋'), ((58, 'BN'), VN, '－')], hole_xy((58, 'a'))[0] - 20, hole_xy((1, 'BN'))[1] + 70)
    return L


def proposal_layout():
    L = Layout('自励発振（帰還付き）版のブレッドボード配置図', {'TP': ('VCC', '+12V'), 'TN': ('GND', 'GND'), 'BP': ('VCC', '+12V'), 'BN': ('GND', 'GND')})
    V, G = 'VCC', 'GND'
    L.jump((2, 'TP'), (2, 'BP'), V)
    L.jump((3, 'TN'), (3, 'BN'), G)
    # input: off-board volume -> Cin -> Rin -> X
    L.part('elec', 'C2', '1µF', [('-', (6, 'c'), 'IN'), ('+', (10, 'c'), 'A')], r=6.5, body=(hole_xy((8, 'c'))[0], hole_xy((8, 'c'))[1] - 20), lab=(0, -11))
    L.part('res', 'R2', '47kΩ', [('1', (10, 'd'), 'A'), ('2', (14, 'd'), 'X')], ohms=47000, lab=(0, 14))
    L.jump((14, 'e'), (14, 'f'), 'X')
    L.part('cer', 'C1', '150pF', [('1', (14, 'j'), 'X'), ('2', (13, 'BN'), G)], lab=(-20, 4))
    L.part('res', 'R1', '22kΩ', [('1', (14, 'h'), 'X'), ('2', (18, 'h'), 'E')], ohms=22000, lab=(0, 14))
    ic555(L, 24, {1: G, 2: 'X', 3: 'OUT', 4: V, 5: 'CV', 6: 'X', 7: 'NC', 8: V})
    L.jump((24, 'b'), (24, 'TP'), V)
    L.jump((25, 'g'), (14, 'g'), 'X')            # pin 2
    L.jump((26, 'a'), (14, 'b'), 'X')            # pin 6
    L.part('cer', 'C3', '10nF', [('1', (27, 'b'), 'CV'), ('2', (28, 'TN'), G)], lab=(-24, -2))
    L.part('res', 'R3', '22kΩ', [('1', (27, 'c'), 'CV'), ('2', (30, 'TN'), G)], ohms=22000, lab=(30, 4))
    L.part('cer', 'C4', '0.1µF', [('1', (22, 'TP'), V), ('2', (22, 'TN'), G)], body=(hole_xy((21, 'TN'))[0] - 2, Y0 + P / 2), lab=(-22, 0))
    L.jump((24, 'j'), (24, 'BN'), G)             # pin 1
    L.jump((27, 'j'), (27, 'BP'), V)             # pin 4
    # push-pull: BD139 upper (E C B), BD140 lower (E C B)
    L.part('to126', 'Q1', 'BD139', [('E', (31, 'c'), 'E'), ('C', (32, 'c'), V), ('B', (33, 'c'), 'OUT')], face='up')
    L.part('to126', 'Q2', 'BD140', [('E', (31, 'h'), 'E'), ('C', (32, 'h'), G), ('B', (33, 'h'), 'OUT')], face='down')
    L.jump((32, 'a'), (32, 'TP'), V)
    L.jump((32, 'j'), (32, 'BN'), G)
    L.jump((31, 'e'), (31, 'f'), 'E')
    L.jump((31, 'a'), (39, 'a'), 'E')
    L.part('diode', 'D1', 'SS14', [('A', (39, 'b'), 'E'), ('K', (42, 'TP'), V)], lab=(10, -2))
    L.part('diode', 'D2', 'SS14', [('A', (44, 'TN'), G), ('K', (39, 'd'), 'E')], lab=(10, 10))
    L.jump((33, 'e'), (33, 'f'), 'OUT')
    L.jump((26, 'i'), (33, 'i'), 'OUT')          # pin 3 -> bases
    L.jump((18, 'i'), (31, 'i'), 'E')            # feedback R1 from emitters
    L.part('ind', 'L1', '33µH', [('1', (31, 'j'), 'E'), ('2', (37, 'j'), 'F')], body=(hole_xy((34, 'j'))[0], hole_xy((34, 'j'))[1] + 20), lab=(0, 22))
    L.part('film', 'C5', '0.47µF', [('1', (37, 'i'), 'F'), ('2', (39, 'BN'), G)], body=(hole_xy((39, 'i'))[0] + 4, hole_xy((39, 'j'))[1] + 14), lab=(26, 4))
    L.part('elec', 'C6', '1000µF', [('+', (37, 'g'), 'F'), ('-', (41, 'g'), 'SPK')], r=10, body=(hole_xy((39, 'g'))[0], hole_xy((39, 'g'))[1] - 26), lab=(0, -15))
    L.part('elec', 'C7', '470µF', [('+', (47, 'BP'), V), ('-', (49, 'BN'), G)], r=10, body=(hole_xy((48, 'BN'))[0], hole_xy((48, 'BN'))[1] + 18), lab=(26, 4))
    L.off('音量VR→入力', [((6, 'a'), 'IN', '信号'), ((7, 'TN'), G, 'GND')], hole_xy((6, 'a'))[0] + 10, Y0 - 52)
    L.off('スピーカー 8Ω', [((41, 'j'), 'SPK', '＋'), ((44, 'BN'), G, '－')], hole_xy((43, 'j'))[0] + 20, hole_xy((1, 'BN'))[1] + 70)
    L.off('電源 12V', [((58, 'BP'), V, '＋'), ((59, 'BN'), G, '－')], hole_xy((58, 'a'))[0], hole_xy((1, 'BN'))[1] + 70)
    return L


if __name__ == '__main__':
    for name, L in (('bb_article', article_layout()), ('bb_proposal', proposal_layout())):
        nets = L.check()
        NET_COLORS.clear()
        open(f'{OUT}/{name}.svg', 'w', encoding='utf-8').write(svg_layout(L))
        json.dump(L.placement_table(), open(f'{OUT}/{name}.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
        print(name, 'ok:', ', '.join(sorted(nets)))
