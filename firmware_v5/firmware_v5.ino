#ifdef ARDUINO_ARCH_ESP32
#include <esp_sleep.h>
#endif
#include <Adafruit_NeoPixel.h>
#include <Wire.h>
#include <math.h>

constexpr int LED_PIN = 21;
constexpr int LED_COUNT = 56;
// V5 with 2.7 kOhm at R12. Budgeted for the compass frames below only.

constexpr int BRIGHTNESS = 255;
// Display orientation relative to the calibrated sensor axes.
constexpr bool INVERT_ROTATION = true;
constexpr float NORTH_OFFSET_DEG = 0.0f;
constexpr float FILTER_GAIN = 0.1f;
constexpr unsigned long SAMPLE_DELAY_MS = 100;

Adafruit_NeoPixel strip(LED_COUNT, LED_PIN, NEO_GRB + NEO_KHZ800);
// Read the complete bursts explicitly so a short I2C read never counts as activity.
constexpr uint8_t MPU = 0x68, QMC = 0x0D;
constexpr uint8_t MPU_INT = 4, MAG_DRDY = 10, MPU_LED = 5, MAG_LED = 20;
struct Sensor;
volatile bool imuEdge = false, magEdge = false;
void ARDUINO_ISR_ATTR onImu() { imuEdge = true; }
void ARDUINO_ISR_ATTR onMag() { magEdge = true; }

struct Sensor {
    uint8_t led;
    bool online = false, fresh = false;
    uint32_t lastReady = 0, lastBlink = 0, lastInit = 0;
    void received(uint32_t now) {
        fresh = true;
        lastReady = now;
        if (now - lastBlink >= 250) {
            lastBlink = now;
            digitalWrite(led, HIGH);
        }
    }
    void stop() {
        online = fresh = false;
        digitalWrite(led, LOW);
    }
};
Sensor imu{MPU_LED}, mag{MAG_LED};
int16_t accel[3], rate[3], field[3];

#define RED      strip.Color(255, 0, 0)
#define DARK_RED strip.Color(201, 24, 40)
#define WHITE    strip.Color(255, 255, 255)

struct LEDState {
    int index;
    uint32_t color;
};

// Needle frames from test_code/needle_animation. Page 0 points up.
const LEDState page0[] = {
    {10,  RED},
    {22,  RED},
    {33,  RED},
    {34,  WHITE},
    {32,  WHITE},
    {45,  WHITE}
};

const LEDState page1[] = {
    //{5, RED},
    {9,  RED},
    {23,  RED},
    {22,  RED},
    {33,  RED},
    {34,  WHITE},
    {32,  WHITE},
    {45,  WHITE}
};

const LEDState page2[] = {
   {8,   RED},
    {9,   RED},
    {22,   RED},
    {23,   RED},
    {33,   RED},
    {34,  WHITE},
    {32,  WHITE},
    {45,  WHITE},
    {44, WHITE}
};

const LEDState page3[] = {
    {33, RED},
    {32, DARK_RED},
    {23, RED},
    {24, DARK_RED},
    {8, RED},
    {7,DARK_RED},
    {34, WHITE},
    {44, WHITE}
};

const LEDState page4[] = {
    {33,  RED},
    {32,  DARK_RED},
    {25,  DARK_RED},
    {24,  RED},
    {23,  RED},
    {34,  WHITE},
    {44,  WHITE},
    {43,  WHITE}
};

const LEDState page5[] = {
    {23, RED},
   {24, RED},
    {25, RED},
    {26, DARK_RED},
    {33, RED},
    {32, DARK_RED},
    {34, WHITE},
    {43, WHITE},
   {44, WHITE}
};

const LEDState page6[] = {
   {26, RED},
    {25, RED},
    {24, RED},
    {31, DARK_RED},
    {32, RED},
    {33, RED},
    {22, WHITE},
    {34, WHITE},
    {35, WHITE},
    {45, WHITE}
};

const LEDState page7[] = {
    {29, RED},
    {30, RED},
    {31, RED},
    {32, RED},
    {33, RED},
    {22, WHITE},
    {34, WHITE},
    {35, WHITE},
    {45, WHITE}
};

