# Quadruped: mechanical build guide

A four-legged frame for 8 SG90 micro servos (hip + knee per leg), carrying the `quadruped_controller` board (ESP32-C3 Super Mini + PCA9685, IP5306 charger and 5 V boost) and one 18650 cell.

Every part can be 3D printed. The two body plates can instead be laser-cut from 3 mm acrylic or plywood.

## Folder layout

```
mechanical/
  fit_test/        fit_test.stl - print this first
  quadruped/       stl/ (print-ready, already oriented), step/, dxf/ (plates), quadruped_assembly.step, tinkercad/
  src/             FreeCAD scripts: cadlib.py (SG90 + horn sizes), robots.py (the frame), build.sh
  build_report.json  clearance and geometry results of the last build
```

The assembly STEP file includes the servos, battery and the real KiCad board at their mounting positions, so you can open it in FreeCAD/Fusion and check everything together.

## The ESP32-C3 Super Mini

The board takes a plug-in ESP32-C3 Super Mini (22.5 × 18 mm, USB-C) instead of a soldered module.

- **Sockets:** solder two 1 × 8 female headers (2.54 mm, 8.5 mm tall) into the board at U5. Solder the male pin strips that come with the Super Mini to the Super Mini itself. You can also solder it straight onto the board.
- **Orientation:** plug it in with its parts facing up and its USB-C at the board edge. Before the first power-up, check that the pin printed **5V** on the underside of your Super Mini lands on the **5V** label printed on the board. The board labels match the print on the Super Mini's underside. Some pinout drawings online are mirrored, so trust the print on your own board: plugged in reversed, the 3.3 V and 5 V supplies land on GPIO pins.
- **Height:** the Super Mini stands about 13 mm above the board, and its USB-C plug needs the board edge clear.
- **Programming:** always through the Super Mini's own USB-C. Its blue LED (GPIO8), BOOT (GPIO9) and RESET buttons replace the ones on the old board.
- **Power:** the board's 3.3 V regulator feeds the Super Mini's 3V3 pin, and its 5V pin is not connected. The board's own 6-pin USB-C is for charging only; programming goes through the Super Mini.
- **Battery:** the 18650 holder (BT1) sits on the board's rear strip. J1 and J12 are for an outside cell or pack instead. Use one source at a time.
- **Top edge:** all the plugs and the switch are on the same edge as the Super Mini's USB-C. From left to right: SW1 on/off switch, J12 battery terminal, J1 battery JST, Super Mini USB-C, J2 charging USB-C.
- **On/off switch (SW1):** ON turns on the 3.3 V regulator, and the firmware then switches the servo rail. OFF turns off the logic and the servo rail; the IP5306 stays on the cell, so USB-C still charges it with the robot off. The four green LEDs along the bottom edge show the charge level. Before first use, check with a meter which slider position connects the middle pin to the right-hand pin (that is ON); the silkscreen assumes the right-hand position.

Firmware with Wi-Fi control and a calibration page is in [firmware/](../firmware/README.md). Board ordering and the full shopping list are in [ORDERING.md](../ORDERING.md).

**Pin map for firmware:**

| GPIO | Use |
|---|---|
| 0 | IP5306 5 V sense (VBOOST × 68/168) |
| 1 | battery sense (VBAT / 2) |
| 2 | AUX header (10 k pull-up) |
| 3 | AUX header |
| 4 | I2C SDA (PCA9685) |
| 5 | I2C SCL (PCA9685) |
| 6 | servo power enable |
| 7 | PCA9685 OE (low = outputs on) |
| 8 | Super Mini LED |
| 9 | BOOT button |
| 10 | IP5306 KEY (high = press, through Q5) |
| 20 | AUX header |
| 21 | AUX header |

## 1. Print and measure the fit test first

SG90 clones vary by a few tenths of a millimetre, and horn shapes vary a lot. `fit_test.stl` is two small pieces:

- a 3 mm plate with the servo cut-out and the two tab pilot holes: the servo should slide in with no force, tabs flat on the plate;
- a pad with the horn pocket: your single-arm horn should drop in flat and not rotate.

If either is off, edit the values at the top of `src/cadlib.py` (`SG90_L`, `SG90_W`, `SG90_BASE`, `SG90_HOLE_PITCH`, `HORN_R1`, `HORN_R2`, `HORN_LEN`, `HORN_T`, `FIT`, `POCKET_FIT`) and rebuild:

```bash
./src/build.sh
```

