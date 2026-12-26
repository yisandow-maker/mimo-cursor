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
    Trail trail={0};
    for(int i=0;i<60;i++){
        Sample a=follow(&trail,i*48,0,i*16,0,1);
        REQUIRE(i*48-a.x>=0&&i*48-a.x<=115.01);
    }
    REQUIRE(follow(&trail,2832,0,1100,0,1).x==2832);
    for(int j=0;j<10;j++){
        Motion dog={.dog=1,.roll=j};
        step(&dog,12000,0,0,0,0);REQUIRE(dog.index==60);
        step(&dog,13000,0,0,0,0);REQUIRE(dog.index==72);
        step(&dog,30000,0,0,0,0);
        REQUIRE(dog.index==(j<4?312:j<8?324:72+17000/165%12));
        if(j>=8)continue;
        for(int k=0;k<48;k++){
            step(&dog,30624+40*k,0,0,0,0);
            REQUIRE(dog.index==(j<4?408+k:300+k/4));
        }
        step(&dog,33000,4,0,0,0);REQUIRE(dog.index==(j<4?336:348));
        step(&dog,33313,0,0,0,0);REQUIRE(!dog.rest);
    }
    Motion dog={.dog=1};
    for(int k=0;k<2;k++){
        dog.scroll=k?-1:1;
        for(int i=0;i<48;i++){
            step(&dog,2000+k*900+i*16,0,0,0,0);
            REQUIRE(dog.index==360+i&&dog.reverse==k);
        }
    }
    play(&dog,19,4000,3700);
    for(int i=0;i<3700;i+=16){step(&dog,4000+i,0,0,0,0);REQUIRE(dog.index>=60&&dog.index<96);}
    for(int j=0;j<8;j++)step(&dog,8000+16*j,42,0,0,0);
    REQUIRE(dog.row==18&&dog.index>=456&&dog.index<516);
    step(&dog,8200,0,0,1,0);REQUIRE(dog.row==8);
    scene(&dog,1,8500,1);step(&dog,9124,0,0,0,1);REQUIRE(dog.index==408);
    step(&dog,13420,0,0,0,1);REQUIRE(!dog.rest);
    puts("PASS: dog trail, rest probabilities, 48 tug poses, mirrored chase, bedtime, leap and interruption");
    puts("PASS: motion timing, idle, run, wake, click, scroll, drag, reduced motion, all 16 action frame ranges");
    return 0;
}
