import sys, pcbnew, netclasses, locked_copper
pcb, dsn = sys.argv[1], sys.argv[2]
b = pcbnew.LoadBoard(pcb)
netclasses.apply(b)
for z in list(b.Zones()): b.Delete(z)
# power copper as locked tracks (see locked_copper.py); post_route.py adds the zones themselves on top
print('locked tracks %d, locked vias %d' % locked_copper.add(b, hatch=True))
pcbnew.SaveBoard(pcb, b)
print(pcbnew.ExportSpecctraDSN(b, dsn))
