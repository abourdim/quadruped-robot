import pcbnew
R = pcbnew.GR_TEXT_H_ALIGN_RIGHT
L = pcbnew.GR_TEXT_H_ALIGN_LEFT
SILK = []
legs = ['FL-H', 'FL-K', 'RL-H', 'RL-K', 'FR-H', 'FR-K', 'RR-H', 'RR-K']
for i, y in enumerate((31, 38, 45, 52)):
    SILK += [('-', 2.7, y - 2.4, 0.8), ('+', 5.24, y - 2.4, 0.8), ('S', 7.78, y - 2.4, 0.8),
             (f'S{i+1} {legs[i]}', 5.24, y - 3.5, 0.7),
             ('-', 71.3, y - 2.4, 0.8), ('+', 68.76, y - 2.4, 0.8), ('S', 66.22, y - 2.4, 0.8),
             (f'S{i+5} {legs[i+4]}', 68.76, y - 3.5, 0.7)]
SILK += [
    ('ON', 10.5, 5.6, 0.7), ('OFF', 6.5, 5.6, 0.7),
    ('2 x 18650 in series, no charging: charge the cells outside', 40.0, 107.0, 1.0, {'back': True}),
    ('QUADRUPED-8 CTRL 2S  ESP32-C3 Super Mini  rev A', 37.0, 33.0, 1.2, {'bold': True, 'back': True}),
]
