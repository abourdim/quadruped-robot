// NeoPixels of the 2-cell NeoPixel boards (the same file in the quadruped and hexapod sketches).
//
// One data chain: LED1 ring centre, LED2-8 ring (clockwise seen from the top), then one LED beside each servo header:
// left side front to back, right side back to front.
//
// Centre      battery: green = full, through yellow, to red = empty
// Ring        servos off: slow blue breathing. Standing: steady teal. Walking: the front (or rear) lights up; turning:
//             a light runs round in the turning direction. Amber instead of these colours: charge soon.
// Servo LEDs  dark = servos off; each one brightens as its servo moves away from its centre. Test: that servo's LED blinks
// Warnings    low battery: only the centre LED, blinking red. Fault (PCA9685 not found): ring blinking purple
//
// The data goes out over SPI with DMA, so Wi-Fi interrupts cannot disturb it. 3.2 MHz, four SPI bits per data bit:
// 0 = 1000 (0.31 us high), 1 = 1110 (0.94 us high, 0.31 us low), inside the XL-5050RGBC-2812B's limits.
//
// Define before including: NEO_PIN, NEO_SERVOS, NEO_RING_DEG (direction of LED2, clockwise degrees, -90 = front).
#pragma once
#include <driver/gpio.h>
#include <driver/spi_master.h>
#include <esp_heap_caps.h>

const int NEO_COUNT = 8 + NEO_SERVOS;
const float NEO_MAX = 0.25f;                  // hard limit: the slider's 100 % is a quarter of the LEDs' full power
const int NEO_LEAD = 100, NEO_TAIL = 40;      // zero bytes around each frame: 250 us and 100 us low = reset (min 80 us)
const int NEO_BYTES = NEO_LEAD + NEO_COUNT * 12 + NEO_TAIL;

struct NeoStatus {
  bool lowBatt, fault, warn, powered, walking;
  float v, w;                                 // commanded speed and turn, -1..1 (turn > 0 = left)
  float battery;                              // 0 empty .. 1 full
  int testServo;                              // -1 = none
  const float *servoDeg;                      // each servo's angle from its centre
};

float neoLevel = 0.5f;                        // brightness slider, 0..1
static float neoRGB[NEO_COUNT][3];
static uint8_t *neoBuf = nullptr;
static spi_device_handle_t neoDev = nullptr;
static bool neoBusy = false;

bool neoBegin() {
  gpio_hold_dis((gpio_num_t)NEO_PIN);         // set by neoSleep()
  spi_bus_config_t bus = {};
  bus.mosi_io_num = NEO_PIN;
  bus.miso_io_num = bus.sclk_io_num = bus.quadwp_io_num = bus.quadhd_io_num = -1;
  bus.max_transfer_sz = NEO_BYTES;
  spi_device_interface_config_t dev = {};
  dev.clock_speed_hz = 3200000;
  dev.spics_io_num = -1;
  dev.queue_size = 1;
  neoBuf = (uint8_t *)heap_caps_calloc(1, NEO_BYTES, MALLOC_CAP_DMA);
  if (!neoBuf || spi_bus_initialize(SPI2_HOST, &bus, SPI_DMA_CH_AUTO) != ESP_OK) return false;
  if (spi_bus_add_device(SPI2_HOST, &dev, &neoDev) != ESP_OK) neoDev = nullptr;
  return neoDev != nullptr;
}

// Send the colours. Returns at once: false = the last frame is still going out (this one is skipped).
bool neoShow() {
  static spi_transaction_t t;
  spi_transaction_t *done;
  if (!neoDev) return false;
  if (neoBusy && spi_device_get_trans_result(neoDev, &done, 0) != ESP_OK) return false;
  neoBusy = false;
  uint8_t *p = neoBuf + NEO_LEAD;
  for (int i = 0; i < NEO_COUNT; i++)
    for (int c : {1, 0, 2}) {                 // green, red, blue; high bit first
      uint8_t x = (uint8_t)lroundf(constrain(neoRGB[i][c], 0.0f, 1.0f) * constrain(neoLevel, 0.0f, 1.0f) * NEO_MAX * 255.0f);
      for (int b = 6; b >= 0; b -= 2) *p++ = ((x >> b) & 2 ? 0xE0 : 0x80) | ((x >> b) & 1 ? 0x0E : 0x08);
    }
  memset(&t, 0, sizeof t);
  t.length = NEO_BYTES * 8;
  t.tx_buffer = neoBuf;
  neoBusy = spi_device_queue_trans(neoDev, &t, 0) == ESP_OK;
  return neoBusy;
}

