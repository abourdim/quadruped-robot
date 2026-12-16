# Shared geometry helpers + SG90 servo / horn interface (FreeCAD Part API).
# All units mm. Change the SG90_* / HORN_* values after printing fit_test.stl
# and measuring your own servos, then rebuild with build.sh.
import math
import FreeCAD as App
import Part

V = App.Vector

# ---------------- SG90 (servo frame S) ----------------
# Origin: shaft axis on the plane of the tab underside (the face that rests on
# the mounting surface).  +z = shaft direction.  +x = from body centre toward
# the shaft end (the body extends mostly toward -x).
SG90_L = 22.8        # body length
SG90_W = 12.2        # body width
SG90_BASE = 15.8     # tab underside -> body base
SG90_TOP = 6.9       # tab underside -> top of rectangular body (22.7 total)
SG90_SHAFT_END = 6.0 # shaft axis -> near body end
SG90_TAB_SPAN = 32.0 # tab tip to tab tip
SG90_TAB_T = 2.5
SG90_HOLE_PITCH = 27.8
SG90_BOSS_R, SG90_BOSS_TOP = 5.9, 11.0
SG90_SPLINE_R, SG90_SPLINE_TOP = 2.4, 14.0
BODY_CX = SG90_SHAFT_END - SG90_L / 2          # body centre x (-5.4)

FIT = 0.3            # clearance added per side to the body cut-out
PILOT_PRINT = 1.7    # self-tapping pilot for the servo's own screws (printed)
PILOT_LASER = 2.2    # through hole for M2 bolt + nut (laser-cut acrylic)

# ---------------- single-arm horn (moves with the output) ----------------
HORN_MATE = 13.2     # tab underside -> horn arm underside = mating face of the link
HORN_T = 1.6         # arm thickness = pocket depth
HORN_HUB_R = 3.5
HORN_R1, HORN_R2, HORN_LEN = 3.2, 2.1, 16.5    # arm half-width at hub / tip, tip centre
POCKET_FIT = 0.3
SCREW_ACCESS_R = 2.75


def box(x0, x1, y0, y1, z0, z1):
    return Part.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))


def cyl(r, p, d, h):
    """cylinder radius r from point p along unit dir d, height h"""
    return Part.makeCylinder(r, h, V(*p), V(*d))


def zcyl(r, x, y, z0, z1):
    return Part.makeCylinder(r, z1 - z0, V(x, y, z0), V(0, 0, 1))


def fuse(shapes):
    s = shapes[0]
    if len(shapes) > 1:
        s = s.fuse(shapes[1:])
    return s.removeSplitter()


def cut(a, tools):
    return a.cut(tools if isinstance(tools, list) else [tools]).removeSplitter() if tools else a


def capsule(p, q, r, z0, z1):
    """2D slot (stadium) from p to q (xy) radius r, extruded z0..z1"""
    (x0, y0), (x1, y1) = p, q
    L = math.hypot(x1 - x0, y1 - y0)
    parts = [zcyl(r, x0, y0, z0, z1), zcyl(r, x1, y1, z0, z1)]
    if L > 1e-6:
        b = box(0, L, -r, r, z0, z1)
        b.rotate(V(0, 0, 0), V(0, 0, 1), math.degrees(math.atan2(y1 - y0, x1 - x0)))
        b.translate(V(x0, y0, 0))
        parts.append(b)
    return fuse(parts)


def taper(c1, r1, c2, r2, z0, z1):
    """hull of two circles, extruded"""
    dx, dy = c2[0] - c1[0], c2[1] - c1[1]
    L = math.hypot(dx, dy)
    a = math.atan2(dy, dx)
    phi = math.acos((r1 - r2) / L)
    pts = []
    for s in (1, -1):
        ang = a + s * phi
        pts.append((c1[0] + r1 * math.cos(ang), c1[1] + r1 * math.sin(ang)))
        pts.append((c2[0] + r2 * math.cos(ang), c2[1] + r2 * math.sin(ang)))
    quad = [pts[0], pts[1], pts[3], pts[2]]
    w = Part.makePolygon([V(x, y, z0) for x, y in quad + [quad[0]]])
    prism = Part.Face(w).extrude(V(0, 0, z1 - z0))
    return fuse([prism, zcyl(r1, c1[0], c1[1], z0, z1), zcyl(r2, c2[0], c2[1], z0, z1)])


