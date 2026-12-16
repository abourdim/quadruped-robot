import sys, sexpdata, pcbnew
from sexpdata import Symbol as S
from placement import PLACE, W, H, OX, OY

NET = sys.argv[1]; OUT = sys.argv[2]
FPDIR = '/usr/share/kicad/footprints/'
mm = pcbnew.FromMM

def nm(x): return x.value() if isinstance(x, S) else x
def sub(lst, key):
    return [c for c in lst if isinstance(c, list) and c and nm(c[0]) == key]
def one(lst, key):
    r = sub(lst, key); return r[0] if r else None

net = sexpdata.loads(open(NET).read())
comps = {}
for c in sub(one(net, 'components'), 'comp'):
    ref = one(c, 'ref')[1]
    comps[ref] = dict(value=one(c, 'value')[1], fp=one(c, 'footprint')[1], tstamp=one(c, 'tstamps')[1])
pinnet = {}
netnames = []
for n in sub(one(net, 'nets'), 'net'):
    name = one(n, 'name')[1]
    netnames.append(name)
    for nd in sub(n, 'node'):
        pinnet[(one(nd, 'ref')[1], one(nd, 'pin')[1])] = name

b = pcbnew.BOARD()
ds = b.GetDesignSettings()
ds.SetCopperLayerCount(2)
nets = {}
for name in netnames:
    ni = pcbnew.NETINFO_ITEM(b, name); b.Add(ni); nets[name] = ni

for ref, c in comps.items():
    lib, fpn = c['fp'].split(':')
    import os
    local = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'lib', lib + '.pretty')
    fp = pcbnew.FootprintLoad(local if os.path.isdir(local) else FPDIR + lib + '.pretty', fpn)
    if fp is None: raise SystemExit('missing fp ' + c['fp'])
    fp.SetReference(ref); fp.SetValue(c['value'])
    fp.SetFPID(pcbnew.LIB_ID(lib, fpn))
    fp.SetPath(pcbnew.KIID_PATH('/' + c['tstamp']))
    b.Add(fp)
    x, y, rot, side = PLACE.get(ref, (W + 10, 10, 0, 'F'))
    if side == 'B': fp.Flip(fp.GetPosition(), False)
    fp.SetPosition(pcbnew.VECTOR2I(mm(OX + x), mm(OY + y)))
    fp.SetOrientationDegrees(rot)
    for p in fp.Pads():
        n = pinnet.get((ref, p.GetNumber()))
        if n: p.SetNet(nets[n])
    if ref not in PLACE: print('unplaced', ref)

# outline: rounded rectangle
r = 3.0
def seg(a, bb):
    s = pcbnew.PCB_SHAPE(b); s.SetShape(pcbnew.SHAPE_T_SEGMENT); s.SetLayer(pcbnew.Edge_Cuts)
    s.SetStart(pcbnew.VECTOR2I(mm(a[0]), mm(a[1]))); s.SetEnd(pcbnew.VECTOR2I(mm(bb[0]), mm(bb[1])))
    s.SetWidth(mm(0.1)); b.Add(s)
def arc(c, st, ang):
    s = pcbnew.PCB_SHAPE(b); s.SetShape(pcbnew.SHAPE_T_ARC); s.SetLayer(pcbnew.Edge_Cuts)
    s.SetCenter(pcbnew.VECTOR2I(mm(c[0]), mm(c[1]))); s.SetStart(pcbnew.VECTOR2I(mm(st[0]), mm(st[1])))
    s.SetArcAngleAndEnd(pcbnew.EDA_ANGLE(ang, pcbnew.DEGREES_T), True); s.SetWidth(mm(0.1)); b.Add(s)
x0, y0, x1, y1 = OX, OY, OX + W, OY + H
seg((x0 + r, y0), (x1 - r, y0)); seg((x1, y0 + r), (x1, y1 - r))
seg((x1 - r, y1), (x0 + r, y1)); seg((x0, y1 - r), (x0, y0 + r))
arc((x1 - r, y0 + r), (x1 - r, y0), 90); arc((x1 - r, y1 - r), (x1, y1 - r), 90)
arc((x0 + r, y1 - r), (x0 + r, y1), 90); arc((x0 + r, y0 + r), (x0, y0 + r), 90)

b.SetFileName(OUT)
pcbnew.SaveBoard(OUT, b)
print('saved', len(comps), 'footprints', len(netnames), 'nets')
