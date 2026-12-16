# JLCPCB assembly files from a KiCad project: <name>_jlc_bom.csv, <name>_jlc_cpl.csv and
# <name>_hand_solder.csv (parts without an LCSC number). Usage: python3 jlc.py <project_dir> <name>
import csv, subprocess, sys, os, io
D, N = sys.argv[1], sys.argv[2]
O = os.path.join(D, 'fab'); os.makedirs(O, exist_ok=True)
tmp = os.path.join(O, '_bom_raw.csv')
subprocess.run(['kicad-cli', 'sch', 'export', 'bom', '--fields', 'Value,Reference,Footprint,LCSC,${QUANTITY}',
                '--labels', 'Comment,Designator,Footprint,LCSC,Qty', '--group-by', 'Value,Footprint,LCSC',
                '--exclude-dnp', '-o', tmp, os.path.join(D, N + '.kicad_sch')], check=True, capture_output=True)
rows = list(csv.DictReader(open(tmp)))
os.remove(tmp)
asm = [r for r in rows if r['LCSC'].strip()]
hand = [r for r in rows if not r['LCSC'].strip()]
def expand(des):      # "R19-R24" -> R19..R24
    out = []
    for part in des.split(','):
        part = part.strip()
        if '-' in part:
            a, b = part.split('-'); p = a.rstrip('0123456789')
            out += [p + str(i) for i in range(int(a[len(p):]), int(b[len(p):]) + 1)]
        elif part: out.append(part)
    return out
with open(os.path.join(O, N + '_jlc_bom.csv'), 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['Comment', 'Designator', 'Footprint', 'LCSC Part #'])
    for r in asm: w.writerow([r['Comment'], ','.join(expand(r['Designator'])), r['Footprint'].split(':')[-1], r['LCSC']])
with open(os.path.join(O, N + '_hand_solder.csv'), 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['Designator', 'Value', 'Footprint', 'Qty'])
    for r in hand: w.writerow([r['Designator'], r['Comment'], r['Footprint'].split(':')[-1], r['Qty']])
asm_refs = {d for r in asm for d in expand(r['Designator'])}
pos = os.path.join(O, '_pos_raw.csv')
subprocess.run(['kicad-cli', 'pcb', 'export', 'pos', '--format', 'csv', '--units', 'mm', '--side', 'both',
                '-o', pos, os.path.join(D, N + '.kicad_pcb')], check=True, capture_output=True)
prow = list(csv.DictReader(open(pos)))
os.remove(pos)
with open(os.path.join(O, N + '_jlc_cpl.csv'), 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['Designator', 'Mid X', 'Mid Y', 'Layer', 'Rotation'])
    n = 0
    for r in prow:
        if r['Ref'] in asm_refs:
            w.writerow([r['Ref'], r['PosX'] + 'mm', r['PosY'] + 'mm', 'Top' if r['Side'] == 'top' else 'Bottom', r['Rot']]); n += 1
missing = asm_refs - {r['Ref'] for r in prow}
print(f'{N}: {len(asm)} BOM lines / {n} placements for assembly, {len(hand)} hand-solder lines', 'MISSING ' + str(missing) if missing else '')
