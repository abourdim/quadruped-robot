# Quadruped femur as a PCB

This is an optional replacement for the quadruped's 3D-printed femur. The femur is made from two plain FR4 boards, 1.6 mm each, with no copper. You glue them together into one 3.2 mm part.

| Layer | What it does |
|---|---|
| A, horn side | The servo horn's shape is cut right through it. A is 1.6 mm thick, the same as the horn, so it acts as the horn pocket. |
| B, servo side | Covers the horn and has a hole for the horn's centre screw. The knee servo's tabs sit on B. |

Both layers have the knee-servo cut-out, with relief holes in the corners for the router bit, and 2.2 mm holes for M2 bolts. One board is one A plus one B, joined by two break-off tabs.

![top](fab/quad_femur_pcb_top.png)

## Why it works

The hip shaft is horizontal, so the robot's weight bends the femur in its own plane. In that direction, 3.2 mm of FR4 (about 20 GPa) is roughly 3× stiffer than the 6 mm PLA part. FR4 is also much stronger. The weak direction is sideways, where the PCB femur is about as stiff as the printed one, but only if A and B are glued over their whole face.

## Before ordering

The horn cut-out can't be adjusted after the boards are made:
1. Print `mechanical/fit_test/` and check that your horn fits the pocket.
2. If you changed `HORN_*` or `SG90_*` in `mechanical/src/cadlib.py`, regenerate the board:
   ```bash
   cd mechanical/src && freecad.cmd femur_pcb.py
   ```
   ```bash
   cd ../.. && python3 generator/femur_board.py
   ```
   The second command rebuilds the board, the Gerbers, the zip and the renders.

## Order

- Upload `fab/quad_femur_pcb_gerbers.zip`. The board is 76.6 × 41.2 mm, 2 layers, **1.6 mm**, no assembly.
- Order **5 boards**: 4 femurs plus a spare. Any solder-mask colour works.
- The fab may ask about the missing copper. That's expected: it's a mechanical part.

## Assembly (per leg)

1. Snap A and B apart at the mouse bites, then sand the stubs flat.
2. Glue A's back onto B's back with epoxy or thin CA, over the whole face:
   - A's "HORN SIDE" text faces out;
   - B's "SERVO SIDE" text faces out;
   - "HIP" ends together.
   
   Clamp it with two M2 bolts through the servo holes while the glue sets.
3. Knee servo: push it through the cut-out from B's side and fix it with **2 × M2 × 10 bolts and nuts**. FR4 does not hold self-tapping screws.
4. Hip horn: it drops into A's cut-out. Drill 1.5 mm through two of the horn's holes and through both layers. Fasten with M1.7–M2 screws and nuts, or the servo-bag screws with nuts.

## Fit

With PCB femurs the knee servo sits 2.8 mm closer to the body. The robot CAD has this variant, `Quad('pcb')` in `mechanical/src/robots.py`. `femur_pcb.py` ran the same leg-motion sweep as the main build (hip ±45°, knee ±110°) and the standing pose: no part clashes. The firmware needs no change, because the leg lengths are the same.

`femur_pcb_pair.step` is the glued pair in the femur's frame, for checking in CAD.

The whole quadruped with PCB femurs, as STL files for Tinkercad, is in [mechanical/quadruped/tinkercad/](../mechanical/quadruped/tinkercad/README.md).
