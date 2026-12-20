// Quadruped 8-servo walker - firmware for quadruped_controller rev B (ESP32-C3 Super Mini + PCA9685)
//
// Board:   ESP32C3 Dev Module, "USB CDC On Boot: Enabled"  (Arduino-ESP32 core 3.x), no extra libraries
// Control: join Wi-Fi "Quadruped-xxxx" (password below) and open http://192.168.4.1
//          or use the serial monitor at 115200: w/s/a/d = walk, space = stop, c = centre all servos.
//
// Gait: trot (diagonal legs together). Foot targets go through the same two-link inverse kinematics
// as the CAD (mechanical/src/robots.py): femur 45 mm, tibia 55 mm, knee pointing backward.
//
// Angles: every joint angle is in degrees about that servo's own output shaft, counter-clockwise
// when looking at the horn. Servo centre (1500 us) = the standing pose the horns were fitted in.

#include <Wire.h>
#include <WiFi.h>
#include <WebServer.h>
#include <Preferences.h>

// ---------------- board version ----------------
// 0 = quadruped_controller (one 18650, IP5306 charger and 5 V boost, servo rail switch)
// 1 = quadruped_controller_2s (two 18650 in series, LM2596 5 V, no charger): set it here or with -DBOARD_2S=1
#ifndef BOARD_2S
#define BOARD_2S 0
#endif
// quadruped_controller_2s_neo (the 2-cell board with NeoPixels): set only this one, or use -DNEOPIXELS=1
#ifndef NEOPIXELS
#define NEOPIXELS 0
#endif
#if NEOPIXELS
#undef BOARD_2S
#define BOARD_2S 1
#define NEO_PIN 10                            // data pin (the 1-cell board's IP5306 KEY pin)
#define NEO_SERVOS 8
#define PCA_STEP 2                            // servo outputs S1-S8 are on the PCA9685's even channels, 0-14
#define NEO_RING_DEG -90.0f                  // where LED2 sits on the ring
#include "neopixels.h"
#else
#define PCA_STEP 1                            // S1-S8 on channels 0-7
#endif

// ---------------- user settings ----------------
const char *AP_PASSWORD = "robot1234";        // at least 8 characters
const float US_PER_DEG = 2000.0f / 180.0f;    // SG90: about 500-2500 us over 180 deg
const float PCA_OSC_HZ = 25000000.0f;         // PCA9685 clock; adjust if a scope shows the period is not 20 ms
const float L1 = 45.0f, L2 = 55.0f;           // femur, tibia (mm)
const float STAND_DEPTH = 70.0f;              // foot below the hip axis when standing
const float STRIDE = 46.0f;                   // full stride at speed 100 %
const float LIFT = 18.0f;                     // foot lift during swing
const float TROT_PERIOD_S = 0.9f;
#if BOARD_2S
const float VBAT_STOP = 6.8f;                 // 2 x 18650: cut servo power below 3.4 V per cell (no protection IC)
const float VBAT_WARN = 7.2f;
const float VBAT_RATIO = 3.0f;                // VBAT / 3
#else
const float VBAT_STOP = 3.4f;                 // 1S 18650: cut servo power below this (the IP5306 stops near 3.0 V)
const float VBAT_WARN = 3.6f;
const float VBAT_RATIO = 2.0f;                // VBAT / 2
#endif

// ---------------- board pins (quadruped_controller rev B) ----------------
const int PIN_SDA = 4, PIN_SCL = 5;           // PCA9685 at I2C address 0x40
const int PIN_SERVO_EN = 6;                   // high = servo rail switch (Q3) on
const int PIN_BOOST_SENSE = 0;                // IP5306 5 V output x 68/168 (about 2.1 V when the boost runs)
const int PIN_IP_KEY = 10;                    // high 150 ms: Q5 pulls the IP5306 KEY low = short press (boost on)
const int PIN_PCA_OE = 7;                     // low = PCA9685 outputs on (10k pull-up keeps them off at boot)
const int PIN_VBAT = 1;                       // VBAT / 2 (2s board: VBAT / 3)
const int PIN_LED = 8;                        // Super Mini blue LED, active low
const uint8_t PCA_ADDR = 0x40;

