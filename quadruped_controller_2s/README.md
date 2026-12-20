# quadruped_controller_2s: simple 2-cell version, for hand soldering

A simpler version of the quadruped controller. It runs from **two 18650 cells in series** and makes 5 V with an **LM2596**. It has **no charger and no protection IC**: you charge the cells outside the robot. Every part can be soldered by hand.

The 1-cell board ([quadruped_controller](../quadruped_controller/)) is unchanged: pick one or the other.

![top](fab/quadruped_controller_2s_3d_top.png)

| | 1-cell board | This board |
|---|---|---|
| Battery | one 18650, charged over USB-C | **two 18650 in series** (6.0–8.4 V), charged outside |
| 5 V for the servos | IP5306 boost, 2.1 A | **LM2596S-5.0 buck, up to 3 A** |
| 3.3 V | AP2112K from the cell | AP2112K from the 5 V |
| Cell protection | DW01A + 8205A | **none** |
| On/off | SW1 turns the 3.3 V off | SW1 turns the LM2596 off (its ON/OFF pin) |
| Battery sense | VBAT / 2 | **VBAT / 3** (2.8 V at 8.4 V) |
| Assembly | JLCPCB | **hand-soldered** (0805 hand-solder pads, SOT-23, SMA, TO-263) |
| Size | 80 × 91 mm | **80 × 113 mm** |

## Circuit

- **Cells:** BT1 (top cell, + at the left) and BT2 (bottom cell, turned round) are joined at the right-hand end. + and − of the pack both end up on the left. The silkscreen marks + and − on each holder.
- **LM2596S-5.0 (U2):** the datasheet's fixed 5 V circuit. 33 µH inductor (L1), SK34A Schottky (D1), 220 µF 16 V + 10 µF at the input, two 470 µF 10 V on the 5 V rail. It holds 5 V down to about 6.5 V on the pack (3.25 V per cell).
- **On/off:** R2 pulls the LM2596's ON/OFF pin up to the battery, which keeps it off. SW1 in its ON position pulls the pin to GND. The switch carries no power.
- **5 V rail:** straight to the 8 servo headers, and to the AP2112K that makes 3.3 V for the ESP32 and the PCA9685. There is no servo rail switch: the firmware holds the PCA9685 outputs off (its OE pin) until the servos are needed, as on the 1-cell board.
- **ESP32-C3 Super Mini:** same socket and pins as on the 1-cell board, powered on its 3V3 pin. IO0, IO6 and IO10 (boost sense, servo switch and IP5306 KEY on the 1-cell board) are not connected.

## Order and build

1. **Bare PCB:** upload `fab/quadruped_controller_2s_gerbers.zip` to JLCPCB or similar (2 layers, 1.6 mm). No assembly.
2. **Parts:** `fab/quadruped_controller_2s_bom.csv` lists every part with an LCSC number. The resistors, small capacitors, the SK34A, the 470 µF capacitors, the green LED, the AP2112K and the switch are parts already in the workshop stock (checked against `00_inventory` on 2026-12-19). To buy:

   | Part | LCSC |
   |---|---|
   | LM2596S-5.0, TO-263-5 (U2) | C347421 |
   | 33 µH 3 A inductor, Bourns SRR1260-330M (L1) | C840528 |
   | 220 µF 16 V electrolytic, 6.3 × 7.7 mm (C3) | C3342 |
   | 18650 holder (BT1, BT2) | ×2, any one type: C5290175 (MYOUNG A1AJ006), C49215505 (MYOUNG A1BJ033) or C5339083 (MPD BH-18650-PC). The footprint takes all three. |
   | PCA9685PW (U3) | C2678753 |

   Plus the headers (servo 1 × 3, Super Mini 2 × 1 × 8 female) and the Super Mini itself, as for the 1-cell board.
3. **Solder order:** the PCA9685 first (drag-solder the 0.65 mm pins, then check for bridges with a magnifier), then the small parts, D1, the capacitors (the + pad is marked), L1, U2 (tack the pins, then heat the big tab with a hot iron or hot air), the switch, the headers and the Super Mini socket, and the two holders last.
4. **Before the first cells go in:** check each holder's polarity: pad 1 (marked +) is +, and an A1AJ006's spring end goes at the − mark; and check with a meter which slider position of SW1 connects the middle pin to the right-hand pin: that is ON.
5. **Firmware:** flash `firmware/quadruped` with `BOARD_2S` set to 1 (see `firmware/README.md`).

## Things to know

- **No protection:** nothing stops the cells from running flat except the firmware, which cuts the servos below 6.8 V (3.4 V per cell). The LM2596 and the Super Mini keep drawing current until SW1 is off, so **switch off as soon as the low-battery warning shows** and recharge. Use two cells of the same type and charge level.
- **Frame:** the board keeps the 1-cell board's four mounting holes, so it fits the same frame. Only those four hold it: the board also has a hole under the middle of BT1, but none of the three holders has a hole there for a screw, so leave out the frame's fifth standoff. The second holder adds a strip at the rear. In CAD it clears the legs over the full sweep. The frame CAD and the 3D viewer still show the 1-cell board.
- **Weight:** the second cell (about 47 g) sits at the rear, on top of the board, so the centre of mass moves further back than on the 1-cell board.

## Checks

ERC 0 errors and 0 warnings. DRC 0 errors and 0 unconnected pads, and the board matches the schematic; the only warnings are silkscreen ones. Every main power path is solid copper fill or a track at least 2 mm wide. Not built or tested on hardware.

## Regenerating

The parts were renumbered by hand in KiCad on 2026-12-20. The generator (`generator/quad2s`) still has the old numbers, so running it again brings them back. After an edit in KiCad, run only the last command below, which rebuilds the order files.

From `generator/` (variant `quad2s`), the same steps as the 1-cell board, then:

```bash
generator/export_hand.sh quadruped_controller_2s quadruped_controller_2s
```
