"""NE555(TLC555) PWM class-D amplifier schematics: half bridge and full bridge.

usage: python draw.py OUTDIR   -> writes half.svg/png, full.svg/png
"""
import sys
import matplotlib
matplotlib.rcParams['svg.fonttype'] = 'none'
matplotlib.rcParams['font.family'] = ['Yu Gothic', 'Meiryo', 'DejaVu Sans']
import schemdraw
import schemdraw.elements as elm
from schemdraw.elements import IcPin

schemdraw.use('matplotlib')
schemdraw.config(fontsize=11, lw=1.4, font='Yu Gothic')
OUT = sys.argv[1] if len(sys.argv) > 1 else '.'
RAIL = '+12V'


def vcc(d, at):
    d += elm.Vdd().at(at).label(RAIL, fontsize=10)


def gnd(d, at):
    d += elm.Ground().at(at)


def wire(d, *pts):
    for a, b in zip(pts, pts[1:]):
        d += elm.Line().at(a).to(b)


def dot(d, p):
    d += elm.Dot().at(p)


def fet(d, drain, name):
    q = elm.NFet(bulk=True).right().anchor('drain').at(drain).label(name, loc='right', ofst=0.15)
    d += q
    return q


def front_end(d):
    """555 PWM oscillator, audio into CV (pin 5). Returns PWM node."""
    # right side lists bottom->top, left side bottom->top, top left->right
    ic = elm.Ic(pins=[
        IcPin(name='CV', pin='5', side='left'),
        IcPin(name='DIS', pin='7', side='left'),
        IcPin(name='TRG', pin='2', side='right'),
        IcPin(name='THR', pin='6', side='right'),
        IcPin(name='OUT', pin='3', side='right'),
        IcPin(name='RST', pin='4', side='top'),
        IcPin(name='VCC', pin='8', side='top'),
        IcPin(name='GND', pin='1', side='bot'),
    ], size=(3.8, 4), pinspacing=1.2, label='U1\nTLC555', lblsize=12).right().at((0, 0))
    d += ic
    d += elm.Line().at(ic.DIS).left(0.5)
    d += elm.Label().at((ic.DIS[0] - 0.6, ic.DIS[1])).label('NC', loc='left', fontsize=9)

    # supply
    top = ic.VCC[1] + 1.0
    wire(d, ic.RST, (ic.RST[0], top), (ic.VCC[0], top), ic.VCC)
    dot(d, (ic.VCC[0], top))
    vcc(d, (ic.VCC[0], top))
    x3, x4 = ic.RST[0] - 2.4, ic.RST[0] - 4.2
    wire(d, (ic.RST[0], top), (x4, top))
    dot(d, (ic.RST[0], top)); dot(d, (x3, top))
    d += elm.Capacitor().at((x3, top)).down().length(1.8).label('C3\n0.1µF', loc='bottom')
    gnd(d, d.here)
    d += elm.Capacitor(polar=True).at((x4, top)).down().length(1.8).label('C4\n100µF', loc='bottom')
    gnd(d, d.here)
    d += elm.Line().at(ic.GND).down(0.6)
    gnd(d, d.here)

    # timing network: OUT -R1-> THR/TRG, C1 to GND  (~100 kHz, ~50 % duty)
    xj = ic.TRG[0] + 0.7
    wire(d, ic.THR, (xj, ic.THR[1]))
    wire(d, ic.TRG, (xj, ic.TRG[1]))
    ybot = ic.TRG[1] - 1.5
    wire(d, (xj, ic.THR[1]), (xj, ybot))
    dot(d, (xj, ic.TRG[1]))
    xr = xj + 2.4
    pwm = (xr, ic.OUT[1])
    wire(d, ic.OUT, pwm)
    dot(d, pwm)
    d += elm.Resistor().at(pwm).toy(ybot).label('R1\n6.8kΩ', loc='bottom')
    wire(d, (xj, ybot), (xr, ybot))
    xc = xj + 1.2
    dot(d, (xc, ybot))
    d += elm.Capacitor().at((xc, ybot)).down().length(1.8).label('C1\n470pF', loc='bottom')
    gnd(d, d.here)

    # audio in -> VR1 -> C2 -> R2 -> CV
    d += elm.Resistor().at(ic.CV).left().length(2.6).label('R2\n10kΩ')
    d += elm.Capacitor(polar=True).left().length(2.4).label('C2\n1µF').reverse()
    d += elm.Line().left(1.0)
    tap = d.here
    pot = elm.Potentiometer().down().anchor('tap').at(tap).label('VR1 10kΩ\n(音量)', loc='top', ofst=0.3)
    d += pot
    gnd(d, pot.end)
    d += elm.Line().at(pot.start).up(0.6)
    d += elm.Line().left(2.4)
    d += elm.Dot(open=True).label('音声入力\n(ライン)', loc='left')
    return pwm


