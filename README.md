# Quadruped robot

A small four-legged walking robot: 8 SG90 servos (hip + knee per leg), one 18650 cell charged over USB-C, and an ESP32-C3 Super Mini driving the servos through a PCA9685. You control it over Wi-Fi from a phone.

![assembly](mechanical/quadruped/tinkercad/preview.png)

Everything to build it is here: the controller board ready to order, the frame as print-ready STLs, the firmware, and the scripts that generate all of it.

## Workshop kit

Running a one-day build workshop (ages 12 and up)? The workshop kit has teasers, a kids' mission book, a facilitator guide and 9:16 videos, in French, English and Arabic:
**[abourdim.github.io/workshop-diy-kits/quadruped-robot](https://abourdim.github.io/workshop-diy-kits/quadruped-robot/)** (sources: [workshop-diy-kits](https://github.com/abourdim/workshop-diy-kits/tree/main/quadruped-robot)).

## What's in the repo

| Folder | Contents |
|---|---|
| [quadruped_controller/](quadruped_controller/) | KiCad 9 controller board: ESP32-C3 Super Mini socket, PCA9685, IP5306 charger and 5 V boost. Order files in `fab/`. |
| [quadruped_controller_2s/](quadruped_controller_2s/README.md) | Simpler hand-soldered version: two 18650 cells in series, LM2596 5 V, no charger. |
| [quadruped_controller_2s_neo/](quadruped_controller_2s_neo/README.md) | The smallest 2-cell version (81 × 75.5 mm), all parts on the top side, with 16 NeoPixels (centred ring + one per servo), TPS565208 5 V, JST and screw-terminal battery inputs. Needs its own mounting holes in the frame. |
| [quad_femur_pcb/](quad_femur_pcb/README.md) | Optional: the four femurs as FR4 parts instead of printed. |
| [mechanical/](mechanical/BUILD.md) | Frame: STL, STEP and DXF files, the assembly STEP, Tinkercad files, and the FreeCAD scripts that make them. |
| [firmware/](firmware/README.md) | Arduino sketch: trot gait, Wi-Fi control page, servo calibration. |
| [robot_3d/](robot_3d/index.html) | 3D viewer of the robot walking. Open `index.html` in a browser; it works offline. |
| [generator/](generator/) | Python scripts that generate the schematic and board, and export the order files. |
| [ORDERING.md](ORDERING.md) | What to order: PCB, assembly, parts you solder, shopping list. |

## Build it

1. **Order the board:** follow [ORDERING.md](ORDERING.md). JLCPCB can assemble the surface-mount parts.
2. **Print the fit test, then the frame:** follow [mechanical/BUILD.md](mechanical/BUILD.md). It also covers the hardware and the assembly.
3. **Flash and calibrate:** follow [firmware/README.md](firmware/README.md).

## Regenerating

You only need these if you change the design.

| Tool | Used for |
|---|---|
| KiCad 9 (`kicad-cli` and its Python module) | board generation, checks, Gerbers |
| Freerouting 2.6 | rerouting the board |
| FreeCAD 1.x (`freecad.cmd`) | the frame |
| Arduino-ESP32 core 3.1.3 | the firmware |

- **Frame** (all STL, STEP, DXF files and the viewer data):
  ```bash
  mechanical/src/build.sh
  ```
- **Board order files:**
  ```bash
  generator/export.sh quadruped_controller quadruped_controller
  ```
- **PCB femurs:** see [quad_femur_pcb/README.md](quad_femur_pcb/README.md).

## Status

The board passes KiCad's electrical and design-rule checks, the frame has no part collisions over the full joint range in CAD, and the firmware compiles. None of it has been built or run on real hardware yet.
