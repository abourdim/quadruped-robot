from placement import MX, W, SERVO_Y, HDR_X, BT2_Y
SILK = []
legs = ['FL-H', 'FL-K', 'RL-H', 'RL-K', 'FR-H', 'FR-K', 'RR-H', 'RR-K']
for i, y in enumerate(SERVO_Y):
    for x, s, n in ((0, 1, i), (W, -1, i + 4)):
        SILK += [('-', x + s * 3.25, y - 2.7, 0.6), (f'S{n+1}', x + s * 4.55, y - 2.9, 0.75)]
        SILK += [(c, x + s * 3.5, y + dy, 1.0, {'back': True}) for c, dy in (('-', -2.54), ('+', 0), ('S', 2.54))]
        SILK += [(f'S{n+1} {legs[n]}', x + s * 6.85, y, 0.8, {'back': True})]
SILK += [
    ('ON', 42.5, 5.4, 0.6), ('OFF', 38.5, 5.4, 0.6),
    ('+', 14.2, 7.9, 0.8), ('-', 11.66, 7.9, 0.8), ('+', 20.8, 9.0, 0.8), ('-', 18.8, 8.7, 0.8),
    ('2S PACK 6-8.4V OR 2 CELLS, NOT BOTH', 46.5, 39.4, 0.9, {'back': True}),
    ('2 x 18650 in series, no charging: charge the cells outside', 40.5, 54.6, 0.9, {'back': True}),
    ('Capacitor beside each LED: 100 nF', 40.5, 56.4, 0.9, {'back': True}),
    ('QUADRUPED-8 CTRL 2S NEO  rev C', 40.5, 52.6, 1.0, {'bold': True, 'back': True}),
]
# names the automatic placement has no room for
BY_HAND = [('R12', MX + 4.15, 2.7, 90), ('R13', MX + 1.74, 2.7, 90), ('R14', MX - 0.72, 2.7, 90), ('R15', MX - 3.15, 2.7, 90), ('C9', MX - 4.1, 2.7, 90),
           ('C10', MX + 5.3, 16.9, 0)]
BY_HAND += [(r, x, 28.25, 0) for r, x in (('C4', 54.6), ('U2', 58.4), ('C5', 62.0), ('R4', 64.15), ('R2', 66.25), ('R3', 68.35), ('C6', 70.45))]
SILK += [(r, x, y, 0.6, {'rot': a}) for r, x, y, a in BY_HAND]
REFS_BOTH_SIDES = True
# no printed name: servo headers (S1..S8 printed), the LEDs (all the same part) and their capacitors (all 100 nF)
HIDE_REFS = [f'J{n}' for n in range(2, 10)] + [f'LED{n}' for n in range(1, 17)] + [f'C{n}' for n in range(21, 37)] + [b[0] for b in BY_HAND]