const LEDState page8[] = {
    {33, RED},
   {32, RED},
    {47, RED},
    {48, RED},
   {46, DARK_RED},
    {20, WHITE},
    {21, WHITE},
    {34, WHITE}
};

const LEDState page9[] = {
   {33, RED},
    {32, RED},
    {46, RED},
    {47, RED},
    {48, DARK_RED},
    {21, WHITE},
    {20, WHITE},
    {34, WHITE},
    {22, WHITE}
};

const LEDState page10[] = {
  {33, RED},
  {32, RED},
  {47, RED},
  {46, DARK_RED},
  {50, DARK_RED},
  {22, WHITE},
  {21, WHITE},
  {34, WHITE}
};

const LEDState page11[] = {
  {33, RED},
  {46, RED},
  {50, RED},
  {45, DARK_RED},
  {51, DARK_RED},
  {21, WHITE},
  {22, WHITE},
  {34, WHITE},
  {32, WHITE}
};

const LEDState page12[] = {
  {22, WHITE},
  {32, WHITE},
  {34, WHITE},
  {33, RED},
  {45, RED},
  {52, DARK_RED}
};

const LEDState page13[] = {
  {22, WHITE},
  {32, WHITE},
  {34, WHITE},
  {33, RED},
  {45, DARK_RED},
  {44, RED},
  {53, RED}
};

const LEDState page14[] = {
  {33, RED},
  {34, RED},
  {43, RED},
  {44,DARK_RED},
  {55, RED},
  {54, DARK_RED},
  {32, WHITE},
  {23, WHITE}
};

const LEDState page15[] = {
  {33, RED},
  {34, RED},
  {35, DARK_RED},
  {43, RED},
  {44,DARK_RED},
  {42, RED},
  {55, DARK_RED},
  {32, WHITE},
  {23, WHITE},
  {24, WHITE}
};

const LEDState page16[] = {
  {33, RED},
  {34, RED},
  {35, DARK_RED},
  {43, RED},
  {44,DARK_RED},
  {42, RED},
  {41, RED},
  {32, WHITE},
  {23, WHITE},
  {24, WHITE}
};

const LEDState page17[] = {
  {33, RED},
  {34, RED},
  {35, RED},
  {43, DARK_RED},
  {42, RED},
  {41, RED},
  {22, WHITE},
  {32, WHITE},
  {31, WHITE},
  {45, WHITE}
};

const LEDState page18[] = {
  {33, RED},
  {34, RED},
  {35, RED},
  {36, RED},
  {37, RED},
  {38, DARK_RED},
  {22, WHITE},
  {32, WHITE},
  {31, WHITE},
  {45, WHITE}
};

const LEDState page19[] = {
  {33, RED},
  {34, RED},
  {35, DARK_RED},
  {20, RED},
  {19, RED},
  {18, RED},
  {22, WHITE},
  {32, WHITE},
  {31, WHITE},
  {45, WHITE}
};

const LEDState page20[] = {
  {33,RED},
  {34, DARK_RED},
  {21, RED},
  {20, RED},
  {19, RED},
  {18, RED},
  {32, WHITE},
  {46, WHITE},
  {47, WHITE}
};

const LEDState page21[] = {
  {33,RED},
  {34, DARK_RED},
  {21, RED},
  {20, RED},
  {19, DARK_RED},
  {13, RED},
  {32, WHITE},
  {46, WHITE},
  {47, WHITE}

};

const LEDState page22[] = {
  {33,RED},
  {34, DARK_RED},
  {21, RED},
  {20, RED},
  {12, RED},
  {13, RED},
  {32, WHITE},
  {46, WHITE},
  {47, WHITE}
};

const LEDState page23[] = {
  {12, RED},
  {11, RED},
  {21, RED},
  {22, RED},
  {33, RED},
  {32, WHITE},
  {46, WHITE},
  {45, WHITE},
  {34, WHITE}
};

const LEDState page24[] = {
    {11,RED},
    {21,RED},
    {22,RED},
    {33,RED},
    {32,WHITE},
    {45,WHITE},
    {34,WHITE}
};


const LEDState* const pages[] = {
    page0,  page1,  page2,  page3,  page4,
    page5,  page6,  page7,  page8,  page9,
    page10, page11, page12, page13, page14,
    page15, page16, page17, page18, page19,
    page20, page21, page22, page23, page24
};

