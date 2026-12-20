import sys, pcbnew, netclasses, locked_copper
pcb, dsn = sys.argv[1], sys.argv[2]
b = pcbnew.LoadBoard(pcb)
netclasses.apply(b)
for z in list(b.Zones()): b.Delete(z)
# power copper as locked tracks (see locked_copper.py); post_route.py adds the zones themselves on top
print('locked tracks %d, locked vias %d' % locked_copper.add(b, hatch=True))
pcbnew.SaveBoard(pcb, b)
import placement
print(pcbnew.ExportSpecctraDSN(b, dsn))
extra = getattr(placement, 'EDGE_EXTRA', 0)      # the router keeps 0.2 mm to the outline: move it in by this much
if extra:
    import re
    x0, y0, x1, y1, c = placement.OX + extra, placement.OY + extra, placement.OX + placement.W - extra, placement.OY + placement.H - extra, 0.8
    pts = [(x0 + c, y0), (x1 - c, y0), (x1, y0 + c), (x1, y1 - c), (x1 - c, y1), (x0 + c, y1), (x0, y1 - c), (x0, y0 + c), (x0 + c, y0)]
    s = open(dsn).read()
    s, n = re.subn(r'\(boundary\s*\(path pcb 0[^)]*\)\s*\)', '(boundary (path pcb 0 ' + ' '.join('%d %d' % (x * 1000, -y * 1000) for x, y in pts) + '))', s)
    assert n == 1
    open(dsn, 'w').write(s)
