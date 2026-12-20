# Quadruped 8-servo controller, simple 2-cell version for hand soldering: two 18650 cells in series (2S, 6.0-8.4 V),
# LM2596S-5.0 buck for the 5 V servo rail, AP2112K 3.3 V LDO from the 5 V for the logic, ESP32-C3 Super Mini +
# PCA9685. No charger and no protection IC: charge the cells outside the robot. Every part is hand-solderable
# (0805 / 1206 hand-solder pads, SOT-23, SMA, TO-263; the PCA9685 is a 0.65 mm TSSOP).
R0805 = 'Resistor_SMD:R_0805_2012Metric_Pad1.20x1.40mm_HandSolder'
C0805 = 'Capacitor_SMD:C_0805_2012Metric_Pad1.18x1.45mm_HandSolder'
CP63 = 'Capacitor_SMD:CP_Elec_6.3x7.7'
HDR3 = 'Connector_PinHeader_2.54mm:PinHeader_1x03_P2.54mm_Vertical'
LED = 'LED_SMD:LED_0805_2012Metric_Pad1.15x1.40mm_HandSolder'

# LCSC numbers: the parts already in the workshop stock where one fits, else an LCSC part to buy
OWN = {('R', '100k'): 'C149504', ('R', '200k'): 'C139906', ('R', '10k'): 'C2930231', ('R', '4.7k'): 'C17673',
       ('R', '1k'): 'C17513', ('C', '100nF'): 'C314285', ('C', '1uF'): 'C344178', ('C', '10uF'): 'C386085'}
PARTS = []
def P(ref, lib, val, fp, pos, nets, **extra): PARTS.append((ref, lib, val, fp, pos, nets, extra))
def R(ref, val, a, b, pos=(0, 0)): P(ref, 'Device:R', val, R0805, pos, {'1': a, '2': b}, LCSC=OWN[('R', val)])
def C(ref, val, a, b, pos=(0, 0)): P(ref, 'Device:C', val, C0805, pos, {'1': a, '2': b}, LCSC=OWN[('C', val.split()[0])])
G = 'GND'

# ---------------- 2 x 18650 in series, on-board holders ----------------
# BT1 = top cell (+ = VBAT), BT2 = bottom cell (- = GND); BAT_M joins them at the right-hand end.
P('BT1', 'Device:Battery_Cell', '18650 top', 'BattParts:BatteryHolder_18650_Universal', (0, 0),
  {'1': 'VBAT', '2': 'BAT_M'}, LCSC='C5290175 or C49215505 or C5339083')
P('BT2', 'Device:Battery_Cell', '18650 bottom', 'BattParts:BatteryHolder_18650_Universal', (0, 0),
  {'1': 'BAT_M', '2': G}, LCSC='C5290175 or C49215505 or C5339083')
# battery sense: VBAT / 3 on IO1 (2.8 V at 8.4 V)
R('R2', '200k', 'VBAT', 'VBAT_SENSE')
R('R3', '100k', 'VBAT_SENSE', G)
C('C6', '100nF', 'VBAT_SENSE', G)

# ---------------- LM2596S-5.0: 5 V, up to 3 A, for the servos and the 3.3 V LDO ----------------
# Datasheet fixed-5 V circuit: 33 uH, Schottky catch diode, FB on the output. ON/OFF high = off: R1 pulls it up to the
# battery, SW1 in its ON position (COM-1) pulls it to GND. SW1 carries no power. Works down to about 6.5 V (3.25 V/cell).
P('U1', 'Regulator_Switching:LM2596S-5', 'LM2596S-5.0', 'Package_TO_SOT_SMD:TO-263-5_TabPin3', (0, 0),
  {'1': 'VBAT', '2': 'LM_SW', '3': G, '4': 'VSERVO', '5': 'LM_ON'}, LCSC='C347421')
P('C1', 'Device:C_Polarized', '220uF 16V', CP63, (0, 0), {'1': 'VBAT', '2': G}, LCSC='C3342')
C('C2', '10uF 25V', 'VBAT', G)
P('D1', 'Device:D', 'SK34A', 'Diode_SMD:D_SMA_Handsoldering', (0, 0), {'1': 'LM_SW', '2': G}, LCSC='C174040')
P('L1', 'Device:L', '33uH SRR1260', 'Inductor_SMD:L_Bourns_SRR1260', (0, 0), {'1': 'LM_SW', '2': 'VSERVO'},
  LCSC='C840528')
P('C3', 'Device:C_Polarized', '470uF 10V', CP63, (0, 0), {'1': 'VSERVO', '2': G}, LCSC='C335982')
P('C11', 'Device:C_Polarized', '470uF 10V', CP63, (0, 0), {'1': 'VSERVO', '2': G}, LCSC='C335982')
R('R1', '100k', 'VBAT', 'LM_ON')
P('SW1', 'BattParts:SK12D07VG4', 'SK12D07VG4', 'BattParts:SK12D07VG4', (0, 0), {'1': 'LM_ON', '2': None, 'COM': G},
  LCSC='C393937')