enum { FL, RL, FR, RR, NLEG };
const char *LEG[NLEG] = {"FL", "RL", "FR", "RR"};
// PCA9685 channel (0 = board output S1) of each leg's hip and knee
const int HIP_CH[NLEG] = {0, 2, 4, 6};        // S1 FL hip, S3 RL hip, S5 FR hip, S7 RR hip
const int KNEE_CH[NLEG] = {1, 3, 5, 7};       // S2 FL knee, S4 RL knee, S6 FR knee, S8 RR knee
// From the CAD: a positive hip angle x FWD moves that foot forward (left side servos are mirrored)
const float FWD[NLEG] = {-1, -1, +1, +1};
const char *NAMES[8] = {"S1 FL hip", "S2 FL knee", "S3 RL hip", "S4 RL knee",
                        "S5 FR hip", "S6 FR knee", "S7 RR hip", "S8 RR knee"};

// ---------------- state ----------------
Preferences prefs;
WebServer server(80);
float trim[8];
bool reversed = false;
float cmdV = 0, cmdW = 0, speedScale = 0.7f;
bool walking = false, powered = false, lowBatt = false;
int testServo = -1;
float phase = 0, vbat = 0;
float servoDeg[8];            // each servo's last angle from its centre, without trim
float standHip, standKnee;   // joint angles of the standing pose, for a leg with FWD = +1

// ---------------- PCA9685 ----------------
void pcaWrite(uint8_t reg, uint8_t val) {
  Wire.beginTransmission(PCA_ADDR); Wire.write(reg); Wire.write(val); Wire.endTransmission();
}
bool pcaInit() {
  Wire.beginTransmission(PCA_ADDR);
  if (Wire.endTransmission() != 0) return false;
  uint8_t prescale = (uint8_t)lroundf(PCA_OSC_HZ / (4096.0f * 50.0f)) - 1;
  pcaWrite(0x00, 0x10);          // MODE1: sleep
  pcaWrite(0xFE, prescale);      // 50 Hz
  pcaWrite(0x01, 0x04);          // MODE2: totem-pole outputs
  pcaWrite(0x00, 0x20);          // wake, auto-increment
  delay(1);
  pcaWrite(0x00, 0xA0);          // restart
  return true;
}
void pcaPulse(int ch, float us) {
  uint16_t off = (uint16_t)constrain(us * 4096.0f / 20000.0f, 0.0f, 4095.0f);
  Wire.beginTransmission(PCA_ADDR);
  Wire.write(0x06 + 4 * ch * PCA_STEP);
  Wire.write(0); Wire.write(0); Wire.write(off & 0xFF); Wire.write(off >> 8);
  Wire.endTransmission();
}
void writeServo(int ch, float deg) {     // deg relative to the fitted (standing) centre
  servoDeg[ch] = deg;
  deg = constrain(deg + trim[ch], -85.0f, 85.0f);
  pcaPulse(ch, 1500.0f + (reversed ? -deg : deg) * US_PER_DEG);
}

// The IP5306 turns its 5 V boost off after 32 s below about 45 mA (servos off, or idle). A short KEY
// press turns it back on. Two presses within 1 s would turn it off, so presses are at least 2 s apart
// and only made when the 5 V output is measured off.
#if BOARD_2S
// 2-cell board: the LM2596 runs whenever SW1 is ON, so there is no boost to wake. SERVO_EN, BST_SENSE and
// IP_KEY are not connected there; servo power is the PCA9685's OE.
bool boostOn() { return true; }
bool wakeBoost() { return true; }
#else
float readBoost() {
  uint32_t mv = 0;
  for (int i = 0; i < 4; i++) mv += analogReadMilliVolts(PIN_BOOST_SENSE);
  return mv / 4.0f / 1000.0f * 168.0f / 68.0f;
}

bool boostOn() { return readBoost() > 4.0f; }

bool wakeBoost() {
  static uint32_t lastPress = 0;
  if (boostOn()) return true;
  if (lastPress && millis() - lastPress < 2000) return false;
  lastPress = millis();
  digitalWrite(PIN_IP_KEY, HIGH);   // Q5 on: KEY low
  delay(150);
  digitalWrite(PIN_IP_KEY, LOW);    // released: the IP5306 pulls KEY up itself
  for (int i = 0; i < 20; i++) { delay(25); if (boostOn()) return true; }
  return false;
}
#endif

void servoPower(bool on) {
  if (on && !wakeBoost()) Serial.println("5 V boost did not start (IP5306): servos stay off.");
  powered = on && boostOn();
  digitalWrite(PIN_SERVO_EN, powered ? HIGH : LOW);
  digitalWrite(PIN_PCA_OE, powered ? LOW : HIGH);
}

