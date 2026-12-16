import sys, uuid, copy
import kilib
from kilib import S, name, find, resolve, pins, loadlib
import design

PROJ = getattr(design, 'PROJ', 'quadruped_controller')
OUT = sys.argv[1]
# Deterministic UUIDs: regenerating the schematic keeps the links to an already-routed PCB.
NS = uuid.UUID('6f1c2a3e-8b0d-4e5f-9a71-2c4b6d8e0f13')
ROOT = str(uuid.uuid5(NS, PROJ))
_seq = [0]
def U(key=None):
    if key is None:
        _seq[0] += 1; key = '#%d' % _seq[0]
    return str(uuid.uuid5(NS, PROJ + '/' + key))

def fmt(v):
    if isinstance(v, S): return v.value()
    if isinstance(v, bool): return 'yes' if v else 'no'
    if isinstance(v, int): return str(v)
    if isinstance(v, float):
        s = ('%.4f' % v).rstrip('0').rstrip('.')
        return s if s not in ('-0', '') else '0'
    if isinstance(v, str): return '"' + v.replace('\\', '\\\\').replace('"', '\\"').replace('\n', '\\n') + '"'
    raise TypeError(v)

def dump(x, ind=0):
    if not isinstance(x, list): return fmt(x)
    simple = all(not isinstance(c, list) for c in x)
    if simple or len(x) <= 3 and all(not isinstance(c, list) or all(not isinstance(d, list) for d in c) for c in x):
        return '(' + ' '.join(dump(c) for c in x) + ')'
    head = []
    i = 0
    while i < len(x) and not isinstance(x[i], list):
        head.append(fmt(x[i])); i += 1
    s = '(' + ' '.join(head)
    for c in x[i:]:
        s += '\n' + '\t' * (ind + 1) + dump(c, ind + 1)
    return s + '\n' + '\t' * ind + ')'

def flat_symbol(lib, n):
    base, der = resolve(lib, n)
    b = copy.deepcopy(base)
    bname = b[1]
    b[1] = f'{lib}:{n}'
    # drop extends; rename units
    out = [b[0], b[1]]
    dprops = {c[1]: c for c in der if isinstance(c, list) and name(c[0]) == 'property'} if der is not base else {}
    for c in b[2:]:
        if isinstance(c, list) and name(c[0]) == 'symbol':
            c[1] = c[1].replace(bname, n, 1)
        if isinstance(c, list) and name(c[0]) == 'property' and c[1] in dprops:
            c = copy.deepcopy(dprops.pop(c[1]))
        out.append(c)
    # extra derived props not present in base
    for k, v in dprops.items():
        out.append(copy.deepcopy(v))
    return out

def libprops(lib, n):
    base, der = resolve(lib, n)
    props = {}
    for src in (base, der):
        for c in src:
            if isinstance(c, list) and name(c[0]) == 'property':
                props[c[1]] = c
    return props

def prop_at(p):
    for c in p:
        if isinstance(c, list) and name(c[0]) == 'at': return c[1], c[2], (c[3] if len(c) > 3 else 0)
    return 0, 0, 0

def prop_hidden(p):
    for c in p:
        if isinstance(c, list) and name(c[0]) == 'effects':
            for d in c:
                if isinstance(d, list) and name(d[0]) == 'hide': return True
                if isinstance(d, S) and d.value() == 'hide': return True
    return False

def eff(hide=False, justify=None):
    e = [S('effects'), [S('font'), [S('size'), 1.27, 1.27]]]
    if justify: e.append([S('justify')] + [S(j) for j in justify])
    if hide: e.append([S('hide'), S('yes')])
    return e

items = []
lib_syms = {}
nets_seen = {}

def add_symbol(ref, lib_id, value, fp, pos, extra_props=None, in_bom=True, on_board=True):
    lib, n = lib_id.split(':')
    if lib_id not in lib_syms: lib_syms[lib_id] = flat_symbol(lib, n)
    X, Y = pos
    lp = libprops(lib, n)
    s = [S('symbol'), [S('lib_id'), lib_id], [S('at'), X, Y, 0], [S('unit'), 1],
         [S('exclude_from_sim'), S('no')], [S('in_bom'), S('yes' if in_bom else 'no')],
         [S('on_board'), S('yes' if on_board else 'no')], [S('dnp'), S('no')], [S('uuid'), U('sym:' + ref)]]
    vals = {'Reference': ref, 'Value': value, 'Footprint': fp,
            'Datasheet': lp['Datasheet'][2] if 'Datasheet' in lp else '~',
            'Description': lp['Description'][2] if 'Description' in lp else ''}
    if extra_props: vals.update(extra_props)
    for k, v in vals.items():
        if k in lp:
            px, py, pa = prop_at(lp[k]); hid = prop_hidden(lp[k])
        else:
            px, py, pa, hid = 0, 0, 0, True
        if k == 'Value': hid = False
        s.append([S('property'), k, v, [S('at'), X + px, Y - py, pa], eff(hide=hid)])
    for p in pins(lib, n):
        s.append([S('pin'), p['num'], [S('uuid'), U()]])
    s.append([S('instances'), [S('project'), PROJ, [S('path'), '/' + ROOT, [S('reference'), ref], [S('unit'), 1]]]])
    items.append(s)

