# High-current copper, board-relative mm (see locked_copper.py for how these are used).
import neo_ring
from placement import RING, SERVO_Y, LED_X, CAP_X, W
POWER_ZONES = [
    # battery input: JST pin 1 down to Q1's drain
    ('/BAT_IN', [(23.7, 6.0), (27.2, 6.0), (27.2, 12.0), (23.7, 12.0)]),
    # battery after Q1: source down to four vias onto the bottom-layer trunk
    ('VBAT', [(24.9, 12.8), (28.1, 12.8), (28.1, 17.6), (24.9, 17.6)]),
    # VBAT at the buck: VIN pin, C2, C13 and C1, with the trunk's vias
    ('VBAT', [(66.1, 5.4), (71.3, 5.4), (71.3, 1.4), (77.2, 1.4), (77.2, 5.1), (72.4, 5.1), (72.4, 6.9), (66.1, 6.9)]),
    # 5 V rail, one piece: L1's output and C11/C12, down the right headers' V+ pins, across under the top edge of the
    # BT1 holder, up past H1 to the left headers' V+ pins, and a tab to C3
    ('VSERVO', [(63.6, 14.9), (69.3, 14.9), (69.3, 13.1), (76.1, 13.1), (76.1, 72.7), (8.0, 72.7), (8.0, 58.4),
                (3.9, 58.4), (3.9, 28.8), (6.6, 28.8), (6.6, 55.9), (20.6, 55.9), (20.6, 58.4), (11.2, 58.4),
                (11.2, 69.4), (73.4, 69.4), (73.4, 17.9), (63.6, 17.9)]),
]
# (net, x0, y0, x1, y1, width[, layer])
LOCKED_TRACKS = [
    # battery +, bottom layer: BT1 pad 1 up past H1, up the free column beside the left headers, right to the JST's pin 1
    ('/BAT_IN', 4.5, 78.5, 4.5, 70.0, 2.5, 'B'), ('/BAT_IN', 4.5, 70.0, 10.0, 70.0, 2.0, 'B'),
    ('/BAT_IN', 10.0, 70.0, 10.0, 9.6, 2.0, 'B'), ('/BAT_IN', 10.0, 9.6, 24.6, 9.6, 2.0, 'B'),
    ('/BAT_IN', 24.6, 9.6, 24.6, 6.8, 2.0, 'B'),
    # screw terminal pin 1 to JST pin 1, above the JST's pin 2
    ('/BAT_IN', 17.8, 3.65, 19.0, 4.85, 1.5, 'B'), ('/BAT_IN', 19.0, 4.85, 23.75, 4.85, 1.5, 'B'),
    ('/BAT_IN', 23.75, 4.85, 24.6, 5.7, 1.2, 'B'), ('/BAT_IN', 24.6, 5.7, 24.6, 6.8, 1.2, 'B'),
    # VBAT trunk, bottom layer: below the Super Mini's antenna keepout, then up to the buck's input
    ('VBAT', 26.3, 15.9, 26.3, 24.0, 2.0, 'B'), ('VBAT', 26.3, 24.0, 72.7, 24.0, 2.0, 'B'),
    ('VBAT', 72.7, 24.0, 72.7, 2.4, 2.0, 'B'),
    # middle of the pack: BT1 - to BT2 + at the right-hand end
    ('Net-(BT1--)', 75.5, 78.5, 75.5, 101.0, 3.0),
    # TPS565208 switch node (narrow between the pins, then wide), boot capacitor, GND pin to its vias
    ('/TPS_SW', 65.5, 6.35, 65.5, 8.3, 0.6), ('/TPS_SW', 65.5, 8.3, 65.5, 10.9, 1.5),
    ('/TPS_SW', 65.5, 8.3, 62.0, 8.3, 0.5), ('/TPS_SW', 62.0, 8.3, 62.0, 6.04, 0.5),
    ('/TPS_BST', 64.55, 3.65, 62.3, 3.65, 0.3), ('/TPS_BST', 62.3, 3.65, 62.0, 3.96, 0.3),
    ('GND', 64.55, 6.5, 63.35, 6.5, 0.6), ('GND', 63.35, 5.8, 63.35, 7.1, 0.6),
    # 5 V to the ring: bottom layer, from the bar between LED5 and LED6 to the ring's 5 V circle; C15 on the way
    ('VSERVO', 36.9, 71.6, 36.9, 67.6, 2.0, 'B'), ('VSERVO', 36.9, 67.6, 38.84, 59.17, 1.6, 'B'),
    ('VSERVO', 36.9, 68.2, 35.24, 68.2, 0.8, 'B'),
]
LOCKED_VIAS = [('VBAT', 25.6, 15.9), ('VBAT', 26.9, 15.9), ('VBAT', 25.6, 17.0), ('VBAT', 26.9, 17.0),
               ('VBAT', 72.1, 2.4), ('VBAT', 73.3, 2.4), ('VBAT', 72.1, 3.9), ('VBAT', 73.3, 3.9),
               ('VSERVO', 36.4, 70.4), ('VSERVO', 37.4, 70.4), ('VSERVO', 36.4, 71.6), ('VSERVO', 37.4, 71.6)]
cx, cy, first = RING
LOCKED_VIAS += [('VSERVO', *neo_ring.at(cx, cy, 102.9, neo_ring.R_5V, t)) for t in (-0.45, 0.45)]
_t, _v = neo_ring.copper(cx, cy, first)
LOCKED_TRACKS += _t; LOCKED_VIAS += _v
# 5 V from the header V+ column to each servo LED's VDD pad, and on to its capacitor on the back
for y in SERVO_Y:
    for x, s, yy in ((0, 1, y - 1.65), (W, -1, y + 1.65)):
        LOCKED_TRACKS += [('VSERVO', x + s * 5.24, yy, x + s * 10.65, yy, 0.9), ('VSERVO', x + s * 10.65, yy, x + s * 12.2, yy, 0.5),
                          ('VSERVO', x + s * 12.2, yy, x + s * (CAP_X - 1.04), yy, 0.5, 'B')]
        LOCKED_VIAS += [('VSERVO', x + s * 12.2, yy)]
# GND vias: at the TPS565208's GND pin, at its input and output capacitors, beside the electrolytics' - pads
GND_VIAS = [(63.35, 5.8), (63.35, 7.1), (70.15, 8.9), (69.7, 10.2), (70.9, 10.2), (78.0, 9.0), (74.4, 9.0),
            (26.9, 57.0), (23.7, 59.0)]
# hand soldering: thermal spokes on the GND pads of the NeoPixels, their capacitors and the small logic parts (the buck's
# parts keep solid copper)
SPOKE_REFS = ['C4', 'C5', 'C6', 'C7', 'C8', 'C9', 'C10', 'C15', 'D2', 'R3', 'R17'] + [f'LED{n}' for n in range(1, 17)]
SPOKE_REFS += [f'C{20 + n}' for n in range(1, 17)]