The build re-runs the clearance check and rewrites every STL, STEP, DXF and the viewer data. Add `--sweep` to also run the extended range-of-motion sweep.

## 2. Printing

- PLA or PETG, 0.2 mm layers, 4 perimeters, 30–40 % infill. Legs and brackets benefit from PETG.
- The STLs are already oriented flat with no supports needed.
- Horn screws: the pockets key the horn but have no screw holes, because hole positions differ between horn brands. Put the horn in its pocket, drill 1.5 mm through two of the horn's own holes into the part, and fasten with the small screws from the servo bag. The centre hole lets you reach the horn screw.

## 3. Laser-cut plates (optional)

`dxf/*_3mm.dxf`: units are mm, all lines are cut lines. In the laser version, the servo-tab holes are 2.2 mm for M2 bolts and nuts. The printed version has 1.7 mm self-tapping pilots, because self-tapping screws crack acrylic.

## 4. Assembly

**Parts:** bottom plate, top plate, 4 × hip bracket, 4 × femur, 4 × tibia. The femurs can also be made as PCBs instead of printed: see [quad_femur_pcb/](../quad_femur_pcb/README.md).

**Hardware:**
- 8 × SG90.
- 8 × M3 × 30 bolt with nyloc nut (each bolt goes through both plates and a bracket).
- 4 × M3 × 10 standoffs and 8 × M3 × 6 screws for the board.
- ESP32-C3 Super Mini and 2 × 1 × 8 female headers (8.5 mm).
- Servo screws from the servo bags.
- One 18650 cell for the board's holder (see [ORDERING.md](../ORDERING.md)).

**Assembly**
1. Screw a hip servo into each bracket from the outside. The tabs sit on the outer face and the shaft points outward, toward the front for front legs and the rear for rear legs.
2. Sandwich the four brackets between the plates with the M3 × 30 bolts. The bracket walls sit flush with the plate edges.
3. Solder one 18650 holder (BT1: MYOUNG A1AJ006 or A1BJ033, or MPD BH-18650-PC) onto the board's rear strip, its + end at the + mark (the A1AJ006's spring end at the − mark), and trim its pins flush underneath.
4. Fit the knee servo through the femur's cut-out from the outside and screw it on. Its shaft points outward, the same side as the tab face.
5. Centre all servos (1500 µs) before fitting any horn. Then fit the horns so that, with the servo centred, the leg is in its standing pose:
   - femur tilted about 52° back from vertical (knee pointing backward);
   - tibia about 92° from the femur line, with the foot under the hip.

   A straight-leg zero is not usable: the stand needs 92° at the knee, which is past the SG90's ±90°. Fine-tune the last few degrees in software.
6. Board on four M3 × 10 standoffs on the top plate, with the Super Mini's USB-C facing forward and the holder at the rear. None of the three holders has a centre hole, so leave out the fifth standoff under the holder's centre hole: the four corner standoffs carry the board. The board overhangs the top plate by 3 mm on the right. Feed the servo leads up through the slots, then put the cell in.

**Servo channels** (PCA9685 outputs, as labelled on the board):

| Channel | Joint | Channel | Joint |
|---|---|---|---|
| S1 | front-left hip | S5 | front-right hip |
| S2 | front-left knee | S6 | front-right knee |
| S3 | rear-left hip | S7 | rear-right hip |
| S4 | rear-left knee | S8 | rear-right knee |

**Geometry** (from the build):
- Femur 45 mm, tibia 55 mm.
- Standing height 70 mm below the hip axis gives 57 mm of ground clearance.
- Feet at ±51 mm in X and ±75 mm in Y.
- A trot with ±23 mm stride and 18 mm lift needs only about ±25° around the standing angles.

## 5. What was checked, and what was not

- **Checked by the build script:**
  - every part is a valid closed solid;
  - no part overlaps another anywhere in the swept range: hip ±90° and knee ±135°;
  - plate holes keep at least 4.9 mm of material between them;
  - the PCB mounting holes match the top plate.
- **Not checked:**
  - real SG90 dimensions: the model uses typical published values, so print the fit test;
  - horn screw positions;
  - actual walking.

  Torque is only estimated. Expect about 0.6 kg·cm at the knee when standing on two legs, against about 1.8 kg·cm for an SG90. The rough all-up mass is 210–230 g.
- **Power:** the IP5306's 5 V boost feeds the servos (about 5.1 V, up to 2.1 A), inside the SG90's 4.8–6 V range.
