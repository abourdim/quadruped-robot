# High-current copper on F.Cu for the quadruped (board-relative mm). prep_route.py hands these to the router as
# planes (other nets keep out, own pads connect through them); post_route.py adds them as zones after routing.
POWER_ZONES = [
    # battery input: XT30 + to Q1 drains (pins 5-8)
    ('/BAT_IN', [(37.4, 41.2), (41.8, 41.2), (41.8, 54.4), (37.4, 54.4)]),
    # protected battery: Q1 sources -> C6/C7 -> L1 input. The notch leaves C6/C7's GND pads in the GND pour.
    ('VBAT', [(19.8, 38.8), (27.3, 38.8), (27.3, 42.1), (32.3, 42.1), (32.3, 38.8), (36.0, 38.8), (36.0, 45.0),
              (24.5, 45.0), (24.5, 43.9), (19.8, 43.9)]),
    # boost switch node: L1 output -> U2 SW
    ('Net-(U2-SW)', [(19.9, 44.2), (24.2, 44.2), (24.2, 48.8), (19.9, 48.8)]),
    # servo rail, one piece: U2 VOUT (pin 6) straight down past C12/C13 pad 1, a bottom bar under the XT30 to C14,
    # C15 and the right headers, and a strip up each column of header V+ pins
    ('VSERVO', [(3.9, 29.8), (6.6, 29.8), (6.6, 56.6), (22.1, 56.6), (22.1, 50.1), (22.6, 50.1), (22.6, 51.2),
                (24.5, 51.2), (24.5, 56.6), (67.4, 56.6), (67.4, 29.8), (70.1, 29.8), (70.1, 59.2), (3.9, 59.2)]),
]

# Short locked tracks placed before routing, where the router cannot start a full-width track itself:
# (net, x0, y0, x1, y1, width[, layer]), layer F (default) or B
LOCKED_TRACKS = [
    # U2 VOUT (pin 6) sits between GND (pin 5) and EN (pin 7), 0.7 mm apart: a narrow stub joins it to the rail
    ('VSERVO', 22.35, 50.7, 22.35, 51.9, 0.45), ('VSERVO', 22.35, 51.9, 23.0, 51.9, 0.45),
    # BQ24075 BAT pins 2+3 to C5, and OUT pins 10+11 outward, centred between the two pins of each pair
    ('VBAT', 58.56, 20.5, 56.55, 20.5, 0.7), ('SYS', 61.44, 20.5, 62.6, 20.5, 0.5),
    # U2 COMP (pin 4) is boxed in by FB (pin 3), GND (pin 5) and C12: a stub to a via just below it
    ('Net-(U2-COMP)', 20.83, 50.75, 20.85, 51.35, 0.25),
    # VBAT trunk on the bottom layer, 0.7 mm: from the VBAT copper at Q1 (via A) right past H4, then one branch up
    # to via B beside C5 / the charger's BAT pins, one down to via C under C1's body (C1 is the VBAT bulk cap)
    ('VBAT', 35.4, 39.4, 50.5, 39.4, 0.7, 'B'), ('VBAT', 50.5, 39.4, 54.2, 35.7, 0.7, 'B'),
    ('VBAT', 54.2, 35.7, 54.2, 22.2, 0.7, 'B'), ('VBAT', 54.2, 22.2, 56.55, 22.2, 0.7),
    ('VBAT', 56.55, 22.2, 56.55, 20.5, 0.7),
    ('VBAT', 50.5, 39.4, 60.0, 48.9, 0.7, 'B'), ('VBAT', 60.0, 48.9, 60.0, 61.2, 0.7, 'B'),
    ('VBAT', 60.0, 61.2, 58.0, 61.2, 0.7),
    # SYS trunk on the bottom layer, 0.5 mm: from the OUT-pin stub straight down to C16 and the LDO's input pin
    ('SYS', 62.6, 20.5, 62.6, 29.1, 0.5, 'B'), ('SYS', 62.6, 29.1, 63.0, 29.6, 0.5), ('SYS', 63.0, 29.6, 63.0, 30.2, 0.5),
    ('SYS', 63.0, 30.2, 61.14, 30.15, 0.5),
]
# other locked vias: (net, x, y)
LOCKED_VIAS = [('Net-(U2-COMP)', 20.85, 51.35), ('VBAT', 35.4, 39.4), ('VBAT', 54.2, 22.2), ('VBAT', 60.0, 61.2),
               ('SYS', 62.6, 20.5), ('SYS', 62.6, 29.1)]
# GND vias placed before routing: next to the boost's output capacitor GND pads, and in the notch above C6/C7
GND_VIAS = [(19.4, 54.0), (19.4, 55.8), (27.9, 54.1), (28.6, 39.7), (31.0, 39.7)]