constexpr int pageSizes[] = {
    sizeof(page0)  / sizeof(page0[0]),
    sizeof(page1)  / sizeof(page1[0]),
    sizeof(page2)  / sizeof(page2[0]),
    sizeof(page3)  / sizeof(page3[0]),
    sizeof(page4)  / sizeof(page4[0]),
    sizeof(page5)  / sizeof(page5[0]),
    sizeof(page6)  / sizeof(page6[0]),
    sizeof(page7)  / sizeof(page7[0]),
    sizeof(page8)  / sizeof(page8[0]),
    sizeof(page9)  / sizeof(page9[0]),
    sizeof(page10) / sizeof(page10[0]),
    sizeof(page11) / sizeof(page11[0]),
    sizeof(page12) / sizeof(page12[0]),
    sizeof(page13) / sizeof(page13[0]),
    sizeof(page14) / sizeof(page14[0]),
    sizeof(page15) / sizeof(page15[0]),
    sizeof(page16) / sizeof(page16[0]),
    sizeof(page17) / sizeof(page17[0]),
    sizeof(page18) / sizeof(page18[0]),
    sizeof(page19) / sizeof(page19[0]),
    sizeof(page20) / sizeof(page20[0]),
    sizeof(page21) / sizeof(page21[0]),
    sizeof(page22) / sizeof(page22[0]),
    sizeof(page23) / sizeof(page23[0]),
    sizeof(page24) / sizeof(page24[0]),
};

constexpr int PAGE_COUNT = sizeof(pages) / sizeof(pages[0]);

static_assert(PAGE_COUNT == sizeof(pageSizes) / sizeof(pageSizes[0]),
              "Each needle page needs a size");

float rollC = 0.0f;
float pitchC = 0.0f;
float yawC = 0.0f;
unsigned long lastSampleMs = 0;
bool haveTilt = false;
bool haveHeading = false;
int displayedPage = -1;

float wrapUnsignedDegrees(float angle) {
    const float wrapped = fmodf(angle, 360.0f);
    return wrapped < 0.0f ? wrapped + 360.0f : wrapped;
}

float wrapSignedDegrees(float angle) {
    float wrapped = fmodf(angle, 360.0f);
    if (wrapped >= 180.0f) {
        wrapped -= 360.0f;
    } else if (wrapped < -180.0f) {
        wrapped += 360.0f;
    }
    return wrapped;
}

float updateYaw(float previousYaw, float deltaYaw, float magneticYaw) {
    const float predictedYaw = previousYaw + deltaYaw;
    // Correct along the shortest arc, including when yaw crosses south.
    const float correction = wrapSignedDegrees(magneticYaw - predictedYaw);
    return wrapSignedDegrees(predictedYaw + FILTER_GAIN * correction);
}

int headingToPage(float heading) {
    const float needleAngle = (INVERT_ROTATION ? -heading : heading) + NORTH_OFFSET_DEG;
    const float wrappedAngle = wrapUnsignedDegrees(needleAngle);
    // Express the angle in pages and round to the nearest frame.
    const float page = wrappedAngle * PAGE_COUNT / 360.0f;
    return static_cast<int>(floorf(page + 0.5f)) % PAGE_COUNT;
}

// Pin revision: battery ADC on D1, USB sense on D8, matrix data on D6.
// R27 pulls the GPIO2 high at reset. Keep MPU INT on RTC GPIO4.
constexpr int USB_SENSE = 8, CELL_ADC = 3;
bool usbPresent = false, gaugeActive = false, dimNeedle = false;
uint32_t gaugeStart = 0;
int cellMv = 0, bars = 0;

void updatePower(uint32_t now) {
    static uint32_t lastRead = 0, edgeTime = 0;
    static bool candidate = false;
    bool raw = digitalRead(USB_SENSE);
    if (raw != candidate) {
        candidate = raw;
        edgeTime = now;
    }
    if (now - edgeTime >= 100) usbPresent = candidate;
    if (cellMv && now - lastRead < 250) return;
    lastRead = now;
    int sum = 0;
    for (int i = 0; i < 16; ++i) sum += analogReadMilliVolts(CELL_ADC);
    int reading = sum / 8; // Two equal 100k resistors
    cellMv = cellMv ? (3 * cellMv + reading) / 4 : reading;
    if (cellMv < 3400) dimNeedle = true;
    if (cellMv > 3550) dimNeedle = false;
    // Approximate terminal voltage only. Characterise with the actual pack.
    const int threshold[] = {2800, 3550, 3720, 3850, 4020};
    while (bars < 5 && cellMv >= threshold[bars] + 25) ++bars;
    while (bars > 0 && cellMv < threshold[bars-1] - 25) --bars;
}

