# High-current copper, board-relative mm (see locked_copper.py for how these are used).
import neo_ring
from placement import RING, SERVO_Y, LED_X, CAP_X, HDR_X, BUS_X, MX, W, BT1_Y, BT2_Y
BAR0, BAR1 = 32.7, 35.7              # 5 V bar across the board, under the front edge of the BT1 holder
POWER_ZONES = [
    # battery input: JST pin 1 to Q1's drain
    ('/BAT_IN', [(19.9, 3.0), (26.9, 3.0), (26.9, 5.3), (22.5, 5.3), (22.5, 7.7), (19.9, 7.7)]),
    # battery after Q1: source down to C1, C13, C2 and the TPS565208's VIN pin
    ('VBAT', [(14.2, 14.0), (19.4, 14.0), (19.4, 9.6), (25.4, 9.6), (25.4, 7.3), (27.4, 7.3), (27.4, 13.4), (20.5, 13.4),
              (20.5, 15.5), (14.2, 15.5)]),
    # 5 V rail: L1's output, C11/C12, C3, then down to the bar that feeds both servo columns and the ring
    ('VSERVO', [(9.9, 23.5), (17.4, 23.5), (17.4, 21.7), (21.7, 21.7), (21.7, 30.0), (17.7, 30.0), (17.7, 26.5),
                (13.5, 26.5), (13.5, BAR0), (W - 2.5, BAR0), (W - 2.5, BAR1), (2.5, BAR1), (2.5, BAR0), (9.9, BAR0)]),
]
# (net, x0, y0, x1, y1, width[, layer])
LOCKED_TRACKS = [
    # battery +, bottom layer: BT1 pad 1 right under the holder, then up to the JST's pin 1 and the screw terminal
    ('/BAT_IN', 5.0, BT1_Y, 5.0, 38.6, 2.5, 'B'), ('/BAT_IN', 5.0, 38.6, 25.9, 38.6, 2.5, 'B'),
    ('/BAT_IN', 25.9, 38.6, 25.9, 9.6, 2.5, 'B'), ('/BAT_IN', 25.9, 9.6, 20.8, 9.6, 2.0, 'B'),
    ('/BAT_IN', 20.8, 9.6, 20.8, 6.8, 2.0, 'B'),
    ('/BAT_IN', 14.2, 3.65, 15.4, 4.85, 1.5, 'B'), ('/BAT_IN', 15.4, 4.85, 19.95, 4.85, 1.5, 'B'),
    ('/BAT_IN', 19.95, 4.85, 20.8, 5.7, 1.2, 'B'), ('/BAT_IN', 20.8, 5.7, 20.8, 6.8, 1.2, 'B'),
    # middle of the pack: BT1 - to BT2 + at the right-hand end
    ('Net-(BT1--)', 76.0, BT1_Y, 76.0, BT2_Y, 3.0),
    # TPS565208 switch node (narrow between the pins, then wide), boot capacitor, GND pin to its vias
    ('/TPS_SW', 13.6, 14.95, 13.6, 16.9, 0.6), ('/TPS_SW', 13.6, 16.9, 13.6, 19.5, 1.5),
    ('/TPS_SW', 13.6, 16.9, 10.1, 16.9, 0.5), ('/TPS_SW', 10.1, 16.9, 10.1, 10.2, 0.5),
    ('/TPS_BST', 12.64, 9.9, 12.64, 12.25, 0.3),
    ('GND', 12.65, 15.1, 11.45, 15.1, 0.6), ('GND', 11.45, 14.4, 11.45, 15.7, 0.6),
    # 5 V: L1's output to the bar, joined end to end (the router needs to see it as one piece)
    ('VSERVO', 13.6, 25.1, 11.7, 25.1, 1.4), ('VSERVO', 11.7, 25.1, 11.7, 34.0, 1.4), ('VSERVO', 11.7, 34.0, BUS_X, 34.0, 1.2),
    ('VSERVO', 11.7, 34.0, 40.5, 34.0, 1.2), ('VSERVO', 40.5, 34.0, 52.07, 34.0, 1.2), ('VSERVO', 52.07, 34.0, 54.61, 34.0, 1.2),
    ('VSERVO', 54.61, 34.0, W - BUS_X, 34.0, 1.2),
    # 5 V to the 3.3 V regulator: from the bar up between two AUX header pins, to C4 and the VIN and EN pins
    ('VSERVO', 54.61, 34.0, 54.61, 27.8, 0.4), ('VSERVO', 54.61, 27.8, 54.61, 27.24, 0.4), ('VSERVO', 54.61, 27.24, 55.7, 27.24, 0.4),
    ('VSERVO', 55.7, 27.24, 57.05, 27.15, 0.4), ('VSERVO', 55.7, 27.24, 55.7, 25.25, 0.3), ('VSERVO', 55.7, 25.25, 57.05, 25.25, 0.3),
    # 5 V to C15, between the first two AUX header pins
    ('VSERVO', 52.07, 34.0, 52.07, 28.4, 0.4), ('VSERVO', 52.07, 28.4, 52.1, 27.64, 0.4),
    # 5 V to the ring: bottom layer, from the bar between LED5 and LED6 to the ring's 5 V circle
    ('VSERVO', 40.5, 34.8, 40.5, 34.0, 1.6, 'B'), ('VSERVO', 40.5, 34.0, 40.5, 24.0, 1.6, 'B'),
]
LOCKED_VIAS = [('VSERVO', x, y) for x in (39.8, 40.5, 41.2) for y in (34.0, 34.8)]
cx, cy, first = RING
LOCKED_VIAS += [('VSERVO', *neo_ring.at(cx, cy, 90.0, neo_ring.R_5V, t)) for t in (-0.7, 0.0, 0.7)]
_t, _v = neo_ring.copper(cx, cy, first)
LOCKED_TRACKS += _t; LOCKED_VIAS += _v
# servo columns: a 5 V bus on the bottom layer under the LEDs, fed from the bar by six vias, with each header's V+ pin,
# each LED's VDD pad and each LED's capacitor
for x, s in ((0, 1), (W, -1)):
    X = lambda d: x + s * d
    LOCKED_TRACKS += [('VSERVO', X(BUS_X), SERVO_Y[0] - 1.75, X(BUS_X), 34.0, 2.0, 'B'), ('VSERVO', X(BUS_X), 34.0, X(BUS_X), 34.8, 2.0, 'B')]
    LOCKED_VIAS += [('VSERVO', X(BUS_X + dx), y) for dx in (-0.7, 0.0, 0.7) for y in (34.0, 34.8)]
    for y in SERVO_Y:
        LOCKED_TRACKS += [('VSERVO', X(HDR_X), y, X(BUS_X), y, 1.4, 'B'),
                          ('VSERVO', X(4.3), y - 1.75, X(CAP_X - 1.04), y - 2.75, 0.6)]
        LOCKED_VIAS += [('VSERVO', X(4.3), y - 1.75)]
        if s > 0: LOCKED_TRACKS += [('VSERVO', X(4.3), y - 1.75, X(LED_X - 2.45), y - 0.4, 0.6)]
        else:                                                  # the right LEDs are turned round: VDD at their lower end
            LOCKED_TRACKS += [('VSERVO', X(BUS_X), y + 2.8, X(5.0), y + 2.8, 0.8, 'B'), ('VSERVO', X(5.0), y + 2.8, X(LED_X - 2.45), y + 2.8, 0.6)]
            LOCKED_VIAS += [('VSERVO', X(5.0), y + 2.8)]
