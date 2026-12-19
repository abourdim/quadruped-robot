# Quadruped 8-servo controller: ESP32-C3 Super Mini + PCA9685, one 18650 cell (DW01A protected), IP5306 power-bank chip
# (USB-C charger + 5 V boost for the servos, as on the pwr_18650_ip5306 board), AP2112K 3.3 V LDO for logic.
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
# Same inputs as the pwr_18650_ip5306 board: the on-board holder (BT1), a JST PH 2.0 lead (J1) or a 2.54 mm screw
# terminal (J12), pin 1 = +. Use one at a time. JST PH is rated 2 A, the terminal 6 A: use the terminal when the servos work hard.
BATJ = {'1': 'BAT_IN', '2': 'BAT_N'}
P('J1', 'Connector_Generic:Conn_01x02', 'JST PH BAT', 'Connector_JST:JST_PH_S2B-PH-K_1x02_P2.00mm_Horizontal',
  (25.4, 35.56), BATJ)
P('J12', 'Connector_Generic:Conn_01x02', 'PHOENIX BAT', 'TerminalBlock_Phoenix:TerminalBlock_Phoenix_MPT-0,5-2-2.54_1x02_P2.54mm_Horizontal',
  (25.4, 50.8), BATJ)
# On-board 18650 holder, universal footprint: MYOUNG A1AJ006 / A1BJ033 or MPD BH-18650-PC, solder one (pad 1 = +), along the board's bottom edge.
P('BT1', 'Device:Battery_Cell', '18650 holder', 'BattParts:BatteryHolder_18650_Universal', (60.96, 63.5),
  {'1': 'BAT_IN', '2': 'BAT_N'})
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
# On/off: SW1 (SK12D07VG4, 0.5 A) only switches the 3.3 V LDO, as on the power board. ON (COM-1): LDO_EN stays high
# (R36), the ESP32 runs and switches the servo rail itself. OFF (COM-2): 3.3 V off, so SERVO_EN drops and the servo
# rail is off too. The IP5306 stays on the cell, so USB-C still charges it with the switch off.
P('SW1', 'BattParts:SK12D07VG4', 'SK12D07VG4', 'BattParts:SK12D07VG4', (63.5, 134.62),
  {'1': None, '2': 'LDO_EN', 'COM': G})
R('R36', '100k', 'VBAT', 'LDO_EN', (40.64, 127.0))
CP('C1', '470uF 10V', 'VBAT', G, (81.28, 55.88))     # battery-side bulk for the boost's input peaks
R('R2', '100k', 'VBAT', 'VBAT_SENSE', (25.4, 91.44))
R('R3', '100k', 'VBAT_SENSE', G, (40.64, 91.44))
C('C2', '100nF', 'VBAT_SENSE', G, (55.88, 91.44))

# ---------------- USB-C (charging only) + IP5306: 2.1 A charger and 5 V 2.1 A boost ----------------
# Same circuit as the pwr_18650_ip5306 board. It charges and powers the robot at the same time.
P('J2', 'Connector:USB_C_Receptacle_PowerOnly_6P', 'USB-C 6P', 'Connector_USB:USB_C_Receptacle_HRO_TYPE-C-31-M-17',
  (40.64, 132.08),
  {'A9': 'VBUS', 'B9': 'VBUS', 'A5': 'CC1', 'B5': 'CC2', 'A12': G, 'B12': G, 'S1': G})
R('R4', '5.1k', 'CC1', G, (76.2, 119.38))
R('R5', '5.1k', 'CC2', G, (88.9, 119.38))
P('U1', 'BattParts:IP5306', 'IP5306', 'Package_SO:HSOP-8-1EP_3.9x4.9mm_P1.27mm_EP2.3x2.3mm_ThermalVias',
  (147.32, 66.04),
  {'1': 'VBUS', '2': 'IP_LED1', '3': 'IP_LED2', '4': 'IP_LED3', '5': 'IP_KEY_IN', '6': 'VBAT', '7': 'IP_SW',
   '8': 'VBOOST', '9': G})