void neoSet(int i, float r, float g, float b) { neoRGB[i][0] = r; neoRGB[i][1] = g; neoRGB[i][2] = b; }
void neoClear() { memset(neoRGB, 0, sizeof neoRGB); }

// chain index of the LED beside servo s (0 = S1): the right side runs back to front
int neoServoLed(int s) { return 8 + (s < NEO_SERVOS / 2 ? s : NEO_SERVOS + NEO_SERVOS / 2 - 1 - s); }

void neoRender(const NeoStatus &st, uint32_t ms) {
  neoClear();
  bool blink = ms % 600 < 300;
  if (st.lowBatt) {                           // almost dark, to save what is left in the cells
    if (blink) neoSet(0, 1, 0, 0);
    return;
  }
  float q = constrain(st.battery, 0.0f, 1.0f);
  neoSet(0, fminf(1.0f, 2 - 2 * q), fminf(1.0f, 2 * q), 0);
  float t = ms / 1000.0f;
  bool moving = st.walking && (fabsf(st.v) > 0.05f || fabsf(st.w) > 0.05f), turning = fabsf(st.w) > fabsf(st.v);
  for (int k = 0; k < 7; k++) {
    float a = (NEO_RING_DEG + k * 360.0f / 7) * PI / 180.0f, b;
    if (st.fault) { if (blink) neoSet(1 + k, 0.7f, 0, 1); continue; }
    if (moving && turning) {                  // a light with a tail, one turn per second, clockwise for a right turn
      float lag = (st.w > 0 ? 1 : -1) * a / (2 * PI) + t;
      lag -= floorf(lag);                     // 0 = the light is here now, then it moves away
      b = lag < 0.5f ? (1 - 2 * lag) * (1 - 2 * lag) : 0;
    } else if (moving) {                      // the side it walks towards, pulsing
      b = fmaxf(0.0f, (st.v > 0 ? -1 : 1) * sinf(a)) * (0.7f + 0.3f * sinf(2 * PI * 1.5f * t));
    } else {
      b = st.powered ? 0.35f : 0.05f + 0.30f * (0.5f - 0.5f * cosf(2 * PI * t / 4));
    }
    if (st.warn) neoSet(1 + k, b, 0.45f * b, 0);
    else if (st.powered) neoSet(1 + k, 0, b, 0.6f * b);
    else neoSet(1 + k, 0, 0.1f * b, b);
  }
  for (int s = 0; s < NEO_SERVOS; s++) {
    float b = fminf(1.0f, 0.12f + fabsf(st.servoDeg[s]) / 25.0f);
    if (st.testServo >= 0) b = (s == st.testServo && blink) ? 1 : 0;
    if (st.powered) neoSet(neoServoLed(s), b, b, b);
  }
}

// LEDs off, data line held low through deep sleep (a floating line could light them)
void neoSleep() {
  spi_transaction_t *done;
  if (!neoDev) return;
  neoClear();
  if (neoBusy) { spi_device_get_trans_result(neoDev, &done, pdMS_TO_TICKS(50)); neoBusy = false; }
  if (neoShow()) { spi_device_get_trans_result(neoDev, &done, pdMS_TO_TICKS(50)); neoBusy = false; }
  pinMode(NEO_PIN, OUTPUT);
  digitalWrite(NEO_PIN, LOW);
  gpio_hold_en((gpio_num_t)NEO_PIN);
}
