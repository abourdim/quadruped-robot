#!/bin/bash
# render.sh <board.kicad_pcb> <out.png> [layers] [dpi]: flat 2D render of a board, for checking placement.
L=${3:-F.Cu,B.Cu,F.Silkscreen,F.Courtyard,Edge.Cuts,F.Fab}
T=$(mktemp -d)
kicad-cli pcb export pdf --mode-single -l $L -o $T/r.pdf "$1" >/dev/null 2>&1
pdftoppm -r ${4:-300} -png -singlefile $T/r.pdf $T/rr
convert $T/rr.png -trim +repage "$2"
rm -rf $T