C('C3', '10uF 10V', 'VBUS', G, (129.54, 38.1), C0805)
R('R6', '2', 'VBUS', 'VIN_RC', (114.3, 88.9))           # VIN RC snubber (datasheet / power board)
C('C4', '10uF 10V', 'VIN_RC', G, (172.72, 38.1), C0805)
P('L1', 'Device:L', '1uH SMNR6045', 'Inductor_SMD:L_Taiyo-Yuden_NR-60xx', (254.0, 30.48), {'1': 'VBAT', '2': 'IP_SW'})
C('C5', '10uF 10V', 'VBAT', G, (185.42, 38.1), C0805)
C('C6', '22uF 10V', 'VBAT', G, (236.22, 38.1), C1206)
R('R7', '2', 'VBAT', 'BAT_RC', (124.46, 99.06))         # BAT RC snubber
C('C7', '10uF 10V', 'BAT_RC', G, (246.38, 50.8), C0805)
C('C8', '22uF 10V', 'VBOOST', G, (355.6, 38.1), C1206)
C('C9', '22uF 10V', 'VBOOST', G, (365.76, 38.1), C1206)
C('C10', '22uF 10V', 'VBOOST', G, (375.92, 38.1), C1206)
# KEY: the ESP32 (IO10) drives IP_KEY high for 150 ms; Q5 then pulls KEY low (a short press) and the boost wakes.
# Never twice within 1 s (that turns it off). An open-drain FET, not a resistor to the GPIO: with SW1 OFF the ESP32 is
# unpowered and its pin would clamp KEY low through its protection diode; R8 keeps Q5 off then.
P('Q5', 'Transistor_FET:2N7002', '2N7002', 'Package_TO_SOT_SMD:SOT-23', (172.72, 88.9),
  {'1': 'IP_KEY', '2': G, '3': 'IP_KEY_IN'})
R('R8', '100k', 'IP_KEY', G, (172.72, 99.06))
# 4 charge LEDs, 25/50/75/100 %, on the IP5306's three LED pins (same wiring as the power board)
P('D1', 'Device:LED', 'Green', LED, (203.2, 76.2), {'1': 'IP_LED3', '2': 'IP_LED1'})
P('D2', 'Device:LED', 'Green', LED, (238.76, 76.2), {'1': 'IP_LED1', '2': 'IP_LED3'})
P('D3', 'Device:LED', 'Green', LED, (203.2, 86.36), {'1': 'IP_LED3', '2': 'IP_LED2'})
P('D4', 'Device:LED', 'Green', LED, (238.76, 86.36), {'1': 'IP_LED2', '2': 'IP_LED3'})

# ---------------- 5 V servo rail switch + boost sense ----------------
# Q3 (P-FET) connects the IP5306 output to the servo rail when the ESP32 drives SERVO_EN (IO6) high through Q4.
# SERVO_EN has a 100k pull-down, so the rail stays off at boot and whenever the 3.3 V rail is off (SW1 OFF).
P('Q3', 'Transistor_FET:AO3401A', 'AO3401A', 'Package_TO_SOT_SMD:SOT-23', (73.66, 33.02),
  {'1': 'SRV_G', '2': 'VBOOST', '3': 'VSERVO'})
R('R35', '100k', 'VBOOST', 'SRV_G', (73.66, 45.72))
P('Q4', 'Transistor_FET:2N7002', '2N7002', 'Package_TO_SOT_SMD:SOT-23', (281.94, 60.96),
  {'1': 'SERVO_EN', '2': G, '3': 'SRV_G'})
