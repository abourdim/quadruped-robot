from placement import W, SERVO_Y
SILK = []
legs = ['FL-H', 'FL-K', 'RL-H', 'RL-K', 'FR-H', 'FR-K', 'RR-H', 'RR-K']
for i, y in enumerate(SERVO_Y):
    for x, s, n in ((0, 1, i), (W, -1, i + 4)):
        SILK += [('-', x + s * 2.7, y - 2.2, 0.8), ('+', x + s * 5.24, y - 2.2, 0.8), ('S', x + s * 7.78, y - 2.2, 0.8),
                 (f'S{n+1} {legs[n]}', x + s * 4.6, y - 3.4, 0.7)]
SILK += [
    ('ON', 10.5, 5.6, 0.7), ('OFF', 6.5, 5.6, 0.7),
    ('+', 17.8, 8.1, 0.8), ('-', 15.26, 8.1, 0.8), ('+', 27.2, 8.6, 0.8), ('-', 21.2, 8.6, 0.8),
    ('2S PACK 6-8.4V', 14.6, 10.2, 0.7), ('OR 2 CELLS, NOT BOTH', 14.6, 11.5, 0.7),
    ('2 x 18650 in series, no charging: charge the cells outside', 40.0, 107.0, 1.0, {'back': True}),
    ('QUADRUPED-8 CTRL 2S NEO  ESP32-C3 Super Mini  rev A', 40.0, 104.0, 1.2, {'bold': True, 'back': True}),
]
REFS_BOTH_SIDES = True
HIDE_REFS = [f'J{n}' for n in range(2, 10)]       # servo headers: S1..S8 printed
