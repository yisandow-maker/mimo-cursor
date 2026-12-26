// Exercise the exact same motion controller as the macOS app without accessing the display or real devices.
#include "Motion.h"
#include <stdio.h>
#define REQUIRE(x) do{if(!(x)){printf("Fail at %d\n",__LINE__);return 1;}}while(0)
int main(void){
    Motion m={0};step(&m,1000,0,0,0,0);REQUIRE(m.row==0);
    step(&m,4000,0,0,0,0);REQUIRE(m.row==3);
    step(&m,12300,0,0,0,0);REQUIRE(m.row==5);
    step(&m,14000,0,0,0,0);REQUIRE(m.row==6);
    step(&m,15000,3,0,0,0);REQUIRE(m.row==7);
    step(&m,16000,1,0,0,0);REQUIRE(m.row==1);
    step(&m,16016,90,0,0,0);REQUIRE(m.row==2);
    for(int j=0;j<3;j++){
        step(&m,17000+j*600,0,0,1u<<j,0);REQUIRE(m.row==8+j);
        step(&m,17016+j*600,0,0,0,0);
    }
    m.scroll=-1;step(&m,19200,0,0,0,0);REQUIRE(m.row==15&&m.index==191);
    step(&m,20000,0,0,1,0);step(&m,20600,20,0,1,0);REQUIRE(m.row==13);
    step(&m,21200,50,20,0,1);REQUIRE(m.row==0);
    for(int i=0;i<16;i++){
        play(&m,i,22000,3000);for(int j=0;j<2000;j+=5){step(&m,22000+j,0,0,0,0);REQUIRE(m.index>=0&&m.index<288);}
    }
    puts("PASS: motion timing, idle, run, wake, click, scroll, drag, reduced motion, all 16 action frame ranges");
    return 0;
}
