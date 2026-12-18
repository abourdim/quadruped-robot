# High-current copper on F.Cu for the quadruped (board-relative mm). prep_route.py hands these to the router as
# planes (other nets keep out, own pads connect through them); post_route.py adds them as zones after routing.
POWER_ZONES = [
    # battery input (top edge): JST pin 1 down to Q1's drains (pins 5-8, top row); the terminal joins on the bottom layer
    ('BAT_IN', [(23.9, 6.0), (26.9, 6.0), (26.9, 10.95), (22.4, 10.95), (22.4, 9.6), (23.9, 9.6)]),
    # battery after reverse protection: Q1 sources (bottom row) to the VBAT trunk via
    ('VBAT', [(22.2, 15.4), (25.65, 15.4), (25.65, 17.6), (22.2, 17.6)]),
    # VBAT at the IP5306 inductor: L1 pad 1, C6/C5 (their GND pads stay out) and the VBAT trunk via
    ('VBAT', [(10.4, 41.2), (16.3, 41.2), (16.3, 50.7), (11.1, 50.7), (11.1, 49.25), (13.3, 49.25), (13.3, 46.4),
              (10.4, 46.4)]),
    # IP5306 5 V output: VOUT pin 8 down to the C8-C10 row and left to Q3's source
    ('VBOOST', [(20.6, 47.9), (23.6, 47.9), (23.6, 49.9), (28.8, 49.9), (28.8, 51.95), (18.75, 51.95), (18.75, 50.9),
                (20.6, 50.9)]),
    # servo rail, one piece: Q3's drain down into a bar along the bottom to C15 and the right headers, and a strip up
    # each column of header V+ pins
    ('VSERVO', [(3.9, 29.8), (6.6, 29.8), (6.6, 56.6), (16.3, 56.6), (16.3, 52.15), (18.45, 52.15), (18.45, 56.6),
                (67.4, 56.6), (67.4, 29.8), (70.1, 29.8), (70.1, 59.2), (3.9, 59.2)]),
]