def driver_leg(d, in_pt, x_ic, tag, qn, lname, lval, cname, cval, dname):
    """IR2104 driving one half bridge + LC filter.

    in_pt: point on the IN net (same y as IN pin). Returns filter output node.
    """
    ic = elm.Ic(pins=[
        IcPin(name='IN', pin='2', side='left'),
        IcPin(name='COM', pin='4', side='bot'),
        IcPin(name='LO', pin='5', side='right'),
        IcPin(name='VS', pin='6', side='right'),
        IcPin(name='HO', pin='7', side='right'),
        IcPin(name='VCC', pin='1', side='top'),
        IcPin(name='SD', pin='3', side='top', invert=True),
        IcPin(name='VB', pin='8', side='top'),
    ], size=(3.6, 4.2), pinspacing=1.3, label=f'{tag}\nIR2104', lblsize=12)
    ic = ic.right().anchor('IN').at((x_ic, in_pt[1]))
    d += ic
    wire(d, in_pt, ic.IN)

    # VCC & SD to +12V, local 1 µF
    top = ic.VCC[1] + 1.0
    wire(d, ic.VCC, (ic.VCC[0], top), (ic.SD[0], top), ic.SD)
    dot(d, (ic.VCC[0], top))
    vcc(d, (ic.VCC[0], top))
    xc = ic.VCC[0] - 1.4
    wire(d, (ic.VCC[0], top), (xc, top))
    d += elm.Capacitor().at((xc, top)).down().length(1.6).label('1µF', loc='bottom')
    gnd(d, d.here)
    d += elm.Line().at(ic.COM).down(0.6)
    gnd(d, d.here)

    # bootstrap: +12V -D-> VB, C_B from VB to VS
    vb_y = top + 0.9
    xb = ic.HO[0] + 0.9
    wire(d, ic.VB, (ic.VB[0], vb_y), (xb, vb_y))
    dot(d, (ic.VB[0], vb_y))
    d += elm.Diode().at((ic.VB[0], vb_y + 2.4)).down().toy(vb_y).label(f'{dname}\nUF4007', loc='bottom')
    vcc(d, (ic.VB[0], vb_y + 2.4))
    d += elm.Capacitor().at((xb, vb_y)).toy(ic.VS[1]).label('C_B\n1µF', loc='bottom')
    dot(d, (xb, ic.VS[1]))

    # half bridge
    xq = ic.HO[0] + 6.0
    q1 = fet(d, (xq, ic.HO[1] + 2.2), f'Q{qn[0]}\nIRFZ44N')
    rail = (xq, vb_y + 2.4)
    wire(d, q1.drain, rail)
    vcc(d, rail)
    sw = (xq, ic.VS[1])
    wire(d, q1.source, sw)
    dot(d, sw)
    q2 = fet(d, (xq, ic.LO[1] - 0.2), f'Q{qn[1]}\nIRFZ44N')
    wire(d, sw, q2.drain)
    gnd(d, q2.source)
    # gate drive
    xg = ic.HO[0] + 4.0
    wire(d, ic.HO, (xg - 1.6, ic.HO[1]), (xg - 1.6, q1.gate[1]))
    d += elm.Resistor().at((xg - 1.6, q1.gate[1])).tox(q1.gate[0]).label('10Ω')
    wire(d, ic.LO, (xg - 1.6, ic.LO[1]), (xg - 1.6, q2.gate[1]))
    d += elm.Resistor().at((xg - 1.6, q2.gate[1])).tox(q2.gate[0]).label('10Ω', loc='bottom')
    wire(d, ic.VS, sw)

    # LC low-pass
    d += elm.Line().at(sw).right(0.8)
    d += elm.Inductor2(loops=3).right().label(f'{lname}\n{lval}')
    o = d.here
    dot(d, o)
    d += elm.Capacitor().at(o).down().length(2.2).label(f'{cname}\n{cval}', loc='bottom')
    gnd(d, d.here)
    return o, rail


