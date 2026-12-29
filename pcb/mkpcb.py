"""Build one 80x50 mm, 2-layer, through-hole board with KiCad's pcbnew + Freerouting.

usage (KiCad python):  python mkpcb.py BOARD OUTDIR [--noroute]
Board definitions live in boards.py (parts: ref, footprint key, value, x, y, rot, {pad: net}).
"""
import os
import subprocess
import sys

import wx
_app = wx.App(False)   # ExportSpecctraDSN hangs without a wx app
import pcbnew
from boards import BOARDS, FP

KLIB = r'C:\Program Files\KiCad\10.0\share\kicad\footprints'
JAVA = r'C:\prog\pcbtools\jdk-25.0.5.1+2\bin\java.exe'
FR = r'C:\prog\pcbtools\freerouting.jar'
W, H = 80.0, 50.0
OX, OY = 100.0, 100.0           # board origin in KiCad coordinates
mm = pcbnew.FromMM


def P(x, y):
    return pcbnew.VECTOR2I(mm(OX + x), mm(OY + y))



def place_refs(b):
    """Put each silkscreen reference where it hits no pad, no other reference and stays on the board.
    Candidates: body centre, above, below, left, right of the courtyard."""
    T = pcbnew.ToMM
    pads = []
    for f in b.GetFootprints():
        for p in f.Pads():
            bb = p.GetBoundingBox()
            pads.append((T(bb.GetLeft()) - 0.35, T(bb.GetTop()) - 0.35, T(bb.GetRight()) + 0.35, T(bb.GetBottom()) + 0.35))
    taken = []
    def hit(r, boxes):
        return any(r[0] < q[2] and r[2] > q[0] and r[1] < q[3] and r[3] > q[1] for q in boxes)
    fps = sorted(b.GetFootprints(), key=lambda f: -T(f.GetCourtyard(pcbnew.F_CrtYd).BBox().GetWidth()))
    for f in fps:
        t = f.Reference()
        if not t.IsVisible():
            continue
        t.SetTextAngleDegrees(0)
        bb = f.GetCourtyard(pcbnew.F_CrtYd).BBox()
        x0, y0, x1, y1 = T(bb.GetLeft()), T(bb.GetTop()), T(bb.GetRight()), T(bb.GetBottom())
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        hw, hh = 0.5 * len(t.GetText()) + 0.2, 0.7
        cands = [(cx, cy), (cx, y0 - 0.9), (cx, y1 + 0.9), (x0 - hw - 0.3, cy), (x1 + hw + 0.3, cy),
                 (x0 + hw, y0 - 0.9), (x1 - hw, y0 - 0.9), (x0 + hw, y1 + 0.9), (x1 - hw, y1 + 0.9)]
        best = None
        for px, py in cands:
            r = (px - hw, py - hh, px + hw, py + hh)
            if r[0] < OX + 0.8 or r[1] < OY + 0.8 or r[2] > OX + W - 0.8 or r[3] > OY + H - 0.8:
                continue
            if hit(r, pads) or hit(r, taken):
                continue
            best = (px, py, r); break
        if best is None:
            px, py = cx, cy; best = (px, py, (px - hw, py - hh, px + hw, py + hh))
            print('ref crowded:', f.GetReference())
        t.SetPosition(pcbnew.VECTOR2I(mm(best[0]), mm(best[1])))
        taken.append(best[2])