float readBattery() {
  uint32_t mv = 0;
  for (int i = 0; i < 8; i++) mv += analogReadMilliVolts(PIN_VBAT);
  return mv / 8.0f / 1000.0f * VBAT_RATIO;
}

// ---------------- kinematics ----------------
// Foot target: x forward of the hip axis, depth below it. Returns joint angles for FWD = +1.
void ik(float x, float depth, float &hip, float &knee) {
  float d = fminf(hypotf(x, depth), L1 + L2 - 0.5f);
  float c = constrain((d * d - L1 * L1 - L2 * L2) / (2 * L1 * L2), -1.0f, 1.0f);
  float k = acosf(c);
  float fem = atan2f(x, depth) - atan2f(L2 * sinf(k), L1 + L2 * cosf(k));
  hip = degrees(fem); knee = degrees(k);
}

void setLeg(int leg, float x, float depth) {
  float h, k;
  ik(x, depth, h, k);
  writeServo(HIP_CH[leg], (h - standHip) * FWD[leg]);
  writeServo(KNEE_CH[leg], (k - standKnee) * FWD[leg]);
}

void gait(float dt) {
  float v = constrain(cmdV, -1.0f, 1.0f), w = constrain(cmdW, -1.0f, 1.0f);
  float side[NLEG];
  side[FL] = side[RL] = constrain(v - w, -1.0f, 1.0f);
  side[FR] = side[RR] = constrain(v + w, -1.0f, 1.0f);
  bool moving = walking && (fabsf(side[FL]) > 0.05f || fabsf(side[FR]) > 0.05f);
  if (moving) phase = fmodf(phase + dt / TROT_PERIOD_S * (0.5f + 0.5f * speedScale), 1.0f);
  else phase = 0;
  for (int leg = 0; leg < NLEG; leg++) {
    float x = 0, depth = STAND_DEPTH;
    if (moving) {
      float S = STRIDE * side[leg] * (0.4f + 0.6f * speedScale);
      float s = fmodf(phase + ((leg == FL || leg == RR) ? 0.0f : 0.5f), 1.0f);
      if (s < 0.5f) x = S / 2 - S * (s / 0.5f);                       // stance: push back
      else {                                                           // swing: lift and bring forward
        float u = (s - 0.5f) / 0.5f;
        x = -S / 2 + S * (0.5f - 0.5f * cosf(u * PI));
        depth = STAND_DEPTH - sinf(u * PI) * LIFT;
      }
    }
    setLeg(leg, x, depth);
  }
  if (testServo >= 0) {   // calibration: hips swing the foot forward, knees bend further
    int leg = testServo / 2;
    writeServo(testServo, 15.0f * FWD[leg]);
  }
}