bool shaken(uint32_t now) {
    static float gravity[3];
    static int axis = -1, sign = 0, hits = 0;
    static uint32_t start = 0, last = 0, previous = 0;
    if (!previous || now - previous > 100) {
        for (int i=0; i<3; ++i) gravity[i] = accel[i];
        hits = 0;
    }
    previous = now;
    if (now - start > 600) hits = 0;
    float delta[3];
    int strongest = 0;
    for (int i=0; i<3; ++i) {
        delta[i] = accel[i] - gravity[i];
        gravity[i] += delta[i] * 0.12f;
        if (fabsf(delta[i]) > fabsf(delta[strongest])) strongest = i;
    }
    if (!hits) axis = strongest;
    if (fabsf(delta[axis]) < 14746 || (hits && now - last < 55)) return false;
    int direction = delta[axis] > 0 ? 1 : -1;
    if (hits && direction == sign) return false;
    if (!hits) start = now;
    sign = direction;
    last = now;
    if (++hits < 3) return false;
    hits = 0;
    return true;
}

void showGauge(uint32_t elapsed) {
    strip.clear();
    for (int i=0; i<5; ++i) {
        unsigned color = bars == 1 ? 0x300000 : bars < 4 ? 0x241000 : 0x002800;
        if (i >= bars) {
            if (!usbPresent || i != bars || elapsed % 600 >= 300) continue;
            color = 0x001020;
        }
        strip.setPixelColor(19+i, color);
        strip.setPixelColor(36-i, color);
    }
    strip.show();
}

void showPage(int pageIndex) {
    strip.clear();
    const LEDState* page = pages[pageIndex];
    for (int i = 0; i < pageSizes[pageIndex]; ++i) {
        uint32_t color = page[i].color;
        if (dimNeedle) color = (color & 0xfefefe) >> 1;
        strip.setPixelColor(page[i].index, color);
    }
    strip.show();
}

bool sampleHeading() {
    const unsigned long sampleMs = millis();
    const float elapsedSeconds = (sampleMs - lastSampleMs) / 1000.0f;
    lastSampleMs = sampleMs;

    // Calibration and tilt equations from test_code/tilt_compensated_compass.
    constexpr float accelerationScale = 0.9856242992436526f;
    const float ax = ((accel[0] * (9.80665f / 16384.0f)) / 9.18f - 0.010905625125521179f) * accelerationScale;
    const float ay = ((accel[1] * (9.80665f / 16384.0f)) / 9.18f - 0.010651179442952907f) * accelerationScale;
    const float az = ((accel[2] * (9.80665f / 16384.0f)) / 9.18f - 0.19526042676085076f) * accelerationScale;

    const float gx = rate[0] / 32.8f - 0.615929629765635f;
    const float gy = rate[1] / 32.8f - 0.6302535746439056f;
    const float gz = rate[2] / 32.8f - 0.5070676486907786f;

    const float rollA = atan2f(ay, sqrtf(az * az + ax * ax)) * RAD_TO_DEG;
    const float pitchA = atan2f(ax, sqrtf(az * az + ay * ay)) * RAD_TO_DEG;
    if (haveTilt) {
        rollC = FILTER_GAIN * rollA + (1.0f - FILTER_GAIN) * (rollC + gx * elapsedSeconds);
        pitchC = FILTER_GAIN * pitchA + (1.0f - FILTER_GAIN) * (pitchC - gy * elapsedSeconds);
    } else {
        rollC = rollA;
        pitchC = pitchA;
        haveTilt = true;
    }


    // Align the QMC5883L axes with the MPU6050.
    const int mxRaw = -field[1];
    const int myRaw = field[0];
    const int mzRaw = field[2];
    if (mxRaw == 0 && myRaw == 0 && mzRaw == 0) {
        return false;
    }

    const float mx = (mxRaw - 420.22925575347176f) * 0.0005607758372217362f;
    const float my = (myRaw + 123.0861110707151f) * 0.0005433158914455471f;
    const float mz = (mzRaw + 7.118115484549207f) * 0.0005600810581960728f;

    const float rollRad = rollC * DEG_TO_RAD;
    const float pitchRad = pitchC * DEG_TO_RAD;
    const float sinRoll = sinf(rollRad);
    const float cosRoll = cosf(rollRad);
    const float sinPitch = sinf(pitchRad);
    const float cosPitch = cosf(pitchRad);
    const float mxHorizontal = mx * cosPitch - (my * sinRoll + mz * cosRoll) * sinPitch;
    const float myHorizontal = my * cosRoll - mz * sinRoll;

    if (mxHorizontal == 0.0f && myHorizontal == 0.0f) {
        return false;
    }
    const float yawM = atan2f(myHorizontal, mxHorizontal) * RAD_TO_DEG;
    if (!isfinite(yawM)) {
        return false;
    }

    if (haveHeading) {
        yawC = updateYaw(yawC, -gz * elapsedSeconds, yawM);
    } else {
        yawC = wrapSignedDegrees(yawM);
        haveHeading = true;
    }
    return true;
}

