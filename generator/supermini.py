# ESP32-C3 Super Mini: KiCad symbol, socket footprint and 3D model (VRML), written into lib/.
# Run: python3 supermini.py   (then freecad.cmd supermini_step.py for the STEP model)
#
# Geometry (sources: 22.52 x 18 mm board, 2 x 8 pins, 2.54 mm pitch, rows 15.24 mm apart).
# Pin order, back (label) side with USB at the top: left 5V GND 3V3 4 3 2 1 0, right 5 6 7 8 9 10 20 21.
# The board plugs in component side UP, so seen from above our PCB the 5V row is on the RIGHT.
# Footprint origin = module centre, USB end toward -Y. Pins assumed centred along the module length.
import os, uuid
HERE = os.path.dirname(os.path.abspath(__file__))
LIB = os.path.join(HERE, 'lib')
NAME = 'ESP32-C3_SuperMini'
FP = NAME + '_Socket'
L, Wd, ROW, PITCH = 22.52, 18.0, 15.24, 2.54
HDR_H, PCB_T = 8.5, 1.0                    # female header height, module PCB thickness
USB_OVER = 1.0                             # USB-C receptacle sticks out past the module edge (estimate)
# pad number -> (name, column x, row index from USB end)
RIGHT = ['5V', 'GND', '3V3', 'GPIO4', 'GPIO3', 'GPIO2', 'GPIO1', 'GPIO0']          # pads 1-8, x = +ROW/2
LEFT = ['GPIO5', 'GPIO6', 'GPIO7', 'GPIO8', 'GPIO9', 'GPIO10', 'GPIO20', 'GPIO21']  # pads 9-16, x = -ROW/2
PADS = {}
for i, n in enumerate(RIGHT): PADS[str(i + 1)] = (n, ROW / 2, -3.5 * PITCH + i * PITCH)
for i, n in enumerate(LEFT): PADS[str(i + 9)] = (n, -ROW / 2, -3.5 * PITCH + i * PITCH)
U = lambda: str(uuid.uuid4())
r = lambda v: ('%.4f' % v).rstrip('0').rstrip('.') if abs(v) > 1e-9 else '0'

# ---------------- symbol ----------------
SYM_PINS = {  # pad: (name, type, side, y)
    '1': ('5V', 'passive', 'L', 10.16), '3': ('3V3', 'power_in', 'L', 7.62),
    '8': ('GPIO0', 'bidirectional', 'L', 2.54), '7': ('GPIO1', 'bidirectional', 'L', 0),
    '6': ('GPIO2', 'bidirectional', 'L', -2.54), '5': ('GPIO3', 'bidirectional', 'L', -5.08),
    '4': ('GPIO4', 'bidirectional', 'L', -7.62), '2': ('GND', 'power_in', 'L', -12.7),
    '9': ('GPIO5', 'bidirectional', 'R', 10.16), '10': ('GPIO6', 'bidirectional', 'R', 7.62),
    '11': ('GPIO7', 'bidirectional', 'R', 5.08), '12': ('GPIO8/LED', 'bidirectional', 'R', 2.54),
    '13': ('GPIO9/BOOT', 'bidirectional', 'R', 0), '14': ('GPIO10', 'bidirectional', 'R', -2.54),
    '15': ('GPIO20/RX', 'bidirectional', 'R', -5.08), '16': ('GPIO21/TX', 'bidirectional', 'R', -7.62),
}
def prop(k, v, x, y, hide=False):
    h = ' (hide yes)' if hide else ''
    return f'\t\t(property "{k}" "{v}"\n\t\t\t(at {r(x)} {r(y)} 0)\n\t\t\t(effects (font (size 1.27 1.27)){h})\n\t\t)\n'
sym = ['(kicad_symbol_lib\n\t(version 20241209)\n\t(generator "robot_generator")\n\t(generator_version "9.0")\n',
       f'\t(symbol "{NAME}"\n\t\t(exclude_from_sim no)\n\t\t(in_bom yes)\n\t\t(on_board yes)\n',
       prop('Reference', 'U', 0, 15.24), prop('Value', NAME, 0, -17.78),
       prop('Footprint', 'RobotParts:' + FP, 0, -20.32, True),
       prop('Datasheet', 'https://www.espboards.dev/esp32/esp32-c3-super-mini/', 0, -22.86, True),
       prop('Description', 'ESP32-C3 Super Mini dev board (22.5 x 18 mm, USB-C, 3.3 V LDO, LED on GPIO8, BOOT on GPIO9), plugs into 2x 1x8 female headers', 0, -25.4, True),
       f'\t\t(symbol "{NAME}_0_1"\n\t\t\t(rectangle (start -10.16 12.7) (end 10.16 -15.24)\n\t\t\t\t(stroke (width 0.254) (type default))\n\t\t\t\t(fill (type background))\n\t\t\t)\n\t\t)\n',
       f'\t\t(symbol "{NAME}_1_1"\n']
