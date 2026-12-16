# PCB femur for the quadruped: outline of the two FR4 layers from the CAD, joined by break-off tabs,
# written as JSON for generator/femur_board.py; plus a clash sweep of the robot with PCB femurs.
# Run: freecad.cmd femur_pcb.py
import sys, os, json, itertools
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))   # repo root
sys.path.insert(0, os.path.join(ROOT, 'mechanical', 'src'))
from robots import *

OUT = ROOT + '/quad_femur_pcb'
Q = Quad('pcb')
T = Q.PCB_T
GAP = 2.0                                       # gap between the two layers in the panel
R_END = 9.8
TABS = [23.0, 54.0]                             # tab centres along the femur (x)
TAB_W, BITE_D, BITE_P = 4.0, 0.6, 1.0           # tab width, mouse-bite drill and pitch

f = Q.femur()                                   # hip output frame, z = HORN_MATE .. HORN_MATE + 3.2
big = lambda z0, z1: box(-30, 100, -30, 30, z0, z1)
A = f.common(big(HORN_MATE, HORN_MATE + T)); A.translate(V(0, 0, -HORN_MATE))
B = f.common(big(HORN_MATE + T, HORN_MATE + 2 * T)); B.translate(V(0, 0, -HORN_MATE - T))
dy = -(2 * R_END + GAP)
Bp = B.copy(); Bp.translate(V(0, dy, 0))
tabs = [box(c - TAB_W / 2, c + TAB_W / 2, dy + R_END - 0.5, -R_END + 0.5, 0, T) for c in TABS]
panel = fuse([A, Bp] + tabs)

def pt(v): return [round(v.x, 4), round(v.y, 4)]
edges = []
for w in panel.slice(V(0, 0, 1), T / 2):
    for e in w.Edges:
        t = type(e.Curve).__name__
        if t in ('Line', 'LineSegment'):
            edges.append(dict(t='line', a=pt(e.Vertexes[0].Point), b=pt(e.Vertexes[-1].Point)))
        elif t == 'Circle':
            c = e.Curve
            if e.isClosed():
                edges.append(dict(t='circle', c=pt(c.Center), r=round(c.Radius, 4)))
            else:
                m = e.valueAt((e.FirstParameter + e.LastParameter) / 2)
                edges.append(dict(t='arc', a=pt(e.Vertexes[0].Point), m=pt(m), b=pt(e.Vertexes[-1].Point)))
        else:
            raise SystemExit('unsupported edge ' + t)
n = int(round(TAB_W / BITE_P)) - 1
bites = [[c + (i - (n - 1) / 2) * BITE_P, y] for c in TABS for y in (-R_END, dy + R_END) for i in range(n)]
kn = Q.knee_S_local()
geo = dict(edges=edges, bites=bites, bite_d=BITE_D, thickness=T, b_offset=dy,
           knee=[Q.L1, 0], servo_holes=[[BODY_CX + Q.L1 + s * SG90_HOLE_PITCH / 2, 0] for s in (-1, 1)],
           servo_cut=[BODY_CX + Q.L1 - SG90_L / 2 - FIT, BODY_CX + Q.L1 + SG90_L / 2 + FIT, SG90_W / 2 + FIT],
           horn_tip=HORN_LEN + HORN_R2 + POCKET_FIT, r_end=R_END, length=Q.L1 + 12)
json.dump(geo, open(OUT + '/femur_outline.json', 'w'), indent=1)

# stacked pair in the femur frame, for checking in CAD
Part.makeCompound([A, B.translated(V(0, 0, T))]).exportStep(OUT + '/femur_pcb_pair.step')

# robot clash sweep with PCB femurs (same angles as make_robots.py)
hits = {}
for ah, ak in itertools.product([-45, -20, 0, 20, 45], [-110, -60, 0, 60, 110]):
    P = Q.assembly(ah, ak)
    h = clash([(nm, s) for nm, s, g, j in P], Q.ignore())
    if h: hits['hip %d knee %d' % (ah, ak)] = h
P0 = Q.assembly({n: Q.ik(n, 0, 70)[0] for n, _, _ in Q.LEGS}, {n: Q.ik(n, 0, 70)[1] for n, _, _ in Q.LEGS})
h = clash([(nm, s) for nm, s, g, j in P0], Q.ignore())
print('FEMURPCB edges', len(edges), 'bites', len(bites), 'clash', hits or 'none', 'stand', h or 'none')
print('FEMURPCB size A', [round(A.BoundBox.XLength, 2), round(A.BoundBox.YLength, 2)],
      'panel', [round(panel.BoundBox.XLength, 2), round(panel.BoundBox.YLength, 2)])