def bulk_caps(d, x, y):
    vcc(d, (x, y))
    wire(d, (x, y), (x + 3.0, y))
    dot(d, (x, y))
    d += elm.Capacitor(polar=True).at((x, y)).down().length(2.0).label('C_bulk\n470µF 25V', loc='bottom')
    gnd(d, d.here)
    d += elm.Capacitor().at((x + 3.0, y)).down().length(2.0).label('0.1µF', loc='bottom')
    gnd(d, d.here)


def speaker(d, p_left, p_right, label):
    sp = elm.Speaker().right().flip().anchor('in1').at((p_left[0], p_left[1])).label(label, loc='bottom', ofst=0.1)
    return sp


def half():
    with schemdraw.Drawing(show=False) as d:
        pwm = front_end(d)
        o, rail = driver_leg(d, pwm, pwm[0] + 4.0, 'U2', (1, 2), 'L1', '33µH', 'C5', '0.47µF', 'D1')
        d += elm.Line().at(o).right(0.8)
        d += elm.Capacitor(polar=True).right().label('C6\n2200µF 25V')
        d += elm.Line().right(1.2)
        p = d.here
        sp = elm.Speaker().right().flip().anchor('in1').at((p[0], p[1] - 1.2)).label('SP 8Ω', loc='bottom', ofst=0.3)
        d += sp
        wire(d, p, sp.in1)
        wire(d, sp.in2, (sp.in2[0], sp.in2[1] - 2.0))
        gnd(d, (sp.in2[0], sp.in2[1] - 2.0))
        bulk_caps(d, rail[0] + 3.0, rail[1] - 0.6)
        d.save(f'{OUT}/half.svg')
        d.save(f'{OUT}/half.png', dpi=100)


def full():
    with schemdraw.Drawing(show=False) as d:
        pwm = front_end(d)
        x_ic = pwm[0] + 6.0
        oa, rail = driver_leg(d, pwm, x_ic, 'U2 (A側)', (1, 2), 'L1', '22µH', 'C5', '0.68µF', 'D1')
        # inverter Q5 for the B side
        yb = pwm[1] - 15.0
        xi = pwm[0] + 1.6
        # PWM down to inverter
        xdn = pwm[0] + 1.0
        dot(d, (xdn, pwm[1]))
        wire(d, (xdn, pwm[1]), (xdn, yb + 0.0))
        r = elm.Resistor().at((xdn, yb)).right().length(2.2).label('10kΩ')
        d += r
        bj = elm.BjtNpn(circle=True).right().anchor('base').at((r.end[0] + 0.6, r.end[1]))
        d += bj
        wire(d, r.end, bj.base)
        d += elm.Label().at((bj.emitter[0] + 0.4, bj.emitter[1] + 0.5)).label('Q5\n2SC1815', halign='left', fontsize=10)
        gnd(d, bj.emitter)
        coll = (bj.collector[0], bj.collector[1] + 0.7)
        wire(d, bj.collector, coll)
        dot(d, coll)
        d += elm.Resistor().at(coll).up().length(2.2).label('4.7kΩ', loc='bottom')
        vcc(d, d.here)
        d += elm.Label().at((coll[0] - 0.3, coll[1] + 0.35)).label('PWM反転', fontsize=9, halign='right')
        ob, _ = driver_leg(d, coll, x_ic, 'U3 (B側)', (3, 4), 'L2', '22µH', 'C7', '0.68µF', 'D2')
        # speaker across OUT A and OUT B (BTL)
        xs = oa[0] + 2.4
        wire(d, oa, (xs, oa[1]))
        sp = elm.Speaker().right().flip().anchor('in1').at((xs, (oa[1] + ob[1]) / 2 + 0.4))
        d += sp
        wire(d, (xs, oa[1]), sp.in1)
        d += elm.Label().at((sp.in1[0] - 0.4, sp.in1[1] - 0.6)).label('SP\n8Ω', halign='right', fontsize=11)
        wire(d, sp.in2, (sp.in2[0], ob[1]), ob)
        d += elm.Label().at((oa[0], oa[1] + 0.5)).label('OUT A', loc='top', fontsize=10)
        d += elm.Label().at((ob[0], ob[1] + 0.5)).label('OUT B', loc='top', fontsize=10)
        bulk_caps(d, rail[0] + 3.0, rail[1] - 0.6)
        d.save(f'{OUT}/full.svg')
        d.save(f'{OUT}/full.png', dpi=100)


