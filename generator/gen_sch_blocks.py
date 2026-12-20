"""Readable schematic: functional blocks, wires, power symbols, few labels.

usage (through run.py):  python3 run.py <variant dir> gen_sch_blocks.py <out.kicad_sch>

design.py gives the parts and their nets (same as gen_sch.py); the variant's
sch_layout.py places them in framed blocks:
  PLACE  = {ref: (x, y, rot)}               symbol position, rotation 0/90/180/270
  BLOCKS = [(title, x1, y1, x2, y2)]        frames drawn around groups of parts
  POWER  = {net: lib_id}                    nets drawn with power symbols
  PORTS  = {net: [(x, y, dir), ...]}        nets that jump between far blocks: a global
                                            label at each port, the router wires the rest
  FLAGS  = {ref: (net, x, y, rot)}          PWR_FLAG symbols
  PAPER  = 'A3' (default) or 'A2'
Every other net is wired by a grid router. Symbol UUIDs are the same as gen_sch.py,
so the PCB keeps its links to the symbols.
"""
import sys, uuid, copy, heapq, math, os
import kilib
from kilib import S, name, resolve, pins
import design
import sch_layout as LY

PROJ = getattr(design, 'PROJ', 'quadruped_controller')
OUT = sys.argv[1]
NS = uuid.UUID('6f1c2a3e-8b0d-4e5f-9a71-2c4b6d8e0f13')
ROOT = str(uuid.uuid5(NS, PROJ))
_seq = [0]


def U(key=None):
    if key is None:
        _seq[0] += 1
        key = 'blk#%d' % _seq[0]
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
    head, i = [], 0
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
    out = [b[0], b[1]]
    dprops = {c[1]: c for c in der if isinstance(c, list) and name(c[0]) == 'property'} if der is not base else {}
    for c in b[2:]:
        if isinstance(c, list) and name(c[0]) == 'symbol':
            c[1] = c[1].replace(bname, n, 1)
        if isinstance(c, list) and name(c[0]) == 'property' and c[1] in dprops:
            c = copy.deepcopy(dprops.pop(c[1]))
        out.append(c)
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


def eff(hide=False, justify=None, size=1.27, bold=False):
    f = [S('font'), [S('size'), size, size]]
    if bold: f.append([S('bold'), S('yes')])
    e = [S('effects'), f]
    if justify: e.append([S('justify')] + [S(j) for j in justify])
    if hide: e.append([S('hide'), S('yes')])
    return e


# ---------------------------------------------------------------- geometry
G = 1.27


def snap(v):
    return round(round(v / G) * G, 4)


def rot_xy(x, y, a):
    """library coordinates (y up) rotated CCW by a, returned as a screen offset (y down)"""
    c, s = round(math.cos(math.radians(a))), round(math.sin(math.radians(a)))
    xr, yr = x * c - y * s, x * s + y * c
    return xr, -yr


def out_dir(pin_rot, a):
    """outward direction of a pin on screen (dx, dy) in grid steps"""
    t = math.radians(pin_rot + a)
    dx, dy_up = -round(math.cos(t)), -round(math.sin(t))
    return dx, -dy_up


def lib_bbox(lib, n):
    base, _ = resolve(lib, n)
    xs, ys = [], []

    def walk(x):
        for c in x:
            if not isinstance(c, list) or not c: continue
            k = name(c[0])
            if k == 'symbol': walk(c)
            elif k == 'rectangle':
                for f in c:
                    if isinstance(f, list) and name(f[0]) in ('start', 'end'):
                        xs.append(f[1]); ys.append(f[2])
            elif k in ('polyline', 'bezier'):
                for f in c:
                    if isinstance(f, list) and name(f[0]) == 'pts':
                        for p in f[1:]:
                            xs.append(p[1]); ys.append(p[2])
            elif k == 'circle':
                cx = cy = r = 0
                for f in c:
                    if isinstance(f, list) and name(f[0]) == 'center': cx, cy = f[1], f[2]
                    if isinstance(f, list) and name(f[0]) == 'radius': r = f[1]
                xs.extend([cx - r, cx + r]); ys.extend([cy - r, cy + r])
            elif k == 'arc':
                for f in c:
                    if isinstance(f, list) and name(f[0]) in ('start', 'mid', 'end'):
                        xs.append(f[1]); ys.append(f[2])
    walk(base)
    if not xs:
        for p in pins(lib, n):
            xs.append(p['x']); ys.append(p['y'])
    if not xs: return (0, 0, 0, 0)
    return min(xs), min(ys), max(xs), max(ys)


