# Quadruped controller, 2-cell NeoPixel version, rev C: the smallest layout with both holders on board and EVERY part on
# the top side. The two holders set the width and 43 mm of the length. In front of them: the NeoPixel ring centred, the
# Super Mini to its right with the PCA9685 and its small parts underneath it, the 5 V supply to its left, and a servo
# column along each side edge.
import neo_ring
W, H = 81.0, 75.5
OX, OY = 100.0, 100.0
CORNER_R = 1.5
THICKNESS = 1.0
EDGE_EXTRA = 0.12
FRONT = 32.4                         # the holders start here
PLACE = {}
def p(ref, x, y, rot=0): PLACE[ref] = (x, y, rot, 'F')

# ---------------- top edge ----------------
# screw terminal and JST PH (openings out, pin 1 = + on the right), reverse-protection FET, switch, front mounting holes
p('J11', 14.2, 3.65, 180)
p('J10', 20.8, 6.8, 180)
p('Q1', 25.4, 6.0, 90)
p('H1', 31.0, 4.3); p('SW1', 40.5, 2.25, 180); p('H2', 50.0, 4.3)

# ---------------- left: TPS565208 ----------------
# GND / SW / VIN face down. Input caps right of VIN, L1 below, output caps right of L1's output
p('U1', 13.6, 13.6, 90); p('C14', 11.6, 9.9, 0)
p('C2', 17.2, 15.8, 270); p('C13', 19.3, 15.8, 270); p('C1', 23.95, 13.55, 270)
p('L1', 13.6, 22.25, 270)
p('C11', 18.3, 21.2, 90); p('C12', 20.4, 21.2, 90); p('C3', 22.4, 28.2, 0)
p('R19', 17.35, 10.1, 0); p('R18', 17.35, 12.2, 180)
p('R1', 15.6, 28.0, 0); p('R17', 15.6, 30.2, 0)

# ---------------- centre: NeoPixel ring, LED2 straight ahead, each LED's capacitor between it and the next ----------------
RING = (40.5, 18.8, -90.0)
neo_ring.place(p, *RING)
p('R20', 52.2, 9.9, 90)                                        # NeoPixel data series resistor
p('C15', 52.1, 26.6, 90)                                       # 10 uF for the ring
p('D2', 29.5, 30.6, 0); p('R16', 29.5, 28.4, 0)                # power LED

# ---------------- right: Super Mini on female headers, USB-C at the top edge ----------------
# under it, between the two headers: PCA9685 with the eight PWM series resistors and two capacitors. Nothing goes under
# the module's antenna end (copper keep-out from y = 16.0 to 22.3)
MX = 62.56
p('U4', MX, 10.76, 0)
p('U3', MX, 8.5, 90)
for x, r in zip((-5.35, -2.0, 0.55, 2.93, 5.35), ('C9', 'R15', 'R14', 'R13', 'R12')): p(r, MX + x, 2.7, 90)
for x, r in zip((-5.3, -2.0, 0.53, 2.93, 5.36), ('R8', 'R9', 'R10', 'R11', 'C10')): p(r, MX + x, 14.35, 270)
# below it: 3.3 V LDO, pull-ups, battery sense (VBAT / 3), AUX header
p('R7', 55.3, 23.05, 0); p('R5', 59.2, 23.05, 0); p('R6', 63.1, 23.05, 0)
p('C4', 54.3, 26.2, 90); p('U2', 58.4, 26.2, 0); p('C5', 62.0, 26.2, 270)
for i, r in enumerate(('R4', 'R2', 'R3', 'C6')): p(r, 64.15 + i * 2.1, 26.05, 90)
p('J1', 50.8, 30.4, 90)

# ---------------- servo columns: S1-S4 left (FL hip/knee, RL hip/knee), S5-S8 right ----------------
# headers along the edge; beside each one its LED, with the LED's capacitor just above it
SERVO_Y = (4.19, 12.19, 20.19, 28.19)
HDR_X, LED_X, CAP_X, BUS_X = 1.5, 6.25, 7.0, 3.6
for i, y in enumerate(SERVO_Y):
    p(f'J{2 + i}', HDR_X, y - 2.54, 0);       p(f'J{6 + i}', W - HDR_X, y - 2.54, 0)
    p(f'LED{9 + i}', LED_X, y + 1.2, 0);      p(f'C{29 + i}', CAP_X, y - 2.75, 0)
    p(f'LED{16 - i}', W - LED_X, y + 1.2, 180); p(f'C{36 - i}', W - CAP_X, y - 2.75, 180)

# ---------------- two 18650 holders in series ----------------
# BT1 (top cell, + left), BT2 (bottom cell) turned round so the link BAT_M is at the right-hand end and both battery
# ends are at the left. BT2's two screw holes are the rear mounting points.
BT1_Y, BT2_Y = FRONT + 10.75, FRONT + 32.25
p('BT1', 4.05, BT1_Y, 0)
p('BT2', 76.95, BT2_Y, 180)
CUTOUTS = [(31.5, 41.0, 60.5, 51.0), (20.5, 57.0, 60.5, 72.0)]         # under the cells
