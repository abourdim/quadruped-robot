# Quadruped 8-servo controller, 2-cell NeoPixel version for hand soldering: two 18650 cells in series (2S, 6.0-8.4 V),
# or a 2S pack on the JST PH / screw terminal, TPS565208 buck for the 5 V rail, AP2112K 3.3 V LDO from the 5 V for the
# logic, ESP32-C3 Super Mini + PCA9685, and 16 NeoPixels: a ring of 7 around 1, and one beside each servo header.
# No charger and no cell protection IC: charge the cells outside the robot. Every part is hand-solderable (0805
# hand-solder pads, SOT-23; the PCA9685 is a 0.65 mm TSSOP). All parts are on the top side.
R0805 = 'Resistor_SMD:R_0805_2012Metric_Pad1.20x1.40mm_HandSolder'
C0805 = 'Capacitor_SMD:C_0805_2012Metric_Pad1.18x1.45mm_HandSolder'
CP63 = 'Capacitor_SMD:CP_Elec_6.3x7.7'
HDR3 = 'RobotParts:ServoHeader_1x03'
LED = 'LED_SMD:LED_0805_2012Metric_Pad1.15x1.40mm_HandSolder'

# LCSC numbers: the parts already in the workshop stock where one fits, else an LCSC part to buy
OWN = {('R', '100k'): 'C149504', ('R', '200k'): 'C139906', ('R', '10k'): 'C2930231', ('R', '4.7k'): 'C17673',
       ('R', '1k'): 'C17513', ('R', '51k'): 'C325782', ('R', '9.1k'): 'C325830', ('R', '330'): 'C17630',
       ('C', '22uF'): 'C45783', ('C', '100nF'): 'C314285', ('C', '1uF'): 'C344178', ('C', '10uF'): 'C386085'}
PARTS = []
def P(ref, lib, val, fp, pos, nets, **extra): PARTS.append((ref, lib, val, fp, pos, nets, extra))
def R(ref, val, a, b, pos=(0, 0)): P(ref, 'Device:R', val, R0805, pos, {'1': a, '2': b}, LCSC=OWN[('R', val)])
def C(ref, val, a, b, pos=(0, 0)): P(ref, 'Device:C', val, C0805, pos, {'1': a, '2': b}, LCSC=OWN[('C', val.split()[0])])
G = 'GND'

# ---------------- 2 x 18650 in series, on-board holders ----------------
# BT1 = top cell (+ = BAT_IN), BT2 = bottom cell (- = GND); BAT_M joins them at the right-hand end.
P('BT1', 'Device:Battery_Cell', '18650 top', 'BattParts:BatteryHolder_18650_Universal_Tight', (0, 0),
  {'1': 'BAT_IN', '2': 'BAT_M'}, LCSC='C5290175 or C49215505 or C5339083')
P('BT2', 'Device:Battery_Cell', '18650 bottom', 'BattParts:BatteryHolder_18650_Universal_Tight', (0, 0),
  {'1': 'BAT_M', '2': G}, LCSC='C5290175 or C49215505 or C5339083')
# battery sense: VBAT / 3 on IO1 (2.8 V at 8.4 V)
R('R2', '200k', 'VBAT', 'VBAT_SENSE')
R('R3', '100k', 'VBAT_SENSE', G)
C('C6', '100nF', 'VBAT_SENSE', G)

# ---------------- battery connectors (top edge) and reverse-protection FET ----------------
# The holders, the JST PH and the screw terminal share one battery input: use ONE of them at a time. Q1 (P-FET, gate to
# GND through R17) blocks a pack plugged in backwards.
P('J10', 'Connector_Generic:Conn_01x02', '2S pack JST PH', 'Connector_JST:JST_PH_S2B-PH-K_1x02_P2.00mm_Horizontal',
  (0, 0), {'1': 'BAT_IN', '2': G}, LCSC='C173752')
P('J11', 'Connector_Generic:Conn_01x02', '2S pack terminal',
  'TerminalBlock_Phoenix:TerminalBlock_Phoenix_MPT-0,5-2-2.54_1x02_P2.54mm_Horizontal', (0, 0),
  {'1': 'BAT_IN', '2': G}, LCSC='C5188442')
P('Q1', 'Transistor_FET:AO3401A', 'AO3401A', 'Package_TO_SOT_SMD:SOT-23_Handsoldering', (0, 0),
  {'1': 'RP_G', '2': 'VBAT', '3': 'BAT_IN'}, LCSC='C347476')
R('R17', '100k', 'RP_G', G)

