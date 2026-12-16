// calibrated accelerometer with my calibration values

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
  UL = 1;
  LL = -1;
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

  Serial.print("x:");
  Serial.print(Ax);
  Serial.print(",y:");
  Serial.print(Ay);
  Serial.print(",z:");
  Serial.print(Az);
  Serial.print(",UL:");
  Serial.print(UL);
  Serial.print(",LL:");
  Serial.println(LL);
  delay(50);
}
