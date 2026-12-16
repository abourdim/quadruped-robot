#!/bin/bash
# export.sh <project_dir> <name>
set -e
D=$1; N=$2; P=$D/$N.kicad_pcb; S=$D/$N.kicad_sch; O=$D/fab
rm -rf $O; mkdir -p $O/gerbers
kicad-cli pcb export gerbers --no-protel-ext -l F.Cu,B.Cu,F.Paste,B.Paste,F.Silkscreen,B.Silkscreen,F.Mask,B.Mask,Edge.Cuts -o $O/gerbers/ $P >/dev/null
kicad-cli pcb export drill --format excellon --excellon-separate-th --generate-map --map-format gerberx2 -o $O/gerbers/ $P >/dev/null
(cd $O/gerbers && zip -q ../${N}_gerbers.zip *)
kicad-cli pcb export pos --format csv --units mm --side front --smd-only -o $O/${N}_cpl.csv $P >/dev/null
kicad-cli sch export bom --fields 'Reference,Value,Footprint,${QUANTITY}' --labels 'Designator,Value,Footprint,Qty' --group-by Value,Footprint --exclude-dnp -o $O/${N}_bom.csv $S >/dev/null
kicad-cli sch export pdf -o $O/${N}_schematic.pdf $S >/dev/null
kicad-cli pcb export step --subst-models -f -o $O/${N}.step $P >/dev/null 2>&1 || true
for side in top bottom; do
  kicad-cli pcb render --side $side --quality high --width 1600 --height 1300 --background opaque -o $O/${N}_3d_$side.png $P >/dev/null 2>&1 || true
done
python3 "$(dirname "$0")/jlc.py" $D $N
ls -la $O
