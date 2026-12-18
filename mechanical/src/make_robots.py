# Build every CAD output:  freecad.cmd make_robots.py   (or ./build.sh)
import sys, os, json, math, time, itertools
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))   # repo root
sys.path.insert(0, os.path.join(ROOT, 'mechanical', 'src'))
import FreeCAD as App, Part
from robots import *

MECH = ROOT + '/mechanical'
VIEW = ROOT + '/robot_3d/cad'
QUICK = '--quick' in sys.argv
report = {}


def mk(*p):
    d = os.path.join(*p)
    os.makedirs(d, exist_ok=True)
    return d


def board_shape(R, z):
    """KiCad STEP of the controller, rotated/centred onto the top plate standoffs."""
    s = Part.read(os.path.join(ROOT, R.BOARD['step']))
    w, h = R.BOARD['w'], R.BOARD['h']
    sub = [so for so in s.Solids if abs(so.BoundBox.XLength - w) < 0.5 and abs(so.BoundBox.YLength - h) < 0.5
           and so.BoundBox.ZLength < 2.0]
    bb = (sub[0] if sub else s).BoundBox
    s.translate(V(-(bb.XMin + bb.XMax) / 2, -(bb.YMin + bb.YMax) / 2, -bb.ZMin))
    s.rotate(V(0, 0, 0), V(0, 0, 1), -90)        # PCB +x -> robot -Y, PCB down (y) -> robot back
    s.translate(V(*R.board_xy(w / 2, h / 2), z))   # board centre, if the board is not centred on the robot
    return s


def mass(shape, infill=0.45):
    return shape.Volume / 1000 * 1.24 * infill  # PLA, rough (walls+infill)


# ------------------------------------------------------------------ parts
def export_parts(name, items, plates):
    d_stl, d_step, d_dxf = mk(MECH, name, 'stl'), mk(MECH, name, 'step'), mk(MECH, name, 'dxf')
    rows = []
    for (fn, shape, qty, pose) in items:
        s = to_print_pose(shape, **pose)
        write_stl(s, os.path.join(d_stl, fn + '.stl'))
        s.exportStep(os.path.join(d_step, fn + '.step'))
        bb = s.BoundBox
        rows.append(dict(part=fn, qty=qty, size='%.0f x %.0f x %.0f' % (bb.XLength, bb.YLength, bb.ZLength),
                         grams=round(mass(s), 1)))
    for (fn, shape) in plates:
        n = write_dxf(shape, os.path.join(d_dxf, fn + '_3mm.dxf'))
        rows.append(dict(part=fn + '_3mm.dxf', entities=n))
    return rows


def export_assembly(name, P, R, z_board):
    comp = [s for (n, s, g, j) in P]
    try:
        comp.append(board_shape(R, z_board))
        board_ok = True
    except Exception as e:
        board_ok = str(e)
    Part.makeCompound(comp).exportStep(os.path.join(MECH, name, name + '_assembly.step'))
    return board_ok


def export_viewer(key, R, P0, extra):
    d = mk(VIEW, key)
    parts = []
    for (n, s, g, j) in P0:
        fn = n + '.stl'
        write_stl(s, os.path.join(d, fn), fine=0.12)
        parts.append(dict(name=n, file=key + '/' + fn, group=g, joint=j))
    out = dict(parts=parts, joints=R.joints(), board=dict(w=R.BOARD['w'], h=R.BOARD['h'], tex=R.BOARD['tex'],
               cx=R.BOARD.get('cx', R.BOARD['w'] / 2),
               z=TOP_Z + PLATE_T + BOARD_STANDOFF,
               holes=[R.board_xy(*h) for h in R.BOARD['holes']],
               supermini=R.board_xy(*R.BOARD['supermini'])))   # plug-in ESP32-C3 Super Mini, 8.5 mm headers
    out.update(extra)
    return out


t0 = time.time()
viewer = {}

# ================= QUADRUPED =================
Q = Quad()
qb, qt = Q.plates(PILOT_PRINT)
qbl, qtl = Q.plates(PILOT_LASER)
report['quad_parts'] = export_parts('quadruped', [
    ('plate_bottom', qb, 1, {}), ('plate_top', qt, 1, {}),
    ('hip_bracket', Q.bracket(), 4, dict(flip=True)),
    ('femur', Q.femur(), 4, dict(flip=True)),
    ('tibia', Q.tibia(), 4, dict(flip=True))],
    [('plate_bottom', qbl), ('plate_top', qtl)])

# standing pose: feet under the hips, 70 mm below the hip axis
stand_h = {n: Q.ik(n, 0, 70)[0] for (n, _, _) in Q.LEGS}
stand_k = {n: Q.ik(n, 0, 70)[1] for (n, _, _) in Q.LEGS}
PQ = Q.assembly(stand_h, stand_k)
report['quad_board_step'] = export_assembly('quadruped', PQ, Q, TOP_Z + PLATE_T + BOARD_STANDOFF)
feet = [Q.foot(n, stand_h[n], stand_k[n]) for (n, _, _) in Q.LEGS]
report['quad_stand'] = dict(hip_deg=round(list(stand_h.values())[0], 1), knee_deg=round(list(stand_k.values())[0], 1),
                            ground_clearance_mm=round(-min(f.z for f in feet), 1),
                            feet=[[round(f.x, 1), round(f.y, 1), round(f.z, 1)] for f in feet])

# clash sweep (same angles on all legs)
hips = [-45, -20, 0, 20, 45] if not QUICK else [-45, 45]
knees = [-110, -60, 0, 60, 110] if not QUICK else [-110, 110]
hits = {}
for ah, ak in itertools.product(hips, knees):
    P = Q.assembly(ah, ak)
    h = clash([(n, s) for n, s, g, j in P], Q.ignore())
    if h:
        hits['hip %d knee %d' % (ah, ak)] = h
report['quad_clash'] = hits or 'none'
# gait reach: trot stroke +-25 mm at 70 mm depth, 20 mm lift
report['quad_gait'] = {('x=%d,d=%d' % (x, d)): [round(a, 1) for a in Q.ik('FL', x, d)]
                       for x, d in [(-25, 70), (25, 70), (0, 50)]}
viewer['quad'] = export_viewer('quad', Q, Q.assembly(0, 0), dict(
    L1=Q.L1, L2=Q.L2, hipZ=Q.HIP_Z, standoffs=[], stand=[0, 70],
    legs={n: dict(fwdHip=Q.fwd_sign(n), fwdKnee=Q.fwd_sign(n), hip=list(Q.hip_S(sx, sy).multiply(V(0, 0, 0))))
          for (n, sx, sy) in Q.LEGS}))
print('quad done', round(time.time() - t0, 1))

# ================= fit test =================
plate = cut(box(BODY_CX - 21, BODY_CX + 21, -10, 10, -3, 0), servo_mount_cuts(PILOT_PRINT))
pad = cut(box(-8, 22, -8.5, 8.5, HORN_MATE, HORN_MATE + 5), horn_pocket(0))
a, b = to_print_pose(plate), to_print_pose(pad, flip=True)
b.translate(V(0, 24, 0))
fit = Part.makeCompound([a, b])
mk(MECH, 'fit_test')
write_stl(fit, MECH + '/fit_test/fit_test.stl')
fit.exportStep(MECH + '/fit_test/fit_test.step')

json.dump(viewer, open(VIEW + '/robots.json', 'w'), indent=1, default=lambda v: [v.x, v.y, v.z])
json.dump(report, open(MECH + '/build_report.json', 'w'), indent=1, default=str)
print(json.dumps(report, indent=1, default=str))
print('total', round(time.time() - t0, 1))
