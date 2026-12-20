# quadruped_controller_2s_neo: 2-cell version with NeoPixels, for hand soldering

The 2-cell quadruped controller with **16 NeoPixels**: a centred ring (1 in the middle, 7 around it) and **one beside each servo connector**. It also has battery connectors on the top edge and a stronger 5 V supply. Like the other 2-cell board it has **no charger and no cell protection IC**: you charge the cells outside the robot.

The other boards ([quadruped_controller](../quadruped_controller/), [quadruped_controller_2s](../quadruped_controller_2s/)) are unchanged: pick one.

![top](fab/quadruped_controller_2s_neo_3d_top.png)

| | quadruped_controller_2s | This board |
|---|---|---|
| NeoPixels | none | **16**: ring of 8 + one per servo |
| Battery input | 2 holders on the board | 2 holders, **JST PH or screw terminal** |
| Reversed battery | no protection | **blocked by Q1** (AO3401A) |
| 5 V | LM2596S-5.0, up to 3 A | **TPS565208, up to 5 A** (small inductor) |
| On/off | SW1 → LM2596 ON/OFF | SW1 → TPS565208 EN |
| Size and mounting holes | 80 × 113 mm | the same |

## Circuit

- **Battery:** BT1 and BT2 in series, the JST PH (J10) and the screw terminal (J11) are all wired in parallel. **Use only one of them at a time**: never plug a pack in while cells are in the holders. On J10 and J11, + is the right-hand pin (marked on the board). Check your pack's lead before plugging it in: JST PH leads are sold in both polarities.
- **Reverse protection:** Q1 passes the battery on only when it is the right way round.
- **TPS565208 (U1):** 5.02 V, set by R18 51 kΩ and R19 9.1 kΩ. 4.7 µH inductor (L1), 220 µF + 2 × 10 µF at the input, 2 × 22 µF + 470 µF on the 5 V rail. It holds 5 V down to about 6.2 V on the pack (calculated).
- **On/off:** SW1 in its ON position connects the EN pin to the battery; R1 pulls it down otherwise. The switch carries no power.
- **NeoPixels:** XL-5050RGBC-2812B (WS2812B type), one data chain from **IO10** through R20. Order: LED1 ring centre, LED2–8 ring clockwise, LED9–12 servos S1–S4, LED13–16 servos S8–S5. LED1 runs from 5 V through D1 (about 4.3 V), so it reads the ESP32's 3.3 V data reliably and passes it on at a higher level. All 16 at full white take about 1 A; the firmware limits them to a quarter of that.
- **Everything else** (Super Mini socket, PCA9685, AUX header, servo pins, battery sense VBAT / 3 on IO1) is as on quadruped_controller_2s.

## Order and build

1. **Bare PCB:** upload `fab/quadruped_controller_2s_neo_gerbers.zip` to JLCPCB or similar (2 layers, 1.6 mm). No assembly.
2. **Parts:** `fab/quadruped_controller_2s_neo_bom.csv` lists every part with an LCSC number. Parts that are not in the workshop stock list (`00_inventory`, checked 2026-12-20):

   | Part | LCSC |
   |---|---|
   | TPS565208DDCR, TSOT-23-6 (U1) | C2650336 |
   | 4.7 µH inductor, Bourns SRP7028A-4R7M (L1) | C840529 |
   | 220 µF 16 V electrolytic, 6.3 × 7.7 mm (C1) | C3342 |
   | 18650 holder (BT1, BT2) | ×2, any one type: C5290175 (MYOUNG A1AJ006), C49215505 (MYOUNG A1BJ033) or C5339083 (MPD BH-18650-PC). The footprint takes all three. |

   Plus the headers (servo 1 × 3, AUX, Super Mini 2 × 1 × 8 female) and the Super Mini itself.
3. **Solder order:**
   1. The PCA9685 (U3): drag-solder the 0.65 mm pins, then check for bridges with a magnifier.
   2. **The back:** the NeoPixel capacitors C21–C36 (all 100 nF), C15 (10 µF) and D1. Each capacitor is right under its LED.
   3. **The front:** U1, Q1, U2, then the resistors and capacitors, L1 and the electrolytics (+ is marked).
   4. **Test the 5 V before going on:** solder SW1 and J11, then with a current-limited supply at 7.4 V on the screw terminal and SW1 ON, measure 5.0 V across C3 and 3.3 V across C5.
   5. **The NeoPixels.** The cut corner of the LED is GND; pin 1 (5 V) is the opposite corner, marked 1. Use an iron at about 300 °C and no more than 2–3 s per pad: these LEDs are easily damaged by heat.
   6. The JST connector, the headers, the Super Mini socket, and the two holders last.
4. **Before the first cells go in:** check each holder's polarity: pad 1 (marked +) is +, and an A1AJ006's spring end goes at the − mark.
5. **Firmware:** flash `firmware/quadruped` with `NEOPIXELS` set to 1. The [firmware README](../firmware/README.md#neopixels) lists what the colours mean.

## Things to know

- **No cell protection:** only the firmware stops the cells from running flat: it cuts the servos below 6.8 V (3.4 V per cell). **Switch off as soon as the low-battery warning shows** and recharge. Use two cells of the same type and charge level.
- **Current:** Q1 is rated 4.2 A. That covers the regulator's full 5 A at 5 V (about 3.7 A from a 7.4 V pack), but Q1 gets hot if that lasts.
- **Frame:** same outline and mounting holes as quadruped_controller_2s, so it fits the same frame. The back now carries small parts up to about 1.4 mm high: use standoffs.

## Checks

ERC 0 errors and 0 warnings. DRC 0 errors and 0 unconnected pads, and the board matches the schematic. The remaining DRC warnings are silkscreen ones and three short track ends inside wide copper. **Not built or tested on hardware.**

## Regenerating

From `generator/` (variant `quad2s_neo`), the same steps as the other boards, then:

```bash
generator/export_hand.sh quadruped_controller_2s_neo quadruped_controller_2s_neo
```