# ---------------------------------------------------------------- schematic items
items = []
lib_syms = {}
wires_out = []       # (a, b)
junctions = []
pwr_count = [0]


def add_symbol(ref, lib_id, value, fp, pos, rot, extra_props=None, in_bom=True, on_board=True, uuid_key=None,
               value_hidden=False, field_pos=None):
    lib, n = lib_id.split(':')
    if lib_id not in lib_syms: lib_syms[lib_id] = flat_symbol(lib, n)
    X, Y = pos
    lp = libprops(lib, n)
    s = [S('symbol'), [S('lib_id'), lib_id], [S('at'), X, Y, rot], [S('unit'), 1],
         [S('exclude_from_sim'), S('no')], [S('in_bom'), S('yes' if in_bom else 'no')],
         [S('on_board'), S('yes' if on_board else 'no')], [S('dnp'), S('no')],
         [S('uuid'), U(uuid_key or ('sym:' + ref))]]
    vals = {'Reference': ref, 'Value': value, 'Footprint': fp,
            'Datasheet': lp['Datasheet'][2] if 'Datasheet' in lp else '~',
            'Description': lp['Description'][2] if 'Description' in lp else ''}
    if extra_props: vals.update(extra_props)
    texts = []
    for k, v in vals.items():
        just = None
        if k in lp:
            px, py, pa = prop_at(lp[k]); hid = prop_hidden(lp[k])
            for c in lp[k]:
                if isinstance(c, list) and name(c[0]) == 'effects':
                    for d in c:
                        if isinstance(d, list) and name(d[0]) == 'justify':
                            just = [name(j) for j in d[1:]]
        else:
            px, py, pa, hid = 0, 0, 0, True
        if k == 'Value': hid = value_hidden
        if k == 'Reference' and ref.startswith('#'): hid = True
        ox, oy = rot_xy(px, py, rot)
        fa = 0
        if field_pos and k in field_pos:
            ox, oy, just = field_pos[k]
        if rot in (90, 270):
            fa = 90         # shown horizontal once the symbol rotation is applied
        if rot == 180 and just:
            just = [{'left': 'right', 'right': 'left'}.get(j, j) for j in just]
        fx, fy = round(X + ox, 4), round(Y + oy, 4)
        s.append([S('property'), k, v, [S('at'), fx, fy, fa], eff(hide=hid, justify=just)])
        if not hid and k in ('Reference', 'Value'):
            texts.append((fx, fy, len(v), just))
    for p in pins(lib, n):
        s.append([S('pin'), p['num'], [S('uuid'), U((uuid_key or ref) + '/pin' + p['num'])]])
    s.append([S('instances'), [S('project'), PROJ, [S('path'), '/' + ROOT, [S('reference'), ref], [S('unit'), 1]]]])
    items.append(s)
    return texts


def wire(a, b):
    wires_out.append((a, b))


def global_label(net, at, ang):
    just = ['left'] if ang in (0, 90) else ['right']
    items.append([S('global_label'), net, [S('shape'), S('bidirectional')], [S('at'), at[0], at[1], ang],
                  [S('fields_autoplaced'), S('yes')], eff(justify=just), [S('uuid'), U()],
                  [S('property'), 'Intersheetrefs', '${INTERSHEET_REFS}', [S('at'), at[0], at[1], 0], eff(hide=True, justify=just)]])


def noconn(at):
    items.append([S('no_connect'), [S('at'), at[0], at[1]], [S('uuid'), U()]])


# ---------------------------------------------------------------- grid
PAPER = getattr(LY, 'PAPER', 'A3')
X_MAX, Y_MAX = {'A3': (420.0, 297.0), 'A2': (594.0, 420.0)}[PAPER]
NXC, NYC = int(X_MAX / G) + 1, int(Y_MAX / G) + 1
HARD = set()            # cells nothing may use
OWN = {}                # cell -> (net, kind) kind: 'H', 'V', 'node', 'pin'


