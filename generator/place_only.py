# Silkscreen + reference placement only (no routing, no zones)
import sys, pcbnew, netclasses
from placement import OX, OY, W, H
mm = pcbnew.FromMM
pcb = sys.argv[1]
b = pcbnew.LoadBoard(pcb)
netclasses.apply(b)
def V(x, y): return pcbnew.VECTOR2I(mm(OX + x), mm(OY + y))
def text(s, x, y, size=1.0, bold=False, just=0, back=False):
    t = pcbnew.PCB_TEXT(b); t.SetText(s); t.SetLayer(pcbnew.B_SilkS if back else pcbnew.F_SilkS); t.SetPosition(V(x, y))
    if back: t.SetMirrored(True)
    t.SetTextSize(pcbnew.VECTOR2I(mm(size), mm(size))); t.SetTextThickness(mm(size * (0.2 if bold else 0.15)))
    if just: t.SetHorizJustify(just)
    b.Add(t)
from silk_def import SILK
for a in SILK: text(*a[:4], **(a[4] if len(a) > 4 else {}))
import refplace
refplace.HIDE_REFS = {f'J{i}' for i in range(3, 11)}
refplace.place(b, OX, OY, W, H)
pcbnew.SaveBoard(pcb, b)
