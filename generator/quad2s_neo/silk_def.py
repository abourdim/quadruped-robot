from placement import W, SERVO_Y, HDR_X, BT2_Y
SILK = []
legs = ['FL-H', 'FL-K', 'RL-H', 'RL-K', 'FR-H', 'FR-K', 'RR-H', 'RR-K']
for i, y in enumerate(SERVO_Y):
    for x, s, n in ((0, 1, i), (W, -1, i + 4)):
        SILK += [(c, x + s * 3.3, y + dy, 0.7) for c, dy in (('-', -2.54), ('S', 2.54))]
        SILK += [(f'S{n+1} {legs[n]}' if s > 0 else f'{legs[n]} S{n+1}', x + s * 7.15, y + 3.85, 0.65)]
        SILK += [(c, x + s * 3.5, y + dy, 1.0, {'back': True}) for c, dy in (('-', -2.54), ('+', 0), ('S', 2.54))]
SILK += [
    ('ON', 42.0, 5.4, 0.6), ('OFF', 38.0, 5.4, 0.6),
    ('+', 13.7, 7.9, 0.8), ('-', 11.16, 7.9, 0.8), ('+', 20.3, 9.0, 0.8), ('-', 18.3, 8.7, 0.8),
    ('2S PACK 6-8.4V OR 2 CELLS, NOT BOTH', 46.0, 39.4, 0.9, {'back': True}),
    ('2 x 18650 in series, no charging: charge the cells outside', 40.0, 54.6, 0.9, {'back': True}),
    ('QUADRUPED-8 CTRL 2S NEO  rev B', 40.0, 52.6, 1.0, {'bold': True, 'back': True}),
]
REFS_BOTH_SIDES = True
HIDE_REFS = [f'J{n}' for n in range(2, 10)] + [f'LED{n}' for n in range(9, 17)]       # servo headers and their LEDs: S1..S8 printed