def C(p):
    return (int(round(p[0] / G)), int(round(p[1] / G)))


def P(c):
    return (round(c[0] * G, 4), round(c[1] * G, 4))


def block_rect(x1, y1, x2, y2):
    for i in range(int(math.floor(min(x1, x2) / G)), int(math.ceil(max(x1, x2) / G)) + 1):
        for j in range(int(math.floor(min(y1, y2) / G)), int(math.ceil(max(y1, y2) / G)) + 1):
            HARD.add((i, j))


def block_text(x, y, nchar, just, size=1.27):
    w = nchar * size * 0.75 + 0.4
    if just and 'left' in just: x1, x2 = x, x + w
    elif just and 'right' in just: x1, x2 = x - w, x
    else: x1, x2 = x - w / 2, x + w / 2
    block_rect(x1, y - size * 0.6, x2, y + size * 0.6)


# ---------------------------------------------------------------- place parts
parts = {}                # ref -> dict
terminals = {}            # net -> list of (cell, outdir)
power_pins = []           # (net, cell, outdir, ref)
nc_pins = []
POWER = LY.POWER
PORTS = getattr(LY, 'PORTS', {})
PIN_LABELS = {(pin, net) for net, pl in getattr(LY, 'PIN_LABELS', {}).items() for pin in pl}
pin_label_list = []

all_parts = list(design.PARTS)
import lcsc
for ref, lib_id, val, fp, _pos, netmap, extra in all_parts:
    if ref not in LY.PLACE:
        raise SystemExit(f'{ref} has no place in sch_layout.PLACE')
    X, Y, rot = LY.PLACE[ref]
    extra = dict(extra)
    if lcsc.lookup(val, fp): extra.setdefault('LCSC', lcsc.lookup(val, fp))
    lib, n = lib_id.split(':')
    two_pin = lib_id in ('Device:R', 'Device:C', 'Device:C_Polarized', 'Device:L')
    fpos = None
    if two_pin:
        if rot in (0, 180):
            fpos = {'Reference': (2.54, -1.27, ['left']), 'Value': (2.54, 1.27, ['left'])}
        else:
            fpos = {'Reference': (0, -2.54, None), 'Value': (0, 2.54, None)}
    if lib_id == 'Device:LED' and rot in (0, 180):
        fpos = {'Reference': (0, -2.54, None), 'Value': (0, 2.54, None)}
    if ref in getattr(LY, 'FIELD_POS', {}):
        fpos = dict(fpos or {}); fpos.update(LY.FIELD_POS[ref])
    texts = add_symbol(ref, lib_id, val, fp, (X, Y), rot, extra, in_bom=not ref.startswith('H'), field_pos=fpos)
    for t in texts:
        block_text(*t)
    # body
    bx1, by1, bx2, by2 = lib_bbox(lib, n)
    pts = [rot_xy(x, y, rot) for x, y in ((bx1, by1), (bx2, by2), (bx1, by2), (bx2, by1))]
    xs = [X + p[0] for p in pts]; ys = [Y + p[1] for p in pts]
    pin_cells = set()
    seen = set()
    for p in pins(lib, n):
        ox, oy = rot_xy(p['x'], p['y'], rot)
        pc = C((X + ox, Y + oy))
        pin_cells.add(pc)
    body = set()
    for i in range(int(math.floor(min(xs) / G + 0.6)), int(math.ceil(max(xs) / G - 0.6)) + 1):
        for j in range(int(math.floor(min(ys) / G + 0.6)), int(math.ceil(max(ys) / G - 0.6)) + 1):
            if (i, j) not in pin_cells:
                body.add((i, j))
    for p in pins(lib, n):            # keep the way into every pin open
        ox, oy = rot_xy(p['x'], p['y'], rot)
        pc = C((X + ox, Y + oy))
        d = out_dir(p['rot'], rot)
        for k in (1, 2):
            body.discard((pc[0] + d[0] * k, pc[1] + d[1] * k))
    HARD.update(body)
    for p in pins(lib, n):            # the pin lines themselves
        ox, oy = rot_xy(p['x'], p['y'], rot)
        pc = C((X + ox, Y + oy))
        d = out_dir(p['rot'], rot)
        for k in range(1, int(round(p.get('len', 2.54) / G)) + 1):
            q = (pc[0] - d[0] * k, pc[1] - d[1] * k)
            if q not in pin_cells: HARD.add(q)
    for p in pins(lib, n):
        net = netmap.get(p['num'], 'MISSING')
        if net == 'MISSING':
            raise SystemExit(f'{ref} pin {p["num"]} unassigned')
        ox, oy = rot_xy(p['x'], p['y'], rot)
        pc = C((X + ox, Y + oy))
        if pc in seen: continue
        seen.add(pc)
        d = out_dir(p['rot'], rot)
        if net is None:
            noconn(P(pc)); HARD.add(pc); continue
        if net in POWER:
            power_pins.append((net, pc, d, ref))
            OWN[pc] = (net, 'pin')
        elif (f'{ref}.{p["num"]}', net) in PIN_LABELS:
            pin_label_list.append((net, pc, d))
            OWN[pc] = (net, 'pin')
        else:
            terminals.setdefault(net, []).append((pc, d, f'{ref}.{p["num"]}'))
            OWN[pc] = (net, 'pin')
    parts[ref] = dict(lib_id=lib_id, netmap=netmap)

