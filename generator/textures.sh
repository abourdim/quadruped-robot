#!/bin/bash
# Board textures for robot_3d/: top render cropped exactly to the board outline, Super Mini model hidden
# (the viewer draws it in 3D). Usage: generator/textures.sh   (from anywhere)
cd "$(dirname "$0")/.."
T=$(mktemp -d)
for pr in quadruped_controller:quad; do
  n=${pr%%:*}; k=${pr##*:}
  python3 - "$n/$n.kicad_pcb" "$T/$k" <<'PY' 2>&1 | grep -v Warn
import pcbnew, sys
src, out = sys.argv[1], sys.argv[2]
for mode in ('full', 'bare'):
    b = pcbnew.LoadBoard(src)
    for f in b.GetFootprints():
        if mode == 'bare' or f.GetFPID().GetLibItemName() == 'ESP32-C3_SuperMini_Socket': f.Models().clear()
    pcbnew.SaveBoard(f'{out}_{mode}.kicad_pcb', b)
PY
  # same camera for both: the bare board gives the exact outline crop
  kicad-cli pcb render --side top --quality high --width 2400 --height 2400 --background transparent -o $T/${k}_full.png $T/${k}_full.kicad_pcb >/dev/null 2>&1
  kicad-cli pcb render --side top --quality basic --width 2400 --height 2400 --background transparent -o $T/${k}_bare.png $T/${k}_bare.kicad_pcb >/dev/null 2>&1
  G=$(convert $T/${k}_bare.png -format '%@' info:)
  convert $T/${k}_full.png -crop $G +repage -background '#2f4a36' -flatten -resize 1024x -quality 86 robot_3d/${k}_board.jpg
  identify robot_3d/${k}_board.jpg
done
rm -rf $T
