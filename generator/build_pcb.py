import sys, sexpdata, pcbnew
from sexpdata import Symbol as S
from placement import PLACE, W, H, OX, OY

NET = sys.argv[1]; OUT = sys.argv[2]
FPDIR = '/usr/share/kicad/footprints/'
mm = pcbnew.FromMM
# KiCad's library has no 3D model for these footprints: show the nearest stock model instead
# (same as the pwr_18650_ip5306 board; pads line up within 0.1 mm)
MODEL_SUBST = {
    'L_Taiyo-Yuden_NR-60xx.step': 'Inductor_SMD.3dshapes/L_Changjiang_FNR6045S.step',
    'HSOP-8-1EP_3.9x4.9mm_P1.27mm_EP2.3x2.3mm.step': 'Package_SO.3dshapes/HSOP-8-1EP_3.9x4.9mm_P1.27mm_EP2.41x3.1mm.step',
    'USB_C_Receptacle_HRO_TYPE-C-31-M-17.step': 'Connector_USB.3dshapes/USB_C_Receptacle_GCT_USB4125-xx-x_6P_TopMnt_Horizontal.step',
}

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
    ms = fp.Models()
    for i in range(len(ms)):
        m = ms[i]; new = MODEL_SUBST.get(m.m_Filename.split('/')[-1])
        if new: m.m_Filename = '${KICAD9_3DMODEL_DIR}/' + new; ms[i] = m      # write back: ms[i] is a copy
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
import placement
r = getattr(placement, 'CORNER_R', 3.0)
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

# cut-outs (weight): rounded rectangles (x0, y0, x1, y1), 1 mm corners
for cx0, cy0, cx1, cy1 in getattr(placement, 'CUTOUTS', []):
    X0, Y0, X1, Y1, q = OX + cx0, OY + cy0, OX + cx1, OY + cy1, 1.0
    seg((X0 + q, Y0), (X1 - q, Y0)); seg((X1, Y0 + q), (X1, Y1 - q)); seg((X1 - q, Y1), (X0 + q, Y1)); seg((X0, Y1 - q), (X0, Y0 + q))
    arc((X1 - q, Y0 + q), (X1 - q, Y0), 90); arc((X1 - q, Y1 - q), (X1, Y1 - q), 90)
    arc((X0 + q, Y1 - q), (X0 + q, Y1), 90); arc((X0 + q, Y0 + q), (X0, Y0 + q), 90)
if hasattr(placement, 'THICKNESS'): ds.SetBoardThickness(mm(placement.THICKNESS))

b.SetFileName(OUT)
pcbnew.SaveBoard(OUT, b)
print('saved', len(comps), 'footprints', len(netnames), 'nets')
