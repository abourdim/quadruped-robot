# Quadruped controller, 2-cell NeoPixel version, rev B: the smallest and lightest layout that keeps both holders on board.
# The two holders set the width and 43 mm of the length. In front of them: the NeoPixel ring centred, the Super Mini to
# its right with the PCA9685 underneath it, the 5 V supply to its left, and a servo column along each side edge.
# Small parts that do not fit on the front are on the back.
import neo_ring
W, H = 80.0, 75.5
OX, OY = 100.0, 100.0
CORNER_R = 1.5
THICKNESS = 1.0
EDGE_EXTRA = 0.12
FRONT = 32.4                         # the holders start here
PLACE = {}
def p(ref, x, y, rot=0, side='F'): PLACE[ref] = (x, y, rot, side)

# ---------------- top edge ----------------
# screw terminal and JST PH (openings out, pin 1 = + on the right), reverse-protection FET, switch, front mounting holes
p('J11', 13.7, 3.65, 180)
p('J10', 20.3, 6.8, 180)
p('Q1', 24.9, 6.0, 90)
p('H1', 30.5, 4.3); p('SW1', 40.0, 2.25, 180); p('H2', 49.5, 4.3)

# ---------------- left: TPS565208 ----------------
# GND / SW / VIN face down. Input caps right of VIN, L1 below, output caps right of L1's output
p('U1', 13.1, 13.6, 90); p('C14', 11.1, 9.9, 0)
p('C2', 16.7, 15.8, 270); p('C13', 18.8, 15.8, 270); p('C1', 23.45, 13.55, 270)
p('L1', 13.1, 22.25, 270)
p('C11', 17.8, 21.2, 90); p('C12', 19.9, 21.2, 90); p('C3', 21.9, 28.2, 0)
p('R19', 16.85, 10.1, 0); p('R18', 16.85, 12.2, 180)
p('R1', 15.1, 28.0, 0); p('R17', 15.1, 30.2, 0)

# ---------------- centre: NeoPixel ring, LED2 straight ahead ----------------
RING = (40.0, 18.8, -90.0)
neo_ring.place(p, *RING)
p('D1', RING[0], RING[1] - 1.6, 0, 'B'); p('C21', RING[0], RING[1] + 1.4, 0, 'B')
p('C15', 37.3, 31.6, 180, 'B')
p('R20', 50.6, 11.0, 90, 'B')                                  # NeoPixel data series resistor

# ---------------- right: Super Mini on female headers, USB-C at the top edge, PCA9685 under it ----------------
MX = 62.1
p('U4', MX, 10.76, 0)
p('U3', MX, 7.1, 0)
p('C9', MX + 2.2, 13.6, 0); p('C10', MX - 2.2, 13.6, 0)
for i in range(4):                                             # PWM series resistors, back
    p(f'R{8 + i}', MX - 4.0, 3.2 + i * 2.4, 0, 'B'); p(f'R{12 + i}', MX + 0.2, 3.2 + i * 2.4, 0, 'B')
p('C7', MX + 4.4, 4.6, 90, 'B'); p('C8', MX + 4.4, 8.8, 90, 'B')
# 3.3 V LDO, pull-ups, power LED, AUX header
p('C4', 53.8, 25.4, 90); p('U2', 57.9, 25.4, 0); p('C5', 61.5, 25.4, 270)
for i, r in enumerate(('R4', 'R5', 'R6', 'R7')): p(r, 63.8 + i * 2.1, 25.4, 90)
p('J1', 50.3, 30.4, 90)
p('R2', 69.2, 26.0, 90, 'B'); p('R3', 66.9, 26.0, 90, 'B'); p('C6', 64.6, 26.0, 90, 'B')    # VBAT / 3
p('D2', 29.0, 30.6, 0); p('R16', 29.0, 30.6, 0, 'B')           # power LED

# ---------------- servo columns: S1-S4 left (FL hip/knee, RL hip/knee), S5-S8 right ----------------
# headers along the edge, each with its LED beside it and the LED's capacitor on the back
SERVO_Y = (4.19, 12.19, 20.19, 28.19)
HDR_X, LED_X, BUS_X = 1.5, 6.2, 3.2
for i, y in enumerate(SERVO_Y):
    p(f'J{2 + i}', HDR_X, y - 2.54, 0);       p(f'J{6 + i}', W - HDR_X, y - 2.54, 0)
    p(f'LED{9 + i}', LED_X, y, 90);           p(f'C{29 + i}', LED_X, y, 0, 'B')
    p(f'LED{16 - i}', W - LED_X, y, 270);     p(f'C{36 - i}', W - LED_X, y, 180, 'B')

# ---------------- two 18650 holders in series ----------------
# BT1 (top cell, + left), BT2 (bottom cell) turned round so the link BAT_M is at the right-hand end and both battery
# ends are at the left. BT2's two screw holes are the rear mounting points.
BT1_Y, BT2_Y = FRONT + 10.75, FRONT + 32.25
p('BT1', 3.55, BT1_Y, 0)
p('BT2', 76.45, BT2_Y, 180)
CUTOUTS = [(31.0, 41.0, 60.0, 51.0), (20.0, 57.0, 60.0, 72.0)]         # under the cells