for pad, (nm, typ, side, y) in SYM_PINS.items():
    x, rot = (-12.7, 0) if side == 'L' else (12.7, 180)
    sym.append(f'\t\t\t(pin {typ} line\n\t\t\t\t(at {r(x)} {r(y)} {rot})\n\t\t\t\t(length 2.54)\n'
               f'\t\t\t\t(name "{nm}" (effects (font (size 1.27 1.27))))\n'
               f'\t\t\t\t(number "{pad}" (effects (font (size 1.27 1.27))))\n\t\t\t)\n')
sym.append('\t\t)\n\t\t(embedded_fonts no)\n\t)\n)\n')
open(os.path.join(LIB, 'RobotParts.kicad_sym'), 'w').write(''.join(sym))

# ---------------- footprint ----------------
def line(a, b, layer, w):
    return f'\t(fp_line (start {r(a[0])} {r(a[1])}) (end {r(b[0])} {r(b[1])}) (stroke (width {w}) (type solid)) (layer "{layer}") (uuid "{U()}"))\n'
def rect(x0, y0, x1, y1, layer, w):
    return f'\t(fp_rect (start {r(x0)} {r(y0)}) (end {r(x1)} {r(y1)}) (stroke (width {w}) (type solid)) (fill no) (layer "{layer}") (uuid "{U()}"))\n'
def txt(s, x, y, layer='F.SilkS', size=0.7, just=None):
    j = f' (justify {just})' if just else ''
    return (f'\t(fp_text user "{s}" (at {r(x)} {r(y)} 0) (layer "{layer}") (uuid "{U()}")\n'
            f'\t\t(effects (font (size {size} {size}) (thickness {r(size * 0.15)})){j})\n\t)\n')
hx, hy = Wd / 2, L / 2
usb_y0 = -hy - USB_OVER
fp = [f'(footprint "{FP}"\n\t(version 20241229)\n\t(generator "robot_generator")\n\t(generator_version "9.0")\n\t(layer "F.Cu")\n',
      '\t(descr "ESP32-C3 Super Mini (22.52 x 18 mm) on two 1x8 2.54 mm female headers, rows 15.24 mm apart. '
      'Component side up, USB-C toward -Y. Pin labels match the print on the bottom of the Super Mini. Can also be soldered directly.")\n',
      '\t(tags "ESP32-C3 SuperMini socket")\n',
      f'\t(property "Reference" "REF**" (at 0 {r(-hy - USB_OVER - 1.6)} 0) (layer "F.SilkS") (uuid "{U()}")\n\t\t(effects (font (size 1 1) (thickness 0.15)))\n\t)\n',
      f'\t(property "Value" "{NAME}" (at 0 {r(hy + 1.6)} 0) (layer "F.Fab") (uuid "{U()}")\n\t\t(effects (font (size 1 1) (thickness 0.15)))\n\t)\n',
      '\t(attr through_hole)\n']
# silkscreen: module outline (clear of pads), USB opening, pin-1 mark, pin labels between the rows
# (no silk across the USB end: that end is meant to sit at, or hang over, the board edge)
fp += [line((-hx, hy), (hx, hy), 'F.SilkS', 0.12),
       line((-hx, -hy + 1.5), (-hx, hy), 'F.SilkS', 0.12), line((hx, -hy + 1.5), (hx, hy), 'F.SilkS', 0.12),
       txt('USB-C this end', 0, -hy + 2.6, size=0.8), txt('ANT', 0, hy - 1.6, size=0.8),
       txt('Super Mini', 0, 1.0, size=0.8), txt('parts up', 0, 2.3, size=0.6)]
for pad, (nm, x, y) in PADS.items():
    lab = nm.replace('GPIO', '')
    fp.append(txt(lab, x - 1.55, y, size=0.7, just='right') if x > 0 else txt(lab, x + 1.55, y, size=0.7, just='left'))
fp.append(line((hx + 0.6, PADS['1'][2] - 0.8), (hx + 0.6, PADS['1'][2] + 0.8), 'F.SilkS', 0.2))  # pin-1 bar
# fab + courtyard
fp += [rect(-hx, -hy, hx, hy, 'F.Fab', 0.1), rect(-4.47, usb_y0, 4.47, usb_y0 + 7.35, 'F.Fab', 0.1),
       txt('${REFERENCE}', 0, -3.0, layer='F.Fab', size=1.0),
       rect(-hx - 0.25, usb_y0 - 0.25, hx + 0.25, hy + 0.25, 'F.CrtYd', 0.05)]
for pad, (nm, x, y) in PADS.items():
    shape = 'rect' if pad == '1' else 'circle'
    fp.append(f'\t(pad "{pad}" thru_hole {shape} (at {r(x)} {r(y)}) (size 1.7 1.7) (drill 1) (layers "*.Cu" "*.Mask")'
              f' (remove_unused_layers no) (pinfunction "{nm}") (pintype "passive") (uuid "{U()}"))\n')
