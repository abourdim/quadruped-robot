# Quadruped 8-servo controller: ESP32-C3 Super Mini + PCA9685, one 18650 cell (DW01A protected) with USB-C charger (BQ24075 power path),
# TPS61089 5.2 V boost for servos, AP2112K 3.3 V LDO for logic.
R0603 = 'Resistor_SMD:R_0603_1608Metric'
C0603 = 'Capacitor_SMD:C_0603_1608Metric'
C0805 = 'Capacitor_SMD:C_0805_2012Metric'
C1206 = 'Capacitor_SMD:C_1206_3216Metric'
CPE = 'Capacitor_SMD:CP_Elec_8x10.5'
HDR3 = 'Connector_PinHeader_2.54mm:PinHeader_1x03_P2.54mm_Vertical'
LED = 'LED_SMD:LED_0603_1608Metric'

PARTS = []
def P(ref, lib, val, fp, pos, nets, **extra): PARTS.append((ref, lib, val, fp, pos, nets, extra))
def R(ref, val, a, b, pos): P(ref, 'Device:R', val, R0603, pos, {'1': a, '2': b})
def C(ref, val, a, b, pos, fp=C0603): P(ref, 'Device:C', val, fp, pos, {'1': a, '2': b})
def CP(ref, val, a, b, pos): P(ref, 'Device:C_Polarized', val, CPE, pos, {'1': a, '2': b})
G = 'GND'

# ---------------- 1S battery input: 18650 cell, DW01A protection, reverse protection, on/off switch ----------------
# Same inputs as the pwr_18650_ip5306 board: a JST PH 2.0 lead (J1) or a 2.54 mm screw terminal (J12), pin 1 = +.
# Use one at a time. JST PH is rated 2 A, the terminal 6 A; the boost current limit below keeps the battery near 2 A.
BATJ = {'1': 'BAT_IN', '2': 'BAT_N'}
P('J1', 'Connector_Generic:Conn_01x02', 'JST PH BAT', 'Connector_JST:JST_PH_S2B-PH-K_1x02_P2.00mm_Horizontal',
  (25.4, 35.56), BATJ)
P('J12', 'Connector_Generic:Conn_01x02', 'PHOENIX BAT', 'TerminalBlock_Phoenix:TerminalBlock_Phoenix_MPT-0,5-2-2.54_1x02_P2.54mm_Horizontal',
  (25.4, 50.8), BATJ)
# Cell protection in the minus lead, as on the power board: DW01A + dual N-FET (8205A). Over-charge 4.30 V,
# over-discharge 2.5 V, over-current 150 mV across both FETs (~3 A), short circuit.
P('U6', 'Battery_Management:DW01A', 'DW01A', 'Package_TO_SOT_SMD:SOT-23-6', (45.72, 96.52),
  {'5': 'DW_VCC', '6': 'BAT_N', '1': 'DW_OD', '3': 'DW_OC', '2': 'DW_CS', '4': None})
R('R33', '100', 'BAT_IN', 'DW_VCC', (30.48, 88.9))
C('C23', '100nF', 'DW_VCC', 'BAT_N', (30.48, 101.6))
R('R34', '1k', 'DW_CS', G, (66.04, 83.82))
P('Q2', 'BattParts:FS8205A', '8205A', 'Package_SO:TSSOP-8_4.4x3mm_P0.65mm', (68.58, 101.6),
  {'2': 'BAT_N', '3': 'BAT_N', '4': 'DW_OD', '5': 'DW_OC', '6': G, '7': G, '1': 'PROT_D', '8': 'PROT_D'})
# Q1: P-FET for reverse-battery protection. Its gate sees only the cell voltage (3.0-4.2 V), so it must be
# specified at low gate drive: DMP2022LSS, Vgs(th) -0.6..-1.1 V, 16 mOhm @ -4.5 V, 22 mOhm @ -2.5 V (same SO-8 pinout).
P('Q1', 'Transistor_FET:FDS9435A', 'DMP2022LSS', 'Package_SO:SOIC-8_3.9x4.9mm_P1.27mm', (50.8, 33.02),
  {'4': 'Q1_G', **{k: 'BAT_IN' for k in '5678'}, **{k: 'VBAT' for k in '123'}})
