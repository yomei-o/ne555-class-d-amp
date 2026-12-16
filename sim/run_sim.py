"""ngspice comparison: article circuit (CV modulation, ~1 MHz) vs proposed
hysteretic self-oscillating NE555 with feedback.

usage: python run_sim.py NGSPICE_CON_EXE OUTDIR
Writes OUTDIR/results.json and waveform CSVs.
"""
import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np

NG = sys.argv[1] if len(sys.argv) > 2 else ''
OUT = sys.argv[2] if len(sys.argv) > 2 else '.'

# Behavioural NE555: 5k/5k/5k divider, two comparators, trigger-dominant latch
# with ~50 ns delay, bipolar output stage (high = VCC-1.7 V, low = 0.1 V, 5 ohm),
# discharge switch 10 ohm.
NE555 = """
.subckt NE555B g trig out rst cv thr dis vcc
R1 vcc cv 5k
R2 cv lo 5k
R3 lo g 5k
Bset s 0 V = 0.5 * (1 + tanh((V(lo,g) - V(trig,g)) / 0.005))
Brst r 0 V = 0.5 * (1 + tanh((V(thr,g) - V(cv,g)) / 0.005))
Bq qx 0 V = V(s) + (1 - V(s)) * (1 - V(r)) * 0.5 * (1 + tanh((V(q) - 0.5) / 0.02))
Rq qx q 1k
Cq q 0 100p
Bqd qdx 0 V = 0.5 * (1 + tanh((V(q) - 0.5) / 0.02))
Rqd qdx qd 1k
Cqd qd 0 20p
Bo oi g V = 0.1 + (V(vcc,g) - 1.8) * V(qd)
Ro oi out 5
Bd dis g I = (1 - V(qd)) * V(dis,g) / 10
.ends
"""


NE555H = """
.subckt NE555H g trig out rst cv thr dis vcc
R1 vcc cv 5k
R2 cv lo 5k
R3 lo g 5k
Bset s 0 V = V(trig,g) < V(lo,g) ? 1 : 0
Brst r 0 V = V(thr,g) > V(cv,g) ? 1 : 0
Bq qx 0 V = V(s) > 0.5 ? 1 : (V(r) > 0.5 ? 0 : (V(q) > 0.5 ? 1 : 0))
Rq qx q 1k
Cq q 0 100p
Bqd qdx 0 V = V(q) > 0.5 ? 1 : 0
Rqd qdx qd 1k
Cqd qd 0 20p
Bo oi g V = 0.1 + (V(vcc,g) - 1.8) * V(qd)
Ro oi out 5
Bd dis g I = (1 - V(qd)) * V(dis,g) / 10
.ends
"""

MODELS = """
.model BC547B NPN(IS=2.39E-14 NF=1.008 ISE=3.545E-15 NE=1.541 BF=294.3 IKF=0.1357 VAF=63.2 NR=1.004
+ ISC=6.272E-14 NC=1.243 BR=7.946 IKR=0.1144 VAR=25.9 RB=1 RE=0.4683 RC=0.85 CJE=1.358E-11 VJE=0.65
+ MJE=0.3279 TF=4.391E-10 XTF=120 VTF=2.643 ITF=0.7495 CJC=3.728E-12 VJC=0.3997 MJC=0.2955 TR=1e-8 FC=0.9579)
.model BC557B PNP(IS=3.83E-14 NF=1.008 ISE=1.22E-14 NE=1.528 BF=344.4 IKF=0.08039 VAF=21.11 NR=1.005
+ ISC=2.85E-13 NC=1.28 BR=14.84 IKR=0.047 VAR=32.02 RB=1 RE=0.6202 RC=0.5713 CJE=1.23E-11 VJE=0.6106
+ MJE=0.378 TF=5.60E-10 XTF=3.414 VTF=5.23 ITF=0.1483 CJC=1.08E-11 VJC=0.1022 MJC=0.3563 TR=1e-8 FC=0.8027)
.model SS14 D(IS=1e-5 N=1.05 RS=0.05 CJO=100p BV=40)
.model BD139 NPN(IS=1e-13 BF=120 VAF=100 IKF=1.5 ISE=1e-14 NE=1.5 RB=2 RC=0.1 RE=0.1 CJE=120p CJC=40p TF=3n TR=200n)
.model BD140 PNP(IS=1e-13 BF=120 VAF=100 IKF=1.5 ISE=1e-14 NE=1.5 RB=2 RC=0.1 RE=0.1 CJE=120p CJC=40p TF=3n TR=200n)
"""