bool writeReg(uint8_t addr, uint8_t reg, uint8_t value) {
    Wire.beginTransmission(addr);
    Wire.write(reg);
    Wire.write(value);
    return Wire.endTransmission() == 0;
}

bool readRegs(uint8_t addr, uint8_t reg, uint8_t *data, size_t n) {
    Wire.beginTransmission(addr);
    Wire.write(reg);
    if (Wire.endTransmission(false) != 0 || Wire.requestFrom(addr, n) != n) return false;
    for (size_t i = 0; i < n; ++i) {
        int v = Wire.read();
        if (v < 0) return false;
        data[i] = v;
    }
    return true;
}

bool startSensor(bool motion) {
    uint8_t id;
    if (motion) {
        // 1 kHz / 10, +/-2 g, +/-1000 dps. Latched active-high INT clears on status read.
        return readRegs(MPU, 0x75, &id, 1) && id == 0x68 &&
               writeReg(MPU, 0x38, 0) && writeReg(MPU, 0x6C, 0) &&
               writeReg(MPU, 0x6B, 1) && writeReg(MPU, 0x1A, 3) &&
               writeReg(MPU, 0x19, 9) && writeReg(MPU, 0x1B, 0x10) &&
               writeReg(MPU, 0x1C, 0) && writeReg(MPU, 0x37, 0x22) &&
               writeReg(MPU, 0x38, 1);
    }
    // QMC5883L: enable DRDY, 512x oversampling, +/-8 G, 100 Hz continuous.
    return writeReg(QMC, 0x0B, 1) && writeReg(QMC, 0x0A, 0) &&
           writeReg(QMC, 0x09, 0x19) && readRegs(QMC, 0x09, &id, 1) && id == 0x19;
}

void serviceSensor(Sensor &s, bool motion, uint32_t now) {
    if (now - s.lastBlink >= 50) digitalWrite(s.led, LOW);
    const char *name = motion ? "MPU6050" : "QMC5883L";
    if (!s.online) {
        if (now - s.lastInit < 1000) return;
        s.lastInit = now;
        s.online = startSensor(motion);
        s.lastReady = now;
        Serial.printf("%s %s\n", name, s.online ? "configured" : "init failed");
        return;
    }
    volatile bool &edge = motion ? imuEdge : magEdge;
    noInterrupts();
    bool pending = edge;
    edge = false;
    interrupts();
    if (now - s.lastReady > 300) {
        Serial.printf("%s timeout\n", name);
        s.stop();
        return;
    }
    if (!pending && !digitalRead(motion ? MPU_INT : MAG_DRDY)) return;
    uint8_t b[15], status;
    if (motion) {
        if (!readRegs(MPU, 0x3A, b, 15)) { s.stop(); Serial.println("MPU read failed"); return; }
        if (!(b[0] & 1)) return;
        for (int i = 0; i < 3; ++i) {
            int j = i * 2;
            accel[i] = int16_t((b[j+1] << 8) | b[j+2]);
            rate[i] = int16_t((b[j+9] << 8) | b[j+10]);
        }
    } else {
        if (!readRegs(QMC, 6, &status, 1) || !readRegs(QMC, 0, b, 6)) {
            s.stop(); Serial.println("QMC read failed"); return;
        }
        if (!(status & 1) || (status & 2)) return;
        for (int i = 0; i < 3; ++i) field[i] = int16_t((b[2*i+1] << 8) | b[2*i]);
    }
    s.received(now);
}