R('R1', '10k', 'Q1_G', G, (50.8, 45.72))
# On/off: SW1 (SK12D07VG4, 0.5 A) only drives gates, as on the power board. ON (COM-1): Q3 connects the boost to the
# battery and LDO_EN stays high. OFF (COM-2): Q3 off, 3.3 V LDO off. The charger stays on VBAT, so the cell charges
# from USB with the switch off.
# Q3 carries only the boost input (<= 2.9 A peak, ~2.2 A average): AO3401A, 60 mOhm @ -4.5 V, 85 mOhm @ -2.5 V.
P('Q3', 'Transistor_FET:AO3401A', 'AO3401A', 'Package_TO_SOT_SMD:SOT-23', (73.66, 33.02),
  {'1': 'SW_ON', '2': 'VBAT', '3': 'VBST'})
R('R35', '100k', 'VBAT', 'SW_ON', (73.66, 45.72))
P('SW1', 'BattParts:SK12D07VG4', 'SK12D07VG4', 'BattParts:SK12D07VG4', (63.5, 134.62),
  {'1': 'SW_ON', '2': 'LDO_EN', 'COM': G})
R('R36', '100k', 'SYS', 'LDO_EN', (40.64, 127.0))
CP('C1', '470uF 10V', 'VBAT', G, (81.28, 55.88))     # battery-side bulk; the boost limits its own input current
R('R2', '100k', 'VBAT', 'VBAT_SENSE', (25.4, 91.44))
R('R3', '100k', 'VBAT_SENSE', G, (40.64, 91.44))
C('C2', '100nF', 'VBAT_SENSE', G, (55.88, 91.44))

# ---------------- USB-C (charging only) + charger with power path (BQ24075) ----------------
# Power-only 6-pin USB-C (HRO TYPE-C-31-M-17, as on the power board): VBUS, GND and the two CC pins
P('J2', 'Connector:USB_C_Receptacle_PowerOnly_6P', 'USB-C 6P', 'Connector_USB:USB_C_Receptacle_HRO_TYPE-C-31-M-17',
  (40.64, 132.08),
  {'A9': 'VBUS', 'B9': 'VBUS', 'A5': 'CC1', 'B5': 'CC2', 'A12': G, 'B12': G, 'S1': G})
R('R4', '5.1k', 'CC1', G, (76.2, 119.38))
R('R5', '5.1k', 'CC2', G, (88.9, 119.38))
P('U1', 'Battery_Management:BQ24075RGT', 'BQ24075RGT', 'Package_DFN_QFN:VQFN-16-1EP_3x3mm_P0.5mm_EP1.6x1.6mm_ThermalVias',
  (147.32, 66.04),
  {'13': 'VBUS', '17': G, '8': G, '10': 'SYS', '11': 'SYS', '2': 'VBAT', '3': 'VBAT', '1': 'TS',
   '7': 'PGOOD', '9': 'CHG', '15': G, '4': G, '14': None, '6': G, '5': 'SYS', '12': 'ILIM', '16': 'ISET'})
C('C3', '10uF 10V', 'VBUS', G, (129.54, 38.1), C0805)
C('C4', '10uF 10V', 'SYS', G, (172.72, 38.1), C0805)
C('C5', '10uF 10V', 'VBAT', G, (185.42, 38.1), C0805)
R('R6', '1.1k', 'ILIM', G, (114.3, 88.9))       # input current limit ~1.4 A (K_ILIM 1550 / R)
R('R7', '910', 'ISET', G, (124.46, 99.06))      # charge current ~1 A (K_ISET 890 / R)
R('R8', '10k', 'TS', G, (172.72, 88.9))         # no NTC: fixed 10k keeps TS in range
R('R9', '1k', 'SYS', 'LED_CHG_A', (190.5, 63.5))
P('D1', 'Device:LED', 'Red CHG', LED, (203.2, 76.2), {'2': 'LED_CHG_A', '1': 'CHG'})
R('R10', '1k', 'SYS', 'LED_PG_A', (226.06, 63.5))
P('D2', 'Device:LED', 'Green USB', LED, (238.76, 76.2), {'2': 'LED_PG_A', '1': 'PGOOD'})

