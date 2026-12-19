#!/bin/bash
# export_hand.sh <project_dir> <name>: order files for a hand-soldered board. Same as export.sh (gerbers, drill,
# schematic PDF, STEP, renders), but instead of JLCPCB assembly files it writes one parts list with the LCSC
# number of every part, for buying them.
set -e
D=$1; N=$2
bash "$(dirname "$0")/export.sh" $D $N >/dev/null
O=$D/fab
rm -f $O/${N}_cpl.csv $O/${N}_jlc_bom.csv $O/${N}_jlc_cpl.csv $O/${N}_hand_solder.csv
kicad-cli sch export bom --fields 'Reference,Value,Footprint,LCSC,${QUANTITY}' \
  --labels 'Designator,Value,Footprint,LCSC,Qty' --group-by Value,Footprint,LCSC --exclude-dnp \
  -o $O/${N}_bom.csv $D/$N.kicad_sch >/dev/null
ls -la $O
