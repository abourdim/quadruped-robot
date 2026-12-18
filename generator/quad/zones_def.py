# High-current copper on F.Cu for the quadruped (board-relative mm). Zone fill clears around other nets.
POWER_ZONES = [
    # battery input: XT30 + to Q1 drains (pins 5-8)
    ('/BAT_IN', [(37.4, 41.2), (41.8, 41.2), (41.8, 54.4), (37.4, 54.4)]),
    # protected battery: Q1 sources -> C6/C7 -> L1 input
    ('VBAT', [(19.8, 38.8), (36.0, 38.8), (36.0, 45.0), (19.8, 45.0)]),
    # boost switch node: L1 output -> U2 SW
    ('Net-(U2-SW)', [(19.9, 44.5), (24.2, 44.5), (24.2, 49.0), (19.9, 49.0)]),
    # servo rail, left: U2 VOUT down to C12-C14, bottom bar to bulk C15, up the left header V+ pins
    ('VSERVO', [(3.9, 29.8), (6.6, 29.8), (6.6, 58.6), (21.4, 58.6), (21.4, 50.0), (23.4, 50.0), (23.4, 58.6),
                (51.0, 58.6), (51.0, 61.4), (3.9, 61.4)]),
    # servo rail, right: header V+ pins down and across to C15
    ('VSERVO', [(67.4, 29.8), (70.1, 29.8), (70.1, 55.2), (47.8, 55.2), (47.8, 53.2), (67.4, 53.2)]),
]