# ---------------- 5.2 V servo boost (TPS61089, resistor-set peak switch current limit) ----------------
P('U2', 'Regulator_Switching:TPS61089', 'TPS61089', 'Package_DFN_QFN:Texas_VQFN-RNR0011A-11', (281.94, 60.96),
  {'11': 'SW_BST', '10': 'BST_BOOT', '1': 'BST_FSW', '9': 'VBST', '7': 'SERVO_EN', '5': G,
   '6': 'VSERVO', '3': 'BST_FB', '4': 'BST_COMP', '8': 'BST_ILIM', '2': 'BST_VCC'})
P('L1', 'Device:L', '1.5uH 9A', 'Inductor_SMD:L_Bourns_SRP7028A_7.3x6.6mm', (254.0, 30.48), {'1': 'VBST', '2': 'SW_BST'})
C('C6', '22uF 10V', 'VBST', G, (236.22, 38.1), C1206)
C('C7', '22uF 10V', 'VBST', G, (246.38, 50.8), C1206)
C('C8', '100nF', 'BST_BOOT', 'SW_BST', (256.54, 71.12))
R('R11', '301k', 'BST_FSW', 'SW_BST', (241.3, 99.06))     # fsw 500 kHz, FSW-to-SW per datasheet
R('R12', '100k', 'SERVO_EN', G, (254.0, 96.52))
R('R13', '330k', 'VSERVO', 'BST_FB', (304.8, 30.48))     # Vout = 1.212 V x (1 + 330k/100k) = 5.2 V
R('R14', '100k', 'BST_FB', G, (314.96, 40.64))
R('R15', '6.8k', 'BST_COMP', 'BST_RC', (325.12, 66.04))
C('C9', '22nF', 'BST_RC', G, (350.52, 81.28))
C('C10', '47pF', 'BST_COMP', G, (337.82, 66.04))
R('R16', '360k', 'BST_ILIM', G, (304.8, 81.28))          # peak switch current limit 1030000 / 360k = 2.9 A typ (127k = 8.1 A)
# 2.9 A peak is about 2.2 A average from the cell (1.4 A ripple at 3.7 V), under the DW01A trip (~3 A) and near the
# JST PH rating. The servo rail gets about 1.4 A at 5.2 V before it sags.
C('C11', '2.2uF', 'BST_VCC', G, (292.1, 96.52))
C('C12', '22uF 10V', 'VSERVO', G, (355.6, 38.1), C1206)
C('C13', '22uF 10V', 'VSERVO', G, (365.76, 38.1), C1206)
C('C14', '22uF 10V', 'VSERVO', G, (375.92, 38.1), C1206)
CP('C15', '470uF 10V', 'VSERVO', G, (391.16, 38.1))

# ---------------- 3.3 V LDO from SYS (USB or battery) ----------------
P('U3', 'Regulator_Linear:AP2112K-3.3', 'AP2112K-3.3', 'Package_TO_SOT_SMD:SOT-23-5', (152.4, 132.08),
  {'1': 'SYS', '3': 'LDO_EN', '2': G, '4': None, '5': '+3V3'})
C('C16', '1uF', 'SYS', G, (132.08, 144.78))
C('C17', '10uF 10V', '+3V3', G, (172.72, 144.78), C0805)

# ---------------- ESP32-C3 Super Mini (plug-in, on 2x 1x8 female headers) ----------------
# Programmed through its own USB-C. Powered from the board's 3.3 V LDO into its 3V3 pin; its 5V pin is left
# open so a PC on the Super Mini's USB never back-feeds the charger. LED (IO8), BOOT (IO9), RESET are on it.
P('U5', 'RobotParts:ESP32-C3_SuperMini', 'ESP32-C3 Super Mini', 'RobotParts:ESP32-C3_SuperMini_Socket', (238.76, 172.72),
  {'1': None, '2': G, '3': '+3V3', '4': 'I2C_SDA', '5': 'IO3', '6': 'IO2', '7': 'VBAT_SENSE', '8': None,
   '9': 'I2C_SCL', '10': 'SERVO_EN', '11': 'PCA_OE', '12': None, '13': None, '14': None,
   '15': 'IO20', '16': 'IO21'})
