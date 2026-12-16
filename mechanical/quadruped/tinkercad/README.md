# Quadruped assembly for Tinkercad (PCB femurs)

The quadruped in its standing pose, with the [PCB femurs](../../../quad_femur_pcb/README.md) and the controller board. Tinkercad can't import STEP files, so everything here is STL, in millimetres.

![preview](preview.png)

| File | Contents |
|---|---|
| `quadruped_1_frame.stl` | plates, hip brackets, board standoffs |
| `quadruped_2_servos.stl` | 8 × SG90 and their horns |
| `quadruped_3_femurs_pcb.stl` | 4 × PCB femur (glued A + B pair) |
| `quadruped_4_tibias.stl` | 4 × tibia |
| `quadruped_5_battery.stl` | 1S LiPo, 50 × 34 × 10 mm |
| `quadruped_6_controller_board.stl` | quadruped_controller with its parts and the ESP32-C3 Super Mini |
| `quadruped_all_in_one.stl` | all of the above as one shape |
| `femur_pcb_layer_A_horn_side.stl`, `femur_pcb_layer_B_servo_side.stl` | the two femur layers lying flat, for editing |

## Ready-made design

The assembled, coloured version is saved in the Tinkercad account as **"Quadruped robot - PCB femurs (assembly)"**: https://www.tinkercad.com/things/l2FXTAdaJno. It's private, so only that account can open it until it's shared from Tinkercad. The six groups are bundled as one multicolour group: servos blue, femurs and controller board green, frame light grey, tibias orange.

## Importing

**Groups you can colour and hide separately:**
1. Import the six `quadruped_1…6` files one after another: **Import**, choose the file, units **mm**.
2. Tinkercad drops every imported file in the middle of the workplane. Each of these files has the same overall size, so they should land in the same place and fit together.
   - That size comes from two tiny 0.5 mm cubes, one at each corner of the robot's bounding box. You'll see them as specks. They're part of each mesh, so leave them or hide them under a shape.
   - Don't move a group before all of them are in. If one ends up offset, align them with the **Align** tool on those corner cubes.
3. Give each group its own colour, then press **Ctrl+B** for a Bundle group, which keeps the colours. A normal group (Ctrl+G) makes a union and turns everything one colour.

**One piece:** import `quadruped_all_in_one.stl` instead. It's a single solid, with no corner cubes.

All files are under 3.5 MB, well within Tinkercad's 25 MB import limit.

## Editing the femur and going back to KiCad

Import a `femur_pcb_layer_…stl`, edit it, then **Export → .SVG**. Tinkercad's SVG is the shape's outline seen from above. In KiCad, open `quad_femur_pcb/quad_femur_pcb.kicad_pcb` and use **File → Import → Graphics** onto the **Edge.Cuts** layer. Keep the horn cut-out and the 2.2 mm bolt holes where they are, or the parts won't fit.

## Regenerating

The files come from the same CAD as everything else. After changing `mechanical/src/cadlib.py` or `robots.py`, run:
```bash
cd mechanical/src && freecad.cmd tinkercad.py
```

This rewrites the quadruped and hexapod files.
