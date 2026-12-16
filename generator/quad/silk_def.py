import pcbnew
R = pcbnew.GR_TEXT_H_ALIGN_RIGHT
L = pcbnew.GR_TEXT_H_ALIGN_LEFT
SILK = []
legs = ['FL-H', 'FL-K', 'RL-H', 'RL-K', 'FR-H', 'FR-K', 'RR-H', 'RR-K']
for i, y in enumerate((31, 38, 45, 52)):
    SILK += [('-', 2.7, y - 2.4, 0.8), ('+', 5.24, y - 2.4, 0.8), ('S', 7.78, y - 2.4, 0.8),
             (f'S{i+1} {legs[i]}', 9.0, y - 2.4, 0.7, {'just': L}),
             ('-', 71.3, y - 2.4, 0.8), ('+', 68.76, y - 2.4, 0.8), ('S', 66.22, y - 2.4, 0.8),
             (f'S{i+5} {legs[i+4]}', 65.0, y - 2.4, 0.7, {'just': R})]
SILK += [
    ('CHG', 67.6, 8.0, 0.6, {'just': R}), ('USB', 67.6, 13.0, 0.6, {'just': R}),
    ('1S LiPo 3.0-4.2V', 37.5, 50.0, 0.7),
    ('QUADRUPED-8 CTRL  ESP32-C3 Super Mini  rev B', 37.0, 33.0, 1.2, {'bold': True, 'back': True}),
]