def article(amp, freq, tstop, step, tsave):
    # 12 V split to +-6 V by R1/R2 + C1/C2; 555 GND at -6 V; signal into CV vs midpoint.
    return f"""article
{NE555H}{MODELS}
V1 vbat vn 12
Rbat vbat vp 0.5
R1 vp 0 2k
R2 0 vn 2k
C1 vp 0 1000u
C2 0 vn 1000u
XU1 vn trig out vp cv vp dis vp NE555H
R4 vp dis 20k
R3 dis trig 20k
C3 trig vn 22n
R5 out vn 10k
Vsig cv 0 SIN(0 {amp} {freq})
Q1 vp out e BC547B
Q2 vn out e BC557B
R6 e f 20
C5 f 0 4.7u
C4 f spk 220u
Rload spk 0 22
.options method=gear reltol=1e-4
.save v(spk)
.tran {step} {tstop} {tsave} {step}
.control
run
wrdata {{OUTFILE}} v(spk)
.endc
.end
"""


def proposal(amp, freq, tstop, step, tsave, rf='22k', rin='22k', rcv='22k', vx0=5.25, cx='330p'):
    # 12 V single supply. Pins 2+6 = integrating node x. Feedback from the emitter
    # node e (before the LC filter), audio through Cin/Rin into the same node.
    return f"""proposal
{NE555}{MODELS}
Vcc vsrc 0 12
Rsrc vsrc vcc 0.05
Cdec vcc 0 470u
Cdec2 vcc 0 100n
XU1 0 x out vcc cv x nc vcc NE555B
Rnc nc 0 1meg
Ccv cv 0 10n
Rcv cv 0 {rcv}
Cx x 0 {cx}
Rf e x {rf}
Vsig in 0 SIN(0 {amp} {freq})
Cin in a 1u
Rin a x {rin}
Q1 vcc out e BD139
Q2 0 out e BD140
Dh e vcc SS14
Dl 0 e SS14
L1 e l1 33u
RL1 l1 f 0.05
C5 f 0 0.47u
Cout f spk 1000u
Rspk spk 0 8
.ic v(a)={vx0} v(x)={vx0}
.options method=gear reltol=1e-4
.save v(spk) v(e)
.tran {step} {tstop} {tsave} {step}
.control
run
wrdata {{OUTFILE}} v(spk) v(e)
.endc
.end
"""


def improved(amp, freq, tstop, step, tsave):
    return f"""improved
{NE555}{MODELS}
Vcc vsrc 0 12
Rsrc vsrc vcc 0.05
Cdec vcc 0 470u
Cdec2 vcc 0 100n
XU1 0 x out vcc cv x nc vcc NE555B
Rnc nc 0 1meg
Rt out x 6.8k
Ct x 0 1n
Vsig in 0 SIN(0 {amp} {freq})
Cin in cv 1u
Q1 vcc out e BD139
Q2 0 out e BD140
Dh e vcc SS14
Dl 0 e SS14
L1 e l1 33u
RL1 l1 f 0.05
C5 f 0 0.47u
Cout f spk 1000u
Rspk spk 0 8
.options method=gear reltol=1e-4
.save v(spk) v(e)
.tran {step} {tstop} {tsave} {step}
.control
run
wrdata {{OUTFILE}} v(spk) v(e)
.endc
.end
"""


def run(name, net):
    cir = os.path.join(OUT, name + '.cir')
    dat = os.path.join(OUT, name + '.dat').replace('\\', '/')
    open(cir, 'w').write(net.replace('{OUTFILE}', dat))
    r = subprocess.run([NG, '-b', cir], capture_output=True, text=True, timeout=3000)
    if not os.path.exists(dat):
        raise RuntimeError(name + '\n' + r.stdout[-2000:] + r.stderr[-2000:])
    return np.loadtxt(dat)