# PWR_FLAGs
for i, (fref, (net, x, y, rot)) in enumerate(LY.FLAGS.items()):
    add_symbol(fref, 'power:PWR_FLAG', 'PWR_FLAG', '', (x, y), rot, in_bom=False, on_board=False,
               uuid_key='flag:' + fref)
    d = out_dir(90, rot)
    pc = C((x, y))
    block_rect(x - 1.3, y - 4 if d[1] > 0 else y, x + 1.3, y if d[1] > 0 else y + 4)
    HARD.discard(pc)
    if net in POWER:
        power_pins.append((net, pc, d, fref))
    else:
        terminals.setdefault(net, []).append((pc, d, fref))
    OWN[pc] = (net, 'pin')

# ---------------------------------------------------------------- power symbols
def add_power(net, at, body_dir):
    """power symbol whose pin is at `at`, body pointing to body_dir (screen dx, dy)"""
    pwr_count[0] += 1
    ref = '#PWR%03d' % pwr_count[0]
    lib_id = POWER[net]
    is_gnd = lib_id == 'power:GND'
    # GND body points down at rot 0, supplies point up at rot 0; rotation is CCW on screen
    base = (0, 1) if is_gnd else (0, -1)
    rots = {0: base}
    for a in (90, 180, 270):
        t = math.radians(a)
        rots[a] = (round(base[0] * math.cos(t) + base[1] * math.sin(t)), round(-base[0] * math.sin(t) + base[1] * math.cos(t)))
    rot = [a for a, v in rots.items() if v == body_dir][0]
    add_symbol(ref, lib_id, net, '', at, rot, in_bom=False, on_board=False, uuid_key='pwr:%s:%d' % (net, pwr_count[0]),
               value_hidden=is_gnd)
    # reserve the symbol body and its name
    c = C(at)
    if body_dir[1] != 0 and not is_gnd:      # upright supply: its name sits across, above the arrow
        L, W = 4, max(1, int(len(net) * 0.45) + 1)
    else:
        L, W = (3 if is_gnd else 3 + int(len(net) * 0.9)), 1
    for k in range(1, L + 1):
        for w in range(-W, W + 1):
            cx = c[0] + body_dir[0] * k + (w if body_dir[0] == 0 else 0)
            cy = c[1] + body_dir[1] * k + (w if body_dir[1] == 0 else 0)
            HARD.add((cx, cy))


def free_line(c, d, n):
    return all((c[0] + d[0] * k, c[1] + d[1] * k) not in HARD and (c[0] + d[0] * k, c[1] + d[1] * k) not in OWN
               for k in range(1, n + 1))


# group pins of one part, same net, same side, consecutive (only no-connect pins between)
pp_by = {}
for net, pc, d, ref in power_pins:
    pp_by.setdefault((ref, net, d), []).append(pc)