# PCA9685 outputs to the series resistors under the Super Mini, and vias on the resistors' outputs
def path(net, *pts):
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]): LOCKED_TRACKS.append((net, MX + x0, y0, MX + x1, y1, 0.2))
LO = lambda pin: (-4.225 + 0.65 * (pin - 1), 11.36)            # lower pin row, 1-14
HI = lambda pin: (4.225 - 0.65 * (pin - 15), 5.64)             # upper pin row, 15-28
path('Net-(U3-LED0)', LO(6), (-0.975, 12.42), (-4.7, 12.42), (-5.3, 13.02), (-5.3, 13.3))
path('Net-(U3-LED2)', LO(8), (0.325, 12.42), (-0.21, 12.42), (-0.47, 12.68), (-0.47, 12.9), (-0.87, 13.3), (-2.0, 13.3))
path('Net-(U3-LED4)', LO(10), (1.625, 12.9), (1.225, 13.3), (0.55, 13.3))
path('Net-(U3-LED6)', LO(12), (2.925, 13.3))
path('Net-(U3-LED8)', HI(15), (4.225, 4.6), (4.6, 4.6), (5.35, 3.85))
path('Net-(U3-LED10)', HI(17), (2.925, 3.75))
path('Net-(U3-LED12)', HI(19), (1.625, 4.15), (1.225, 3.75), (0.55, 3.75))
path('Net-(U3-LED14)', HI(21), (0.325, 4.6), (-0.85, 4.6), (-1.7, 3.75), (-2.0, 3.75))
for j, (x, y), vx in ((3, (-2.0, 15.35), -0.75), (4, (0.53, 15.35), 1.73), (5, (2.93, 15.35), 4.13),
                      (7, (2.95, 1.7), 1.75), (8, (0.55, 1.7), -0.75)):
    path(f'Net-(J{j}-Pin_3)', (x, y), (vx, y)); LOCKED_VIAS.append((f'Net-(J{j}-Pin_3)', MX + vx, y))
