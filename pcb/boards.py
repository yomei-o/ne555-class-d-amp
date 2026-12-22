"""Part placement + nets for the four 80x50 mm boards.

Each part: (ref, footprint key, value, x, y, rotation_deg, {pad: net}); x/y = footprint origin (pad 1 for most)
in board mm, origin at the top-left corner. Pads not listed stay unconnected.
"""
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
    'TO92': ('Package_TO_SOT_THT', 'TO-92_Inline_Wide'),
    'DO41': ('Diode_THT', 'D_DO-41_SOD81_P10.16mm_Horizontal'),
    'POT': ('Potentiometer_THT', 'Potentiometer_Alps_RK09K_Single_Vertical'),
    'MH': ('MountingHole', 'MountingHole_3.2mm_M3'),
}

MH = [('H1', 'MH', 'M3', 3.5, 3.5, 0, {}), ('H2', 'MH', 'M3', 76.5, 3.5, 0, {}),
      ('H3', 'MH', 'M3', 3.5, 46.5, 0, {}), ('H4', 'MH', 'M3', 76.5, 46.5, 0, {})]

BOARDS = {}

# ------------------------------------------------------------------ reference (article) circuit
# Split supply: jack + = VP (+6 V), jack - = VN (-6 V), mid point = GND.
BOARDS['reference'] = {
    'power': ['VP', 'VN', 'GND', 'EM', 'FN', 'SPK'],
    'parts': MH + [
        ('J1', 'DCJACK', 'DC 12V', 14.5, 12.0, 0, {'1': 'VP', '2': 'VN'}),
        ('J2', 'AJACK', '3.5mm', 6.3, 33.0, 270, {'T': 'AIN', 'S': 'GND'}),
        ('J3', 'TB2', 'SP 22Ω', 74.2, 22.0, 270, {'1': 'SPK', '2': 'GND'}),
        ('C1', 'CP10', '1000µF 16V', 20.0, 8.0, 0, {'1': 'VP', '2': 'GND'}),
        ('C2', 'CP10', '1000µF 16V', 20.0, 21.0, 0, {'1': 'GND', '2': 'VN'}),
        ('R1', 'R', '2kΩ', 30.0, 5.0, 0, {'1': 'VP', '2': 'GND'}),
        ('R2', 'R', '2kΩ', 30.0, 28.0, 0, {'1': 'GND', '2': 'VN'}),
        ('U1', 'DIP8', 'NE555', 40.0, 14.0, 0, {'1': 'VN', '2': 'TRIG', '3': 'OUT', '4': 'VP', '5': 'CV', '6': 'VP', '7': 'DIS', '8': 'VP'}),
        ('R4', 'R', '20kΩ', 36.0, 32.0, 0, {'1': 'VP', '2': 'DIS'}),
        ('R3', 'R', '20kΩ', 36.0, 36.0, 0, {'1': 'DIS', '2': 'TRIG'}),
        ('C3', 'CD', '22nF', 36.0, 40.5, 0, {'1': 'TRIG', '2': 'VN'}),
        ('C6', 'CP5', '1µF', 18.0, 34.0, 0, {'1': 'CV', '2': 'AIN'}),
        ('R5', 'R', '10kΩ', 50.0, 32.0, 0, {'1': 'OUT', '2': 'VN'}),
        ('Q1', 'TO92', 'BC547B', 55.0, 12.0, 0, {'1': 'VP', '2': 'OUT', '3': 'EM'}),
        ('Q2', 'TO92', 'BC557B', 55.0, 20.0, 0, {'1': 'VN', '2': 'OUT', '3': 'EM'}),
        ('R6', 'R', '20Ω', 50.0, 36.0, 0, {'1': 'EM', '2': 'FN'}),
        ('C5', 'CP5', '4.7µF (無極性)', 63.0, 40.5, 0, {'1': 'FN', '2': 'GND'}),
        ('C4', 'CP63', '220µF 16V', 64.0, 22.0, 0, {'1': 'FN', '2': 'SPK'}),
    ],
    'silk': [('NE555 D級アンプ（記事の回路）', 40.0, 47.5, 1.2), ('12V', 8.0, 20.5, 1.0), ('IN', 6.5, 41.5, 1.0), ('SP', 76.0, 31.0, 1.0)],
}
