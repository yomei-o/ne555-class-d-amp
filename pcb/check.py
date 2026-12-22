"""Courtyard overlap / off-board check for a placed board. usage: python check.py file.kicad_pcb"""
import sys, pcbnew
b = pcbnew.LoadBoard(sys.argv[1])
t = pcbnew.ToMM
cy = {}
for f in b.GetFootprints():
    s = f.GetCourtyard(pcbnew.F_CrtYd)
    cy[f.GetReference()] = s
    bb = s.BBox()
    x0, y0, x1, y1 = t(bb.GetLeft()) - 100, t(bb.GetTop()) - 100, t(bb.GetRight()) - 100, t(bb.GetBottom()) - 100
    pads = ' '.join(f'{p.GetNumber()}({t(p.GetPosition().x)-100:.1f},{t(p.GetPosition().y)-100:.1f})' for p in f.Pads() if p.GetNumber())
    flag = ' OFFBOARD' if x0 < -0.5 or y0 < -0.5 or x1 > 80.5 or y1 > 50.5 else ''
    print(f'{f.GetReference():4s} x[{x0:5.1f},{x1:5.1f}] y[{y0:5.1f},{y1:5.1f}]{flag}  {pads}')
refs = sorted(cy)
for i, a in enumerate(refs):
    for c in refs[i + 1:]:
        sa, sc = cy[a], cy[c]
        if sa.OutlineCount() and sc.OutlineCount() and sa.Collide(sc.COutline(0)) if hasattr(sa, 'Collide') else False:
            print('OVERLAP', a, c)
        else:
            x = sa.CloneDropTriangulation(); x.BooleanIntersection(sc)
            if x.OutlineCount() and x.Area() > 0:
                print('OVERLAP', a, c, round(x.Area() / 1e12, 2), 'mm2')
import os as _o, sys as _s
_s.stdout.flush()
_o._exit(0)
