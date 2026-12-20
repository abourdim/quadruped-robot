# Quadruped controller, 2-cell hand-solder version. Same outline, mounting holes, Super Mini, PCA9685 and servo
# headers as the 1-cell board; the LM2596 buck sits where the IP5306 was, and a second 18650 strip is added at the rear.
W, H = 80.0, 113.0                   # 74 x 66 controller + two 18650 holder strips
OX, OY = 100.0, 100.0
PLACE = {}
def p(ref, x, y, rot=0, side='F'): PLACE[ref] = (x, y, rot, side)

# ESP32-C3 Super Mini on female headers: USB-C at the top edge (0.5 mm overhang), antenna inward
p('U4', 37, 10.76, 0)
p('C7', 48.0, 5.0, 90); p('C8', 50.2, 5.0, 90)
# top-left: on/off switch (actuator over the edge), aux header and pull-ups
p('SW1', 8.5, 2.25, 180)
p('J1', 2.7, 7.5, 0)
p('R4', 6.3, 13.0, 90); p('R5', 8.5, 13.0, 90); p('R6', 6.3, 17.5, 90); p('R7', 8.5, 17.5, 90)
# battery sense divider (VBAT / 3) next to IO1
p('R2', 48.0, 15.5, 90); p('R3', 50.2, 15.5, 90); p('C6', 52.4, 15.5, 90)
# power LED, top right
p('D2', 62.0, 3.5, 0); p('R16', 62.0, 6.4, 0)
# 3.3 V LDO from the 5 V rail
p('U2', 59.5, 31.1, 180); p('C4', 63.2, 31.0, 270); p('C5', 55.6, 31.0, 90)
# PCA9685 + decoupling + servo series resistors
p('U3', 37, 33.5, 0)
p('C9', 41.5, 27.1, 0); p('C10', 32.5, 27.0, 0)
for i in range(4):
    p(f'R{8 + i}', 27.5, 29.3 + i * 2.5, 0)
    p(f'R{12 + i}', 46.5, 29.3 + i * 2.5, 0)
# servo headers: S1-S4 left (FL hip/knee, RL hip/knee), S5-S8 right
for i, y in enumerate((31, 38, 45, 52)):
    p(f'J{2 + i}', 2.7, y, 90)
    p(f'J{6 + i}', 71.3, y, 270)
# LM2596 buck, bottom left: input cap C1 above, inductor L1 left (SW pad right), catch diode D1 between them,
# output caps C3 / C11 on the 5 V bar along the bottom. ON/OFF pull-up R1 under the pins.
p('U1', 37.5, 47.0, 0)
p('L1', 16.3, 47.0, 180)
p('D1', 24.9, 49.5, 270)
p('C1', 17.5, 35.0, 180)
p('C2', 30.5, 40.2, 0)
p('R1', 30.5, 54.5, 0)
p('C3', 30.0, 62.6, 0)
p('C11', 60.0, 62.6, 0)
# mounting holes (as on the 1-cell board)
p('H1', 4.0, 62.0); p('H2', 70.0, 62.0); p('H3', 17.5, 25.5); p('H4', 49.5, 42.5)
# two 18650 holders in series: BT1 (top cell, + left), BT2 (bottom cell) turned round so the link BAT_M is at the
# right-hand end and both battery ends (+ and -) are at the left. BT1's centre hole lines up with the
# frame's fifth standoff, but no supported holder has a hole there, so only H1-H4 hold the board.
p('BT1', 3.55, 78.5, 0)
p('BT2', 76.45, 101.0, 180)