// IP5306-I2C. The XIAO and MPU run from the separate cell branch.
// R27 holds the strap high at reset. U7 translates a low to a KEY press.
constexpr uint8_t IP = 0x75, KEY_GPIO = 2;
constexpr uint32_t QUIET_MS = 60000;
uint32_t activity, lastPowerCheck, lastKey, bootTime;
bool railConfigured = false, keyUsed = false;

void pressKey() {
    pinMode(KEY_GPIO, OUTPUT_OPEN_DRAIN);
    digitalWrite(KEY_GPIO, LOW);
    delay(100);
    digitalWrite(KEY_GPIO, HIGH);
    pinMode(KEY_GPIO, INPUT);
    lastKey = millis();
    keyUsed = true;
}

bool editIP(uint8_t reg, uint8_t mask, uint8_t bits) {
    uint8_t before, after;
    if (!readRegs(IP, reg, &before, 1)) return false;
    uint8_t want = (before & ~mask) | (bits & mask);
    if (want == before) return true;
    return writeReg(IP, reg, want) && readRegs(IP, reg, &after, 1) && after == want;
}

bool configureRail() {
    // SYS_CTL1 double-click shutdown, no single-click toggle, low-cell cutoff.
    // SYS_CTL0 boost on, charge off, stay on, allow button shutdown.
    return editIP(1, 0xA1, 0x01) && editIP(0, 0x33, 0x23);
}

void serviceRail(uint32_t now) {
    if (now - lastPowerCheck < 1000) return;
    lastPowerCheck = now;
    if (cellMv < 3100) {
        if (railConfigured) {
            strip.clear();
            strip.show();
            editIP(0, 0x02, 0);
        }
        railConfigured = false;
    } else {
        bool ok = configureRail();
        if (!ok && (!keyUsed || now - lastKey >= 10000)) {
            pressKey();
            delay(100);
            ok = configureRail();
        }
        if (ok && !railConfigured) {
            strip.clear();
            strip.show();
        }
        railConfigured = ok;
    }
    if (!railConfigured) {
        digitalWrite(LED_PIN, LOW);
        displayedPage = -1;
        gaugeActive = false;
    }
}

void recordMotion(uint32_t now) {
    static int baseline[3];
    static bool initial = true;
    bool moved = initial;
    for (int i=0; i<3; ++i) {
        if (abs(int(accel[i]) - baseline[i]) > 1600 || abs(int(rate[i])) > 400)
            moved = true;
    }
    if (moved) {
        for (int i=0; i<3; ++i) baseline[i] = accel[i];
        activity = now;
        initial = false;
    }
}

bool armMotion() {
    // Leave the accelerometer active. Disable data-ready and the gyros,
    // reset the high-pass filter, then latch motion on INT until status read.
    uint8_t status;
    if (!writeReg(MPU, 0x38, 0) || !writeReg(MPU, 0x6B, 0) ||
        !writeReg(MPU, 0x6C, 7) || !writeReg(MPU, 0x1A, 0) ||
        !writeReg(MPU, 0x1C, 0)) return false;
    delay(20);
    if (!writeReg(MPU, 0x1C, 1) || !writeReg(MPU, 0x1F, 80) ||
        !writeReg(MPU, 0x20, 5) || !writeReg(MPU, 0x37, 0x22) ||
        !readRegs(MPU, 0x3A, &status, 1) || !writeReg(MPU, 0x38, 0x40) ||
        !readRegs(MPU, 0x38, &status, 1) || status != 0x40) return false;
    delay(20);
    return !digitalRead(MPU_INT);
}

