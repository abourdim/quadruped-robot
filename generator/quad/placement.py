W, H = 80.0, 91.0                    # 74 x 66 controller + a bottom strip for the 18650 holder
OX, OY = 100.0, 100.0
PLACE = {}
def p(ref, x, y, rot=0, side='F'): PLACE[ref] = (x, y, rot, side)

# ESP32-C3 Super Mini on female headers: USB-C at the top edge (0.5 mm overhang), antenna inward
p('U5', 37, 10.76, 0)
p('C18', 48.5, 5.0, 90); p('C19', 50.5, 5.0, 90)
# top-left: aux header, pull-ups
p('J11', 2.7, 7.5, 0)
p('R21', 6.3, 13.0, 90); p('R22', 8.1, 13.0, 90); p('R23', 6.3, 16.5, 90); p('R24', 8.1, 16.5, 90)
# top-right: USB-C (charging only) and its CC resistors
p('J2', 60, 4.04, 180)
p('R4', 55.0, 12.6, 90); p('R5', 65.0, 12.6, 90)
# boost sense divider (VBOOST x 68/168) next to IO0
p('R9', 48.0, 20.5, 90); p('R10', 50.0, 20.5, 90)
# battery sense divider near IO1
p('R2', 48.0, 15.5, 90); p('R3', 50.0, 15.5, 90); p('C2', 52.0, 15.5, 90)
# 3.3 V LDO from the battery
p('U3', 60.0, 31.1, 180); p('C16', 63.0, 31.0, 270); p('C17', 56.5, 31.0, 90)
# PCA9685 + decoupling + servo series resistors
p('U4', 37, 33.5, 0)
p('C21', 41.5, 27.1, 0); p('C22', 32.5, 27.0, 0)
for i in range(4):
    p(f'R{25 + i}', 28.5, 30.0 + i * 1.9, 0)
    p(f'R{29 + i}', 45.5, 33.0 + i * 1.9, 0)
# servo headers: S1-S4 left (FL hip/knee, RL hip/knee), S5-S8 right
for i, y in enumerate((31, 38, 45, 52)):
    p(f'J{3 + i}', 2.7, y, 90)
    p(f'J{7 + i}', 71.3, y, 270)
p('C15', 49.5, 53.0, 90)
# IP5306 (left-bottom), rot 180: VOUT/SW/BAT/KEY face left, VIN and the LED pins face right.
# L1 left of it (pad 2 = SW beside the SW pin, pad 1 = VBAT with C5/C6 and the VBAT trunk via further left);
# VBOOST caps C8-C10 in a row under it, then Q3 (servo switch) dropping its drain into the servo rail below.
p('U1', 25.0, 46.5, 180)
p('L1', 17.0, 46.5, 0)
p('C6', 11.5, 46.5, 270); p('C5', 12.0, 50.9, 270)
p('R7', 12.4, 40.0, 0); p('C7', 15.6, 40.0, 0)               # BAT RC snubber
p('C8', 22.4, 52.6, 270); p('C9', 24.9, 52.6, 270); p('C10', 27.4, 52.6, 270)
p('Q3', 18.6, 52.6, 180)
# KEY switch Q5 right above the KEY pin (drain at its left, straight down to pin 5), gate pull-down R8 right of it
p('Q5', 24.6, 41.6, 180); p('R8', 27.8, 41.6, 90)
# VIN: input cap and RC snubber right of the VIN pin
p('C3', 30.6, 49.2, 0); p('R6', 33.4, 47.8, 270); p('C4', 33.4, 51.0, 270)
# servo rail switch drive: R35 (gate pull-up to VBOOST), Q4 (driven by SERVO_EN), R12 (SERVO_EN pull-down)
p('R35', 30.6, 53.6, 90); p('Q4', 34.0, 54.6, 0); p('R12', 37.0, 54.6, 90)
# servo rail ceramics, their VSERVO pads on the rail bar
p('C12', 40.5, 54.9, 90); p('C13', 43.0, 54.9, 90)
# four charge LEDs (25 / 50 / 75 / 100 %) along the bottom edge
p('D1', 12.0, 62.8, 0); p('D2', 15.0, 62.8, 0); p('D3', 18.0, 62.8, 0); p('D4', 21.0, 62.8, 0)
# battery input on the top edge, left of the Super Mini (all power connectors share the top edge): on/off switch
# (actuator over the edge), screw terminal and JST PH (openings out, pin 1 = +); DW01A protection below them, and
# the reverse-protection FET Q1 under the JST (drains up to the battery input, sources down to the VBAT trunk)
p('SW1', 8.5, 2.25, 180)
p('J12', 17.8, 3.65, 180)
p('J1', 24.6, 6.8, 180)
p('Q2', 14.6, 11.3, 180)
p('U6', 14.0, 15.6, 0)
p('C23', 17.5, 15.4, 90); p('R33', 19.3, 15.4, 90); p('R34', 11.0, 18.5, 0)
p('Q1', 24.6, 12.9, 90)
p('R1', 26.6, 18.3, 90)
p('R36', 61.2, 28.2, 180)
p('C1', 60.0, 61.2, 0)
# mounting holes (39 x 35 mm rectangle + bottom corners)
p('H1', 4.0, 62.0); p('H2', 70.0, 62.0); p('H3', 17.5, 25.5); p('H4', 49.5, 42.5)
# 18650 holder along the bottom edge: pad 1 (+) left, its centre M3 hole (40, 78.5) is a fifth board mount
p('BT1', 3.55, 78.5, 0)