def article():
    """Circuit of the reference article (pooq.biz), redrawn. Split +-6 V from one 12 V."""
    P, N = '+6V', '−6V'

    def vp(at):
        d.add(elm.Vdd().at(at).label(P, fontsize=10))

    def vn(at):
        d.add(elm.Vss().at(at).label(N, fontsize=10, loc='bottom'))

    with schemdraw.Drawing(show=False) as d:
        # --- supply: 12 V split into +-6 V by R1/R2 and C1/C2
        x0 = -13
        top, bot = 4.5, -4.5
        d += elm.Battery().at((x0, bot)).up().toy(top).label('V1\n12V', loc='bottom')
        d += elm.Label().at((x0 - 0.5, 0.9)).label('+', fontsize=12)
        xr, xc = x0 + 2.6, x0 + 5.0
        wire(d, (x0, top), (xc, top))
        wire(d, (x0, bot), (xc, bot))
        dot(d, (xr, top)); dot(d, (xr, bot))
        d += elm.Resistor().at((xr, top)).down().toy(0).label('R1\n2kΩ', loc='bottom')
        d += elm.Resistor().at((xr, 0)).down().toy(bot).label('R2\n2kΩ', loc='bottom')
        d += elm.Capacitor(polar=True).at((xc, top)).down().toy(0).label('C1\n1000µF', loc='bottom')
        d += elm.Capacitor(polar=True).at((xc, 0)).down().toy(bot).label('C2\n1000µF', loc='bottom')
        wire(d, (xr, 0), (xc, 0))
        dot(d, (xr, 0)); dot(d, (xc, 0))
        wire(d, (xc, 0), (xc + 1.2, 0), (xc + 1.2, -0.6))
        gnd(d, (xc + 1.2, -0.6))
        vp((xc, top))
        vn((xc, bot))
        d += elm.Label().at((x0 + 2.5, bot - 2.2)).label('電源部：中点をGNDにして±6Vとして使う', fontsize=10)

        # --- 555
        ic = elm.Ic(pins=[
            IcPin(name='TRIG', pin='2', side='left'),
            IcPin(name='DIS', pin='7', side='left'),
            IcPin(name='OUT', pin='3', side='right'),
            IcPin(name='RST', pin='4', side='top'),
            IcPin(name='VCC', pin='8', side='top'),
            IcPin(name='THR', pin='6', side='top'),
            IcPin(name='GND', pin='1', side='bot'),
            IcPin(name='CV', pin='5', side='bot'),
        ], size=(4.2, 4), pinspacing=1.4, label='U1\nNE555', lblsize=12).right().at((0, -2))
        d += ic
        t = ic.VCC[1] + 1.0
        wire(d, ic.RST, (ic.RST[0], t), (ic.THR[0], t), ic.THR)
        wire(d, ic.VCC, (ic.VCC[0], t))
        dot(d, (ic.VCC[0], t))
        vp((ic.VCC[0], t))
        d += elm.Line().at(ic.GND).down(0.8)
        vn(d.here)
        # timing: +6V -R4- DIS -R3- TRIG -C3- -6V
        xl = ic.DIS[0] - 1.6
        wire(d, ic.DIS, (xl, ic.DIS[1]))
        wire(d, ic.TRIG, (xl, ic.TRIG[1]))
        dot(d, (xl, ic.DIS[1])); dot(d, (xl, ic.TRIG[1]))
        d += elm.Resistor().at((xl, ic.DIS[1])).up().length(2.4).label('R4\n20kΩ', loc='bottom')
        vp(d.here)
        d += elm.Resistor().at((xl, ic.DIS[1])).toy(ic.TRIG[1]).label('R3\n20kΩ', loc='bottom')
        d += elm.Capacitor().at((xl, ic.TRIG[1])).down().length(2.2).label('C3\n22nF', loc='bottom')
        vn(d.here)
        # CV <- signal (0.1 V 1 kHz in the article's simulation)
        d += elm.Line().at(ic.CV).down(2.0)
        cvn = d.here
        dot(d, cvn)
        wire(d, cvn, (cvn[0] + 2.4, cvn[1]))
        d += elm.Dot(open=True).at((cvn[0] + 2.4, cvn[1])).label('音声入力', loc='right')
        d += elm.SourceSin().at(cvn).down().length(2.6).label('信号源\n0.1V 1kHz', loc='bottom')
        gnd(d, d.here)

        # --- output: OUT drives both bases, R5 pulls OUT down to -6V
        xb = ic.OUT[0] + 3.2
        wire(d, ic.OUT, (xb, ic.OUT[1]))
        xr5 = ic.OUT[0] + 1.2
        dot(d, (xr5, ic.OUT[1]))
        d += elm.Resistor().at((xr5, ic.OUT[1])).down().length(2.6).label('R5\n10kΩ', loc='bottom')
        vn(d.here)
        q1 = elm.BjtNpn(circle=True).right().anchor('base').at((xb, ic.OUT[1] + 1.4))
        d += q1
        q2 = elm.BjtPnp(circle=True).right().anchor('base').at((xb, ic.OUT[1] - 1.4))
        d += q2
        wire(d, q1.base, q2.base)
        dot(d, (xb, ic.OUT[1]))
        d += elm.Label().at((q1.collector[0] + 0.3, q1.base[1] + 0.3)).label('Q1\nBC547B', halign='left', fontsize=10)
        d += elm.Label().at((q2.collector[0] + 0.3, q2.base[1] - 0.3)).label('Q2\nBC557B', halign='left', fontsize=10)
        d += elm.Line().at(q1.collector).up(0.8)
        vp(d.here)
        d += elm.Line().at(q2.collector).down(0.8)
        vn(d.here)
        em = (q1.emitter[0], ic.OUT[1])
        wire(d, q1.emitter, em, q2.emitter)
        dot(d, em)
        # RC low-pass, DC block, load
        d += elm.Line().at(em).right(0.8)
        d += elm.Resistor().right().label('R6\n20Ω')
        n = d.here
        dot(d, n)
        d += elm.Capacitor().at(n).down().length(2.4).label('C5\n4.7µF', loc='bottom')
        gnd(d, d.here)
        d += elm.Line().at(n).right(0.8)
        d += elm.Capacitor(polar=True).right().label('C4\n220µF')
        o = d.here
        d += elm.Line().right(1.0)
        o2 = d.here
        dot(d, o2)
        d += elm.Resistor().at(o2).down().length(2.4).label('Rload 22Ω\n(スピーカー)', loc='bottom')
        gnd(d, d.here)
        d += elm.Label().at((o2[0], o2[1] + 0.4)).label('OUTPUT', loc='top', fontsize=10)
        d.save(f'{OUT}/article.svg')
        d.save(f'{OUT}/article.png', dpi=100)