# Short locked tracks placed before routing, where the router cannot start a full-width track itself:
# (net, x0, y0, x1, y1, width[, layer]), layer F (default) or B
LOCKED_TRACKS = [
    # IP5306 SW (pin 7) straight left to L1 pad 2, between the BAT and VOUT pins
    ('Net-(U1-SW)', 22.52, 47.14, 19.35, 47.14, 0.8),
    # IP5306 BAT (pin 6, 0.6 mm as on the power board) out left, up and over to L1 pad 1 (VBAT)
    ('VBAT', 22.52, 45.86, 21.0, 45.86, 0.6), ('VBAT', 21.0, 45.86, 21.0, 42.8, 0.6),
    ('VBAT', 21.0, 42.8, 14.65, 42.8, 0.6), ('VBAT', 14.65, 42.8, 14.65, 43.9, 0.6),
    # VBAT trunk on the bottom layer, 1.5 mm: from Q1's sources (via at the top left) straight down, then left to the
    # via in the VBAT copper at L1; a 0.7 mm branch right past H4 and down to via C under C1 (battery bulk cap)
    ('VBAT', 23.4, 17.0, 23.4, 38.5, 1.5, 'B'), ('VBAT', 23.4, 38.5, 20.1, 41.8, 1.5, 'B'),
    ('VBAT', 20.1, 41.8, 13.0, 41.8, 1.5, 'B'),
    ('VBAT', 23.4, 38.5, 50.5, 38.5, 0.7, 'B'), ('VBAT', 50.5, 38.5, 60.0, 48.0, 0.7, 'B'),
    ('VBAT', 60.0, 48.0, 60.0, 61.2, 0.7, 'B'), ('VBAT', 60.0, 61.2, 58.0, 61.2, 0.7),
]
LOCKED_TRACKS += [
    # battery +: terminal pin 1 to JST pin 1 on the bottom layer (both through-hole), above the JST's pin 2
    ('BAT_IN', 17.8, 3.65, 19.0, 4.85, 1.0, 'B'), ('BAT_IN', 19.0, 4.85, 23.75, 4.85, 1.0, 'B'),
    ('BAT_IN', 23.75, 4.85, 24.6, 5.7, 1.0, 'B'), ('BAT_IN', 24.6, 5.7, 24.6, 6.8, 1.0, 'B'),
    # battery -: both connectors' pin 2 to the 8205A S1 pins (2, 3), coming in from the right between G1 and D
    ('BAT_N', 22.6, 6.8, 21.0, 8.4, 0.8), ('BAT_N', 21.0, 8.4, 19.3, 8.4, 0.8),
    ('BAT_N', 15.26, 3.65, 15.26, 6.4, 0.8), ('BAT_N', 15.26, 6.4, 17.26, 8.4, 0.8), ('BAT_N', 17.26, 8.4, 19.3, 8.4, 0.8),
    ('BAT_N', 19.3, 8.4, 19.3, 11.3, 0.8), ('BAT_N', 19.3, 11.3, 17.46, 11.3, 0.6),
]
# 18650 holder BT1 (bottom strip) to the battery inputs at J1. Both leads run up the free column at the right edge,
# then left on the bottom layer through the gap under the Super Mini, and into J1's through-hole pins.
LOCKED_TRACKS += [
    # +: pad 1 (left) up, right along under the holder (4 mm), up the right edge (4 mm, top layer), 3 vias to the
    # bottom layer, left below the Super Mini (2 mm), up beside its left pin row and into J1 pin 1
    ('BAT_IN', 3.55, 78.5, 3.55, 70.5, 3.0), ('BAT_IN', 3.55, 70.5, 77.0, 70.5, 4.0),
    ('BAT_IN', 77.0, 70.5, 77.0, 24.0, 4.0), ('BAT_IN', 75.8, 24.0, 77.0, 24.0, 2.0), ('BAT_IN', 77.0, 24.0, 78.4, 24.0, 2.0),
    ('BAT_IN', 78.4, 24.0, 77.0, 24.0, 2.0, 'B'), ('BAT_IN', 77.0, 24.0, 75.8, 24.0, 2.0, 'B'),
    ('BAT_IN', 75.8, 24.0, 27.5, 24.0, 2.0, 'B'), ('BAT_IN', 27.5, 24.0, 27.5, 6.8, 1.4, 'B'),
    ('BAT_IN', 27.5, 6.8, 24.6, 6.8, 1.4, 'B'),
    # -: pad 2 (right) up the right edge on the bottom layer (4 mm), left (3 mm), up beside the VBAT trunk and into
    # J1 pin 2 from below. Both horizontal runs pass below the Super Mini's antenna keepout.
    ('BAT_N', 77.0, 78.5, 77.0, 28.0, 4.0, 'B'), ('BAT_N', 77.0, 28.0, 26.2, 28.0, 3.0, 'B'),
    ('BAT_N', 26.2, 28.0, 25.5, 27.3, 1.4, 'B'), ('BAT_N', 25.5, 27.3, 25.5, 9.5, 1.4, 'B'),
    ('BAT_N', 25.5, 9.5, 22.6, 9.5, 1.2, 'B'), ('BAT_N', 22.6, 9.5, 22.6, 6.8, 1.2, 'B'),
]
# other locked vias: (net, x, y)
LOCKED_VIAS = [('VBAT', 23.4, 17.0), ('VBAT', 13.0, 41.8), ('VBAT', 60.0, 61.2),
               ('BAT_IN', 75.8, 24.0), ('BAT_IN', 77.0, 24.0), ('BAT_IN', 78.4, 24.0)]
# GND vias placed before routing: between the VBOOST caps' GND pads, beside C6/C5, and at the 8205A
GND_VIAS = [(23.65, 55.4), (26.15, 55.4), (10.0, 48.0), (12.0, 53.3), (9.9, 11.3), (9.9, 10.0)]
