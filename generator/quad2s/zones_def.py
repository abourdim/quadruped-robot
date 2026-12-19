# High-current copper on F.Cu, board-relative mm (see quad/zones_def.py for how these are used).
POWER_ZONES = [
    # battery + at the buck: C1 + pad down and right to C2 and the LM2596 VIN pin (pin 1)
    ('VBAT', [(18.2, 33.9), (22.3, 33.9), (22.3, 38.9), (30.4, 38.9), (30.4, 42.75), (32.5, 42.75), (32.5, 44.4),
              (27.3, 44.4), (27.3, 40.5), (18.2, 40.5)]),
    # switch node: LM2596 OUT (pin 2), D1 cathode and L1 pad 1, kept small
    ('/LM_SW', [(19.4, 44.6), (32.4, 44.6), (32.4, 46.0), (26.3, 46.0), (26.3, 49.0), (19.4, 49.0)]),
    # 5 V servo rail, one piece: L1 pad 2 down into a bar along the bottom, a strip up each column of header V+ pins,
    # and tabs down to the + pads of C3 and C11
    ('VSERVO', [(3.9, 29.8), (6.6, 29.8), (6.6, 56.6), (9.7, 56.6), (9.7, 44.3), (13.0, 44.3), (13.0, 56.6),
                (67.4, 56.6), (67.4, 29.8), (70.1, 29.8), (70.1, 59.2), (59.2, 59.2), (59.2, 63.6), (55.4, 63.6),
                (55.4, 59.2), (29.2, 59.2), (29.2, 63.6), (25.4, 63.6), (25.4, 59.2), (3.9, 59.2)]),
]
# (net, x0, y0, x1, y1, width[, layer])
LOCKED_TRACKS = [
    # battery +: BT1 pad 1 up and right on the bottom layer, up the free column beside the left headers, and right
    # under C1 to two vias into the VBAT copper
    ('VBAT', 3.55, 78.5, 3.55, 70.0, 2.5, 'B'), ('VBAT', 3.55, 70.0, 10.0, 70.0, 2.0, 'B'),
    ('VBAT', 10.0, 70.0, 10.0, 39.7, 2.0, 'B'), ('VBAT', 10.0, 39.7, 19.2, 39.7, 2.0, 'B'),
    ('VBAT', 19.2, 39.7, 21.2, 39.7, 2.0, 'B'),
    # middle of the pack: BT1 - to BT2 + at the right-hand end
    ('BAT_M', 76.45, 78.5, 76.45, 101.0, 3.0),
    # LM2596 feedback (pin 4) to the 5 V bar: out to a via, down on the bottom layer
    ('VSERVO', 28.5, 48.7, 27.0, 48.7, 0.5), ('VSERVO', 27.0, 48.7, 27.0, 57.9, 0.5, 'B'),
]
LOCKED_VIAS = [('VBAT', 19.2, 39.7), ('VBAT', 21.2, 39.7), ('VSERVO', 27.0, 48.7), ('VSERVO', 27.0, 57.9)]
# GND vias: in the LM2596 tab (heat), under D1's anode, beside the electrolytics' - pads
GND_VIAS = [(36.0, 44.0), (36.0, 50.0), (42.0, 44.0), (42.0, 50.0), (39.0, 47.0), (24.9, 55.0),
            (14.8, 37.6), (35.6, 62.6), (65.6, 62.6)]
