"""Rename the PCB's nets to the schematic's names, matched by the pads each net joins.

usage: python3 sync_net_names.py board.kicad_pcb schematic.kicad_sch
Copper, tracks, zones and placement stay as they are; only names change. The project's
netclass patterns follow the renamed nets. Stops if any net's pads differ from the schematic.
"""
import sys, os, json, subprocess, tempfile
import pcbnew, sexpdata

pcb_path, sch_path = sys.argv[1], sys.argv[2]
tmp = tempfile.mkdtemp()
net_path = os.path.join(tmp, 'n.net')
subprocess.run(['kicad-cli', 'sch', 'export', 'netlist', '--format', 'kicadsexpr', '-o', net_path, sch_path],
               check=True, capture_output=True)
d = sexpdata.loads(open(net_path).read())


def find(x, key):
    return [c for c in x if isinstance(c, list) and c and isinstance(c[0], sexpdata.Symbol) and c[0].value() == key]


sch = {}
for n in find(find(d, 'nets')[0], 'net'):
    name = find(n, 'name')[0][1]
    sch[name] = {(find(x, 'ref')[0][1], find(x, 'pin')[0][1]) for x in find(n, 'node')
                 if not find(x, 'ref')[0][1].startswith('#')}
b = pcbnew.LoadBoard(pcb_path)
pcb = {}
for f in b.GetFootprints():
    for p in f.Pads():
        if str(p.GetNetname()) and p.GetNumber():
            pcb.setdefault(str(p.GetNetname()), set()).add((str(f.GetReference()), str(p.GetNumber())))
ren = {}
for old, pads in pcb.items():
    match = [n for n, nodes in sch.items() if nodes == pads]
    if len(match) != 1:
        raise SystemExit(f'net {old}: pads {sorted(pads)} match {match} in the schematic')
    if match[0] != old:
        ren[old] = match[0]
for old, new in ren.items():
    b.FindNet(old).SetNetname(new)
b.GetNetInfo().RebuildDisplayNetnames() if hasattr(b.GetNetInfo(), 'RebuildDisplayNetnames') else None
pcbnew.SaveBoard(pcb_path, b)
pro = os.path.splitext(pcb_path)[0] + '.kicad_pro'
if os.path.exists(pro):
    pj = json.load(open(pro))
    pats = pj['net_settings'].get('netclass_patterns') or []
    for pt in list(pats):
        if pt['pattern'] in ren:
            pats.append({'netclass': pt['netclass'], 'pattern': ren[pt['pattern']]})
    pj['net_settings']['netclass_patterns'] = pats
    json.dump(pj, open(pro, 'w'), indent=2)
print(f'{len(ren)} nets renamed')
for a, c in sorted(ren.items()):
    print(f'  {a} -> {c}')