done_pp = set()
for (ref, net, d), cells in pp_by.items():
    is_gnd = POWER[net] == 'power:GND'
    if d[0] != 0:            # horizontal pins: chain along y
        cells.sort(key=lambda c: c[1])
        groups, cur = [], [cells[0]]
        for c in cells[1:]:
            between = [(c[0], j) for j in range(cur[-1][1] + 1, c[1])]
            if all(b not in OWN for b in between):
                cur.append(c)
            else:
                groups.append(cur); cur = [c]
        groups.append(cur)
    else:
        groups = [[c] for c in cells]
    for g in groups:
        stub = 2
        ends = []
        for c in g:
            e = (c[0] + d[0] * stub, c[1] + d[1] * stub)
            wire(P(c), P(e)); ends.append(e)
            for k in range(1, stub + 1):
                HARD.add((c[0] + d[0] * k, c[1] + d[1] * k))
        if len(ends) > 1:
            for a, b in zip(ends, ends[1:]):
                wire(P(a), P(b))
                for j in range(a[1], b[1] + 1): HARD.add((a[0], j))
        # symbol at the end of the chain that faces its natural direction
        if d[0] == 0:
            add_power(net, P(ends[0]), d)          # vertical pin: symbol continues outward
            continue
        end = ends[-1] if is_gnd else ends[0]       # chain: GND at the bottom, supplies at the top
        if len(ends) > 1:
            e2 = (end[0] + d[0] * 2, end[1] + d[1] * 2)
            wire(P(end), P(e2))
            for k in (1, 2): HARD.add((end[0] + d[0] * k, end[1] + d[1] * k))
            end = e2
        add_power(net, P(end), d)

# ---------------------------------------------------------------- labels on pins
ANG = {(-1, 0): 180, (1, 0): 0, (0, -1): 90, (0, 1): 270}
for net, pc, d in pin_label_list:
    e = (pc[0] + d[0] * 2, pc[1] + d[1] * 2)
    wire(P(pc), P(e))
    global_label(net, P(e), ANG[d])
    L = int((len(net) * 1.0 + 4) / G) + 1
    for k in range(1, L + 3):
        for w in (-1, 0, 1):
            HARD.add((pc[0] + d[0] * k + (w if d[0] == 0 else 0), pc[1] + d[1] * k + (w if d[1] == 0 else 0)))

# ---------------------------------------------------------------- ports (global labels)
for net, plist in PORTS.items():
    for (x, y, dname) in plist:
        d = {'left': (-1, 0), 'right': (1, 0), 'up': (0, -1), 'down': (0, 1)}[dname]
        ang = {'left': 180, 'right': 0, 'up': 90, 'down': 270}[dname]
        global_label(net, (x, y), ang)
        c = C((x, y))
        L = int((len(net) * 1.0 + 4) / G) + 1
        for k in range(1, L + 1):
            for w in (-1, 0, 1):
                HARD.add((c[0] + d[0] * k + (w if d[0] == 0 else 0), c[1] + d[1] * k + (w if d[1] == 0 else 0)))
        terminals.setdefault(net, []).append((c, (-d[0], -d[1]), 'port'))
        OWN[c] = (net, 'pin')

groups = []          # (net, [terminal cells])
for net, terms in terminals.items():
    ports = [t for t in terms if t[2] == 'port']
    rest = [t for t in terms if t[2] != 'port']
    if not ports:
        groups.append((net, [t[0] for t in rest]))
        continue
    part = {p[0]: [p[0]] for p in ports}
    for t in rest:
        near = min(ports, key=lambda p: abs(p[0][0] - t[0][0]) + abs(p[0][1] - t[0][1]))
        part[near[0]].append(t[0])
    for cells in part.values():
        groups.append((net, cells))

