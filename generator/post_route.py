import sys, pcbnew, netclasses
from placement import OX, OY, W, H
mm = pcbnew.FromMM
pcb, ses = sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None
b = pcbnew.LoadBoard(pcb)
netclasses.apply(b)
if ses:
    for t in list(b.GetTracks()): b.Remove(t)
    assert pcbnew.ImportSpecctraSES(b, ses), 'SES import failed'
for z in list(b.Zones()):
    b.Remove(z)
for d in list(b.GetDrawings()):
    if d.GetLayer() in (pcbnew.F_SilkS, pcbnew.B_SilkS): b.Remove(d)

def V(x, y): return pcbnew.VECTOR2I(mm(OX + x), mm(OY + y))

def zone(net, layer, pts, prio, solid=False, clearance=0.25, minw=0.25):
    z = pcbnew.ZONE(b)
    z.SetLayer(layer)
    z.SetNet(b.FindNet(net))
    ol = z.Outline(); ol.NewOutline()
    for x, y in pts: ol.Append(mm(OX + x), mm(OY + y))
    z.SetAssignedPriority(prio)
    z.SetLocalClearance(mm(clearance))
    z.SetMinThickness(mm(minw))
    z.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL if solid else pcbnew.ZONE_CONNECTION_THERMAL)
    z.SetThermalReliefGap(mm(0.3)); z.SetThermalReliefSpokeWidth(mm(0.5))
    z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
    z.SetZoneName(f'{net}_{layer}_{prio}')
    b.Add(z)
    return z

def rect(x0, y0, x1, y1): return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]

F, B = pcbnew.F_Cu, pcbnew.B_Cu
e = 0.4
# full-board GND pours, both layers (lowest priority)
zone('GND', B, rect(e, e, W - e, H - e), 0)
zone('GND', F, rect(e, e, W - e, H - e), 0)
# high-current copper on top layer
from zones_def import POWER_ZONES
for i, (net, pts) in enumerate(POWER_ZONES):
    zone(net, F, pts, 5 + i, solid=True)

# ---------------- silkscreen ----------------
def text(s, x, y, size=1.0, rot=0, layer=pcbnew.F_SilkS, bold=False, just=0, back=False):
    if back: layer = pcbnew.B_SilkS
    t = pcbnew.PCB_TEXT(b)
    t.SetText(s); t.SetLayer(layer)
    t.SetPosition(V(x, y))
    t.SetTextSize(pcbnew.VECTOR2I(mm(size), mm(size))); t.SetTextThickness(mm(size * (0.2 if bold else 0.15)))
    t.SetTextAngleDegrees(rot)
    if just: t.SetHorizJustify(just)
    if layer == pcbnew.B_SilkS: t.SetMirrored(True)
    b.Add(t)
from silk_def import SILK
for args in SILK:
    text(*args[:4], **(args[4] if len(args) > 4 else {}))

# thermal vias inside an exposed pad (same number as an SMD pad): connect solidly, not with spokes
for f in b.GetFootprints():
    smd = {p.GetNumber() for p in f.Pads() if not p.HasHole()}
    for p in f.Pads():
        if p.HasHole() and p.GetNumber() in smd:
            p.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL)

import math
# ---------------- GND stitching vias ----------------
gnd = b.FindNet('GND')
gz = [z for z in b.Zones() if z.GetNetname() == 'GND']
for z in gz: z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_NEVER)
filler = pcbnew.ZONE_FILLER(b); filler.Fill(b.Zones())
polys = {z.GetLayer(): z.GetFilledPolysList(z.GetLayer()) for z in gz}
def inside(ps, x, y, r):
    pts = [(x, y)] + [(x + r * math.cos(a * math.pi / 4), y + r * math.sin(a * math.pi / 4)) for a in range(8)]
    return all(ps.Contains(pcbnew.VECTOR2I(int(px), int(py))) for px, py in pts)
pitch = 4.0; nvia = 0
holes = [(pd.GetPosition().x, pd.GetPosition().y) for f in b.GetFootprints() for pd in f.Pads() if pd.HasHole()]
yy = 1.5
while yy < H - 1.0:
    xx = 1.5
    while xx < W - 1.0:
        X, Y = mm(OX + xx), mm(OY + yy)
        if all(inside(polys[L], X, Y, mm(0.62)) for L in (F, B)) and all((X-hx)**2+(Y-hy)**2 > mm(1.2)**2 for hx, hy in holes):
            v = pcbnew.PCB_VIA(b); v.SetPosition(pcbnew.VECTOR2I(X, Y)); v.SetWidth(mm(0.6)); v.SetDrill(mm(0.3))
            v.SetNet(gnd); b.Add(v); nvia += 1
        xx += pitch
    yy += pitch
for z in gz: z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
print('stitching vias', nvia)

# ---------------- reference designator placement ----------------
import refplace
refplace.place(b, OX, OY, W, H)

filler = pcbnew.ZONE_FILLER(b)
filler.Fill(b.Zones())
pcbnew.SaveBoard(pcb, b)
print('tracks', len(b.GetTracks()), 'zones', len(b.Zones()))
