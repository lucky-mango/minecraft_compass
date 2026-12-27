// Host-only Arduino stubs. No hardware or sensor physics are simulated.
#include <cassert>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <algorithm>
#define ARDUINO_ISR_ATTR
#define ARDUINO_ARCH_ESP32 1
#define HIGH 1
#define LOW 0
#define NEO_GRB 0
#define NEO_KHZ800 0
#define INPUT_PULLDOWN 0
#define INPUT 2
int analogReadMilliVolts(int pin){assert(pin==3);return 1900;}
#define OUTPUT 1
#define OUTPUT_OPEN_DRAIN 3
#define RISING 1
#define DEG_TO_RAD (3.141592653589793/180)
#define RAD_TO_DEG (180/3.141592653589793)
static uint32_t ticks=1000;
uint32_t millis(){return ticks;}
bool pins[32]={};
int keyPresses=0;
void digitalWrite(int pin, bool x){
 if(pin==2&&!x)keyPresses++;
 pins[pin]=x;
}
int digitalRead(int pin){return pins[pin];}
void noInterrupts(){}
void interrupts(){}
void pinMode(int,int){}
void attachInterrupt(int,void(*)(),int){}
void delay(int n){ticks+=n;}
struct {void begin(int){} void println(const char*){} void printf(const char*,...){} } Serial;
struct Adafruit_NeoPixel{
 unsigned pixels[56]={};
 Adafruit_NeoPixel(int n,int,int){assert(n==56);}
 static unsigned Color(int r,int g,int b){return r<<16|g<<8|b;}
 void begin(){} void show(){} void setBrightness(int b){assert(b==255);}
 void clear(){memset(pixels,0,sizeof pixels);}
 void setPixelColor(int i,unsigned x){assert(i>=0&&i<56);pixels[i]=x;}
};
struct {
 int reg,addr,idx,shortAddr=-1,fail=-1,magStatus=1,imuStatus=1;
 void begin(int,int,int){} void setTimeOut(int){}
 void beginTransmission(int a){addr=a;reg=-1;}
 int ip[2]={0xbe,0xec},enable=0;
 void write(int x){
  if(reg==-1)reg=x;
  else if(addr!=fail){
   if(addr==0x75){assert(reg<=1);ip[reg]=x;}
   if(addr==0x68&&reg==0x38)enable=x;
  }
 }
 int endTransmission(bool stop=true){return addr==fail;}
 size_t requestFrom(int a,size_t n){idx=0;return a==shortAddr&&n>1?n-1:n;}
 int read(){
  int i=idx++;
  if(addr==0x75)return ip[reg];
  if(addr==0x68){
   if(reg==0x38)return enable;
   if(reg==0x75)return 0x68;
   if(reg==0x3a)return i==0?imuStatus:(i==5?64:0);
  }else{
   if(reg==9)return 0x19;
   if(reg==6)return magStatus;
   if(reg==0)return i==1?4:0;
  }
  assert(false);return 0;
 }
} Wire;
#include "../../firmware_v5/firmware_v5.ino"
void sample(uint32_t t){ticks=t;onImu();onMag();loop();}
int main(){
 setup();loop();assert(imu.online&&mag.online);
 sample(1100);assert(pins[5]&&pins[20]&&displayedPage>=0);
 sample(1149);assert(pins[5]&&pins[20]);
 sample(1150);assert(!pins[5]&&!pins[20]);
 sample(1349);assert(!pins[5]&&!pins[20]);
 sample(1350);assert(pins[5]&&pins[20]);
 Wire.magStatus=3;sample(1600);assert(!pins[20]&&pins[5]&&displayedPage<0);
 Wire.magStatus=1;sample(1651);assert(!mag.online);
 sample(1900);sample(2100);assert(mag.online);sample(2110);assert(imu.online&&mag.online&&displayedPage>=0);
 Wire.shortAddr=QMC;sample(2120);assert(!mag.online&&!pins[20]&&imu.online&&displayedPage<0);
 Wire.shortAddr=MPU;sample(2130);assert(!imu.online&&!pins[5]);
 Wire.shortAddr=-1;Wire.fail=QMC;sample(3200);assert(imu.online&&!mag.online);
 Wire.fail=-1;sample(4300);sample(4350);sample(4400);assert(imu.online&&mag.online&&displayedPage>=0);
 Wire.imuStatus=0;sample(4650);assert(!pins[5]&&pins[20]&&displayedPage<0);
 assert(PAGE_COUNT==25);
 int peak=0,active=0,maxChannels=0;
 for(int i=0;i<PAGE_COUNT;i++){
  assert(headingToPage(-360.0f*i/PAGE_COUNT)==i);showPage(i);
  int sum=0,n=0,channels=0;
  for(auto px:strip.pixels){n+=px!=0;for(int j=0;j<3;j++){int c=px>>8*j&255;sum+=c;channels+=c!=0;}}
  peak=std::max(peak,sum);active=std::max(active,n);maxChannels=std::max(maxChannels,channels);
 }
 assert(peak==4600 && active==10 && maxChannels==22);
 pins[8]=true;sample(4800);sample(4920);
 assert(usbPresent && displayedPage==-1 && bars==3);
 accel[0]=0;assert(!shaken(5200));
 accel[0]=23000;assert(!shaken(5270));
 accel[0]=-23000;assert(!shaken(5340));
 accel[0]=23000;assert(shaken(5410));
 showGauge(0);assert(strip.pixels[19] && strip.pixels[36] && strip.pixels[22]);
 showGauge(350);assert(!strip.pixels[22]);
 pins[8]=false;sample(5500);sample(5620);assert(!usbPresent);
 assert(LED_PIN==21 && CELL_ADC==3 && USB_SENSE==8);
 assert(MPU_INT==4 && MAG_DRDY==10 && MPU_LED==5 && MAG_LED==20);
 assert(std::abs(updateYaw(179,0,-179)-179.2)<0.001);
 assert(railConfigured && keyPresses==0 && Wire.ip[0]==0xaf && Wire.ip[1]==0x4d);
 assert(armMotion() && Wire.enable==0x40);
 pins[4]=true;assert(!armMotion());pins[4]=false;
 Wire.fail=MPU;assert(!armMotion());Wire.fail=-1;
 assert(startSensor(true) && Wire.enable==1);
 Wire.fail=IP; ticks=8000;serviceRail(ticks);
 assert(!railConfigured && keyPresses==1 && pins[2] && displayedPage==-1);
 ticks=9000;serviceRail(ticks);assert(keyPresses==1);
 Wire.fail=-1;ticks=10000;serviceRail(ticks);assert(railConfigured);
 cellMv=3050;ticks=12000;serviceRail(ticks);
 assert(!railConfigured && !(Wire.ip[0]&2) && keyPresses==1);
 cellMv=3800;ticks=14000;serviceRail(ticks);
 assert(railConfigured);
 activity=14000;imu.online=true;imu.lastReady=ticks=73999;
 sleepIfQuiet(ticks);assert(!slept);
 pins[8]=true;imu.lastReady=ticks=74000;
 sleepIfQuiet(ticks);assert(!slept);
 pins[8]=false;imu.lastReady=ticks=74001;
 sleepIfQuiet(ticks);
 assert(slept && keyPresses==3 && pins[2] && !pins[21] && Wire.enable==0x40);
 assert(Wire.ip[0]==0xad);
 printf("PASS 60 s sleep, USB inhibit, GPIO4 wake selection and two KEY presses.\n");
 printf("PASS IP register preservation, KEY recovery, low cell, motion arming and abort.\n");
 printf("PASS pulse timing, ready, short transfers, overflow, timeout, recovery, wrap, 25 pages. Max RGB sum %d active pixels %d active channels %d\n",peak,active,maxChannels);
}
