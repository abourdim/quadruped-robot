# Parametric frame for the quadruped (8x SG90).
# World frame: X forward, Y left, Z up, origin = centre of the bottom plate underside.
import math
import FreeCAD as App
import Part
from cadlib import *

PLATE_T, GAP = 3.0, 20.0                 # plate thickness, gap between plates (M3 x 20 standoffs)
TOP_Z = PLATE_T + GAP                    # underside of top plate
BOARD_STANDOFF = 10.0                    # M3 x 10 standoffs under the PCB
M3_CLEAR, M3_INSERT, M3_INSERT_DEPTH = 3.3, 4.0, 4.6


def rect_pts(L, W):
    return [(L / 2, W / 2), (-L / 2, W / 2), (-L / 2, -W / 2), (L / 2, -W / 2)]


# =====================================================================
# QUADRUPED  - hip (fore/aft swing) + knee per leg, 8 servos
# =====================================================================
class Quad:
    L, W, R = 130.0, 80.0, 8.0           # plate outline
    XH = 51.4                            # hip shaft X
    HIP_Z = PLATE_T + GAP / 2            # 13
    L1, L2 = 45.0, 55.0                  # hip->knee, knee->foot
    TF, TT = 6.0, 5.0                    # femur / tibia thickness
    BOLT_Z = -15.0                       # bracket bolts 15 mm in from the plate edge (clear of PCB holes)
    # 80 x 91 board; the 18650 holder sits on its rear strip, and the holder's own centre hole (40, 78.5) is the
    # fifth standoff. cx: the PCB x on the robot's centre line (37, the Super Mini), so the board's 6 mm extension
    # overhangs the plate on the right instead of pushing the left holes to the plate edge.
    BOARD = dict(w=80.0, h=91.0, cx=37.0, holes=[(4, 62), (70, 62), (17.5, 25.5), (49.5, 42.5), (40, 78.5)],
                 step='quadruped_controller/fab/quadruped_controller.step',
                 tex='quad_board.jpg',
                 supermini=(37.0, 10.76))          # ESP32-C3 Super Mini centre, PCB coords (USB toward PCB y=0)
    CELL = (40.0, 78.5, 9.3, 65.2)       # 18650 in the on-board holder: PCB centre x, y, radius, length (along PCB x)
    LEGS = [('FL', 1, 1), ('RL', -1, 1), ('FR', 1, -1), ('RR', -1, -1)]

    PCB_T = 1.6                          # FR4 thickness for the PCB femur option

    def __init__(self, femur='print'):
        # 'print': 6 mm printed femur.  'pcb': two 1.6 mm FR4 layers glued together (quad_femur_pcb/):
        # layer A (horn side) has the horn cut through it (= the 1.6 mm horn pocket), layer B carries the
        # knee servo, fixed with M2 bolts + nuts.
        self.pcb = femur == 'pcb'
        self.TF = 2 * self.PCB_T if self.pcb else 6.0

    @staticmethod
    def board_xy(bx, by):                # PCB coords -> robot XY (USB at the front)
        return (Quad.BOARD['h'] / 2 - by, Quad.BOARD.get('cx', Quad.BOARD['w'] / 2) - bx)

    # ---- frames ----
    def hip_S(self, sx, sy):
        return frame((sx * self.XH, sy * self.W / 2, self.HIP_Z), (sx, 0, 0), (0, sy, 0))

    def hip_O(self, sx, sy, a):
        return self.hip_S(sx, sy).multiply(rotz(sx * sy * 90 + a))

    def knee_S_local(self):              # knee servo frame inside the hip output frame
        return trans(self.L1, 0, HORN_MATE + self.TF)

    def knee_O(self, sx, sy, a_hip, a_knee):
        return self.hip_O(sx, sy, a_hip).multiply(self.knee_S_local()).multiply(rotz(a_knee))

    # ---- parts (local frames) ----
    def bracket(self):                   # in hip servo frame S; wall = plate edge
        xc = BODY_CX
        wall = box(xc - 18.8, xc + 18.8, -GAP / 2, GAP / 2, -3, 0)
        fl = [box(xc + 11.8, xc + 18.8, -GAP / 2, GAP / 2, -19, -3),
              box(xc - 18.8, xc - 11.8, -GAP / 2, GAP / 2, -19, -3)]
        holes = [cyl(M3_CLEAR / 2, (xc + s * 15.3, -GAP, self.BOLT_Z), (0, 1, 0), 2 * GAP) for s in (-1, 1)]
        return cut(fuse([wall] + fl), servo_mount_cuts(PILOT_PRINT) + holes)

    def bracket_bolts_world(self, sx, sy):
        m = self.hip_S(sx, sy)
        return [apply(m, (BODY_CX + s * 15.3, 0, self.BOLT_Z)) for s in (-1, 1)]

    def femur(self):                     # in hip output frame
        z0, z1 = HORN_MATE, HORN_MATE + self.TF
        body = capsule((0, 0), (self.L1 + 12, 0), 9.8, z0, z1)
        cuts = servo_mount_cuts(PILOT_LASER if self.pcb else PILOT_PRINT)
        if self.pcb:                     # router can't cut sharp inside corners: relief holes at the servo corners
            hl, w = SG90_L / 2 + FIT, SG90_W / 2 + FIT
            cuts += [zcyl(0.75, BODY_CX + i * hl, j * w, -30, 30) for i in (-1, 1) for j in (-1, 1)]
        kc = [placed(c, self.knee_S_local()) for c in cuts]
        return cut(body, [horn_pocket(0)] + kc)

    def tibia(self):                     # in knee output frame
        z0, z1 = HORN_MATE, HORN_MATE + self.TT
        body = taper((0, 0), 7.5, (self.L2 - 5, 0), 5.0, z0, z1)
        return cut(body, horn_pocket(0))

    def plates(self, pilot):
        pts = rect_pts(self.L, self.W)
        bolts = [p for (n, sx, sy) in self.LEGS for p in self.bracket_bolts_world(sx, sy)]
        bot = rounded_poly_plate(pts, 0, PLATE_T, self.R)
        top = rounded_poly_plate(pts, TOP_Z, TOP_Z + PLATE_T, self.R)
        bh = [zcyl(M3_CLEAR / 2, p.x, p.y, -1, 40) for p in bolts]
        boardh = [zcyl(1.6, *self.board_xy(*h), -1, 40) for h in self.BOARD['holes']]
        slots = [capsule((-8, s * 30), (12, s * 30), 2.5, -1, 40) for s in (-1, 1)] + \
                [capsule((-45, -6), (-45, 6), 3.0, -1, 40)]
        return cut(bot, bh), cut(top, bh + boardh + slots)

    # ---- assembly ----
    def assembly(self, a_hip=0.0, a_knee=0.0, pilot=PILOT_PRINT, legs_only=False):
        """returns list of (name, shape, group, joint) at the given joint angles (deg).
        a_hip/a_knee: dict leg->angle or a single number.  joint = which joint moves it."""
        P = []
        bot, top = self.plates(pilot)
        if not legs_only:
            P += [('plate_bottom', bot, 'frame', None), ('plate_top', top, 'frame', None)]
            cx, cy, r, ln = self.CELL                # cell axis along PCB x = robot Y, 1.2 mm above the board top
            x, y = self.board_xy(cx, cy)
            zc = TOP_Z + PLATE_T + BOARD_STANDOFF + 1.6 + 1.2 + r
            P.append(('battery', cyl(r, (x, y - ln / 2, zc), (0, 1, 0), ln), 'battery', None))
        br, fe, ti, sv = self.bracket(), self.femur(), self.tibia(), sg90_model()
        hn = horn_model(0)
        for (n, sx, sy) in self.LEGS:
            ah = a_hip[n] if isinstance(a_hip, dict) else a_hip
            ak = a_knee[n] if isinstance(a_knee, dict) else a_knee
            S, O = self.hip_S(sx, sy), self.hip_O(sx, sy, ah)
            KS = O.multiply(self.knee_S_local())
            KO = self.knee_O(sx, sy, ah, ak)
            P += [(n + '_bracket', placed(br, S), 'frame', None),
                  (n + '_hip_servo', placed(sv, S), 'servo', None),
                  (n + '_hip_horn', placed(hn, O), 'horn', n + '_hip'),
                  (n + '_femur', placed(fe, O), 'leg', n + '_hip'),
                  (n + '_knee_servo', placed(sv, KS), 'servo', n + '_hip'),
                  (n + '_knee_horn', placed(hn, KO), 'horn', n + '_knee'),
                  (n + '_tibia', placed(ti, KO), 'leg', n + '_knee')]
        return P

    def ignore(self):
        ig = set()
        for (n, sx, sy) in self.LEGS:
            ig |= {(n + '_hip_servo', n + '_hip_horn'), (n + '_knee_servo', n + '_knee_horn')}
        return ig

    def joints(self):
        J = []
        for (n, sx, sy) in self.LEGS:
            S = self.hip_S(sx, sy)
            KS = self.hip_O(sx, sy, 0).multiply(self.knee_S_local())
            J.append(dict(id=n + '_hip', parent=None, pivot=list(apply(S, (0, 0, 0))),
                          axis=list(apply(S, (0, 0, 1)) - apply(S, (0, 0, 0)))))
            J.append(dict(id=n + '_knee', parent=n + '_hip', pivot=list(apply(KS, (0, 0, 0))),
                          axis=list(apply(KS, (0, 0, 1)) - apply(KS, (0, 0, 0)))))
        return J

    def foot(self, n, ah, ak):
        sx, sy = [(s1, s2) for (m, s1, s2) in self.LEGS if m == n][0]
        return apply(self.knee_O(sx, sy, ah, ak), (self.L2, 0, HORN_MATE + self.TT / 2))

    def ik(self, n, x, depth):
        """foot target relative to hip axis: x forward, depth below hip. returns (a_hip, a_knee)
        with the knee pointing backward."""
        sx, sy = [(s1, s2) for (m, s1, s2) in self.LEGS if m == n][0]
        d = math.hypot(x, depth)
        c = (d * d - self.L1 ** 2 - self.L2 ** 2) / (2 * self.L1 * self.L2)
        k = math.acos(max(-1, min(1, c)))
        fem = math.atan2(x, depth) - math.atan2(self.L2 * math.sin(k), self.L1 + self.L2 * math.cos(k))
        fwd = self.fwd_sign(n)
        return math.degrees(fem) * fwd, math.degrees(k) * fwd

    def fwd_sign(self, n):
        p0, p1 = self.foot(n, 0, 0), self.foot(n, 5, 0)
        return 1 if p1.x > p0.x else -1