R('R12', '100k', 'SERVO_EN', G, (254.0, 96.52))
# boost sense on IO0: VBOOST x 68/168 = 2.1 V when the IP5306 boost is on, ~0 V when it sleeps (load < 45 mA for 32 s)
R('R9', '100k', 'VBOOST', 'BST_SENSE', (304.8, 30.48))
R('R10', '68k', 'BST_SENSE', G, (314.96, 40.64))
C('C12', '22uF 10V', 'VSERVO', G, (355.6, 38.1), C1206)
C('C13', '22uF 10V', 'VSERVO', G, (365.76, 38.1), C1206)
CP('C15', '470uF 10V', 'VSERVO', G, (391.16, 38.1))

# ---------------- 3.3 V LDO from the battery (as on the power board) ----------------
P('U3', 'Regulator_Linear:AP2112K-3.3', 'AP2112K-3.3', 'Package_TO_SOT_SMD:SOT-23-5', (152.4, 132.08),
  {'1': 'VBAT', '3': 'LDO_EN', '2': G, '4': None, '5': '+3V3'})
C('C16', '1uF', 'VBAT', G, (132.08, 144.78))
C('C17', '10uF 10V', '+3V3', G, (172.72, 144.78), C0805)

# ---------------- ESP32-C3 Super Mini (plug-in, on 2x 1x8 female headers) ----------------
# Programmed through its own USB-C. Powered from the board's 3.3 V LDO into its 3V3 pin; its 5V pin is left
# open so a PC on the Super Mini's USB never back-feeds the board. LED (IO8), BOOT (IO9), RESET are on it.
P('U5', 'RobotParts:ESP32-C3_SuperMini', 'ESP32-C3 Super Mini', 'RobotParts:ESP32-C3_SuperMini_Socket', (238.76, 172.72),
  {'1': None, '2': G, '3': '+3V3', '4': 'I2C_SDA', '5': 'IO3', '6': 'IO2', '7': 'VBAT_SENSE', '8': 'BST_SENSE',
   '9': 'I2C_SCL', '10': 'SERVO_EN', '11': 'PCA_OE', '12': None, '13': None, '14': 'IP_KEY',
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

PWR_FLAGS = ['BAT_IN', 'GND', 'VBUS', 'BAT_N', 'VBAT', 'VSERVO', 'DW_VCC']
FLAG_Y = 241.3
PROJ = 'quadruped_controller'
TITLE = 'Quadruped 8-Servo Controller'
SUBTITLE = 'ESP32-C3 Super Mini (socketed) + PCA9685, one 18650 cell, IP5306 charger and 5 V boost'
NOTE_POS = (25.4, 254.0)
NOTES = [
    'Quadruped 8-servo controller - ESP32-C3 + PCA9685 (I2C 0x40), one 18650 cell 3.0-4.2 V, USB-C charging.',
    'Battery: JST PH 2.0 (J1) or 2.54 mm terminal (J12), pin 1 = +, one at a time. DW01A + 8205A protect the cell (4.30 V / 2.5 V / ~3 A).',
    'IP5306 (as on pwr_18650_ip5306): USB-C charger up to 2.1 A and 5 V boost up to 2.1 A; charges and runs at the same time.',
    'IP5306 boost sleeps when its load stays under 45 mA for 32 s. Firmware reads BST_SENSE (IO0) and drives IP_KEY (IO10) high 150 ms: Q5 pulls KEY low (a press) to wake it.',
    'SW1 on/off: ON enables the 3.3 V LDO (from the cell). OFF turns off the logic and the servo rail; USB-C still charges the cell.',
    'Servo rail: Q3 switches VBOOST to VSERVO when SERVO_EN (IO6) is high, via Q4; 100k pull-down keeps it off at boot.',
    'PCA_OE (IO7) has 10k pull-up: PWM outputs stay off until firmware drives it low.',
    'VBAT_SENSE = VBAT / 2 on IO1 (ADC1_CH1). I2C SDA=IO4 SCL=IO5. Board USB-C = charging only; program via the Super Mini USB-C.',
]
