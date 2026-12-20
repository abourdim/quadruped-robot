# High-current copper, board-relative mm (see locked_copper.py for how these are used).
import neo_ring
from placement import RING, SERVO_Y, LED_X, HDR_X, BUS_X, W, BT1_Y, BT2_Y
BAR0, BAR1 = 32.7, 35.7              # 5 V bar across the board, under the front edge of the BT1 holder
POWER_ZONES = [
    # battery input: JST pin 1 to Q1's drain
    ('/BAT_IN', [(19.4, 3.0), (26.4, 3.0), (26.4, 5.3), (22.0, 5.3), (22.0, 7.7), (19.4, 7.7)]),
    # battery after Q1: source down to C1, C13, C2 and the TPS565208's VIN pin
    ('VBAT', [(13.7, 14.0), (18.9, 14.0), (18.9, 9.6), (24.9, 9.6), (24.9, 7.3), (26.9, 7.3), (26.9, 13.4), (20.0, 13.4),
              (20.0, 15.5), (13.7, 15.5)]),
    # 5 V rail: L1's output, C11/C12, C3, then down to the bar that feeds both servo columns and the ring
    ('VSERVO', [(9.4, 23.5), (16.9, 23.5), (16.9, 21.7), (21.2, 21.7), (21.2, 30.0), (17.2, 30.0), (17.2, 26.5),
                (13.0, 26.5), (13.0, BAR0), (W - 2.5, BAR0), (W - 2.5, BAR1), (2.5, BAR1), (2.5, BAR0), (9.4, BAR0)]),
]
# (net, x0, y0, x1, y1, width[, layer])
LOCKED_TRACKS = [
    # battery +, bottom layer: BT1 pad 1 right under the holder, then up to the JST's pin 1 and the screw terminal
    ('/BAT_IN', 4.5, BT1_Y, 4.5, 38.6, 2.5, 'B'), ('/BAT_IN', 4.5, 38.6, 25.4, 38.6, 2.5, 'B'),
    ('/BAT_IN', 25.4, 38.6, 25.4, 9.6, 2.5, 'B'), ('/BAT_IN', 25.4, 9.6, 20.3, 9.6, 2.0, 'B'),
    ('/BAT_IN', 20.3, 9.6, 20.3, 6.8, 2.0, 'B'),
    ('/BAT_IN', 13.7, 3.65, 14.9, 4.85, 1.5, 'B'), ('/BAT_IN', 14.9, 4.85, 19.45, 4.85, 1.5, 'B'),
    ('/BAT_IN', 19.45, 4.85, 20.3, 5.7, 1.2, 'B'), ('/BAT_IN', 20.3, 5.7, 20.3, 6.8, 1.2, 'B'),
    # middle of the pack: BT1 - to BT2 + at the right-hand end
    ('Net-(BT1--)', 75.5, BT1_Y, 75.5, BT2_Y, 3.0),
    # TPS565208 switch node (narrow between the pins, then wide), boot capacitor, GND pin to its vias
    ('/TPS_SW', 13.1, 14.95, 13.1, 16.9, 0.6), ('/TPS_SW', 13.1, 16.9, 13.1, 19.5, 1.5),
    ('/TPS_SW', 13.1, 16.9, 9.6, 16.9, 0.5), ('/TPS_SW', 9.6, 16.9, 9.6, 10.2, 0.5),
    ('/TPS_BST', 12.14, 9.9, 12.14, 12.25, 0.3),
    ('GND', 12.15, 15.1, 10.95, 15.1, 0.6), ('GND', 10.95, 14.4, 10.95, 15.7, 0.6),
    # 5 V: L1's output to the left servo bus, joined end to end (the router needs to see it as one piece)
    ('VSERVO', 13.1, 25.1, 11.2, 25.1, 1.4), ('VSERVO', 11.2, 25.1, 11.2, 34.0, 1.4), ('VSERVO', 11.2, 34.0, BUS_X, 34.0, 1.2),
    ('VSERVO', 11.2, 34.0, 40.0, 34.0, 1.2), ('VSERVO', 40.0, 34.0, 54.11, 34.0, 1.2), ('VSERVO', 54.11, 34.0, W - BUS_X, 34.0, 1.2),
    # 5 V to the 3.3 V regulator: from the bar up between two AUX header pins, to C4 and the VIN and EN pins
    ('VSERVO', 54.11, 34.0, 54.11, 27.4, 0.4), ('VSERVO', 54.11, 26.44, 55.2, 26.44, 0.4), ('VSERVO', 54.11, 27.4, 54.11, 26.44, 0.4),
    ('VSERVO', 55.2, 26.44, 56.55, 26.35, 0.4), ('VSERVO', 55.2, 26.44, 55.2, 24.45, 0.3), ('VSERVO', 55.2, 24.45, 56.55, 24.45, 0.3),
    # 5 V to the ring: bottom layer, from the bar between LED5 and LED6 to the ring's 5 V circle; C15 on the way
    ('VSERVO', 40.0, 34.8, 40.0, 34.0, 1.6, 'B'), ('VSERVO', 40.0, 34.0, 40.0, 31.6, 1.6, 'B'), ('VSERVO', 40.0, 31.6, 40.0, 24.0, 1.6, 'B'), ('VSERVO', 40.0, 31.6, 38.34, 31.6, 0.8, 'B'),
]
LOCKED_VIAS = [('VSERVO', x, y) for x in (39.3, 40.0, 40.7) for y in (34.0, 34.8)]
cx, cy, first = RING
LOCKED_VIAS += [('VSERVO', *neo_ring.at(cx, cy, 90.0, neo_ring.R_5V, t)) for t in (-0.7, 0.0, 0.7)]
_t, _v = neo_ring.copper(cx, cy, first)
LOCKED_TRACKS += _t; LOCKED_VIAS += _v
# servo columns: a 5 V bus between the headers and the LEDs, with each header's V+ pin, each LED's VDD pad, and a via to
# the LED's capacitor on the back
for x, s, e in ((0, 1, 1), (W, -1, -1)):
    LOCKED_TRACKS.append(('VSERVO', x + s * BUS_X, SERVO_Y[0], x + s * BUS_X, 34.0, 1.25))
    for y in SERVO_Y:
        LOCKED_TRACKS += [('VSERVO', x + s * HDR_X, y, x + s * BUS_X, y, 1.4),
                          ('VSERVO', x + s * BUS_X, y + e * 2.45, x + s * (LED_X - 1.65), y + e * 2.45, 0.8),
                          ('VSERVO', x + s * BUS_X, y, x + s * (LED_X - 1.04), y, 0.5, 'B')]
        LOCKED_VIAS += [('VSERVO', x + s * BUS_X, y)]
