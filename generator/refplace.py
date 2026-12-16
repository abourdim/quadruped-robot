import pcbnew
mm = pcbnew.FromMM
HIDE = ('H', )
HIDE_REFS = {'J3', 'J4', 'J5', 'J6', 'J7', 'J8'}

def box(x0, y0, x1, y1): return (min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1))
def bb(item):
    r = item.GetBoundingBox(); return box(r.GetX(), r.GetY(), r.GetRight(), r.GetBottom())
def grow(bx, d): return (bx[0] - d, bx[1] - d, bx[2] + d, bx[3] + d)
def hit(a, c): return not (a[2] <= c[0] or c[2] <= a[0] or a[3] <= c[1] or c[3] <= a[1])

def place(b, OX, OY, W, H):
    obst = []
    for fp in b.GetFootprints():
        for p in fp.Pads(): obst.append(grow(bb(p), mm(0.15)))
        for g in fp.GraphicalItems():
            if g.GetLayer() == pcbnew.F_SilkS and not isinstance(g, pcbnew.PCB_TEXT): obst.append(grow(bb(g), mm(0.1)))
    for d in b.GetDrawings():
        if d.GetLayer() == pcbnew.F_SilkS: obst.append(grow(bb(d), mm(0.1)))
    for t in b.GetTracks():
        if isinstance(t, pcbnew.PCB_VIA): obst.append(grow(bb(t), mm(0.05)))
    edge = box(mm(OX + 0.6), mm(OY + 0.6), mm(OX + W - 0.6), mm(OY + H - 0.6))
    fps = sorted(b.GetFootprints(), key=lambda f: -f.GetCourtyard(pcbnew.F_CrtYd).BBox().GetArea() if f.GetCourtyard(pcbnew.F_CrtYd).OutlineCount() else 0)
    hidden = []
    for fp in fps:
        r = fp.Reference(); ref = fp.GetReference()
        r.SetTextSize(pcbnew.VECTOR2I(mm(0.7), mm(0.7))); r.SetTextThickness(mm(0.11))
        r.SetKeepUpright(True)
        if ref.startswith(HIDE) or ref in HIDE_REFS: r.SetVisible(False); continue
        cy = fp.GetCourtyard(pcbnew.F_CrtYd)
        c = bb(fp) if not cy.OutlineCount() else (lambda q: box(q.GetX(), q.GetY(), q.GetRight(), q.GetBottom()))(cy.BBox())
        cx, cyy = (c[0] + c[2]) // 2, (c[1] + c[3]) // 2
        g = mm(0.55)
        cands = [((cx, c[1] - g), 0), ((cx, c[3] + g), 0), ((c[0] - g - mm(0.6), cyy), 0), ((c[2] + g + mm(0.6), cyy), 0),
                 ((c[0] - g, cyy), 90), ((c[2] + g, cyy), 90), ((cx, cyy), 0)]
        ok = False
        for (x, y), ang in cands:
            r.SetTextAngleDegrees(ang); r.SetPosition(pcbnew.VECTOR2I(int(x), int(y)))
            tb = bb(r)
            if ang == 0:
                w = tb[2] - tb[0]; tb = box(x - w // 2, tb[1], x + w // 2, tb[3])
            if tb[0] < edge[0] or tb[1] < edge[1] or tb[2] > edge[2] or tb[3] > edge[3]: continue
            if any(hit(tb, o) for o in obst): continue
            obst.append(grow(tb, mm(0.1))); ok = True; break
        if not ok:
            r.SetVisible(False); hidden.append(ref)
    print('refs hidden (no room):', hidden)
