# Tight variants of four footprints, for the smallest boards (written into lib/). Run: python3 tight_footprints.py
#   ServoHeader_1x03                     pin header with an 8 mm long courtyard: servo plugs (7.6 mm) side by side
#   BatteryHolder_18650_Universal_Tight  outline 21.2 mm wide (the holders are 20.7-21.0 mm), no centre hole
#   ESP32-C3_SuperMini_Socket_Raised     courtyard only around the two headers: low parts fit under the plugged-in module
#   LED_WS2812B_5050_Tight               no outline print, a dot above pin 1: goes right beside a servo header
import re, os
L = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'lib')


def blocks(s):
    """top-level child expressions of a footprint: [(start, end)]"""
    out, d, st = [], 0, 0
    q = False
    for i, c in enumerate(s):
        if c == '"' and s[i - 1] != '\\': q = not q
        if q: continue
        if c == '(':
            d += 1
            if d == 2: st = i
        elif c == ')':
            if d == 2: out.append((st, i + 1))
            d -= 1
    return out


def drop(s, test):
    for a, b in reversed(blocks(s)):
        if test(s[a:b]): s = s[:a] + s[b:]
    return s


def crtyd(*r): return ''.join(f'\t(fp_rect (start {a} {b}) (end {c} {d}) (stroke (width 0.05) (type solid)) (fill no) (layer "F.CrtYd"))\n' for a, b, c, d in r)


def close(s, extra):
    i = s.index('\t(embedded_fonts') if '\t(embedded_fonts' in s else s.index('\t(model')
    return s[:i] + extra + s[i:]


is_crt = lambda t: 'F.CrtYd' in t
s = open('/usr/share/kicad/footprints/Connector_PinHeader_2.54mm.pretty/PinHeader_1x03_P2.54mm_Vertical.kicad_mod').read()
s = close(drop(s, is_crt).replace('PinHeader_1x03_P2.54mm_Vertical"', 'ServoHeader_1x03"'), crtyd((-1.5, -1.45, 1.5, 6.53)))
open(L + '/RobotParts.pretty/ServoHeader_1x03.kicad_mod', 'w').write(s)

s = open('/usr/share/kicad/footprints/LED_SMD.pretty/LED_WS2812B_PLCC4_5.0x5.0mm_P3.2mm.kicad_mod').read()
s = drop(drop(s, is_crt), lambda t: t.startswith('(fp_') and 'F.SilkS' in t).replace('"LED_WS2812B_PLCC4_5.0x5.0mm_P3.2mm"', '"LED_WS2812B_5050_Tight"')
s = close(s, '\t(fp_circle (center -2.9 -2.7) (end -2.72 -2.7) (stroke (width 0.1) (type solid)) (fill yes) (layer "F.SilkS"))\n' + crtyd((-3.25, -2.52, 3.25, 2.52)))
open(L + '/RobotParts.pretty/LED_WS2812B_5050_Tight.kicad_mod', 'w').write(s)

s = open(L + '/BattParts.pretty/BatteryHolder_18650_Universal.kicad_mod').read()
s = drop(s, is_crt)
s = drop(s, lambda t: 'np_thru_hole' in t and re.search(r'\(at 36\.45 0\)', t))
s = s.replace('11.06', '10.6').replace('"BatteryHolder_18650_Universal"', '"BatteryHolder_18650_Universal_Tight"')
open(L + '/BattParts.pretty/BatteryHolder_18650_Universal_Tight.kicad_mod', 'w').write(close(s, crtyd((-3.15, -10.72, 76.05, 10.72))))

s = open(L + '/RobotParts.pretty/ESP32-C3_SuperMini_Socket.kicad_mod').read()
s = drop(s, is_crt)
s = drop(s, lambda t: t.startswith('(fp_text') and any(w in t for w in ('USB-C this end', 'Super Mini"', 'parts up')))
s = drop(s, lambda t: t.startswith('(fp_') and 'F.SilkS' in t and re.search(r'\(start (-?9(\.0+)?) [^)]*\)\s*\(end \1 ', t))     # side lines
s = drop(s, lambda t: t.startswith('(fp_text user') and 'F.SilkS' in t and 'ANT' not in t)       # pin names: printed on the module itself
s = s.replace('(footprint "ESP32-C3_SuperMini_Socket"', '(footprint "ESP32-C3_SuperMini_Socket_Raised"')
s = close(s, crtyd((-8.9, -10.25, -6.34, 10.25), (6.34, -10.25, 8.9, 10.25)))
open(L + '/RobotParts.pretty/ESP32-C3_SuperMini_Socket_Raised.kicad_mod', 'w').write(s)