def wire(a, b):
    items.append([S('wire'), [S('pts'), [S('xy'), a[0], a[1]], [S('xy'), b[0], b[1]]],
                  [S('stroke'), [S('width'), 0], [S('type'), S('default')]], [S('uuid'), U()]])

def label(net, at, ang):
    just = ['left'] if ang in (0, 90) else ['right']
    items.append([S('global_label'), net, [S('shape'), S('passive')], [S('at'), at[0], at[1], ang],
                  [S('fields_autoplaced'), S('yes')], eff(justify=just), [S('uuid'), U()],
                  [S('property'), 'Intersheetrefs', '${INTERSHEET_REFS}', [S('at'), at[0], at[1], 0], eff(hide=True, justify=just)]])

def noconn(at):
    items.append([S('no_connect'), [S('at'), at[0], at[1]], [S('uuid'), U()]])

POINTS = {}
OUTDIR = {0: (-1, 0, 180), 180: (1, 0, 0), 90: (0, 1, 270), 270: (0, -1, 90)}
STUB = 2.54

def connect_pins(lib_id, pos, netmap, ref):
    lib, n = lib_id.split(':')
    X, Y = pos
    done = set()
    for p in pins(lib, n):
        net = netmap.get(p['num'], 'MISSING')
        if net == 'MISSING':
            raise SystemExit(f'{ref} pin {p["num"]} ({p["name"]}) unassigned')
        px, py = round(X + p['x'], 4), round(Y - p['y'], 4)
        key = (px, py)
        if key in done: continue
        done.add(key)
        if net is None:
            noconn(key); continue
        dx, dy, ang = OUTDIR[int(p['rot'])]
        e = (round(px + dx * STUB, 4), round(py + dy * STUB, 4))
        for q in (key, e, (round(px + dx * STUB / 2, 4), round(py + dy * STUB / 2, 4))):
            if q in POINTS and POINTS[q] != (ref, net): raise SystemExit(f'collision at {q}: {ref}/{net} vs {POINTS[q]}')
            POINTS[q] = (ref, net)
        wire(key, e)
        label(net, e, ang)
        nets_seen.setdefault(net, []).append(f'{ref}.{p["num"]}')

import lcsc
for ref, lib_id, val, fp, pos, netmap, extra in design.PARTS:
    extra = dict(extra)
    if lcsc.lookup(val, fp): extra.setdefault('LCSC', lcsc.lookup(val, fp))
    add_symbol(ref, lib_id, val, fp, pos, extra, in_bom=not ref.startswith('H'))
    connect_pins(lib_id, pos, netmap, ref)
    # sanity: every mapped pin exists
    pn = {p['num'] for p in pins(*lib_id.split(':'))}
    bad = set(netmap) - pn
    if bad: raise SystemExit(f'{ref}: unknown pins {bad}')

# PWR_FLAGs
for i, net in enumerate(design.PWR_FLAGS):
    pos = (30.48 + i * 17.78, getattr(design, 'FLAG_Y', 228.6))
    add_symbol(f'#FLG0{i + 1}', 'power:PWR_FLAG', 'PWR_FLAG', '', pos, in_bom=False, on_board=False)
    connect_pins('power:PWR_FLAG', pos, {'1': net}, f'#FLG0{i + 1}')

# Title block / notes
notes = design.NOTES
for i, t in enumerate(notes):
    items.append([S('text'), t, [S('exclude_from_sim'), S('no')], [S('at'), design.NOTE_POS[0], design.NOTE_POS[1] + i * 5.08, 0],
                  eff(justify=['left', 'bottom']), [S('uuid'), U()]])

sch = [S('kicad_sch'), [S('version'), 20250114], [S('generator'), 'eeschema'], [S('generator_version'), '9.0'],
       [S('uuid'), ROOT], [S('paper'), 'A3'],
       [S('title_block'), [S('title'), design.TITLE], [S('date'), getattr(design, 'DATE', '2026-12-15')], [S('rev'), getattr(design, 'REV', 'B')],
        [S('comment'), 1, design.SUBTITLE]],
       [S('lib_symbols')] + list(lib_syms.values())] + items + \
      [[S('sheet_instances'), [S('path'), '/', [S('page'), '1']]], [S('embedded_fonts'), S('no')]]
open(OUT, 'w').write(dump(sch) + '\n')
singles = {k: v for k, v in nets_seen.items() if len(v) < 2}
print('nets:', len(nets_seen), 'single-pin nets:', singles)
