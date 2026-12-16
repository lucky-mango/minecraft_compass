// 1. calibrated accelerometer with my calibration values
// 2. printing pitch and roll using accelerometer
// 3. adding gyro output with drift correction 
// 4. adding a complimentary filter (gyro+acc)

#include <Adafruit_MPU6050.h>
#include <Adafruit_Sensor.h>
#include <Wire.h>

float Ax,Ay,Az; //acceleromter
float Gx,Gy,Gz; //gyro
//calibratiom values for accelerometer
float xMax = 0.99;
float xMin =-1.00;
float yMax = 1.02;
float yMin =-0.98;
float zMax = 1.14;
float zMin =-0.92 ;
int tStart;

int UL,LL;  // UpperLimit and LowerLimit
float rollG=0;
float pitchG=0;
float yawG =0;
float deltaRoll = 0;
float deltaPitch = 0;

float rollComp=0;
float pitchComp=0;

float pitchLP=0;
float rollLP=0;
float pitchRaw,rollRaw;
//Off-sets
//gyro
float gyroXOffset =0;
float gyroYOffset =0;
float gyroZOffset =0;
//accelerometer
float xOffset = (xMax+xMin)/2;
float yOffset = (yMax+yMin)/2;
float zOffset = (zMax+zMin)/2;

float xScale = 2/(xMax-xMin);
float yScale = 2/(yMax-yMin);
float zScale = 2/(zMax-zMin);

Adafruit_MPU6050 mpu;

void calibrateGyro(){
  Serial.println("Calibrating the gyro: keep Stationary");
  delay(1000);
  int i;
  float sumX = 0;
  float sumY = 0;
  float sumZ = 0;
  int numPoints=1000;
  for(i=0;i<numPoints;i+=1){
    sensors_event_t a,g,temp;
    mpu.getEvent(&a,&g,&temp);
    sumX = sumX+g.gyro.x;
    sumY = sumY+g.gyro.y;
    sumZ = sumZ+g.gyro.z;
    delay(10);
  }
  gyroXOffset = sumX/numPoints;
  gyroYOffset = sumY/numPoints;
  gyroZOffset = sumZ/numPoints;

}
void setup() {
  Serial.begin(115200);
  mpu.begin();
  Serial.println("MPU6050 Started !");
  mpu.setAccelerometerRange(MPU6050_RANGE_2_G);
  mpu.setFilterBandwidth(MPU6050_BAND_21_HZ);
  mpu.setGyroRange(MPU6050_RANGE_2000_DEG);
  //set UL and LL
  UL = 90;
  LL = -90;
  calibrateGyro();
  tStart = millis();
}

void loop() {
  sensors_event_t a,g,temp;
  mpu.getEvent(&a,&g,&temp);
  Ax=a.acceleration.x/9.81;
  Ay=a.acceleration.y/9.81;
  Az=a.acceleration.z/9.81;
  Ax=xScale*(Ax-xOffset);
  Ay=yScale*(Ay-yOffset);
  Az=zScale*(Az-zOffset); 

  Gx=-(g.gyro.x-gyroXOffset);//aligning the sign to accelerometer
  Gy=g.gyro.y-gyroYOffset; 
  Gz=g.gyro.z-gyroZOffset;
  rollG = rollG + (millis()-tStart)/1000.*Gx*360./2/PI;
  pitchG = pitchG + (millis()-tStart)/1000.*Gy*360./2/PI;
  yawG =  yawG + (millis()-tStart)/1000.*Gz*360./2/PI;
  deltaRoll= (millis()-tStart)/1000.*Gx*360./2/PI;
  deltaPitch= (millis()-tStart)/1000.*Gy*360./2/PI;
  tStart = millis();

  pitchRaw = atan2(-Ax,sqrt(Ay * Ay + Az * Az)) * 180.0 / PI;
  rollRaw = atan2(-Ay,sqrt(Ax * Ax + Az * Az)) * 180.0 / PI;
  // LowPass Fliter
  pitchLP = .25*pitchLP + .75*pitchRaw; //trust the new data by 25% and the old data 75%
  rollLP = .30*rollLP + .70*rollRaw; //trust the new data by 30% and the old data 70%
  // Complimentary Filter
  rollComp = .15*rollLP +0.85*(rollComp +deltaRoll);
  pitchComp = .15*pitchLP +0.85*(pitchComp +deltaPitch);

  // Serial.print("Gx:");
  // Serial.print(Gx);
  // Serial.print(",Gy:");
  // Serial.print(Gy);
  // Serial.print(",Gz:");
  // Serial.print(Gz);
    
  // Serial.print("rollG:");
  // Serial.print(rollG);
  // Serial.print(",pitchG:");
  // Serial.print(pitchG);
  // Serial.print(",yawG:");
  // Serial.print(yawG);

  Serial.print("rollRaw:");
    Serial.print(rollRaw);
  Serial.print(",rollLP:");
    Serial.print(rollLP);
  // Serial.print(",rollG:");
  //   Serial.print(rollG);
  Serial.print(",rollComp:");
    Serial.print(rollComp);

  Serial.print("pitchRaw:");
    Serial.print(pitchRaw);
  Serial.print(",pitchLP:");
    Serial.print(pitchLP);
  // Serial.print(",pitchG:");
  //   Serial.print(pitchG);
  Serial.print(",pitchComp:");
    Serial.print(pitchComp);

  // Serial.print(",pitchRaw:");
  // Serial.print(rollRaw);
  // Serial.print(",yawRaw:");
  // Serial.println(pitchRaw);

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
  delay(10);
}

