# FreeCAD: STEP model of the Super Mini socket from the same boxes (KiCad uses it for STEP export).
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) if '__file__' in dir() else '.')
import FreeCAD, Part
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import supermini as sm
shapes = []
for x0, x1, y0, y1, z0, z1, c, n in sm.BOXES:
    # KiCad 3D frame: y up, so flip footprint y
    shapes.append(Part.makeBox(x1 - x0, y1 - y0, z1 - z0, FreeCAD.Vector(x0, -y1, z0)))
comp = Part.makeCompound(shapes)
out = os.path.join(HERE, 'lib', 'RobotParts.3dshapes', sm.FP + '.step')
comp.exportStep(out)
print('STEP_OK', out, comp.BoundBox)