# frames and their titles
for (title, x1, y1, x2, y2) in LY.BLOCKS:
    items.append([S('rectangle'), [S('start'), x1, y1], [S('end'), x2, y2],
                  [S('stroke'), [S('width'), 0.3], [S('type'), S('dash')], [S('color'), 0, 90, 160, 1]],
                  [S('fill'), [S('type'), S('none')]], [S('uuid'), U()]])
    items.append([S('text'), title, [S('exclude_from_sim'), S('no')], [S('at'), x1 + 1.27, y1 + 3.3, 0],
                  eff(justify=['left', 'bottom'], size=2.0, bold=True), [S('uuid'), U()]])
    block_rect(x1 + 1, y1 + 0.5, x1 + 1.27 + len(title) * 1.6, y1 + 4.5)

# ---------------------------------------------------------------- router
CROSS, BEND, STEP = 40.0, 3.0, 1.0
DIRS = [(1, 0), (-1, 0), (0, 1), (0, -1)]


def can_enter(c, net, d):
    """may net enter cell c moving in direction d; returns (ok, crossing)"""
    if not (0 <= c[0] < NXC and 0 <= c[1] < NYC): return False, False
    if c in HARD: return False, False
    o = OWN.get(c)
    if o is None: return True, False
    onet, kind = o
    if onet == net: return True, False
    if kind == 'H' and d[1] != 0: return True, True
    if kind == 'V' and d[0] != 0: return True, True
    return False, False


def route(net, sources, targets):
    """multi-source A*; returns list of cells from a source to a target"""
    tset = set(targets)
    tx = [t[0] for t in targets]; ty = [t[1] for t in targets]

    def h(c):
        return min(abs(c[0] - a) + abs(c[1] - b) for a, b in zip(tx, ty))
    pq, best, prev = [], {}, {}
    for s in sources:
        for d in DIRS:
            st = (s, d)
            best[st] = 0.0
            heapq.heappush(pq, (h(s), 0.0, s, d))
    while pq:
        f, g, c, d = heapq.heappop(pq)
        if g > best.get((c, d), 1e18): continue
        if c in tset:
            path = [c]; st = (c, d)
            while st in prev:
                st = prev[st]; path.append(st[0])
            return path[::-1]
        crossing_here = OWN.get(c) is not None and OWN[c][0] != net
        for nd in DIRS:
            if crossing_here and nd != d: continue          # no turns on another net's wire
            nc = (c[0] + nd[0], c[1] + nd[1])
            ok, cross = can_enter(nc, net, nd)
            if not ok: continue
            if cross and nc in tset: continue
            ng = g + STEP + (BEND if nd != d else 0) + (CROSS if cross else 0)
            if ng < best.get((nc, nd), 1e18):
                best[(nc, nd)] = ng; prev[(nc, nd)] = (c, d)
                heapq.heappush(pq, (ng + h(nc), ng, nc, nd))
    return None


net_edges = {}
failed = []
groups.sort(key=lambda g: max(c[0] for c in g[1]) - min(c[0] for c in g[1]) + max(c[1] for c in g[1]) - min(c[1] for c in g[1]))
for net, cells in groups:
    if len(cells) < 2:
        if not any(t[0] == cells[0] and t[2] == 'port' for t in terminals[net]) and net not in {n for n, _, _ in pin_label_list}:
            print('single-terminal net', net, cells)
        continue
    tree = {cells[0]}
    remaining = list(cells[1:])
    edges = net_edges.setdefault(net, set())
    while remaining:
        path = route(net, list(tree), remaining)
        if path is None:
            if net not in failed: failed.append(net)
            break
        for a, b in zip(path, path[1:]):
            edges.add((a, b) if a < b else (b, a))
        for c in path:
            tree.add(c)
        remaining = [r for r in remaining if r not in tree]
        # mark ownership
        for i, c in enumerate(path):
            if OWN.get(c, (None,))[0] not in (None, net): continue      # crossing cell stays the other net's
            if OWN.get(c, (None, ''))[1] == 'pin': continue
            a = path[i - 1] if i > 0 else None
            b = path[i + 1] if i + 1 < len(path) else None
            dirs = set()
            for q in (a, b):
                if q is not None: dirs.add('H' if q[1] == c[1] else 'V')
            kind = 'node' if (len(dirs) != 1 or a is None or b is None) else dirs.pop()
            old = OWN.get(c)
            if old and old[0] == net and old[1] != kind: kind = 'node'
            OWN[c] = (net, kind)

