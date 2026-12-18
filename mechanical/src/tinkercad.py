# Quadruped assembly with PCB femurs, as STL files for Tinkercad (it imports STL/OBJ/SVG, not STEP).
# Tinkercad drops every imported file onto the middle of the workplane, which loses the positions between
# files. So each group file carries two tiny 0.5 mm marker cubes at the corners of the whole assembly's
# bounding box: every file then has the same box and lands in the same place, and the groups line up.
# Run: freecad.cmd tinkercad.py
import sys, os, math
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))   # repo root
sys.path.insert(0, os.path.join(ROOT, 'mechanical', 'src'))
from robots import *
import Mesh, MeshPart

Q = Quad('pcb')
ah = {n: Q.ik(n, 0, 70)[0] for n, _, _ in Q.LEGS}
ak = {n: Q.ik(n, 0, 70)[1] for n, _, _ in Q.LEGS}
P = Q.assembly(ah, ak)

def board_shape(R, z):                    # controller STEP from KiCad, on its standoffs (as make_robots.py)
    s = Part.read(os.path.join(ROOT, R.BOARD['step']))
    w, h = R.BOARD['w'], R.BOARD['h']
    sub = [so for so in s.Solids if abs(so.BoundBox.XLength - w) < 0.5 and abs(so.BoundBox.YLength - h) < 0.5
           and so.BoundBox.ZLength < 2.0]
    bb = (sub[0] if sub else s).BoundBox
    s.translate(V(-(bb.XMin + bb.XMax) / 2, -(bb.YMin + bb.YMax) / 2, -bb.ZMin))
    s.rotate(V(0, 0, 0), V(0, 0, 1), -90)
    s.translate(V(*R.board_xy(w / 2, h / 2), z))   # board centre, if the board is not centred on the robot
    return s

zb = TOP_Z + PLATE_T + BOARD_STANDOFF
standoffs = [zcyl(2.5, *Q.board_xy(*hb), TOP_Z + PLATE_T, zb) for hb in Q.BOARD['holes']]
groups = {'1_frame': [], '2_servos': [], '3_femurs_pcb': [], '4_tibias': [], '5_battery': [], '6_controller_board': []}
for n, s, g, j in P:
    k = ('3_femurs_pcb' if n.endswith('_femur') else '4_tibias' if n.endswith('_tibia') else
         '2_servos' if g in ('servo', 'horn') else '5_battery' if g == 'battery' else '1_frame')
    groups[k].append((s, 0.08))
groups['1_frame'] += [(s, 0.08) for s in standoffs]
groups['6_controller_board'].append((board_shape(Q, zb), 0.15))

def write_groups(OUT, prefix, groups):
  os.makedirs(OUT, exist_ok=True)
  bb = App.BoundBox()
  for items in groups.values():
      for s, _ in items: bb.add(s.BoundBox)
  m0, m1 = V(bb.XMin - 1, bb.YMin - 1, bb.ZMin - 1), V(bb.XMax + 1, bb.YMax + 1, bb.ZMax + 1)
  marker = lambda p: Part.makeBox(0.5, 0.5, 0.5, p - V(0.25, 0.25, 0.25))

  def mesh_of(items, markers=True):
      m = Mesh.Mesh()
      for s, d in items + ([(marker(m0), 0.1), (marker(m1), 0.1)] if markers else []):
          m.addMesh(MeshPart.meshFromShape(Shape=s, LinearDeflection=d, AngularDeflection=0.35, Relative=False))
      return m

  allm = Mesh.Mesh()
  for k, items in groups.items():
      m = mesh_of(items)
      m.write(os.path.join(OUT, prefix + k + '.stl'))
      allm.addMesh(mesh_of(items, markers=False))
      print('TC', k, m.CountFacets, round(os.path.getsize(os.path.join(OUT, prefix + k + '.stl')) / 1e6, 2), 'MB',
            [round(m.BoundBox.XLength, 1), round(m.BoundBox.YLength, 1), round(m.BoundBox.ZLength, 1)])
  allm.write(os.path.join(OUT, prefix + 'all_in_one.stl'))
  print('TC all', allm.CountFacets, round(os.path.getsize(os.path.join(OUT, prefix + 'all_in_one.stl')) / 1e6, 2), 'MB',
        [round(allm.BoundBox.XLength, 1), round(allm.BoundBox.YLength, 1), round(allm.BoundBox.ZLength, 1)])

OUT = ROOT + '/mechanical/quadruped/tinkercad'
write_groups(OUT, 'quadruped_', groups)

# the two flat PCB femur layers on their own, lying flat, for editing
f = Q.femur()
big = lambda z0, z1: box(-30, 100, -30, 30, z0, z1)
for nm, z in (('A_horn_side', HORN_MATE), ('B_servo_side', HORN_MATE + Q.PCB_T)):
    L = f.common(big(z, z + Q.PCB_T)); L.translate(V(0, 0, -z))
    MeshPart.meshFromShape(Shape=L, LinearDeflection=0.03, AngularDeflection=0.2, Relative=False).write(
        os.path.join(OUT, 'femur_pcb_layer_' + nm + '.stl'))
print('TC done')