# GND vias: at the TPS565208's GND pin, at its input and output capacitors, beside the electrolytics' - pads
GND_VIAS = [(10.95, 14.4), (10.95, 15.7), (17.75, 17.9), (17.3, 19.2), (18.5, 19.2), (21.5, 17.6),
            (27.6, 27.2), (27.6, 28.6),
            (21.8, 19.4), (23.0, 19.4), (21.8, 20.6), (23.0, 20.6),                 # ground across the battery + track
            (27.8, 37.4), (29.0, 37.4), (27.8, 39.0), (29.0, 39.0)]               # battery - return, left of the cut-out
# hand soldering: thermal spokes on the GND pads of the NeoPixels, their capacitors and the small logic parts (the buck's
# parts keep solid copper)
SPOKE_REFS = ['C4', 'C5', 'C6', 'C7', 'C8', 'C9', 'C10', 'C15', 'D2', 'R3', 'R17'] + [f'LED{n}' for n in range(1, 17)]
SPOKE_REFS += [f'C{20 + n}' for n in range(1, 17)]
# no GND pour here (layer, x0, y0, x1, y1): the strips between the 5 V buses and the board edges would be cut-off islands;
# the servo GND pins join the bottom layer's pour
NO_POUR = [('F', 0.0, 0.0, 2.6, 32.0), ('F', W - 2.6, 0.0, W, 32.0)]
