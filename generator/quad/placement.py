W, H = 74.0, 66.0
OX, OY = 100.0, 100.0
PLACE = {}
def p(ref, x, y, rot=0, side='F'): PLACE[ref] = (x, y, rot, side)

# ESP32-C3 Super Mini on female headers: USB-C at the top edge (0.5 mm overhang), antenna inward
p('U5', 37, 10.76, 0)
p('C18', 48.5, 5.0, 90); p('C19', 50.5, 5.0, 90)
# top-left: aux header, pull-ups
p('J11', 2.7, 7.5, 0)
p('R21', 6.3, 13.0, 90); p('R22', 8.1, 13.0, 90); p('R23', 6.3, 16.5, 90); p('R24', 8.1, 16.5, 90)
# top-right: USB-C (charging), charger, LEDs
p('J2', 60, 4.04, 180)
p('R4', 55.0, 12.6, 90); p('R5', 65.0, 12.6, 90)
p('U1', 60, 20.5, 0)
# C5 (battery cap) right at the BAT pins (left side), C3 (input cap) beside the IN pin (top)
p('C3', 62.0, 16.8, 0); p('C4', 64.8, 19.5, 90); p('C5', 55.6, 20.5, 180)
p('R6', 57.0, 25.0, 90); p('R7', 59.0, 25.0, 90); p('R8', 61.0, 25.0, 90)
p('D1', 70.0, 8.0); p('R9', 70.0, 10.0); p('D2', 70.0, 13.0); p('R10', 70.0, 15.0)
# battery sense divider near IO1
p('R2', 48.0, 15.5, 90); p('R3', 50.0, 15.5, 90); p('C2', 52.0, 15.5, 90)
# 3.3 V LDO
# 3.3 V LDO under the charger, right of the VBAT trunk: SYS comes straight down from U1 to C16 then U3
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
# 5.2 V boost (left-bottom)
p('C15', 49.5, 53.0, 90)
p('L1', 22.0, 43.5, 270)
p('U2', 22.0, 50.0, 0)
p('C8', 25.2, 48.6, 90); p('R11', 18.8, 49.8, 90)
p('C11', 18.3, 53.6, 90); p('R16', 26.0, 50.85, 0); p('R12', 26.0, 52.45, 0)
p('R13', 16.6, 46.2, 90); p('R14', 16.6, 50.0, 90)
p('R15', 16.6, 53.8, 90); p('C9', 14.6, 53.8, 90); p('C10', 14.6, 50.0, 90)
# output caps right under U2: VSERVO pads (pad 1) under VOUT (pin 6), GND pads under GND (pin 5), per the
# TPS61089 layout guide (output cap close to both VOUT and GND to limit SW overshoot)
p('C12', 22.0, 52.85, 180); p('C13', 22.0, 55.35, 180); p('C14', 26.4, 55.6, 90)
p('C6', 28.6, 42.5, 90); p('C7', 31.0, 42.5, 90)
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
# switch FET Q3 stays at the boost input, between the VBAT trunk via and C6/C7
p('Q3', 31.0, 47.8, 90)
p('R35', 28.3, 48.3, 90)
p('R36', 61.2, 28.2, 180)
p('C1', 60.0, 61.2, 0)
# mounting holes (39 x 35 mm rectangle + bottom corners)
p('H1', 4.0, 62.0); p('H2', 70.0, 62.0); p('H3', 17.5, 25.5); p('H4', 49.5, 42.5)