# ---------------- TPS565208: 5 V, up to 5 A, for the servos, the NeoPixels and the 3.3 V LDO ----------------
# Vout = 0.76 V x (1 + 51k / 9.1k) = 5.02 V. EN high = on: SW1 in its ON position (COM-1) ties it to the battery, R1
# pulls it down = off. SW1 carries no power.
P('U1', 'Regulator_Switching:TPS565208', 'TPS565208', 'Package_TO_SOT_SMD:SOT-23-6_Handsoldering', (0, 0),
  {'1': G, '2': 'TPS_SW', '3': 'VBAT', '4': 'TPS_FB', '5': 'TPS_EN', '6': 'TPS_BST'}, LCSC='C2650336')
P('C1', 'Device:C_Polarized', '220uF 16V', CP63, (0, 0), {'1': 'VBAT', '2': G}, LCSC='C3342')
C('C2', '10uF 25V', 'VBAT', G)
C('C13', '10uF 25V', 'VBAT', G)
C('C14', '100nF', 'TPS_SW', 'TPS_BST')
P('L1', 'Device:L', '4.7uH SRP7028A', 'Inductor_SMD:L_Bourns_SRP7028A_7.3x6.6mm', (0, 0),
  {'1': 'TPS_SW', '2': 'VSERVO'}, LCSC='C840529')
R('R18', '51k', 'VSERVO', 'TPS_FB')
R('R19', '9.1k', 'TPS_FB', G)
C('C11', '22uF 25V', 'VSERVO', G)
C('C12', '22uF 25V', 'VSERVO', G)
P('C3', 'Device:C_Polarized', '470uF 10V', CP63, (0, 0), {'1': 'VSERVO', '2': G}, LCSC='C335982')
R('R1', '100k', 'TPS_EN', G)
P('SW1', 'BattParts:SK12D07VG4', 'SK12D07VG4', 'BattParts:SK12D07VG4', (0, 0),
  {'1': 'VBAT', '2': None, 'COM': 'TPS_EN'}, LCSC='C393937')

# ---------------- 3.3 V LDO from the 5 V rail + power LED ----------------
P('U2', 'Regulator_Linear:AP2112K-3.3', 'AP2112K-3.3', 'Package_TO_SOT_SMD:SOT-23-5_HandSoldering', (0, 0),
  {'1': 'VSERVO', '3': 'VSERVO', '2': G, '4': None, '5': '+3V3'}, LCSC='C51118')
C('C4', '1uF', 'VSERVO', G)
C('C5', '10uF', '+3V3', G)
R('R16', '1k', '+3V3', 'LED_PWR_A')
P('D2', 'Device:LED', 'Green', LED, (0, 0), {'2': 'LED_PWR_A', '1': G}, LCSC='C7496832')

# ---------------- ESP32-C3 Super Mini (plug-in, on 2x 1x8 female headers) ----------------
# Powered from the 3.3 V LDO into its 3V3 pin; its 5V pin stays open so a PC on its USB never back-feeds the board.
P('U4', 'RobotParts:ESP32-C3_SuperMini', 'ESP32-C3 Super Mini', 'RobotParts:ESP32-C3_SuperMini_Socket_Raised', (0, 0),
  {'1': None, '2': G, '3': '+3V3', '4': 'I2C_SDA', '5': 'IO3', '6': 'IO2', '7': 'VBAT_SENSE', '8': None,
   '9': 'I2C_SCL', '10': None, '11': 'PCA_OE', '12': None, '13': None, '14': 'NEO_DATA',
   '15': 'IO20', '16': 'IO21'})
R('R4', '10k', '+3V3', 'IO2')
R('R5', '4.7k', '+3V3', 'I2C_SDA')
R('R6', '4.7k', '+3V3', 'I2C_SCL')
R('R7', '10k', '+3V3', 'PCA_OE')          # PWM outputs off until the firmware pulls OE low
P('J1', 'Connector_Generic:Conn_01x08', 'AUX', 'Connector_PinHeader_2.54mm:PinHeader_1x08_P2.54mm_Vertical',
  (0, 0), {'1': '+3V3', '2': G, '3': 'I2C_SDA', '4': 'I2C_SCL', '5': 'IO2', '6': 'IO3', '7': 'IO20', '8': 'IO21'})

