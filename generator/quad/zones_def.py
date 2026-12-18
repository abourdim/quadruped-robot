# High-current copper on F.Cu for the quadruped (board-relative mm). prep_route.py hands these to the router as
# planes (other nets keep out, own pads connect through them); post_route.py adds them as zones after routing.
POWER_ZONES = [
    # battery input (top edge): JST pin 1 down to Q1's drains (pins 5-8, top row); the terminal joins on the bottom layer
    ('BAT_IN', [(23.9, 6.0), (26.9, 6.0), (26.9, 10.95), (22.4, 10.95), (22.4, 9.6), (23.9, 9.6)]),
    # battery after reverse protection: Q1 sources (bottom row) to the VBAT trunk via
    ('VBAT', [(22.2, 15.4), (25.65, 15.4), (25.65, 17.6), (22.2, 17.6)]),
    # VBAT trunk via at the boost to the switch FET Q3 source
    ('VBAT', [(31.6, 48.2), (35.9, 48.2), (35.9, 49.5), (31.6, 49.5)]),
    # switched boost input: Q3 drain -> C6/C7 -> L1 input. The notch leaves C6/C7's GND pads in the GND pour.
    ('VBST', [(19.8, 38.8), (27.3, 38.8), (27.3, 42.1), (32.3, 42.1), (32.3, 38.8), (33.6, 38.8), (33.6, 45.0),
              (31.7, 45.0), (31.7, 47.0), (30.3, 47.0), (30.3, 45.0), (24.5, 45.0), (24.5, 43.9), (19.8, 43.9)]),
    # boost switch node: L1 output -> U2 SW
    ('Net-(U2-SW)', [(19.9, 44.2), (24.2, 44.2), (24.2, 48.8), (19.9, 48.8)]),
    # servo rail, one piece: U2 VOUT (pin 6) straight down past C12/C13 pad 1, a bar along the bottom to C14,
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
    # VBAT trunk on the bottom layer: 1.0 mm from Q1's sources (via at the top left) down under U4 to a junction at
    # (35.4, 39.4); from there 1.0 mm down to the via at Q3, and 0.7 mm right past H4, then one branch up to via B
    # beside C5 / the charger's BAT pins, one down to via C under C1's body (VBAT bulk cap)
    ('VBAT', 23.4, 17.0, 23.4, 23.4, 1.0, 'B'), ('VBAT', 23.4, 23.4, 35.4, 35.4, 1.0, 'B'),
    ('VBAT', 35.4, 35.4, 35.4, 39.4, 1.0, 'B'),
    ('VBAT', 35.4, 48.7, 35.4, 39.4, 1.0, 'B'), ('VBAT', 35.4, 39.4, 50.5, 39.4, 0.7, 'B'), ('VBAT', 50.5, 39.4, 54.2, 35.7, 0.7, 'B'),
    ('VBAT', 54.2, 35.7, 54.2, 22.2, 0.7, 'B'), ('VBAT', 54.2, 22.2, 56.55, 22.2, 0.7),
    ('VBAT', 56.55, 22.2, 56.55, 20.5, 0.7),
    ('VBAT', 50.5, 39.4, 60.0, 48.9, 0.7, 'B'), ('VBAT', 60.0, 48.9, 60.0, 61.2, 0.7, 'B'),
    ('VBAT', 60.0, 61.2, 58.0, 61.2, 0.7),
    # SYS trunk on the bottom layer, 0.5 mm: from the OUT-pin stub straight down to C16 and the LDO's input pin
    ('SYS', 62.6, 20.5, 62.6, 29.1, 0.5, 'B'), ('SYS', 62.6, 29.1, 63.0, 29.6, 0.5), ('SYS', 63.0, 29.6, 63.0, 30.2, 0.5),
    # ...and on to the LDO's VIN (pin 1, bottom right); its top-right pin 3 is EN, now driven by the on/off switch
    ('SYS', 62.6, 29.1, 62.6, 33.5, 0.5, 'B'), ('SYS', 62.6, 33.5, 61.6, 33.5, 0.5), ('SYS', 61.6, 33.5, 61.14, 33.04, 0.5),
    ('SYS', 61.14, 33.04, 61.14, 32.05, 0.5),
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
# other locked vias: (net, x, y)
LOCKED_VIAS = [('Net-(U2-COMP)', 20.85, 51.35), ('VBAT', 35.4, 48.7), ('VBAT', 54.2, 22.2), ('VBAT', 60.0, 61.2),
               ('VBAT', 23.4, 17.0),
               ('SYS', 62.6, 20.5), ('SYS', 62.6, 29.1), ('SYS', 62.6, 33.5)]
# GND vias placed before routing: next to the boost's output capacitor GND pads, and in the notch above C6/C7
GND_VIAS = [(19.4, 54.0), (19.4, 55.8), (27.9, 54.1), (28.6, 39.7), (31.0, 39.7), (9.9, 11.3), (9.9, 10.0)]
