# Quadruped controller, 2-cell NeoPixel version. Same outline, mounting holes and holders as quadruped_controller_2s.
# Row A (top edge): switch, battery connectors, Super Mini, TPS565208 buck. Row B: 3.3 V LDO, PCA9685 centred, aux header.
# Row C: NeoPixel ring, centred. A servo header and its LED every 6.8 mm down each side.
import neo_ring
W, H = 80.0, 113.0
OX, OY = 100.0, 100.0
PLACE = {}
def p(ref, x, y, rot=0, side='F'): PLACE[ref] = (x, y, rot, side)

# ---------------- row A ----------------
# on/off switch (actuator over the edge), screw terminal and JST PH (openings out, pin 1 = + on the right), and the
# reverse-protection FET under the JST: drain up to the battery input, source down to VBAT
p('SW1', 8.5, 2.25, 180)
p('J11', 17.8, 3.65, 180)
p('J10', 24.6, 6.8, 180)
p('Q1', 24.6, 12.5, 90); p('R17', 20.8, 14.0, 180)
# ESP32-C3 Super Mini on female headers: USB-C at the top edge (0.5 mm overhang), antenna inward
p('U4', 37, 10.76, 0)
p('R20', 23.0, 19.0, 180)                                      # NeoPixel data series resistor
p('C7', 48.0, 5.0, 90); p('C8', 50.2, 5.0, 90)
p('R2', 48.0, 15.5, 90); p('R3', 50.2, 15.5, 90); p('C6', 52.4, 15.5, 90)       # VBAT / 3 next to IO1
p('D2', 55.0, 3.0, 0); p('R16', 55.0, 5.6, 0)                  # power LED
# TPS565208: GND / SW / VIN face down. Input caps right of VIN, L1 below, output caps right of L1's output, boot cap
# left, feedback divider right above the input caps
p('U1', 65.5, 5.0, 90)
p('C2', 69.1, 7.2, 270); p('C13', 71.2, 7.2, 270); p('C1', 76.0, 5.9, 270)
p('L1', 65.5, 13.65, 270)
p('C14', 62.0, 5.0, 90)
p('C11', 70.2, 12.6, 90); p('C12', 72.3, 12.6, 90)
p('R19', 69.25, 1.5, 0); p('R18', 69.25, 3.6, 180)
p('R1', 59.6, 5.0, 90)

# ---------------- row B ----------------
p('U2', 21.5, 32.0, 0); p('C4', 17.7, 32.0, 270); p('C5', 25.4, 32.0, 270)
p('U3', 40.0, 33.5, 0)
p('C9', 44.5, 27.0, 0); p('C10', 35.5, 27.0, 0)
for i in range(4):
    p(f'R{8 + i}', 30.5, 29.3 + i * 2.5, 0)
    p(f'R{12 + i}', 49.5, 29.3 + i * 2.5, 0)
p('R4', 55.0, 29.5, 90); p('R5', 57.2, 29.5, 90); p('R6', 55.0, 33.8, 90); p('R7', 57.2, 33.8, 90)
p('J1', 61.0, 26.4, 0)
# servo headers S1-S4 left (FL hip/knee, RL hip/knee), S5-S8 right, each with its LED beside it and the LED's
# capacitor on the back
SERVO_Y = (31.7, 38.5, 45.3, 52.1)
LED_X, CAP_X = 13.1, 14.25
for i, y in enumerate(SERVO_Y):
    p(f'J{2 + i}', 2.7, y, 90)
    p(f'J{6 + i}', W - 2.7, y, 270)
    p(f'LED{9 + i}', LED_X, y, 0);            p(f'C{29 + i}', CAP_X, y - 1.65, 0, 'B')
    p(f'LED{16 - i}', W - LED_X, y, 180);     p(f'C{36 - i}', W - CAP_X, y + 1.65, 180, 'B')

# ---------------- row C ----------------
p('C3', 21.5, 57.0, 0)
# the ring, turned so that hole H4 falls between LED2 and LED3
RING = (40.0, 54.1, -77.1)
neo_ring.place(p, *RING)
p('D1', RING[0], RING[1] - 1.6, 0, 'B'); p('C21', RING[0], RING[1] + 1.4, 0, 'B')
p('C15', 34.2, 68.2, 180, 'B')

# mounting holes (as on the other quadruped boards)
p('H1', 4.0, 62.0); p('H2', 70.0, 62.0); p('H3', 17.5, 25.5); p('H4', 49.5, 42.5)
# two 18650 holders in series: BT1 (top cell, + left), BT2 (bottom cell) turned round so the link BAT_M is at the
# right-hand end and both battery ends are at the left
p('BT1', 3.55, 78.5, 0)
p('BT2', 76.45, 101.0, 180)
