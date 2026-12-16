# Quadruped PCB femur: KiCad board from mechanical/src/femur_pcb.py's outline (two FR4 layers + break-off tabs).
# No copper: the board is a structural part. Usage: python3 femur_board.py   (writes quad_femur_pcb/)
import json, os, pcbnew
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(ROOT, 'quad_femur_pcb'); N = 'quad_femur_pcb'
g = json.load(open(os.path.join(D, 'femur_outline.json')))
OX, OY = 100.0, 100.0
P = lambda x, y: pcbnew.VECTOR2I(pcbnew.FromMM(OX + x), pcbnew.FromMM(OY - y))   # CAD y up -> KiCad y down
b = pcbnew.BOARD()
ds = b.GetDesignSettings()
ds.SetBoardThickness(pcbnew.FromMM(g['thickness']))
ds.SetCopperLayerCount(2)

for e in g['edges']:
    s = pcbnew.PCB_SHAPE(b); s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(pcbnew.FromMM(0.1))
    if e['t'] == 'line':
        s.SetShape(pcbnew.SHAPE_T_SEGMENT); s.SetStart(P(*e['a'])); s.SetEnd(P(*e['b']))
    elif e['t'] == 'circle':
        s.SetShape(pcbnew.SHAPE_T_CIRCLE); s.SetCenter(P(*e['c'])); s.SetEnd(P(e['c'][0] + e['r'], e['c'][1]))
    else:
        s.SetShape(pcbnew.SHAPE_T_ARC); s.SetArcGeometry(P(*e['a']), P(*e['m']), P(*e['b']))
    b.Add(s)

# mouse bites: unplated drilled holes along the two break lines of each tab
fp = pcbnew.FOOTPRINT(b); fp.SetReference('MB1'); fp.SetValue('mouse bites'); fp.SetPosition(P(0, 0))
fp.SetAttributes(pcbnew.FP_EXCLUDE_FROM_POS_FILES | pcbnew.FP_EXCLUDE_FROM_BOM | pcbnew.FP_BOARD_ONLY)
fp.Reference().SetVisible(False); fp.Value().SetVisible(False)
b.Add(fp)
d = pcbnew.FromMM(g['bite_d'])
for x, y in g['bites']:
    pad = pcbnew.PAD(fp); pad.SetAttribute(pcbnew.PAD_ATTRIB_NPTH); pad.SetShape(pcbnew.PAD_SHAPE_CIRCLE)
    pad.SetSize(pcbnew.VECTOR2I(d, d)); pad.SetDrillSize(pcbnew.VECTOR2I(d, d))
    pad.SetLayerSet(pad.UnplatedHoleMask()); fp.Add(pad); pad.SetPosition(P(x, y))

def text(s, x, y, size=1.0, back=False, bold=True):
    t = pcbnew.PCB_TEXT(b); t.SetText(s); t.SetPosition(P(x, y))
    t.SetLayer(pcbnew.B_SilkS if back else pcbnew.F_SilkS)
    t.SetTextSize(pcbnew.VECTOR2I(pcbnew.FromMM(size), pcbnew.FromMM(size)))
    t.SetTextThickness(pcbnew.FromMM(size * (0.18 if bold else 0.15)))
    if back: t.SetMirrored(True)
    b.Add(t)

c0, c1, w = g['servo_cut']
xr, yr = (c0 + c1) / 2, (w + 0.75 + g['r_end']) / 2          # middle of the rails beside the servo cut-out
dy = g['b_offset']
# layer A: horn side faces down, its top gets glued to B -> text on the back (horn) side
text('FEMUR A - HORN SIDE', xr, yr, 0.9, back=True)
text('QUADRUPED  x4', xr, -yr, 0.9, back=True)
# layer B: top faces the knee servo tabs
text('FEMUR B - SERVO SIDE', xr, dy + yr, 0.9)
text('GLUE ON A, M2 BOLTS', xr, dy - yr, 0.9)
text('HIP', 11.0, dy + 5.0, 1.0); text('HIP', 11.0, 5.0, 1.0, back=True)

os.makedirs(D, exist_ok=True)
pcbnew.SaveBoard(os.path.join(D, N + '.kicad_pcb'), b)
pro = os.path.join(D, N + '.kicad_pro')
if not os.path.exists(pro):
    json.dump({'meta': {'filename': N + '.kicad_pro', 'version': 1}}, open(pro, 'w'))
print('saved', N, len(g['edges']), 'edges', len(g['bites']), 'bites')

# ---- fab outputs: Gerbers + NPTH drill, zip, renders ----
import subprocess, glob, zipfile
pcb = os.path.join(D, N + '.kicad_pcb'); G = os.path.join(D, 'fab', 'gerbers'); os.makedirs(G, exist_ok=True)
for f in glob.glob(G + '/*'): os.remove(f)
run = lambda *a: subprocess.run(['kicad-cli', 'pcb', *a], check=True, capture_output=True)
run('export', 'gerbers', '--layers', 'F.Cu,B.Cu,F.Mask,B.Mask,F.Silkscreen,B.Silkscreen,Edge.Cuts',
    '--subtract-soldermask', '-o', G + '/', pcb)
run('export', 'drill', '--format', 'excellon', '--excellon-separate-th', '--generate-map', '--map-format', 'gerberx2',
    '-o', G + '/', pcb)
for f in glob.glob(G + '/*-PTH*'): os.remove(f)          # no plated holes on this board
with zipfile.ZipFile(os.path.join(D, 'fab', N + '_gerbers.zip'), 'w', zipfile.ZIP_DEFLATED) as z:
    for f in sorted(glob.glob(G + '/*')): z.write(f, os.path.basename(f))
for side in ('top', 'bottom'):
    run('render', '--side', side, '--quality', 'high', '--width', '1600', '--height', '1000', '--zoom', '1.6',
        '-o', os.path.join(D, 'fab', f'{N}_{side}.png'), pcb)
print('fab done:', sorted(os.listdir(G)))