# ---------------- 3.3 V LDO from the 5 V rail + power LED ----------------
P('U2', 'Regulator_Linear:AP2112K-3.3', 'AP2112K-3.3', 'Package_TO_SOT_SMD:SOT-23-5_HandSoldering', (0, 0),
  {'1': 'VSERVO', '3': 'VSERVO', '2': G, '4': None, '5': '+3V3'}, LCSC='C51118')
C('C4', '1uF', 'VSERVO', G)
C('C5', '10uF', '+3V3', G)
R('R16', '1k', '+3V3', 'LED_PWR_A')
P('D2', 'Device:LED', 'Green', LED, (0, 0), {'2': 'LED_PWR_A', '1': G}, LCSC='C7496832')

# ---------------- ESP32-C3 Super Mini (plug-in, on 2x 1x8 female headers) ----------------
# Powered from the 3.3 V LDO into its 3V3 pin; its 5V pin stays open so a PC on its USB never back-feeds the board.
P('U4', 'RobotParts:ESP32-C3_SuperMini', 'ESP32-C3 Super Mini', 'RobotParts:ESP32-C3_SuperMini_Socket', (0, 0),
  {'1': None, '2': G, '3': '+3V3', '4': 'I2C_SDA', '5': 'IO3', '6': 'IO2', '7': 'VBAT_SENSE', '8': None,
   '9': 'I2C_SCL', '10': None, '11': 'PCA_OE', '12': None, '13': None, '14': None,
   '15': 'IO20', '16': 'IO21'})
C('C7', '10uF', '+3V3', G)
C('C8', '100nF', '+3V3', G)
R('R4', '10k', '+3V3', 'IO2')
R('R5', '4.7k', '+3V3', 'I2C_SDA')
R('R6', '4.7k', '+3V3', 'I2C_SCL')
R('R7', '10k', '+3V3', 'PCA_OE')          # PWM outputs off until the firmware pulls OE low
P('J1', 'Connector_Generic:Conn_01x08', 'AUX', 'Connector_PinHeader_2.54mm:PinHeader_1x08_P2.54mm_Vertical',
  (0, 0), {'1': '+3V3', '2': G, '3': 'I2C_SDA', '4': 'I2C_SCL', '5': 'IO2', '6': 'IO3', '7': 'IO20', '8': 'IO21'})

# ---------------- PCA9685 16-ch PWM, 8 servos ----------------
P('U3', 'Driver_LED:PCA9685PW', 'PCA9685PW', 'Package_SO:TSSOP-28_4.4x9.7mm_P0.65mm', (0, 0),
  {'26': 'I2C_SCL', '27': 'I2C_SDA', '25': G, '23': 'PCA_OE', '1': G, '2': G, '3': G, '4': G, '5': G, '24': G,
   '28': '+3V3', '14': G, **{str(6 + i): f'PWM{i + 1}' for i in range(8)},
   **{n: None for n in ('15', '16', '17', '18', '19', '20', '21', '22')}}, LCSC='C2678753')
C('C9', '100nF', '+3V3', G)
C('C10', '10uF', '+3V3', G)
LEGS = ['FL HIP', 'FL KNEE', 'RL HIP', 'RL KNEE', 'FR HIP', 'FR KNEE', 'RR HIP', 'RR KNEE']
for i in range(8):
    n = i + 1
    R(f'R{7 + n}', '1k', f'PWM{n}', f'SRV{n}_SIG')
    P(f'J{1 + n}', 'Connector_Generic:Conn_01x03', f'S{n} {LEGS[i]}', HDR3, (0, 0),
      {'1': G, '2': 'VSERVO', '3': f'SRV{n}_SIG'})

for i in range(4):
    P(f'H{i + 1}', 'Mechanical:MountingHole', 'M3', 'MountingHole:MountingHole_3.2mm_M3', (0, 0), {})

PWR_FLAGS = ['VBAT', 'GND', 'VSERVO']
PROJ = 'quadruped_controller_2s'
TITLE = 'Quadruped 8-Servo Controller, 2 cells'
SUBTITLE = 'Simple hand-solder version: 2 x 18650, LM2596 5 V, ESP32-C3 Super Mini + PCA9685, no charging'
REV = 'A'
DATE = '2026-12-19'
NOTES = [
    'Quadruped 8-servo controller, 2-cell version - ESP32-C3 + PCA9685 (I2C 0x40), two 18650 in series (6.0-8.4 V).',
    'No charger and no protection IC: charge the cells outside the robot, use protected cells or watch the firmware cutoff.',
    'LM2596S-5.0: 5 V up to 3 A for the servos (VSERVO) and the AP2112K 3.3 V LDO. Holds 5 V down to about 6.5 V.',
    'SW1 on/off drives the LM2596 ON/OFF pin (ON = COM-1 to GND); R1 pulls it up to the battery = off.',
    'PCA_OE (IO7) has a 10k pull-up: PWM outputs stay off until the firmware drives it low.',
    'VBAT_SENSE = VBAT / 3 on IO1 (ADC1_CH1). I2C SDA=IO4 SCL=IO5. Program via the Super Mini USB-C.',
]