def poly_prism(pts, z0, z1):
    w = Part.makePolygon([V(x, y, z0) for x, y in pts] + [V(pts[0][0], pts[0][1], z0)])
    return Part.Face(w).extrude(V(0, 0, z1 - z0))


def round_vertical_edges(solid, r):
    edges = [e for e in solid.Edges
             if len(e.Vertexes) == 2
             and abs(e.Vertexes[0].Point.x - e.Vertexes[1].Point.x) < 1e-6
             and abs(e.Vertexes[0].Point.y - e.Vertexes[1].Point.y) < 1e-6]
    return solid.makeFillet(r, edges) if edges else solid


def rounded_poly_plate(pts, z0, z1, r):
    return round_vertical_edges(poly_prism(pts, z0, z1), r)


# ---------------- frames ----------------
def frame(o, x, z):
    """4x4 matrix of a right-handed frame with origin o, x axis, z axis (world)"""
    o, x, z = V(*o), V(*x).normalize(), V(*z).normalize()
    y = z.cross(x)
    return App.Matrix(x.x, y.x, z.x, o.x,
                      x.y, y.y, z.y, o.y,
                      x.z, y.z, z.z, o.z,
                      0, 0, 0, 1)


def rotz(deg):
    m = App.Matrix()
    m.rotateZ(math.radians(deg))
    return m


def trans(x, y, z):
    m = App.Matrix()
    m.move(V(x, y, z))
    return m


def placed(shape, m):
    s = shape.copy()
    s.transformShape(m)
    return s


def apply(m, p):
    return m.multiply(V(*p))


# ---------------- servo + horn models (for assembly/clearance) ----------------
def sg90_model():
    x0, x1 = SG90_SHAFT_END - SG90_L, SG90_SHAFT_END
    w = SG90_W / 2
    body = box(x0, x1, -w, w, -SG90_BASE, SG90_TOP)
    tabs = box(BODY_CX - SG90_TAB_SPAN / 2, BODY_CX + SG90_TAB_SPAN / 2, -w, w, 0, SG90_TAB_T)
    holes = [zcyl(1.0, BODY_CX + s * SG90_HOLE_PITCH / 2, 0, -1, 4) for s in (-1, 1)]
    boss = zcyl(SG90_BOSS_R, 0, 0, SG90_TOP - 0.01, SG90_BOSS_TOP)
    spline = zcyl(SG90_SPLINE_R, 0, 0, SG90_BOSS_TOP - 0.01, SG90_SPLINE_TOP)
    return cut(fuse([body, tabs, boss, spline]), holes)


def horn_model(angle_deg=0.0):
    """horn in output frame O (same origin/z as S); arm along +x rotated by angle"""
    z0, z1 = HORN_MATE, HORN_MATE + HORN_T
    hub = zcyl(HORN_HUB_R, 0, 0, SG90_BOSS_TOP + 0.2, z1)
    arm = taper((0, 0), HORN_R1, (HORN_LEN, 0), HORN_R2, z0, z1)
    h = cut(fuse([hub, arm]), zcyl(SG90_SPLINE_R + 0.05, 0, 0, 0, z1 - 0.6))
    h.rotate(V(0, 0, 0), V(0, 0, 1), angle_deg)
    return h


def horn_pocket(angle_deg=0.0, depth_through=30.0):
    """material to remove from a link whose mating face is z = HORN_MATE (link on +z side)"""
    z0, z1 = HORN_MATE - 1.0, HORN_MATE + HORN_T
    p = fuse([taper((0, 0), HORN_R1 + POCKET_FIT, (HORN_LEN, 0), HORN_R2 + POCKET_FIT, z0, z1),
              zcyl(HORN_HUB_R + POCKET_FIT, 0, 0, z0, z1),
              zcyl(SCREW_ACCESS_R, 0, 0, z0, HORN_MATE + depth_through)])
    p.rotate(V(0, 0, 0), V(0, 0, 1), angle_deg)
    return p


def servo_mount_cuts(pilot, z0=-30, z1=30):
    """cut-out + 2 tab holes in servo frame S, for a wall occupying z_s in [-t, 0]"""
    w = SG90_W / 2 + FIT
    hl = SG90_L / 2 + FIT
    return [box(BODY_CX - hl, BODY_CX + hl, -w, w, z0, z1)] + \
           [zcyl(pilot / 2, BODY_CX + s * SG90_HOLE_PITCH / 2, 0, z0, z1) for s in (-1, 1)]


