import sys, pcbnew, netclasses
pcb, dsn = sys.argv[1], sys.argv[2]
b = pcbnew.LoadBoard(pcb)
netclasses.apply(b)
pcbnew.SaveBoard(pcb, b)
print(pcbnew.ExportSpecctraDSN(b, dsn))