// ---------------- web page ----------------
const char PAGE[] PROGMEM = R"HTML(<!doctype html><html><head><meta name=viewport content="width=device-width,initial-scale=1">
<title>Quadruped</title><style>
body{font-family:system-ui,sans-serif;margin:16px;background:#f3f1ec;color:#1b1b1b;max-width:520px}
h1{font-size:22px;margin:0 0 8px}.pad{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin:12px 0}
button{font-size:18px;padding:16px 0;border-radius:14px;border:1px solid #1b1b1b;background:#fff}
button.go{background:#ffd400;border-color:#ffd400}button.stop{background:#1b1b1b;color:#fff}
.row{display:flex;gap:8px;align-items:center;margin:8px 0}.row>*{flex:1}small{color:#666}
fieldset{border:1px solid #ccc;border-radius:12px;margin:14px 0}select,input{font-size:16px}
</style></head><body><h1>Quadruped</h1><div id=st>...</div>
<div class=pad><span></span><button class=go onclick="m(1,0)">&#9650;</button><span></span>
<button class=go onclick="m(0,1)">&#10226;</button><button class=stop onclick="m(0,0)">STOP</button><button class=go onclick="m(0,-1)">&#10227;</button>
<span></span><button class=go onclick="m(-1,0)">&#9660;</button><span></span></div>
<div class=row><span>Speed</span><input type=range min=0 max=100 value=70 onchange="q('speed?v='+this.value)"></div>
%LIGHTS%<div class=row><button onclick="q('power?on=1')">Servos on</button><button onclick="q('power?on=0')">Servos off</button></div>
<fieldset><legend>Calibration</legend>
<small>1. "Centre all": every servo goes to its trimmed centre. Fit the horns there in the standing pose
(femur about 52&deg; back from vertical, tibia about 92&deg; from the femur, foot under the hip).<br>
2. "Test": a hip should swing its foot forward; a knee should bend further. If it moves the other way,
press "Flip direction" once.</small>
<div class=row><button onclick="q('center')">Centre all</button><button onclick="q('flip')">Flip direction</button></div>
<div class=row><select id=sv>%OPTS%</select><button onclick="q('test?s='+sv.value)">Test</button></div>
<div class=row><span>Trim</span><input id=tr type=range min=-30 max=30 step=0.5 value=0 oninput="tv.textContent=this.value"
 onchange="q('trim?s='+sv.value+'&d='+this.value)"><b id=tv>0</b></div>
<div class=row><button onclick="q('save')">Save trims</button></div></fieldset>
<script>
function q(u){fetch('/'+u).then(r=>r.text()).then(t=>st.textContent=t)}
function m(v,w){q('move?v='+v+'&w='+w)}
sv.onchange=()=>fetch('/trimget?s='+sv.value).then(r=>r.text()).then(t=>{tr.value=t;tv.textContent=t});
setInterval(()=>q('status'),2000);q('status');
</script></body></html>)HTML";

bool pcaOk = false;
String status() {
  char b[220];
  snprintf(b, sizeof b, "Battery %.2f V%s | servos %s | %s | direction %s%s", vbat,
           lowBatt ? " LOW - servos off" : (vbat < VBAT_WARN ? " (charge soon)" : ""),
           powered ? "on" : "off", walking ? "walking" : "standing", reversed ? "flipped" : "normal",
           pcaOk ? "" : " | PCA9685 NOT FOUND");
  return String(b);
}

int argServo() { return constrain(server.arg("s").toInt(), 0, 7); }

void setupWeb() {
  server.on("/", [] {
    String p = FPSTR(PAGE), o;
    for (int i = 0; i < 8; i++) o += "<option value=" + String(i) + ">" + NAMES[i] + "</option>";
    p.replace("%OPTS%", o);
#if NEOPIXELS
    p.replace("%LIGHTS%", "<div class=row><span>Lights</span><input type=range min=0 max=100 value=" + String(lroundf(neoLevel * 100)) +
              " onchange=\"q('light?v='+this.value)\"></div>");
#else
    p.replace("%LIGHTS%", "");
#endif
    server.send(200, "text/html", p);
  });
  server.on("/status", [] { server.send(200, "text/plain", status()); });
  server.on("/move", [] {
    cmdV = server.arg("v").toFloat(); cmdW = server.arg("w").toFloat();
    walking = (cmdV != 0 || cmdW != 0); testServo = -1;
    if (walking && !lowBatt) servoPower(true);
    server.send(200, "text/plain", status());
  });
  server.on("/speed", [] { speedScale = constrain(server.arg("v").toInt(), 0, 100) / 100.0f; server.send(200, "text/plain", status()); });
  server.on("/power", [] { servoPower(server.arg("on") == "1" && !lowBatt); server.send(200, "text/plain", status()); });
  server.on("/center", [] {
    walking = false; testServo = -1; if (!lowBatt) servoPower(true);
    for (int i = 0; i < 8; i++) writeServo(i, 0);
    server.send(200, "text/plain", "All servos at centre + trim. " + status());
  });
  server.on("/flip", [] { reversed = !reversed; prefs.putBool("rev", reversed); server.send(200, "text/plain", status()); });
  server.on("/test", [] { walking = false; testServo = argServo(); if (!lowBatt) servoPower(true); server.send(200, "text/plain", String("Testing ") + NAMES[testServo]); });
  server.on("/trim", [] { int i = argServo(); trim[i] = constrain(server.arg("d").toFloat(), -30.0f, 30.0f); server.send(200, "text/plain", String(NAMES[i]) + " trim " + String(trim[i], 1)); });
  server.on("/trimget", [] { server.send(200, "text/plain", String(trim[argServo()], 1)); });
  server.on("/save", [] { prefs.putBytes("trim", trim, sizeof trim); server.send(200, "text/plain", "Trims saved. " + status()); });
#if NEOPIXELS
  server.on("/light", [] {
    neoLevel = constrain(server.arg("v").toInt(), 0, 100) / 100.0f; prefs.putFloat("light", neoLevel);
    server.send(200, "text/plain", status());
  });
#endif
  server.begin();
}

void serialControl() {
  while (Serial.available()) {
    char ch = Serial.read();
    walking = true; testServo = -1;
    switch (ch) {
      case 'w': cmdV = 1; cmdW = 0; break;
      case 's': cmdV = -1; cmdW = 0; break;
      case 'a': cmdV = 0; cmdW = 1; break;
      case 'd': cmdV = 0; cmdW = -1; break;
      case 'c': walking = false; break;
      case ' ': walking = false; cmdV = cmdW = 0; break;
      default: continue;
    }
    if (!lowBatt) servoPower(true);
    Serial.println(status());
  }
}

void setup() {
  pinMode(PIN_SERVO_EN, OUTPUT); pinMode(PIN_PCA_OE, OUTPUT);
  pinMode(PIN_IP_KEY, OUTPUT); digitalWrite(PIN_IP_KEY, LOW);      // NeoPixel board: data line low
  servoPower(false);
  pinMode(PIN_LED, OUTPUT); digitalWrite(PIN_LED, HIGH);
  Serial.begin(115200);
  analogSetPinAttenuation(PIN_VBAT, ADC_11db);
  analogSetPinAttenuation(PIN_BOOST_SENSE, ADC_11db);
  prefs.begin("quadruped", false);
  for (int i = 0; i < 8; i++) trim[i] = 0;
  prefs.getBytes("trim", trim, sizeof trim);
  reversed = prefs.getBool("rev", false);
#if NEOPIXELS
  neoLevel = prefs.getFloat("light", 0.5f);
  if (!neoBegin()) Serial.println("NeoPixel driver did not start: LEDs stay off.");
#endif
  ik(0, STAND_DEPTH, standHip, standKnee);
  Wire.begin(PIN_SDA, PIN_SCL, 400000);
  pcaOk = pcaInit();
  for (int leg = 0; leg < NLEG; leg++) setLeg(leg, 0, STAND_DEPTH);
  char ssid[22];
  snprintf(ssid, sizeof ssid, "Quadruped-%04X", (uint16_t)(ESP.getEfuseMac() >> 32));
  WiFi.softAP(ssid, AP_PASSWORD);
  WiFi.setTxPower(WIFI_POWER_8_5dBm);   // Super Mini clones are often unstable at full power
  setupWeb();
  vbat = readBattery();
  Serial.printf("\n%s ready: join Wi-Fi %s, open http://192.168.4.1  (PCA9685 %s)\n", ssid, ssid, pcaOk ? "ok" : "NOT FOUND");
}

void loop() {
  static uint32_t last = millis(), lastBatt = 0, lastBlink = 0;
  server.handleClient();
  serialControl();
  uint32_t now = millis();
  if (now - lastBatt > 500) {
    lastBatt = now;
    vbat = 0.8f * vbat + 0.2f * readBattery();
    if (vbat > 2.5f && vbat < VBAT_STOP && !lowBatt) {
      lowBatt = true; walking = false; servoPower(false);
      Serial.println(BOARD_2S ? "Battery low: servos off. Switch SW1 off and charge the cells."
                              : "Battery low: servos off. Plug in USB-C to charge.");
    }
    if (lowBatt && vbat > VBAT_WARN + 0.2f) lowBatt = false;   // recovered while charging
    // servos on but the IP5306 dropped its boost (light load while standing still): press KEY again
    if (powered && !lowBatt && !boostOn() && !wakeBoost()) Serial.println("5 V boost off, retrying");
  }
  if (now - last >= 20 && pcaOk) {
    gait((now - last) / 1000.0f);
    last = now;
  }
#if NEOPIXELS
  static uint32_t lastNeo = 0;
  if (now - lastNeo >= 33) {                // 30 frames a second
    lastNeo = now;
    neoRender({lowBatt, !pcaOk, vbat < VBAT_WARN, powered, walking, cmdV, cmdW,
               (vbat - VBAT_STOP) / (8.2f - VBAT_STOP), testServo, servoDeg}, now);
    neoShow();
  }
#endif
  if (now - lastBlink > (lowBatt || !pcaOk ? 150 : (walking ? 400 : 1500))) {
    lastBlink = now;
    digitalWrite(PIN_LED, !digitalRead(PIN_LED));
  }
}