# ---------------- DXF (R12) writer for flat plates ----------------
def write_dxf(shape, path, z=None):
    bb = shape.BoundBox
    zc = (bb.ZMin + 0.01) if z is None else z
    wires = shape.slice(V(0, 0, 1), zc)
    out = ['0', 'SECTION', '2', 'HEADER', '9', '$INSUNITS', '70', '4', '0', 'ENDSEC',
           '0', 'SECTION', '2', 'ENTITIES']
    n = {'LINE': 0, 'CIRCLE': 0, 'ARC': 0}
    for w in wires:
        for e in w.Edges:
            c = e.Curve
            t = type(c).__name__
            if t in ('Line', 'LineSegment'):
                a, b = e.Vertexes[0].Point, e.Vertexes[-1].Point
                out += ['0', 'LINE', '8', 'CUT', '10', '%.4f' % a.x, '20', '%.4f' % a.y, '30', '0',
                        '11', '%.4f' % b.x, '21', '%.4f' % b.y, '31', '0']
                n['LINE'] += 1
            elif t == 'Circle':
                cc, r = c.Center, c.Radius
                if e.isClosed():
                    out += ['0', 'CIRCLE', '8', 'CUT', '10', '%.4f' % cc.x, '20', '%.4f' % cc.y, '30', '0',
                            '40', '%.4f' % r]
                    n['CIRCLE'] += 1
                else:
                    p0, p1 = e.Vertexes[0].Point, e.Vertexes[-1].Point
                    pm = e.valueAt((e.FirstParameter + e.LastParameter) / 2)
                    ang = lambda p: math.degrees(math.atan2(p.y - cc.y, p.x - cc.x)) % 360
                    a0, a1, am = ang(p0), ang(p1), ang(pm)
                    ccw = lambda s, e_, m: ((m - s) % 360) < ((e_ - s) % 360)
                    if not ccw(a0, a1, am):
                        a0, a1 = a1, a0
                    out += ['0', 'ARC', '8', 'CUT', '10', '%.4f' % cc.x, '20', '%.4f' % cc.y, '30', '0',
                            '40', '%.4f' % r, '50', '%.4f' % a0, '51', '%.4f' % a1]
                    n['ARC'] += 1
            else:
                pts = e.discretize(Deflection=0.02)
                for a, b in zip(pts, pts[1:]):
                    out += ['0', 'LINE', '8', 'CUT', '10', '%.4f' % a.x, '20', '%.4f' % a.y, '30', '0',
                            '11', '%.4f' % b.x, '21', '%.4f' % b.y, '31', '0']
                    n['LINE'] += 1
    out += ['0', 'ENDSEC', '0', 'EOF']
    open(path, 'w').write('\n'.join(out) + '\n')
    return n


# ---------------- export helpers ----------------
def to_print_pose(shape, flip=False, side=False):
    s = shape.copy()
    if side:
        s.rotate(V(0, 0, 0), V(1, 0, 0), 90)
    if flip:
        s.rotate(V(0, 0, 0), V(1, 0, 0), 180)
    bb = s.BoundBox
    s.translate(V(-(bb.XMin + bb.XMax) / 2, -(bb.YMin + bb.YMax) / 2, -bb.ZMin))
    return s


def write_stl(shape, path, fine=0.05):
    import MeshPart
    m = MeshPart.meshFromShape(Shape=shape, LinearDeflection=fine, AngularDeflection=0.26, Relative=False)
    m.write(path)
    return m.CountFacets


def clash(parts, ignore, tol=0.5):
    """parts: list of (name, shape). returns [(a,b,volume)] overlaps > tol mm^3"""
    hits = []
    for i in range(len(parts)):
        for j in range(i + 1, len(parts)):
            a, sa = parts[i]
            b, sb = parts[j]
            if (a, b) in ignore or (b, a) in ignore:
                continue
            if not sa.BoundBox.intersect(sb.BoundBox):
                continue
            v = sa.common(sb).Volume
            if v > tol:
                hits.append((a, b, round(v, 2)))
    return hits
