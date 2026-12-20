# Firmware

The Arduino sketch `quadruped/quadruped.ino` runs on the ESP32-C3 Super Mini plugged into `quadruped_controller` (rev B). It drives the 8 servos through the board's PCA9685 over I2C.

It compiles with Arduino-ESP32 core 3.1.3 (checked with `arduino-cli`) and needs no extra libraries.

## Flash

Arduino IDE: install "esp32 by Espressif Systems" (3.x) in the Boards Manager, choose **ESP32C3 Dev Module**, set **USB CDC On Boot: Enabled**, plug the Super Mini's USB-C in and upload.

Or from a terminal (replace the port):

```bash
arduino-cli compile --fqbn esp32:esp32:esp32c3:CDCOnBoot=cdc firmware/quadruped
```

```bash
arduino-cli upload --fqbn esp32:esp32:esp32c3:CDCOnBoot=cdc -p /dev/ttyACM0 firmware/quadruped
```

If the upload does not start, hold BOOT on the Super Mini, tap RESET, release BOOT, and upload again.

**2-cell board (quadruped_controller_2s):** set `#define BOARD_2S 1` at the top of the sketch, or compile with:

```bash
arduino-cli compile --fqbn esp32:esp32:esp32c3:CDCOnBoot=cdc --build-property "compiler.cpp.extra_flags=-DBOARD_2S=1" firmware/quadruped
```

It then reads the battery as VBAT / 3, cuts the servos below 6.8 V (3.4 V per cell) and skips the IP5306 handling. The board has no protection IC and cannot turn itself off: switch SW1 off as soon as the low-battery warning shows.

**2-cell NeoPixel board (quadruped_controller_2s_neo):** set `#define NEOPIXELS 1` (it sets `BOARD_2S` for you), or compile with:

```bash
arduino-cli compile --fqbn esp32:esp32:esp32c3:CDCOnBoot=cdc --build-property "compiler.cpp.extra_flags=-DNEOPIXELS=1" firmware/quadruped
```

Use it only on that board: the data pin (IO10) is the IP5306 KEY pin on the 1-cell board. See [NeoPixels](#neopixels) for what the colours mean.

## Drive it

1. Plug the battery in and slide SW1 to ON. The servos stay unpowered at boot. When they are needed, the firmware checks the IP5306's 5 V output and, if it is off, presses the IP5306's KEY to start it.
2. Join the Wi-Fi network **Quadruped-xxxx** (password `robot1234`, change `AP_PASSWORD` in the sketch) and open **http://192.168.4.1**.
3. Use the arrows (forward, back, turn left, turn right) and STOP. The speed slider sets stride and cadence.

The serial monitor (115200 baud) also works: `w` `s` `a` `d` walk, space stops, `c` centres all servos.

The Super Mini's blue LED blinks slowly when standing, faster when walking, and very fast on low battery (servo power is then cut below 3.4 V) or if the PCA9685 is not found.

## NeoPixels

Only with `NEOPIXELS 1`. The code is in `quadruped/neopixels.h` and needs no library.

| LEDs | Meaning |
|---|---|
| Centre | Battery: green = full, through yellow, to red = nearly empty |
| Ring, slow blue breathing | Servos off |
| Ring, steady teal | Servos on, standing |
| Ring, front or rear lit and pulsing | Walking that way |
| Ring, a light running round | Turning that way |
| Ring in amber | Charge soon (below 7.2 V) |
| Ring blinking purple | PCA9685 not found |
| Only the centre, blinking red | Battery low: servos off. Switch SW1 off and charge |
| Beside each servo | Dark = servos off. It brightens as that servo moves away from its centre. During **Test**, only the tested servo's LED blinks |

The **Lights** slider on the web page sets the brightness and is kept across power cycles; 0 turns them off. Its maximum is a quarter of the LEDs' full power (`NEO_MAX`), which keeps the colours under about 150 mA in total.

## First-time calibration (do this before fitting the horns)

All joint angles are measured about each servo's own shaft, counter-clockwise looking at the horn, with 0 = the pose the horns are fitted in. So one setting covers every servo's direction, and each servo has its own trim.

1. Press **Centre all** with no horns fitted. Every servo goes to 1500 µs plus its trim.
2. Fit the horns in the standing pose given in `mechanical/BUILD.md`: femur about 52° back from vertical, tibia about 92° from the femur, foot under the hip.
3. Pick a servo and press **Test**. A hip should swing its foot forward and a knee should bend further. If it goes the other way, press **Flip direction** once: it applies to all servos.
4. Move the **Trim** slider until each leg sits exactly in the neutral pose, then press **Save trims**. Trims and the direction are kept on the Super Mini across power cycles.

## Pins

See the pin map in `mechanical/BUILD.md`, or the constants at the top of the sketch.

## Not tested on hardware

The code compiles and follows the CAD geometry and the gaits shown in `robot_3d/`, but it has not run on a real robot yet. Expect to tune `STAND_DEPTH`, `STRIDE`, `LIFT` and `TROT_PERIOD_S` once it walks.
