"""NeoPixel ring geometry, shared by the *_neo board variants.

LED1 sits at the ring centre, LED2..LED8 on a circle around it with their pads pointing along the radius
(VDD and DOUT towards the centre, DIN and GND outwards), numbered clockwise. Copper, all locked before routing:
a closed 5 V circle on the top layer between LED1 and the ring LEDs, a stub from it to every VDD pad, and one via per
ring LED down to its 100 nF capacitor, which sits on the back right under the LED.
Coordinates are board-relative mm, y down; angles in degrees, clockwise from +x as seen from the top.
"""
import math
R_LED = 9.35          # ring radius: the tightest fit with the LED courtyards just clear of each other
R_5V = 5.2            # radius of the 5 V circle
R_CAP = 8.6           # radius of the capacitors on the back
STEP = 360.0 / 7


def at(cx, cy, ang, r, t=0.0):
    """point at radius r and tangential offset t (clockwise) on the direction ang"""
    a = math.radians(ang)
    return round(cx + r * math.cos(a) - t * math.sin(a), 3), round(cy + r * math.sin(a) + t * math.cos(a), 3)


def place(p, cx, cy, first, cap0=20):
    """LED1..LED8 on the front, the ring capacitors C(cap0+2)..C(cap0+8) on the back"""
    p('LED1', cx, cy, 0)
    for k in range(7):
        a = first + k * STEP
        p(f'LED{k + 2}', *at(cx, cy, a, R_LED), round(-a, 3))
        p(f'C{cap0 + k + 2}', *at(cx, cy, a, R_CAP), round(-a, 3), 'B')       # pad 1 (5 V) inwards


def copper(cx, cy, first, net='VSERVO'):
    """(tracks, vias) for zones_def.LOCKED_TRACKS / LOCKED_VIAS"""
    tr, vi, n = [], [], 56
    for i in range(n):
        a, b = at(cx, cy, first + i * 360 / n, R_5V), at(cx, cy, first + (i + 1) * 360 / n, R_5V)
        tr.append((net, *a, *b, 0.8))
    for k in range(7):
        a = first + k * STEP
        tr.append((net, *at(cx, cy, a, 5.0, -1.65), *at(cx, cy, a, 6.9, -1.65), 0.7))       # to the VDD pad
        v = at(cx, cy, a, R_5V)
        vi.append((net, *v))
        tr.append((net, *v, *at(cx, cy, a, R_CAP - 1.04), 0.6, 'B'))                        # to the capacitor
    return tr, vi