# GND pin of the left headers S2-S4: its own via, so that a signal track cannot box it in
for y in SERVO_Y[1:]:
    LOCKED_TRACKS += [('GND', HDR_X, y - 2.54, 3.2, y - 2.54, 0.4), ('GND', 3.2, y - 2.54, 4.5, y - 3.84, 0.4), ('GND', 4.5, y - 3.84, 5.18, y - 3.84, 0.4)]
    LOCKED_VIAS.append(('GND', 5.18, y - 3.84))
LOCKED_TRACKS.append(('GND', HDR_X, 1.65, 2.9, 0.75, 0.4)); LOCKED_VIAS.append(('GND', 2.9, 0.75))      # and S1's
# GND vias: at the TPS565208's GND pin, at its input and output capacitors, beside the electrolytics' - pads
GND_VIAS = [(11.45, 14.4), (11.45, 15.7), (18.25, 17.9), (17.8, 19.2), (19.0, 19.2), (22.0, 17.6),
            (28.1, 26.3), (28.1, 25.2),
            (22.3, 19.4), (23.5, 19.4), (22.3, 20.6), (23.5, 20.6),                 # ground across the battery + track
            (28.3, 37.4), (29.5, 37.4), (28.3, 39.0), (29.5, 39.0)]               # battery - return, left of the cut-out
# hand soldering: thermal spokes on the GND pads of the NeoPixels, their capacitors and the small logic parts (the buck's
# parts keep solid copper)
SPOKE_REFS = ['C4', 'C5', 'C6', 'C9', 'C10', 'C15', 'D2', 'R3', 'R17'] + [f'LED{n}' for n in range(1, 17)]
SPOKE_REFS += [f'C{20 + n}' for n in range(1, 17)]
# no GND pour here (layer, x0, y0, x1, y1): the strips between the 5 V buses and the board edges would be cut-off islands;
# the servo GND pins join the top layer's pour
NO_POUR = [('B', 0.0, 3.2, 2.6, 32.0), ('B', W - 2.6, 0.0, W, 32.0)]