# fallback: label every terminal of a failed net
for net in failed:
    print('ROUTE FAILED, labels used:', net)
    for (c, d, who) in terminals[net]:
        if who == 'port': continue
        e = (c[0] + d[0] * 2, c[1] + d[1] * 2)
        wire(P(c), P(e))
        ang = {(-1, 0): 180, (1, 0): 0, (0, -1): 90, (0, 1): 270}[d]
        global_label(net, P(e), ang)
    net_edges.pop(net, None)

# ---------------------------------------------------------------- wires from cell graphs
pin_cells_all = {c for net in terminals for (c, d, w) in terminals[net]}
net_runs = {}
for net, edges in net_edges.items():
    adj = {}
    for a, b in edges:
        adj.setdefault(a, set()).add(b); adj.setdefault(b, set()).add(a)
    nodes = set()
    for c, nb in adj.items():
        if len(nb) != 2 or c in pin_cells_all:
            nodes.add(c)
        else:
            a, b = list(nb)
            if (a[0] - c[0], a[1] - c[1]) != (c[0] - b[0], c[1] - b[1]):
                nodes.add(c)
        if len(nb) + (1 if c in pin_cells_all else 0) >= 3:
            junctions.append(P(c))
    seen_e = set()
    for s in nodes:
        for nb in adj[s]:
            if (s, nb) in seen_e: continue
            run = [s, nb]
            while run[-1] not in nodes:
                nxt = [q for q in adj[run[-1]] if q != run[-2]][0]
                run.append(nxt)
            for a, b in zip(run, run[1:]):
                seen_e.add((a, b)); seen_e.add((b, a))
            wire(P(run[0]), P(run[-1]))
            net_runs.setdefault(net, []).append((run[0], run[-1]))

for a, b in wires_out:
    if a == b: continue
    items.append([S('wire'), [S('pts'), [S('xy'), a[0], a[1]], [S('xy'), b[0], b[1]]],
                  [S('stroke'), [S('width'), 0], [S('type'), S('default')]], [S('uuid'), U()]])
for j in junctions:
    items.append([S('junction'), [S('at'), j[0], j[1]], [S('diameter'), 0], [S('color'), 0, 0, 0, 0], [S('uuid'), U()]])

# local net-name labels: one small label on the longest horizontal wire of each named net
for net in getattr(LY, 'NET_NAMES', []):
    hz = [(abs(b[0] - a[0]), min(a, b)) for a, b in net_runs.get(net, []) if a[1] == b[1]]
    assert hz, f'NET_NAMES: {net} has no horizontal wire'
    L, (cx, cy) = max(hz)
    at = P((cx + (2 if L >= 4 else 1), cy))
    items.append([S('label'), net, [S('at'), at[0], at[1], 0], [S('fields_autoplaced'), S('yes')],
                  eff(justify=['left', 'bottom']), [S('uuid'), U()]])

# notes
for i, t in enumerate(design.NOTES):
    items.append([S('text'), t, [S('exclude_from_sim'), S('no')], [S('at'), LY.NOTE_POS[0], LY.NOTE_POS[1] + i * 4.4, 0],
                  eff(justify=['left', 'bottom']), [S('uuid'), U()]])

sch = [S('kicad_sch'), [S('version'), 20250114], [S('generator'), 'eeschema'], [S('generator_version'), '9.0'],
       [S('uuid'), ROOT], [S('paper'), PAPER],
       [S('title_block'), [S('title'), design.TITLE], [S('date'), getattr(design, 'DATE', '2026-12-15')],
        [S('rev'), getattr(design, 'REV', 'B')], [S('comment'), 1, design.SUBTITLE]],
       [S('lib_symbols')] + list(lib_syms.values())] + items + \
      [[S('sheet_instances'), [S('path'), '/', [S('page'), '1']]], [S('embedded_fonts'), S('no')]]
open(OUT, 'w').write(dump(sch) + '\n')
nw = sum(1 for i in items if name(i[0]) == 'wire')
nl = sum(1 for i in items if name(i[0]) == 'global_label')
print(f'wires {nw}, global labels {nl}, power symbols {pwr_count[0]}, failed nets {failed}')
