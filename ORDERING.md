# Ordering: board, parts and shopping list

The controller board (rev B, ESP32-C3 Super Mini) is routed and passes KiCad's electrical and design-rule checks with no errors. Its order files are in `quadruped_controller/fab/`:

| File | What it is for |
|---|---|
| `quadruped_controller_gerbers.zip` | the bare PCB (copper, mask, silkscreen, outline, drill) |
| `quadruped_controller_jlc_bom.csv` | JLCPCB assembly BOM, with an LCSC part number on every line |
| `quadruped_controller_jlc_cpl.csv` | JLCPCB pick-and-place positions for those parts |
| `quadruped_controller_hand_solder.csv` | through-hole parts you solder yourself |
| `quadruped_controller_bom.csv`, `_schematic.pdf`, `.step`, `_3d_top.png` | full BOM, schematic, 3D model, preview |

The LCSC numbers were checked on jlcpcb.com/parts on **2026-12-15**, and the battery-input parts (Q1, Q2, Q3, U6, R16, R33, J2) on **2026-12-18** (stock changes daily). They are also stored in each schematic symbol's `LCSC` field, and `generator/lcsc.py` holds the table.

## 1. PCB order (JLCPCB or similar)

- Upload `quadruped_controller_gerbers.zip`. 2 layers, 1.6 mm, HASL or ENIG, any colour, 1 oz copper.
- Assembly: top side only. Upload `quadruped_controller_jlc_bom.csv` and `quadruped_controller_jlc_cpl.csv`.
- In JLCPCB's placement preview, check the rotation of the polarised and multi-pin parts before you confirm: electrolytic capacitors, diodes, LEDs, SOT-23 and QFN chips, the USB-C socket. Rotation offsets between KiCad and JLCPCB are common and they fix them on request.

Extended parts (JLCPCB charges a small loading fee for each), 13 in all:
- 470 µF capacitor
- green LED
- USB-C socket (6-pin, charging only)
- DW01A battery protection and 8205A dual MOSFET
- 1.5 µH inductor
- DMP2022LSS MOSFET
- BQ24075 charger
- TPS61089 boost
- AP2112K regulator
- PCA9685
- 910 Ω and 301 kΩ resistors

The 1.1 kΩ and 360 kΩ resistors are "preferred" extended parts, with no fee in Economic assembly. The AO3401A switch MOSFET and the 100 Ω resistor are basic parts.

### Stock notes (2026-12-15)

| Part | Note |
|---|---|
| Bourns SRP7028A-1R5M (L1, C5355649) | Only about 34 in stock: enough for a few boards. If it runs out, Sunltech SLO0630H1R5MTT (C207837, 18 A / 9.5 A) is the suggested replacement, but its size is 7.1 × 6.6 mm: compare its pads with the SRP7028A footprint first. |
| AP2112K-3.3 (C23380830) | The genuine Diodes part is out of stock at JLCPCB; the BOM uses the TECH PUBLIC drop-in clone. |
| DMP2022LSS-13 (Q1, C154919) | Reverse-battery P-MOSFET, chosen because it is specified at low gate drive: 16 mΩ at −4.5 V, 22 mΩ at −2.5 V, threshold −0.6 to −1.1 V. Its gate only ever sees the cell voltage. The previous AO4407A is specified only down to −6 V and can stay half-on from a 1S cell. About 7000 in stock (2026-12-18). Any replacement needs R<sub>DS(on)</sub> specified at −2.5 V and the S-S-S-G / D-D-D-D SO-8 pinout. |
| 360 kΩ (R16, C23146) | Sets the boost's peak switch current to about 2.9 A, so the cell supplies at most about 2.2 A: under the DW01A's ~3 A trip and close to the JST PH's 2 A rating. The servo rail gets about 1.4 A at 5.2 V before its voltage sags, so expect less torque on fast moves than with a big LiPo. |
| DW01A (U6, C351410) + 8205A (Q2, C5148694) | Cell protection in the minus lead, as on the pwr_18650_ip5306 board: cuts off above 4.30 V, below 2.5 V (back on at 2.9 V), above about 3 A and on a short. |
| AO3401A (Q3, C15127) | On/off switch for the servo boost, driven by SW1. |
| HRO TYPE-C-31-M-17 (J2, C283540) | 6-pin power-only USB-C for charging (VBUS, GND, CC1, CC2), same part as the pwr_18650_ip5306 board. Programming stays on the Super Mini's own USB-C. |
| 470 µF electrolytic | Rubycon 16TZV470M8X10.5 (C88736, 16 V). |

### Optional: PCB femurs

[quad_femur_pcb/](quad_femur_pcb/README.md) replaces the four printed femurs with glued FR4 pairs. Order 5 boards, 1.6 mm, no assembly. You also need 8 × M2 × 10 bolts and nuts for the knee servos.

## 2. Parts you solder yourself

| Part | Qty | Source |
|---|---|---|
| ESP32-C3 Super Mini | 1 | any seller, comes with male pin strips |
| 1 × 8 female header, 2.54 mm, 8.5 mm tall (Super Mini socket) | 2 | LCSC C27438 |
| 1 × 3 male header, 2.54 mm (servo plugs) | 8 | LCSC C32713269 or C49257 |
| 1 × 8 male header (AUX) | 1 | LCSC C32713274 |
| JST PH 2-pin socket, right angle, S2B-PH-K (J1, battery) | 1 | same part as on the pwr_18650_ip5306 board |
| 2-pin screw terminal, 2.54 mm, Phoenix MPT 0,5/2-2,54 (J12, battery, alternative to J1) | 1 | same part as on the pwr_18650_ip5306 board |
| SK12D07VG4 slide switch (SW1, on/off) | 1 | same part as on the pwr_18650_ip5306 board |

## 3. Everything else

| Item | Qty |
|---|---|
| SG90 servo (with horns and screws) | 8 |
| 18650 Li-ion cell + single-cell holder with leads | 1 cell, rated for at least 5 A continuous. Holder max 77 × 21 × 19.5 mm (it sits between the plates). Wire the holder to a JST PH plug for J1, or into the J12 terminal: **pin 1 / + is the right-hand pin** of both, marked on the board. Use only one of the two connectors. |
| Battery charger | none: the board charges over USB-C |
| M3 × 30 bolts + nyloc nuts (hip brackets) | 8 + 8 |
| M3 × 10 standoffs + M3 × 6 screws (board) | 4 + 8 |
| Velcro strap, 10 mm | 1 |
| PLA or PETG filament (or 3 mm acrylic/plywood for the two plates) | under 150 g |
| USB-C cable (programming and charging) | 1 |

Printed parts, plate DXFs and the assembly steps are in [mechanical/BUILD.md](mechanical/BUILD.md); firmware and calibration are in [firmware/README.md](firmware/README.md).

## Regenerating the order files

Everything comes from the scripts in `generator/`. After changing a design file, rebuild the schematic and netlist, the board (rerouting it if needed), then run:

```bash
generator/export.sh quadruped_controller quadruped_controller
```