def build(name, out, route=True):
    spec = BOARDS[name]
    b = pcbnew.BOARD()
    b.SetCopperLayerCount(2)
    ds = b.GetDesignSettings()
    ds.m_TrackMinWidth = mm(0.3)
    ds.m_MinClearance = mm(0.25)
    ds.m_HolesMinimumDiameter = mm(0.3)
    ds.m_ViasMinSize = mm(0.6)

    # outline with 2 mm corner radius
    r = 2.0
    segs = [((r, 0), (W - r, 0)), ((W, r), (W, H - r)), ((W - r, H), (r, H)), ((0, H - r), (0, r))]
    for a, c in segs:
        s = pcbnew.PCB_SHAPE(b, pcbnew.SHAPE_T_SEGMENT)
        s.SetLayer(pcbnew.Edge_Cuts); s.SetStart(P(*a)); s.SetEnd(P(*c)); s.SetWidth(mm(0.1)); b.Add(s)
    import math
    for cx, cy, a0 in ((r, r, 180), (W - r, r, 270), (W - r, H - r, 0), (r, H - r, 90)):
        pts = [(cx + r * math.cos(math.radians(a0 + k * 45)), cy + r * math.sin(math.radians(a0 + k * 45))) for k in (0, 1, 2)]
        s = pcbnew.PCB_SHAPE(b, pcbnew.SHAPE_T_ARC)
        s.SetLayer(pcbnew.Edge_Cuts); s.SetArcGeometry(P(*pts[0]), P(*pts[1]), P(*pts[2])); s.SetWidth(mm(0.1)); b.Add(s)

    # nets
    nets = {}
    allnets = sorted({n for p in spec['parts'] for n in p[6].values()})
    for n in allnets:
        ni = pcbnew.NETINFO_ITEM(b, n)
        b.Add(ni)
        nets[n] = ni

    # net classes: power nets wide
    ns = ds.m_NetSettings
    dflt = ns.GetDefaultNetclass()
    dflt.SetTrackWidth(mm(0.5)); dflt.SetClearance(mm(0.3)); dflt.SetViaDiameter(mm(1.0)); dflt.SetViaDrill(mm(0.5))
    pw = pcbnew.NETCLASS('Power')
    pw.SetTrackWidth(mm(1.2)); pw.SetClearance(mm(0.3)); pw.SetViaDiameter(mm(1.4)); pw.SetViaDrill(mm(0.8))
    ns.SetNetclass('Power', pw)
    for n in spec.get('power', []):
        ns.SetNetclassPatternAssignment(n, 'Power')

    # footprints
    for ref, key, val, x, y, rot, pads in spec['parts']:
        lib, fpn = FP[key]
        f = pcbnew.FootprintLoad(os.path.join(KLIB, lib + '.pretty'), fpn)
        if f is None:
            raise SystemExit(f'missing footprint {fpn}')
        f.SetReference(ref)
        f.SetValue(val)
        f.SetPosition(P(x, y))
        f.SetOrientationDegrees(rot)
        f.Value().SetVisible(key != 'MH')   # values live on F.Fab (assembly drawing)
        f.Value().SetLayer(pcbnew.F_Fab)
        f.Value().SetTextSize(pcbnew.VECTOR2I(mm(0.9), mm(0.9)))
        for g in list(f.GraphicalItems()):          # some jacks carry an Edge.Cuts sketch of the board edge
            if g.GetLayer() == pcbnew.Edge_Cuts:
                f.Remove(g)
        f.Reference().SetTextSize(pcbnew.VECTOR2I(mm(1.0), mm(1.0)))
        f.Reference().SetTextThickness(mm(0.15))
        if key == 'AJACK':                  # PJ-307: 0.8x1.5 mm slots, plus the two switch pins TN / RN
            for p in list(f.Pads()):
                if p.GetNumber() in ('T', 'R', 'S'):
                    wide = p.GetNumber() == 'S'
                    p.SetSize(pcbnew.VECTOR2I(mm(2.3), mm(1.6)) if wide else pcbnew.VECTOR2I(mm(1.6), mm(2.3)))
                    p.SetDrillSize(pcbnew.VECTOR2I(mm(1.5), mm(0.8)) if wide else pcbnew.VECTOR2I(mm(0.8), mm(1.5)))
                if p.GetNumber() in ('T', 'R'):
                    q = pcbnew.PAD(p); q.SetNumber(p.GetNumber() + 'N')
                    q.SetFPRelativePosition(pcbnew.VECTOR2I(mm(2.5 if p.GetNumber() == 'T' else -2.5), mm(-5)))
                    f.Add(q)
        b.Add(f)
        seen = set()
        for p in f.Pads():
            num = p.GetNumber()
            if num in pads:
                p.SetNet(nets[pads[num]]); seen.add(num)
        miss = set(pads) - seen
        if miss:
            raise SystemExit(f'{ref}: pads {miss} not in footprint')
        if key == 'MH':
            f.Reference().SetVisible(False)


    if spec.get('ref_center'):
        place_refs(b)

    # silkscreen title + connector labels
    def silk(txt, x, y, size=1.2, layer=pcbnew.F_SilkS, bold=True):
        t = pcbnew.PCB_TEXT(b)
        t.SetText(txt); t.SetPosition(P(x, y)); t.SetLayer(layer)
        t.SetTextSize(pcbnew.VECTOR2I(mm(size), mm(size))); t.SetTextThickness(mm(size * 0.15)); t.SetBold(bold)
        if layer == pcbnew.B_SilkS:
            t.SetMirrored(True)
        b.Add(t)
    for txt, x, y, sz in spec.get('silk', []):
        silk(txt, x, y, sz)

    base = os.path.join(out, name)
    pcbnew.SaveBoard(base + '_placed.kicad_pcb', b)
    if not route:
        return b

    # route: DSN -> Freerouting -> SES
    dsn, ses = base + '.dsn', base + '.ses'
    pcbnew.ExportSpecctraDSN(b, dsn)
    cmd = [JAVA, '-jar', FR, '-de', dsn, '-do', ses, '-mp', '40', '-mt', '1', '--gui.enabled=false']
    print('freerouting...', flush=True)
    subprocess.run(cmd, check=True, timeout=1800, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    pcbnew.ImportSpecctraSES(b, ses)

    pcbnew.SaveBoard(base + '_traces.kicad_pcb', b)   # routed, before the pour (for the wiring picture)
    # GND pour on both layers
    for layer in (pcbnew.F_Cu, pcbnew.B_Cu):
        z = pcbnew.ZONE(b)
        z.SetLayer(layer); z.SetNet(nets['GND'])
        z.SetLocalClearance(mm(0.4)); z.SetMinThickness(mm(0.3))
        z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
        z.SetThermalReliefGap(mm(0.4)); z.SetThermalReliefSpokeWidth(mm(0.6))
        z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
        ol = z.Outline(); ol.NewOutline()
        for x, y in ((0.5, 0.5), (W - 0.5, 0.5), (W - 0.5, H - 0.5), (0.5, H - 0.5)):
            ol.Append(mm(OX + x), mm(OY + y))
        b.Add(z)
    pcbnew.ZONE_FILLER(b).Fill(b.Zones())
    pcbnew.SaveBoard(base + '.kicad_pcb', b)
    return b


if __name__ == '__main__':
    build(sys.argv[1], sys.argv[2], route='--noroute' not in sys.argv)
    print('ok')
import os as _o, sys as _s
_s.stdout.flush()
_o._exit(0)