def analyse(d, freq, rload, ncyc=6, kind='proposal'):
    global KIND_FS
    KIND_FS = kind
    t, v = d[:, 0], d[:, 1]
    T = ncyc / freq
    t0 = t[-1] - T
    fs = 8e6 if KIND_FS == 'article' else 4e6
    n = int(round(T * fs))
    tu = t0 + np.arange(n) / fs
    vu = np.interp(tu, t, v)
    x = (tu - t0) / T
    vu = vu - np.polyval(np.polyfit(x, vu, 3), x)  # remove slow coupling-cap drift
    raw = np.interp(tu, t, v)
    spr = np.fft.rfft(raw - raw.mean())
    fr_ = np.fft.rfftfreq(n, 1 / fs)
    spr[fr_ < 25e3] = 0
    ripple = float(np.sqrt(np.mean(np.fft.irfft(spr, n) ** 2)))
    w = np.hanning(n)
    sp = np.abs(np.fft.rfft(vu * w)) * 2 / w.sum()
    f = np.fft.rfftfreq(n, 1 / fs)

    def amp_at(fx):
        k = int(round(fx / (fs / n)))
        return np.sqrt(np.sum(sp[max(k - 2, 0):k + 3] ** 2) / 1.5)  # Hann: ENBW 1.5 bins

    a1 = amp_at(freq)
    harm = [amp_at(freq * k) for k in range(2, 11) if freq * k < 20e3 or k <= 3]
    thd = np.sqrt(np.sum(np.square(harm))) / a1
    band = (f > 200) & (f < 20e3)
    k1 = int(round(freq / (fs / n)))
    mask = band.copy()
    mask[max(k1 - 3, 0):k1 + 4] = False
    noise = np.sqrt(np.sum(sp[mask] ** 2) / 1.5)
    thdn = noise / a1  # everything 200 Hz-20 kHz except the fundamental
    return {
        'a1': float(a1), 'p_w': float(a1 ** 2 / 2 / rload),
        'thd_pct': float(thd * 100), 'thdn_pct': float(thdn * 100),
        'harm': [float(h / a1) for h in harm], 'ripple_vrms': ripple,
    }


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    jobs = []
    ART_STEP, PRO_STEP = '2n', '10n'
    for a in [0.2, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0]:
        jobs.append(('art_a%.2f' % a, 'art', a, 1000, article(a, 1000, '10m', ART_STEP, '3.5m'), 22))
        jobs.append(('imp_a%.2f' % a, 'imp', a, 1000, improved(a, 1000, '30m', PRO_STEP, '23.5m'), 8))
    for a in [0.5, 1.0, 2.0, 3.0, 4.0]:
        jobs.append(('hys_a%.2f' % a, 'hys', a, 1000, proposal(a, 1000, '30m', '5n', '23.5m', rin='47k', cx='150p'), 8))
    for fr in [500, 2000, 5000, 10000, 20000]:
        win = 6000 / fr + 0.5           # ms: 6 analysed cycles + margin
        ta = max(10, win + 3.5)
        jobs.append(('art_f%d' % fr, 'art', 1.0, fr, article(1.0, fr, '%gm' % ta, ART_STEP, '%gm' % (ta - win)), 22))
        jobs.append(('hys_f%d' % fr, 'hys', 1.0, fr, proposal(1.0, fr, '30m', '5n', '%gm' % (30 - win), rin='47k', cx='150p'), 8))

    def work(j):
        name, kind, a, fr, net, rl = j
        try:
            d = run(name, net)
        except Exception as ex:
            print(name, 'FAILED', str(ex).splitlines()[-3:], flush=True)
            return None
        r = analyse(d, fr, rl, kind='article' if kind == 'art' else kind)
        r.update(name=name, kind=kind, amp_in=a, freq=fr)
        if name in ('art_a1.00', 'imp_a1.00', 'hys_a2.00'):
            np.savetxt(os.path.join(OUT, name + '_wave.csv'), d[d[:, 0] > d[-1, 0] - 3e-3][::20], delimiter=',')
        print(name, round(r['p_w'], 4), 'W thd', round(r['thd_pct'], 3), '%', flush=True)
        return r


    if os.environ.get('ONLY'):  # e.g. ONLY=hys_f500,hys_f2000
        jobs = [j for j in jobs if j[0] in os.environ['ONLY'].split(',')]
    with ThreadPoolExecutor(max_workers=18) as ex:
        res = [r for r in ex.map(work, jobs) if r]
    json.dump(res, open(os.path.join(OUT, os.environ.get('RES', 'results.json')), 'w'), indent=1)