void sleepIfQuiet(uint32_t now) {
    if (!imu.online || now - imu.lastReady > 200 || gaugeActive || usbPresent ||
        digitalRead(USB_SENSE) || now - activity < QUIET_MS) return;
    activity = now;
    bool armed = armMotion();
#ifdef ARDUINO_ARCH_ESP32
    if (armed && esp_deep_sleep_enable_gpio_wakeup(
            1ULL << MPU_INT, ESP_GPIO_WAKEUP_GPIO_HIGH) == ESP_OK) {
        if (railConfigured) {
            strip.clear();
            strip.show();
        }
        digitalWrite(LED_PIN, LOW);
        digitalWrite(MAG_LED, LOW);
        digitalWrite(MPU_LED, LOW);
        writeReg(QMC, 0x09, 0);
        if (editIP(0, 0x03, 0x01)) {
            pressKey();
            delay(150);
            pressKey();
        }
        // A new latched motion event during shutdown wakes us immediately.
        esp_deep_sleep_start();
    }
#else
    (void)armed;
#endif
    // Never go to sleep with a failed sensor transaction or a stuck INT.
    imu.stop();
    imu.lastInit = now - 1000;
}


void setup() {
    pinMode(KEY_GPIO, INPUT);
    digitalWrite(LED_PIN, LOW);
    pinMode(LED_PIN, OUTPUT);
    pinMode(USB_SENSE, INPUT);
    Serial.begin(115200);
    pinMode(MPU_LED, OUTPUT);
    pinMode(MAG_LED, OUTPUT);
    imu.stop();
    mag.stop();
    pinMode(MPU_INT, INPUT_PULLDOWN);
    pinMode(MAG_DRDY, INPUT_PULLDOWN);
    attachInterrupt(MPU_INT, onImu, RISING);
    attachInterrupt(MAG_DRDY, onMag, RISING);
    Wire.begin(6, 7, 400000);
    Wire.setTimeOut(10);
    strip.begin();
    strip.setBrightness(BRIGHTNESS);
    strip.clear();
    updatePower(millis());
    lastPowerCheck = millis() - 1000;
    serviceRail(millis());
    bootTime = activity = millis();
    imu.lastInit = mag.lastInit = millis() - 1000;
}

void loop() {
    const uint32_t now = millis();
    uint32_t previousImu = imu.lastReady;
    serviceSensor(imu, true, now);
    updatePower(now);
    if (imu.fresh && imu.lastReady != previousImu) recordMotion(now);
    if (usbPresent) activity = now;
    sleepIfQuiet(now);
    serviceRail(now);
    static uint32_t lastGaugeDraw = 0;
    if (imu.fresh && imu.lastReady != previousImu && railConfigured && now - bootTime >= 1200 && shaken(now) && !gaugeActive && cellMv >= 3100) {
        gaugeActive = true;
        gaugeStart = now;
        lastGaugeDraw = now - 100;
    }
    serviceSensor(mag, false, now);
    if (!railConfigured) { delay(1); return; }
    if (gaugeActive && (now - gaugeStart >= 3000 || cellMv < 3100)) {
        gaugeActive = false;
        strip.clear();
        strip.show();
    }
    if (gaugeActive || usbPresent || cellMv < 3100) {
        if (gaugeActive && now - lastGaugeDraw >= 100) {
            showGauge(now - gaugeStart);
            lastGaugeDraw = now;
        } else if (!gaugeActive && displayedPage >= 0) {
            strip.clear();
            strip.show();
        }
        displayedPage = -1;
        haveTilt = haveHeading = false;
        delay(1);
        return;
    }
    if (!imu.online || !mag.online || now - imu.lastReady > 200 || now - mag.lastReady > 200) {
        haveTilt = haveHeading = false;
        if (displayedPage >= 0) {
            strip.clear(); strip.show(); displayedPage = -1;
        }
    } else if (imu.fresh && mag.fresh && now - lastSampleMs >= SAMPLE_DELAY_MS) {
        imu.fresh = mag.fresh = false;
        if (sampleHeading()) {
            int page = headingToPage(yawC);
            // Refresh periodically if the LED supply restarted while the MCU stayed on.
            static uint32_t lastDraw = 0;
            if (page != displayedPage || now - lastDraw >= 1000) {
                showPage(page);
                displayedPage = page;
                lastDraw = now;
            }
            Serial.printf("yawC:%.2f,page:%d\n", yawC, page);
        }
    }
    delay(1);
}