# antenna end: keep copper pour (and tracks/vias) out from between the rows
ay0, ay1, ax = hy - 6.0, hy + 0.25, ROW / 2 - 1.6
fp.append(f'\t(zone (net 0) (net_name "") (layers "F.Cu" "B.Cu") (uuid "{U()}") (name "SuperMini antenna keepout") (hatch edge 0.5)\n'
          f'\t\t(connect_pads (clearance 0)) (min_thickness 0.25) (filled_areas_thickness no)\n'
          f'\t\t(keepout (tracks not_allowed) (vias not_allowed) (pads allowed) (copperpour not_allowed) (footprints allowed))\n'
          f'\t\t(placement (enabled no) (sheetname ""))\n\t\t(fill (thermal_gap 0.5) (thermal_bridge_width 0.5))\n'
          f'\t\t(polygon (pts (xy {r(-ax)} {r(ay0)}) (xy {r(ax)} {r(ay0)}) (xy {r(ax)} {r(ay1)}) (xy {r(-ax)} {r(ay1)})))\n\t)\n')
fp.append(f'\t(model "${{KIPRJMOD}}/lib/RobotParts.3dshapes/{FP}.wrl"\n\t\t(offset (xyz 0 0 0)) (scale (xyz 1 1 1)) (rotate (xyz 0 0 0))\n\t)\n)\n')
os.makedirs(os.path.join(LIB, 'RobotParts.pretty'), exist_ok=True)
open(os.path.join(LIB, 'RobotParts.pretty', FP + '.kicad_mod'), 'w').write(''.join(fp))

# ---------------- 3D model: boxes in footprint mm (y down), z up from our PCB top ----------------
z0 = HDR_H; z1 = z0 + PCB_T
BOXES = [  # (x0, x1, y0, y1, z0, z1, rgb, name)
    (-ROW / 2 - 1.27, -ROW / 2 + 1.27, -4 * PITCH, 4 * PITCH, 0, HDR_H, (0.08, 0.08, 0.08), 'header_L'),
    (ROW / 2 - 1.27, ROW / 2 + 1.27, -4 * PITCH, 4 * PITCH, 0, HDR_H, (0.08, 0.08, 0.08), 'header_R'),
    (-hx, hx, -hy, hy, z0, z1, (0.10, 0.12, 0.30), 'module_pcb'),
    (-4.47, 4.47, usb_y0, usb_y0 + 7.35, z1, z1 + 3.16, (0.78, 0.78, 0.80), 'usb_c'),
    (-2.5, 2.5, 0.0, 5.0, z1, z1 + 0.9, (0.12, 0.12, 0.12), 'esp32c3'),
    (-2.6, 2.6, hy - 2.8, hy - 1.2, z1, z1 + 1.2, (0.72, 0.68, 0.60), 'antenna'),
    (-7.2, -4.8, -hy + 0.8, -hy + 3.8, z1, z1 + 1.5, (0.90, 0.90, 0.90), 'btn_boot'),
    (4.8, 7.2, -hy + 0.8, -hy + 3.8, z1, z1 + 1.5, (0.90, 0.90, 0.90), 'btn_reset'),
    (-1.5, 1.5, -3.6, -2.0, z1, z1 + 1.1, (0.15, 0.15, 0.15), 'ldo'),
]
for pad, (nm, x, y) in PADS.items():   # pins above the module
    BOXES.append((x - 0.32, x + 0.32, y - 0.32, y + 0.32, z1, z1 + 0.8, (0.85, 0.75, 0.35), 'pin' + pad))
def wrl_box(b):
    x0, x1, y0, y1, za, zb, c, _ = b
    s = 1 / 2.54
    X = [x0 * s, x1 * s]; Y = [-y1 * s, -y0 * s]; Z = [za * s, zb * s]
    pts = [(X[i], Y[j], Z[k]) for k in (0, 1) for j in (0, 1) for i in (0, 1)]
    faces = [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)]
    return ('Shape { appearance Appearance { material Material { diffuseColor %.3f %.3f %.3f specularColor 0.2 0.2 0.2 shininess 0.3 } }\n'
            ' geometry IndexedFaceSet { coord Coordinate { point [ %s ] }\n coordIndex [ %s ] } }\n') % (
        c[0], c[1], c[2], ', '.join('%.4f %.4f %.4f' % p for p in pts), ', '.join('%d,%d,%d,%d,-1' % f for f in faces))
os.makedirs(os.path.join(LIB, 'RobotParts.3dshapes'), exist_ok=True)
open(os.path.join(LIB, 'RobotParts.3dshapes', FP + '.wrl'), 'w').write('#VRML V2.0 utf8\n' + ''.join(wrl_box(b) for b in BOXES))
if __name__ == '__main__':
    print('wrote symbol, footprint, wrl;', len(PADS), 'pads,', len(BOXES), 'boxes')
