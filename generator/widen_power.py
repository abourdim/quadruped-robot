"""Widen power tracks the router necked down. Freerouting drops a net to the board's minimum track width wherever its
class width does not fit, and keeps that width for the whole run. This brings every power-net segment back up to its
net class width, or to the widest step that still passes DRC.

usage (through run.py):  python3 run.py <variant dir> widen_power.py board.kicad_pcb
Each round sets every candidate segment to its next width step, runs kicad-cli DRC, and puts back the segments that
caused an error, so they try the next step down in the following round.
"""
import sys, os, json, subprocess, tempfile, collections
import pcbnew, netclasses

pcb = sys.argv[1]
mm, tomm = pcbnew.FromMM, pcbnew.ToMM
STEPS = [0.7, 0.5, 0.4, 0.3, 0.25]


def load():
    b = pcbnew.LoadBoard(pcb); netclasses.apply(b); return b


def drc_errors():
    out = os.path.join(tempfile.mkdtemp(), 'drc.json')
    subprocess.run(['kicad-cli', 'pcb', 'drc', '--format', 'json', '--severity-error', '--all-track-errors',
                    '-o', out, pcb], capture_output=True)
    d = json.load(open(out))
    bad = set()
    for v in d.get('violations', []):
        if v.get('type') in ('unconnected_items',): continue
        for it in v.get('items', []): bad.add(it['uuid'])
    return bad


b = load()
want = {}                      # uuid -> list of widths still to try, widest first
orig = {}                      # uuid -> width the router gave it
for t in b.GetTracks():
    if t.GetClass() == 'PCB_VIA' or t.IsLocked(): continue
    nc = b.GetDesignSettings().m_NetSettings.GetEffectiveNetClass(t.GetNetname())
    target = tomm(nc.GetTrackWidth())
    w = tomm(t.GetWidth())
    if nc.GetName() in ('HighCurrent', 'Power') and w < target - 1e-6:
        want[t.m_Uuid.AsString()] = [s for s in STEPS if s <= target + 1e-6 and s > w + 1e-6]
        orig[t.m_Uuid.AsString()] = w
print('narrow power segments', len(want))
final = {}
for rnd in range(len(STEPS)):
    b = load()
    trial = {}
    for t in b.GetTracks():
        u = t.m_Uuid.AsString()
        if u in final: t.SetWidth(mm(final[u]))
        elif u in want and want[u]:
            trial[u] = want[u].pop(0); t.SetWidth(mm(trial[u]))
        elif u in orig: t.SetWidth(mm(orig[u]))
    if not trial: break
    pcbnew.ZONE_FILLER(b).Fill(b.Zones())
    pcbnew.SaveBoard(pcb, b)
    bad = drc_errors()
    ok = {u: w for u, w in trial.items() if u not in bad}
    final.update(ok)
    print(f'round {rnd + 1}: tried {len(trial)}, kept {len(ok)}')
# write the result: kept widths, everything else back to what the router gave it
b = load()
for t in b.GetTracks():
    u = t.m_Uuid.AsString()
    if u in final: t.SetWidth(mm(final[u]))
    elif u in orig: t.SetWidth(mm(orig[u]))
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
pcbnew.SaveBoard(pcb, b)
left = collections.Counter()
for t in b.GetTracks():
    u = t.m_Uuid.AsString()
    if u in want and u not in final: left[t.GetNetname()] += tomm(t.GetLength())
print('widened', len(final), 'of', len(want), '; still narrow (mm):', {k: round(v, 1) for k, v in left.items()})