C('C18', '10uF 10V', '+3V3', G, (185.42, 223.52), C0805)
C('C19', '100nF', '+3V3', G, (195.58, 223.52))
R('R21', '10k', '+3V3', 'IO2', (259.08, 223.52))
R('R22', '4.7k', '+3V3', 'I2C_SDA', (271.78, 223.52))
R('R23', '4.7k', '+3V3', 'I2C_SCL', (284.48, 223.52))
R('R24', '10k', '+3V3', 'PCA_OE', (297.18, 223.52))   # outputs disabled until firmware pulls OE low
P('J11', 'Connector_Generic:Conn_01x08', 'AUX', 'Connector_PinHeader_2.54mm:PinHeader_1x08_P2.54mm_Vertical',
  (284.48, 254.0), {'1': '+3V3', '2': G, '3': 'I2C_SDA', '4': 'I2C_SCL', '5': 'IO2', '6': 'IO3', '7': 'IO20', '8': 'IO21'})

# ---------------- PCA9685 16-ch PWM, 8 servos ----------------
P('U4', 'Driver_LED:PCA9685PW', 'PCA9685PW', 'Package_SO:TSSOP-28_4.4x9.7mm_P0.65mm', (330.2, 152.4),
  {'26': 'I2C_SCL', '27': 'I2C_SDA', '25': G, '23': 'PCA_OE', '1': G, '2': G, '3': G, '4': G, '5': G, '24': G,
   '28': '+3V3', '14': G, **{str(6 + i): f'PWM{i + 1}' for i in range(8)},
   **{n: None for n in ('15', '16', '17', '18', '19', '20', '21', '22')}})
C('C21', '100nF', '+3V3', G, (304.8, 114.3))
C('C22', '10uF 10V', '+3V3', G, (294.64, 114.3), C0805)
LEGS = ['FL HIP', 'FL KNEE', 'RL HIP', 'RL KNEE', 'FR HIP', 'FR KNEE', 'RR HIP', 'RR KNEE']
for i in range(8):
    n = i + 1
    y = 104.14 + i * 15.24
    R(f'R{24 + n}', '220', f'PWM{n}', f'SRV{n}_SIG', (365.76 if n % 2 else 378.46, y))
    P(f'J{2 + n}', 'Connector_Generic:Conn_01x03', f'S{n} {LEGS[i]}', HDR3, (396.24, y),
      {'1': G, '2': 'VSERVO', '3': f'SRV{n}_SIG'})

for i in range(4):
    P(f'H{i + 1}', 'Mechanical:MountingHole', 'M3', 'MountingHole:MountingHole_3.2mm_M3', (30.48 + i * 12.7, 215.9), {})

PWR_FLAGS = ['BAT_IN', 'GND', 'VBUS', 'BAT_N', 'VBST', 'DW_VCC']
FLAG_Y = 241.3
PROJ = 'quadruped_controller'
TITLE = 'Quadruped 8-Servo Controller'
SUBTITLE = 'ESP32-C3 Super Mini (socketed) + PCA9685, one 18650 cell with USB-C charger'
NOTE_POS = (25.4, 254.0)
NOTES = [
    'Quadruped 8-servo controller - ESP32-C3 + PCA9685 (I2C 0x40), one 18650 cell 3.0-4.2 V, USB-C charging.',
    'Battery: JST PH 2.0 (J1) or 2.54 mm terminal (J12), pin 1 = +, one at a time. DW01A + 8205A protect the cell (4.30 V / 2.5 V / ~3 A).',
    'SW1 on/off: ON turns on Q3 (boost input) and the 3.3 V LDO. OFF leaves only the charger on the cell, so USB still charges it.',
    'Charger BQ24075: input limit ~1.4 A (R6), charge current ~1 A (R7), power path OUT=SYS feeds the 3.3 V LDO.',
    'Servo rail: TPS61089 boost, VBST -> 5.2 V. Enabled by SERVO_EN (IO6), 100k pull-down. Note: when off, rail = VBST - diode.',
    'PCA_OE (IO7) has 10k pull-up: PWM outputs stay off until firmware drives it low.',
    'VBAT_SENSE = VBAT / 2 on IO1 (ADC1_CH1). I2C SDA=IO4 SCL=IO5. Board USB-C = charging only; program via the Super Mini USB-C.',
    'Boost: fsw 500 kHz (R11 301k FSW-SW), peak current limit 2.9 A (R16 360k): ~2.2 A from the cell, under the DW01A trip.',
]