# ---------------- PCA9685 16-ch PWM, 8 servos ----------------
# servo n on output 2(n - 1): S1-S4 leave on the chip's lower side, S5-S8 on its upper side, with room for the resistors
PWM_PIN = [str(6 + ch if ch < 8 else 7 + ch) for ch in range(0, 16, 2)]
P('U3', 'Driver_LED:PCA9685PW', 'PCA9685PW', 'Package_SO:TSSOP-28_4.4x9.7mm_P0.65mm', (0, 0),
  {'26': 'I2C_SCL', '27': 'I2C_SDA', '25': G, '23': 'PCA_OE', '1': G, '2': G, '3': G, '4': G, '5': G, '24': G,
   '28': '+3V3', '14': G, **{str(n): None for n in (*range(6, 14), *range(15, 23))}, **{PWM_PIN[i]: f'PWM{i + 1}' for i in range(8)}}, LCSC='C2678753')
C('C9', '100nF', '+3V3', G)
C('C10', '10uF', '+3V3', G)
LEGS = ['FL HIP', 'FL KNEE', 'RL HIP', 'RL KNEE', 'FR HIP', 'FR KNEE', 'RR HIP', 'RR KNEE']
for i in range(8):
    n = i + 1
    R(f'R{7 + n}', '1k', f'PWM{n}', f'SRV{n}_SIG')
    P(f'J{1 + n}', 'Connector_Generic:Conn_01x03', f'S{n} {LEGS[i]}', HDR3, (0, 0),
      {'1': G, '2': 'VSERVO', '3': f'SRV{n}_SIG'})

# ---------------- 16 NeoPixels, one data chain from IO10 ----------------
# LED1 = ring centre, LED2-8 = ring, LED9-12 = left servos S1-S4 (front to back), LED13-16 = right servos S8-S5 (back
# to front). LED1 runs from 5 V through D1 (about 4.3 V), so it reads the ESP32's 3.3 V data as high; it passes the
# data on at 4.3 V, enough for the others at 5 V. One 100 nF per LED (C21-C36), beside it.
N_LED = 16
LED5050 = 'LED_SMD:LED_WS2812B_PLCC4_5.0x5.0mm_P3.2mm'
R('R20', '330', 'NEO_DATA', 'NEO_DIN')
P('D1', 'Device:D', '1N4148W', 'Diode_SMD:D_SOD-123', (0, 0), {'1': 'NEO_V1', '2': 'VSERVO'}, LCSC='C115103')
C('C15', '10uF 25V', 'VSERVO', G)
for n in range(1, N_LED + 1):
    v = 'NEO_V1' if n == 1 else 'VSERVO'
    P(f'LED{n}', 'LED:WS2812B', 'XL-5050RGBC-2812B', LED5050 if 1 < n < 9 else 'RobotParts:LED_WS2812B_5050_Tight', (0, 0),
      {'1': v, '2': f'NEO_{n}' if n < N_LED else None, '3': G, '4': f'NEO_{n - 1}' if n > 1 else 'NEO_DIN'},
      LCSC='C2843785')
    C(f'C{20 + n}', '100nF', v, G)

# two M3 holes at the front; the rear holder's own screw holes are the rear mounts
for i in range(2):
    P(f'H{i + 1}', 'Mechanical:MountingHole', 'M3', 'MountingHole:MountingHole_3.2mm_M3', (0, 0), {})

PWR_FLAGS = ['VBAT', 'GND', 'VSERVO']
PROJ = 'quadruped_controller_2s_neo'
TITLE = 'Quadruped 8-Servo Controller, 2 cells, NeoPixels'
SUBTITLE = 'Hand-solder: 2 x 18650, TPS565208 5 V, ESP32-C3 + PCA9685, 16 NeoPixels'
REV = 'C'
DATE = '2026-12-20'
NOTES = [
    'Quadruped 8-servo controller, 2-cell NeoPixel version - ESP32-C3 + PCA9685 (I2C 0x40), two 18650 in series (6.0-8.4 V).',
    'Battery input: the two holders, the JST PH (J10) and the screw terminal (J11) are in parallel. Use ONE at a time. Q1 blocks a reversed pack.',
    'No charger and no cell protection IC: charge the cells outside the robot, use protected cells or watch the firmware cutoff.',
    'TPS565208: 5.02 V (51k / 9.1k), up to 5 A, for the servos, the NeoPixels (VSERVO) and the AP2112K 3.3 V LDO.',
    'SW1 on/off drives the TPS565208 EN pin (ON = COM-1 to the battery); R1 pulls it down = off.',
    'PCA_OE (IO7) has a 10k pull-up: PWM outputs stay off until the firmware drives it low.',
    'VBAT_SENSE = VBAT / 3 on IO1 (ADC1_CH1). I2C SDA=IO4 SCL=IO5. NeoPixel data on IO10. Program via the Super Mini USB-C.',
    'NeoPixels at full white take about 1 A: limit the brightness in firmware (about 25 %).',
]
