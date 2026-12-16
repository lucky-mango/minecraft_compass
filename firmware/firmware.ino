// ====================================================================
// DISCLAIMER:
// This code is provided as-is for educational and experimental 
// purposes only. The author makes no representations or warranties of 
// any kind concerning the safety, suitability, or accuracy of this 
// code. Use at your own risk. The author assumes no liability for any 
// damages, system failures, security breaches, or network issues 
// resulting from the use or implementation of this script.
// ====================================================================
#include <Adafruit_MPU6050.h>
#include <Adafruit_Sensor.h>
#include <Wire.h>
#include <QMC5883LCompass.h>
float AxRaw,AyRaw,AzRaw,GxRaw,GyRaw,GzRaw,MxRaw,MyRaw,MzRaw;
float AxCal,AyCal,AzCal,GxCal,GyCal,GzCal,MxCal,MyCal,MzCal;
float rollA,pitchA,yawM,rollC,pitchC,yawC;
float rollG = 0;
float pitchG =0 ;
float yawG = 0;
float deltaRoll = 0;
float deltaPitch = 0;
float deltaYaw = 0;
float alpha = .2;
float rollCrad;
float pitchCrad;

float MxCalH; 
float MyCalH;
int tStart =millis();
Adafruit_MPU6050 mpu;
QMC5883LCompass compass;

void setup() {
  // put your setup code here, to run once:
Serial.begin(115200);
mpu.begin();
mpu.setI2CBypass(true);
compass.init();
mpu.setGyroRange(MPU6050_RANGE_1000_DEG);
delay(100);
}

void calibrateSensors() {
    // const float axOffset = -0.014522729897004982;
    // const float ayOffset = 0.0162441893780938;
    // const float azOffset = 0.0617740692152865;
    // const float axScale = 0.9811999998480155;
    // const float ayScale = 0.9811999998480155;
    // const float azScale = 0.9811999998480155;
    // // const float gxOffset = 0.005729577951308232;
    // // const float gyOffset = 1.664442394855042;
    // // const float gzOffset = 0.3093972093706445;
    // // const float mxOffset = 36.802696992870324;
    // // const float myOffset = -34.98402169804933;
    // // const float mzOffset = -128.2861052412435;
    // // const float mxScale = 0.0005441138401794706;
    // // const float myScale = 0.0005545823370057073;
    // // const float mzScale = 0.0005620091673726818;

    const float axOffset = -0.0032909615848841778;
    const float ayOffset = 0.01689463583497741;
    const float azOffset = 0.12679626907894925;
    // const float axScale = 0.9718436915409003;
    // const float ayScale = 0.9718436915409003;
    // const float azScale = 0.9718436915409003;
    // const float gxOffset = 0.014323944878270583;
    // const float gyOffset = 1.8220057885160181;
    // const float gzOffset = 0.3093972093706445;
    // const float mxOffset = 19.088605173892688;
    // const float myOffset = -68.9725715100617;
    // const float mzOffset = 59.143645014381605;
    // const float mxScale = 0.0006490753655490891;
    // const float myScale = 0.0006474853767863041;
    // const float mzScale = 0.0006484360962419992;


    // const float axOffset = 0.038727720151787715;
    // const float ayOffset = 0.023207457403944365;
    // const float azOffset = 0.0654325785491463;
    const float axScale = 0.9702922118996499;
    const float ayScale = 0.9702922118996499;
    const float azScale = 0.9702922118996499;
    const float gxOffset = 0.014323944878270583;
    const float gyOffset = 1.6730367617820041;
    const float gzOffset = 0.3896113006889598;
    const float mxOffset = -14.361056149753495;
    const float myOffset = -56.77307266738205;
    const float mzOffset = -34.60373827699004;
    const float mxScale = 0.000573597482973243;
    const float myScale = 0.000566813240703011;
    const float mzScale = 0.0005675882720269235;

    AxCal = (AxRaw - axOffset) * axScale;
    AyCal = (AyRaw - ayOffset) * ayScale;
    AzCal = (AzRaw - azOffset) * azScale;
    GxCal = GxRaw*180/PI - gxOffset;
    GyCal = GyRaw*180/PI - gyOffset;
    GzCal = GzRaw*180/PI - gzOffset;
    MxCal = (MxRaw - mxOffset) * mxScale;
    MyCal = (MyRaw - myOffset) * myScale;
    MzCal = (MzRaw - mzOffset) * mzScale;
 
    AxCal = (AxRaw - axOffset) * axScale;
    AyCal = (AyRaw - ayOffset) * ayScale;
    AzCal = (AzRaw - azOffset) * azScale;
    GxCal = GxRaw*180/PI - gxOffset;
    GyCal = GyRaw*180/PI - gyOffset;
    GzCal = GzRaw*180/PI - gzOffset;
    MxCal = (MxRaw - mxOffset) * mxScale;
    MyCal = (MyRaw - myOffset) * myScale;
    MzCal = (MzRaw - mzOffset) * mzScale;
}

