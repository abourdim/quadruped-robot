#!/bin/bash
# Rebuild all CAD outputs (STL, STEP, DXF, assemblies, viewer data) with FreeCAD.
# Edit SG90_* / HORN_* in cadlib.py after measuring your servos with fit_test.stl.
cd "$(dirname "$0")"
FC=$(command -v freecad.cmd || command -v freecadcmd || command -v FreeCADCmd)
"$FC" make_robots.py && python3 pack_meshes.py
[ "$1" = "--sweep" ] && "$FC" clearance_sweep.py
