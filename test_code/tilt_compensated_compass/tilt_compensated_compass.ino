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
float rollG=0;
float yawG=0;
float pitchG = 0;
float deltaRoll = 0;
float deltaPitch = 0;
float deltaYaw = 0;
float alpha=.1;
int tStart = millis();
float rollCrad;
float pitchCrad;
float MxCalH; 
float MyCalH;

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
    const float axOffset = 0.010905625125521179;
    const float ayOffset = 0.010651179442952907;
    const float azOffset = 0.19526042676085076;
    const float axScale = 0.9856242992436526;
    const float ayScale = 0.9856242992436526;
    const float azScale = 0.9856242992436526;

    const float gxOffset = -0.615929629765635;
    const float gyOffset = 0.6302535746439056;
    const float gzOffset = 0.5070676486907786;
    
    const float mxOffset = 420.22925575347176;
    const float myOffset = -123.0861110707151;
    const float mzOffset = -7.118115484549207;
    const float mxScale = 0.0005607758372217362;
    const float myScale = 0.0005433158914455471;
    const float mzScale = 0.0005600810581960728;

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

AxRaw = a.acceleration.x/9.18;
AyRaw = a.acceleration.y/9.18;
AzRaw = a.acceleration.z/9.18;

GxRaw = g.gyro.x;
GyRaw = g.gyro.y;
GzRaw = g.gyro.z;

MxRaw= -compass.getY(); // allignment offsets compesation between the MPU6050 and QMC5883L
MyRaw= compass.getX(); // allignment offsets compesation between the MPU6050 and QMC5883L
MzRaw= compass.getZ();

calibrateSensors();

rollA = atan2(AyCal,sqrt(AzCal*AzCal + AxCal*AxCal))*180/PI;
pitchA = atan2(AxCal,sqrt(AzCal*AzCal + AyCal*AyCal))*180/PI;

deltaRoll = GxCal*(millis()-tStart)/1000;
deltaPitch = -GyCal*(millis()-tStart)/1000;
deltaYaw = -GzCal*(millis()-tStart)/1000;
tStart = millis();

rollG = rollG + deltaRoll;
pitchG = pitchG + deltaPitch;
yawG = yawG + deltaYaw;

rollC = alpha*(rollA)+ (1-alpha)*(rollC+deltaRoll);
pitchC = alpha*(pitchA)+ (1-alpha)*(pitchC+deltaPitch);

rollCrad = rollC*PI/180;
pitchCrad = pitchC*PI/180;

MxCalH = MxCal*cos(pitchCrad) 
          -MyCal*sin(rollCrad)*sin(pitchCrad)
            -MzCal*cos(rollCrad)*sin(pitchCrad);
MyCalH = MyCal*cos(rollCrad) 
          -MzCal*sin(rollCrad);


yawM = atan2(MyCalH,MxCalH)*180./PI;
yawC = alpha*(yawM)+ (1-alpha)*(yawC+deltaYaw);

Serial.print("UL:");Serial.print(90);Serial.print(",");
Serial.print("LL:");Serial.print(-90);Serial.print(",");

// Serial.print("rollA:");Serial.print(rollA);Serial.print(",");
// Serial.print("AxCal:");Serial.print(AxCal);Serial.print(",");
// Serial.print("AyCal:");Serial.print(AyCal);Serial.print(",");
// Serial.print("AzCal:");Serial.print(AzCal);Serial.print(",");

// Serial.print("GyCal:");Serial.print(GyCal);Serial.print(",");
// Serial.print("GxCal:");Serial.println(GxCal);


Serial.print("rollC:");Serial.print(rollC);Serial.print(",");
Serial.print("pitchC:");Serial.print(pitchC);Serial.print(",");
Serial.print("yawc:");Serial.println(yawC);//Serial.print(",");

// Serial.print(',');
// Serial.print(AyCal);
// Serial.print(',');
// Serial.print(AzCal);
// Serial.print(',');
// Serial.print(GxCal);
// Serial.print(',');
// Serial.print(GyCal);
// Serial.print(',');
// Serial.print(GzCal);
// Serial.print(',');
// Serial.print(MxCal);
// Serial.print(',');
// Serial.print(MyCal);
// Serial.print(',');
// Serial.println(MzCal);
delay(100);
}