void loop() {
  // put your main code here, to run repeatedly:
compass.read();
sensors_event_t a, g, temp;
mpu.getEvent(&a, &g, &temp);

AxRaw = a.acceleration.x;
AyRaw = a.acceleration.y;
AzRaw = a.acceleration.z;

GxRaw = g.gyro.x;
GyRaw = g.gyro.y;
GzRaw = g.gyro.z;

MxRaw= -compass.getY(); // allignment offsets compesation between the MPU6050 and QMC5883L
MyRaw= compass.getX(); // allignment offsets compesation between the MPU6050 and QMC5883L
MzRaw= compass.getZ();

calibrateSensors();

rollA = atan2(AyCal,sqrt(AzCal*AzCal + AxCal*AxCal))*180/PI;
pitchA = atan2(AxCal,sqrt(AzCal*AzCal + AyCal*AyCal))*180/PI;

deltaRoll = GxCal*(millis()-tStart)/1000.;
deltaPitch = -GyCal*(millis()-tStart)/1000.;
deltaYaw = -GzCal*(millis()-tStart)/1000.;
tStart = millis();

rollG = rollG + deltaRoll;
pitchG = pitchG + deltaPitch;
yawG = yawG + deltaYaw;

rollC = alpha*(rollA) + (1-alpha)*(rollC+deltaRoll);
pitchC = alpha*(pitchA) + (1-alpha)*(pitchC+deltaPitch);

rollCrad = rollC*PI/180;
pitchCrad = pitchC*PI/180;

MxCalH = MxCal*cos(pitchCrad) -MyCal*sin(rollCrad)*sin(pitchCrad)-MzCal*cos(rollCrad)*sin(pitchCrad);
MyCalH = MyCal*cos(rollCrad) - MzCal*sin(rollCrad);

yawM = atan2(MyCalH,MxCalH)*180./PI;
yawM=int(yawM +360)%360;
if (abs(yawM-yawC)>300){
  yawC=yawM;
}
if (abs(yawM-yawC)<=300){
yawC = alpha*(yawM) + (1-alpha)*(yawC + deltaYaw);
}

Serial.print("pitchA:");Serial.print(pitchA);Serial.print(',');
Serial.print("pitchG:");Serial.print(pitchG);Serial.print(',');
Serial.print("pitchC:");Serial.print(pitchC);Serial.print(',');
// Serial.print("LL:");Serial.print(-90);Serial.print(',');
// Serial.print("UL:");Serial.println(90);

// Serial.print("rollC:");Serial.print(rollC);Serial.print(',');
// Serial.print("pitchC:");Serial.print(pitchC);Serial.print(',');
// Serial.print("yawC:");Serial.print(yawC);Serial.print(',');
Serial.print("LL:");Serial.print(-90);Serial.print(',');
Serial.print("UL:");Serial.println(90);

delay(100);
}