def hifi():
    """Proposed: hysteretic self-oscillating NE555 with feedback from the emitters."""
    with schemdraw.Drawing(show=False) as d:
        ic = elm.Ic(pins=[
            IcPin(name='TRIG', pin='2', side='left'),
            IcPin(name='THR', pin='6', side='left'),
            IcPin(name='DIS', pin='7', side='left'),
            IcPin(name='OUT', pin='3', side='right'),
            IcPin(name='RST', pin='4', side='top'),
            IcPin(name='VCC', pin='8', side='top'),
            IcPin(name='GND', pin='1', side='bot'),
            IcPin(name='CV', pin='5', side='bot'),
        ], size=(4.0, 4.2), pinspacing=1.2, label='U1\nNE555', lblsize=12).right().at((0, 0))
        d += ic
        d += elm.Line().at(ic.DIS).left(0.5)
        d += elm.Label().at((ic.DIS[0] - 0.6, ic.DIS[1])).label('NC', loc='left', fontsize=9)
        # supply
        top = ic.VCC[1] + 1.0
        wire(d, ic.RST, (ic.RST[0], top), (ic.VCC[0], top), ic.VCC)
        dot(d, (ic.VCC[0], top)); vcc(d, (ic.VCC[0], top))
        x4, x7 = ic.RST[0] - 3.8, ic.RST[0] - 5.6
        wire(d, (ic.RST[0], top), (x7, top))
        dot(d, (ic.RST[0], top)); dot(d, (x4, top))
        d += elm.Capacitor().at((x4, top)).down().length(1.5).label('C4\n0.1µF', loc='bottom')
        gnd(d, d.here)
        d += elm.Capacitor(polar=True).at((x7, top)).down().length(1.5).label('C7\n470µF', loc='bottom')
        gnd(d, d.here)
        d += elm.Line().at(ic.GND).down(0.6)
        gnd(d, d.here)
        d += elm.Line().at(ic.CV).down(0.5)
        cvn = d.here
        dot(d, cvn)
        d += elm.Capacitor().at(cvn).down().length(1.4).label('C3\n10nF', loc='bottom')
        gnd(d, d.here)
        wire(d, cvn, (cvn[0] + 1.6, cvn[1]))
        d += elm.Resistor().at((cvn[0] + 1.6, cvn[1])).down().length(1.4).label('R3\n22kΩ', loc='bottom')
        gnd(d, d.here)
        # integrating node X = pins 2 + 6
        xj = ic.TRIG[0] - 0.9
        wire(d, ic.THR, (xj, ic.THR[1]))
        wire(d, ic.TRIG, (xj, ic.TRIG[1]))
        wire(d, (xj, ic.THR[1]), (xj, ic.TRIG[1]))
        dot(d, (xj, ic.TRIG[1]))
        n1 = (xj - 1.6, ic.TRIG[1])
        wire(d, (xj, ic.TRIG[1]), n1)
        dot(d, n1)
        d += elm.Capacitor().at(n1).down().length(1.8).label('C1\n150pF', loc='bottom')
        gnd(d, d.here)
        d += elm.Resistor().at(n1).left().length(2.6).label('R2\n47kΩ\n(入力)')
        d += elm.Capacitor(polar=True).left().length(2.4).label('C2\n1µF')
        d += elm.Line().left(1.0)
        tap = d.here
        pot = elm.Potentiometer().down().anchor('tap').at(tap).label('VR1 10kΩ\n(音量)', loc='top', ofst=0.3)
        d += pot
        gnd(d, pot.end)
        d += elm.Line().at(pot.start).up(0.6)
        d += elm.Line().left(2.4)
        d += elm.Dot(open=True).label('音声入力\n(ライン)', loc='left')
        # push-pull
        xb = ic.OUT[0] + 2.2
        wire(d, ic.OUT, (xb, ic.OUT[1]))
        q1 = elm.BjtNpn(circle=True).right().anchor('base').at((xb, ic.OUT[1] + 1.4))
        d += q1
        q2 = elm.BjtPnp(circle=True).right().anchor('base').at((xb, ic.OUT[1] - 1.4))
        d += q2
        wire(d, q1.base, q2.base)
        dot(d, (xb, ic.OUT[1]))
        d += elm.Label().at((q1.collector[0] + 0.3, q1.base[1] + 0.3)).label('Q1\nBD139', halign='left', fontsize=10)
        d += elm.Label().at((q2.collector[0] + 0.3, q2.base[1] - 0.3)).label('Q2\nBD140', halign='left', fontsize=10)
        d += elm.Line().at(q1.collector).up(0.8)
        vcc(d, d.here)
        d += elm.Line().at(q2.collector).down(0.8)
        gq2 = d.here
        gnd(d, gq2)
        em = (q1.emitter[0], ic.OUT[1])
        wire(d, q1.emitter, em, q2.emitter)
        dot(d, em)
        e2 = (em[0] + 3.0, em[1])
        wire(d, em, e2)
        dot(d, e2)
        xd = em[0] + 1.7
        dot(d, (xd, em[1]))
        d += elm.Diode().at((xd, em[1])).up().length(1.6).label('D1\nSS14', loc='bottom', ofst=0.1)
        vcc(d, d.here)
        d += elm.Diode().at((xd, em[1])).down().length(1.6).reverse().label('D2\nSS14', loc='bottom', ofst=0.1)
        gnd(d, d.here)
        # feedback R1 from e2 back to X, routed below everything
        yfb = min(gq2[1], ic.GND[1] - 2.6) - 1.4
        wire(d, (xj, ic.TRIG[1]), (xj, yfb))
        d += elm.Resistor().at((xj, yfb)).right().length(3.0).label('R1 22kΩ (帰還)', loc='bottom')
        wire(d, d.here, (e2[0], yfb), e2)
        # LC + DC block + speaker
        d += elm.Inductor2(loops=3).at(e2).right().label('L1\n33µH')
        f = d.here
        dot(d, f)
        d += elm.Capacitor().at(f).down().length(2.2).label('C5\n0.47µF', loc='bottom')
        gnd(d, d.here)
        d += elm.Line().at(f).right(0.8)
        d += elm.Capacitor(polar=True).right().label('C6\n1000µF 16V')
        d += elm.Line().right(1.2)
        p = d.here
        sp = elm.Speaker().right().flip().anchor('in1').at((p[0], p[1] - 1.2)).label('SP 8Ω', loc='bottom', ofst=0.3)
        d += sp
        wire(d, p, sp.in1)
        wire(d, sp.in2, (sp.in2[0], sp.in2[1] - 2.0))
        gnd(d, (sp.in2[0], sp.in2[1] - 2.0))
        d.save(f'{OUT}/hifi.svg')
        d.save(f'{OUT}/hifi.png', dpi=100)


if __name__ == '__main__':
    half()
    full()
    article()
    hifi()
