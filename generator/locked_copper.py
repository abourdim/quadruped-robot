"""Copper placed before routing and kept through it (from the variant's zones_def.py).

prep_route.py calls add(b, hatch=True): the POWER_ZONES polygons are hatched with locked wide tracks so the router
keeps other nets clear of the power copper (it does not do that for zones exported as planes), plus the short locked
stubs and vias. Freerouting's session file leaves locked items out, so post_route.py calls add(b) again after the
import to put the stubs and vias back (the zones it adds replace the hatching).
"""
import pcbnew
from placement import OX, OY
from zones_def import POWER_ZONES, LOCKED_TRACKS, GND_VIAS, LOCKED_VIAS
mm = pcbnew.FromMM
HATCH_W, HATCH_PITCH = 1.0, 0.8


def intervals(pts, y):
    """x-intervals of the (rectilinear) polygon on the horizontal line y, even-odd rule"""
    xs = []
    for (x1, y1), (x2, y2) in zip(pts, pts[1:] + pts[:1]):
        if (y1 > y) != (y2 > y):
            xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
    xs.sort()
    return [(xs[i], xs[i + 1]) for i in range(0, len(xs) - 1, 2)]


def intersect(a, c):
    out = []
    for x0, x1 in a:
        for u0, u1 in c:
            lo, hi = max(x0, u0), min(x1, u1)
            if hi > lo: out.append((lo, hi))
    return out


def add(b, hatch=False):
    def track(net, x0, y0, x1, y1, w, layer='F'):
        t = pcbnew.PCB_TRACK(b)
        t.SetStart(pcbnew.VECTOR2I(mm(OX + x0), mm(OY + y0))); t.SetEnd(pcbnew.VECTOR2I(mm(OX + x1), mm(OY + y1)))
        t.SetWidth(mm(w)); t.SetLayer(pcbnew.B_Cu if layer == 'B' else pcbnew.F_Cu); t.SetNet(b.FindNet(net)); t.SetLocked(True)
        b.Add(t)
    n = 0
    if hatch:
        h = HATCH_W / 2
        for net, pts in POWER_ZONES:
            ys = [y for _, y in pts]
            y = min(ys) + h
            while y <= max(ys) - h + 1e-6:
                span = intersect(intersect(intervals(pts, y - h + 0.01), intervals(pts, y)), intervals(pts, y + h - 0.01))
                for x0, x1 in span:
                    if x1 - x0 >= HATCH_W:
                        track(net, x0 + h, y, x1 - h, y, HATCH_W); n += 1
                y += HATCH_PITCH
    for tr in LOCKED_TRACKS:
        track(*tr); n += 1
    for net, x, y in [('GND', x, y) for x, y in GND_VIAS] + LOCKED_VIAS:
        v = pcbnew.PCB_VIA(b); v.SetPosition(pcbnew.VECTOR2I(mm(OX + x), mm(OY + y)))
        v.SetWidth(mm(0.6)); v.SetDrill(mm(0.3)); v.SetNet(b.FindNet(net)); v.SetLocked(True); b.Add(v)
    return n, len(GND_VIAS) + len(LOCKED_VIAS)
