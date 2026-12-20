"""Reference designators on both sides, for hand-soldered boards (used when silk_def.REFS_BOTH_SIDES is set).

Small parts choose first. Each label tries positions right around its part, then a little further out, first clear of
vias and then over them (they are tented), and last the middle of the part itself, where it helps until the part is
soldered. silk_def.HIDE_REFS lists parts whose printed names already say what they are.
"""
import pcbnew, silk_def
mm = pcbnew.FromMM


def grown(bb, d):
    b = pcbnew.BOX2I(bb.GetPosition(), bb.GetSize()); b.Inflate(mm(d)); return b


def place(b, OX, OY, W, H):
    hide = set(getattr(silk_def, 'HIDE_REFS', ()))
    edge = pcbnew.BOX2I(pcbnew.VECTOR2I(mm(OX + 0.5), mm(OY + 0.5)), pcbnew.VECTOR2I(mm(W - 1.0), mm(H - 1.0)))
    vias = [grown(t.GetBoundingBox(), 0.0) for t in b.GetTracks() if t.GetClass() == 'PCB_VIA']
    hidden, inside = [], []
    for side, silk, cu, court in ((0, pcbnew.F_SilkS, pcbnew.F_Cu, pcbnew.F_CrtYd), (1, pcbnew.B_SilkS, pcbnew.B_Cu, pcbnew.B_CrtYd)):
        boxes, shapes = [], []                       # (box, owner) and (silkscreen shape, owner)
        for fp in b.GetFootprints():
            ref = fp.GetReference()
            boxes += [(grown(p.GetBoundingBox(), 0.12), ref) for p in fp.Pads() if p.IsOnLayer(cu) or p.HasHole()]
            for g in fp.GraphicalItems():
                if g.GetLayer() != silk: continue
                if g.GetClass() == 'PCB_SHAPE': shapes.append((g, ref))
                else: boxes.append((grown(g.GetBoundingBox(), 0.1), ref))
            # no printed outline on these: keep labels out from under the part
            if fp.GetFPIDAsString().endswith('LED_WS2812B_5050_Tight') and fp.IsFlipped() == bool(side):
                boxes.append((fp.GetCourtyard(court).BBox(), ref))
        for d in b.GetDrawings():
            if d.GetLayer() == silk: boxes.append((grown(d.GetBoundingBox(), 0.1), None))

        def free(tb, own, over_vias, middle):
            if not edge.Contains(tb): return False
            if any(tb.Intersects(o) for o, r in boxes): return False
            if any(s.HitTest(tb, False, mm(0.12)) for s, r in shapes if not (middle and r == own)): return False
            return over_vias or not any(tb.Intersects(v) for v in vias)

        def area(fp):
            c = fp.GetCourtyard(court); return c.BBox().GetArea() if c.OutlineCount() else 0
        for fp in sorted((f for f in b.GetFootprints() if f.IsFlipped() == bool(side)), key=area):
            r, ref = fp.Reference(), fp.GetReference()
            r.SetLayer(silk); r.SetKeepUpright(True); r.SetVisible(True)
            if ref.startswith('H') or ref in hide: r.SetVisible(False); continue
            cy = fp.GetCourtyard(court)
            c = cy.BBox() if cy.OutlineCount() else fp.GetBoundingBox(False)
            mid = c.GetCenter(); ok = False
            for size in (0.8, 0.7, 0.6):
                r.SetTextSize(pcbnew.VECTOR2I(mm(size), mm(size))); r.SetTextThickness(mm(max(0.1, size * 0.15)))
                cands = []
                for ang in (0, 90):
                    r.SetTextAngleDegrees(ang); r.SetPosition(mid)
                    t = r.GetBoundingBox(); tw, th = t.GetWidth() // 2, t.GetHeight() // 2
                    hw, hh = c.GetWidth() // 2, c.GetHeight() // 2
                    for gap in (0.05, 0.4, 0.8):
                        g = mm(gap)
                        for f in (0, -0.5, 0.5, -1, 1):
                            cands += [(ang, int(f * hw), s * (hh + th + g)) for s in (-1, 1)]
                            cands += [(ang, s * (hw + tw + g), int(f * hh)) for s in (-1, 1)]
                for over, middle, cs in ((False, False, cands), (True, False, cands), (True, True, [(0, 0, 0), (90, 0, 0)])):
                    if middle and size > 0.6: continue
                    for ang, dx, dy in cs:
                        r.SetTextAngleDegrees(ang); r.SetPosition(pcbnew.VECTOR2I(mid.x + dx, mid.y + dy))
                        tb = r.GetBoundingBox()
                        off = tb.GetCenter()                     # centre the visible text on the candidate point
                        r.SetPosition(pcbnew.VECTOR2I(2 * (mid.x + dx) - off.x, 2 * (mid.y + dy) - off.y))
                        tb = r.GetBoundingBox()
                        if free(tb, ref, over, middle): ok = True; break
                    if ok: break
                if ok: break
            if ok:
                boxes.append((grown(r.GetBoundingBox(), 0.1), None))
                if middle: inside.append(ref)
            else: r.SetVisible(False); hidden.append(ref)
    print('labels under their part:', inside, '; hidden (no room):', hidden)
