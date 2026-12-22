import pcbnew, sys
L = r'C:\Program Files\KiCad\10.0\share\kicad\footprints'
FP = {
 'DCJACK': ('Connector_BarrelJack', 'BarrelJack_Horizontal'),
 'AJACK': ('Connector_Audio', 'Jack_3.5mm_CUI_SJ1-3523N_Horizontal'),
 'TB2': ('TerminalBlock_Phoenix', 'TerminalBlock_Phoenix_MKDS-1,5-2-5.08_1x02_P5.08mm_Horizontal'),
 'DIP8': ('Package_DIP', 'DIP-8_W7.62mm'),
 'R': ('Resistor_THT', 'R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal'),
 'R7': ('Resistor_THT', 'R_Axial_DIN0207_L6.3mm_D2.5mm_P7.62mm_Horizontal'),
 'CD': ('Capacitor_THT', 'C_Disc_D5.0mm_W2.5mm_P5.00mm'),
 'CF': ('Capacitor_THT', 'C_Rect_L7.2mm_W3.5mm_P5.00mm_FKS2_FKP2_MKS2_MKP2'),
 'CP5': ('Capacitor_THT', 'CP_Radial_D5.0mm_P2.00mm'),
 'CP63': ('Capacitor_THT', 'CP_Radial_D6.3mm_P2.50mm'),
 'CP8': ('Capacitor_THT', 'CP_Radial_D8.0mm_P3.50mm'),
 'CP10': ('Capacitor_THT', 'CP_Radial_D10.0mm_P5.00mm'),
 'CP125': ('Capacitor_THT', 'CP_Radial_D12.5mm_P5.00mm'),
 'L10': ('Inductor_THT', 'L_Radial_D10.0mm_P5.00mm_Fastron_07P'),
 'TO126': ('Package_TO_SOT_THT', 'TO-126-3_Vertical'),
 'TO220': ('Package_TO_SOT_THT', 'TO-220-3_Vertical'),
 'TO92': ('Package_TO_SOT_THT', 'TO-92_Inline'),
 'DO41': ('Diode_THT', 'D_DO-41_SOD81_P10.16mm_Horizontal'),
 'POT': ('Potentiometer_THT', 'Potentiometer_Alps_RK09K_Single_Vertical'),
 'MH': ('MountingHole', 'MountingHole_3.2mm_M3'),
}
for k, (lib, name) in FP.items():
    f = pcbnew.FootprintLoad(L + '\\' + lib + '.pretty', name)
    if f is None:
        print(k, 'MISSING', name); continue
    bb = f.GetCourtyard(pcbnew.F_CrtYd).BBox() if f.GetCourtyard(pcbnew.F_CrtYd).OutlineCount() else f.GetBoundingBox(False)
    t = pcbnew.ToMM
    pads = ' '.join(f'{p.GetNumber()}@({t(p.GetPosition().x):.2f},{t(p.GetPosition().y):.2f})' for p in f.Pads())
    print(f'{k:6s} crt x[{t(bb.GetLeft()):.2f},{t(bb.GetRight()):.2f}] y[{t(bb.GetTop()):.2f},{t(bb.GetBottom()):.2f}]  {pads}')
import os as _o, sys as _s
_s.stdout.flush()
_o._exit(0)
