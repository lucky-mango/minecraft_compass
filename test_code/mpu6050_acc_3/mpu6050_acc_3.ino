// 1. calibrated accelerometer with my calibration values
// 2. printing pitch and roll using accelerometer

#include <Adafruit_MPU6050.h>
#include <Adafruit_Sensor.h>
#include <Wire.h>
float Ax,Ay,Az;
float xMax = 0.99;
float xMin =-1.00;
float yMax = 1.02;
float yMin =-0.98;
float zMax = 1.14;
float zMin =-0.92 ;
int UL,LL;  // UpperLimit and LowerLimit
float pitch=0;
float roll=0;
float pitchRaw,rollRaw;

float xOffset = (xMax+xMin)/2;
float yOffset = (yMax+yMin)/2;
float zOffset = (zMax+zMin)/2;

float xScale = 2/(xMax-xMin);
float yScale = 2/(yMax-yMin);
float zScale = 2/(zMax-zMin);

Adafruit_MPU6050 mpu;

void setup() {
  Serial.begin(115200);
  mpu.begin();
  Serial.println("MPU6050 Started !");
  mpu.setAccelerometerRange(MPU6050_RANGE_2_G);
  mpu.setFilterBandwidth(MPU6050_BAND_21_HZ);
  //set UL and LL
  UL = 90;
  LL = -90;
}

void loop() {
  // put your main code here, to run repeatedly:
  sensors_event_t a,g,temp;
  mpu.getEvent(&a,&g,&temp);
  Ax=a.acceleration.x/9.81;
  Ay=a.acceleration.y/9.81;
  Az=a.acceleration.z/9.81;
  
  Ax=xScale*(Ax-xOffset);
  Ay=yScale*(Ay-yOffset);
  Az=zScale*(Az-zOffset); 

  pitchRaw = atan2(-Ax,sqrt(Ay * Ay + Az * Az)) * 180.0 / PI;
  rollRaw = atan2(-Ay,sqrt(Ax * Ax + Az * Az)) * 180.0 / PI;
  // roll = atan2(Ay,Az)*180/PI;
  // pitch = atan2(Ax,Az)*180/PI;

  // LowPass Fliter
  pitch = .77*pitch + .23*pitchRaw; //trust the new data by 22% and the old data 78%
  roll = .77*roll + .23*rollRaw;

  Serial.print("RollRaw:");
  Serial.print(rollRaw);
  Serial.print(",PitchRaw:");
  Serial.print(pitchRaw);
  Serial.print(",Roll:");
  Serial.print(roll);
  Serial.print(",Pitch:");
  Serial.println(pitch);

  // Serial.print(",x:");
  // Serial.print(Ax);
  // Serial.print(",y:");
  // Serial.print(Ay);
  // Serial.print(",z:");
  // Serial.print(Az);
  Serial.print(",UL:");
  Serial.print(UL);
  Serial.print(",LL:");
  Serial.println(LL);
  delay(50);
}
