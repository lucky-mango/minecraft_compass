#include <Adafruit_MPU6050.h>
#include <Adafruit_NeoPixel.h>
#include <Adafruit_Sensor.h>
#include <QMC5883LCompass.h>
#include <Wire.h>
#include <math.h>

constexpr int LED_PIN = 3;
constexpr int LED_COUNT = 56;
constexpr int BRIGHTNESS = 50;
// Display orientation relative to the calibrated sensor axes.
constexpr bool INVERT_ROTATION = true;
constexpr float NORTH_OFFSET_DEG = 0.0f;
constexpr float FILTER_GAIN = 0.1f;
constexpr unsigned long SAMPLE_DELAY_MS = 100;

Adafruit_NeoPixel strip(LED_COUNT, LED_PIN, NEO_GRB + NEO_KHZ800);
Adafruit_MPU6050 mpu;
QMC5883LCompass compass;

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
bool imuReady = false;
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

void showPage(int pageIndex) {
    strip.clear();
    const LEDState* page = pages[pageIndex];
    for (int i = 0; i < pageSizes[pageIndex]; ++i) {
        strip.setPixelColor(page[i].index, page[i].color);
    }
    strip.show();
}

bool sampleHeading() {
    sensors_event_t acceleration, gyro, temperature;
    if (!mpu.getEvent(&acceleration, &gyro, &temperature)) {
        return false;
    }

    const unsigned long sampleMs = millis();
    const float elapsedSeconds = (sampleMs - lastSampleMs) / 1000.0f;
    lastSampleMs = sampleMs;

    // Calibration and tilt equations from test_code/tilt_compensated_compass.
    constexpr float accelerationScale = 0.9856242992436526f;
    const float ax = (acceleration.acceleration.x / 9.18f - 0.010905625125521179f) * accelerationScale;
    const float ay = (acceleration.acceleration.y / 9.18f - 0.010651179442952907f) * accelerationScale;
    const float az = (acceleration.acceleration.z / 9.18f - 0.19526042676085076f) * accelerationScale;

    const float gx = gyro.gyro.x * RAD_TO_DEG - 0.615929629765635f;
    const float gy = gyro.gyro.y * RAD_TO_DEG - 0.6302535746439056f;
    const float gz = gyro.gyro.z * RAD_TO_DEG - 0.5070676486907786f;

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

    compass.read();
    // Align the QMC5883L axes with the MPU6050.
    const int mxRaw = -compass.getY();
    const int myRaw = compass.getX();
    const int mzRaw = compass.getZ();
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

void setup() {
    Serial.begin(115200);
    strip.begin();
    strip.setBrightness(BRIGHTNESS);
    strip.clear();
    strip.show();

    imuReady = mpu.begin();
    if (!imuReady) {
        Serial.println("MPU6050 initialization failed");
        return;
    }

    mpu.setI2CBypass(true);
    compass.init();
    mpu.setGyroRange(MPU6050_RANGE_1000_DEG);
    delay(100);
}

void loop() {
    if (imuReady && sampleHeading()) {
        const int page = headingToPage(yawC);
        if (page != displayedPage) {
            showPage(page);
            displayedPage = page;
        }

        Serial.print("yawC:");
        Serial.print(yawC);
        Serial.print(",page:");
        Serial.println(displayedPage);
    }

    delay(SAMPLE_DELAY_MS);
}
