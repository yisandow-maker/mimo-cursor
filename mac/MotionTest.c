// Exercise the exact same motion controller as the macOS app without accessing the display or real devices.
#include "Motion.h"
#include "GuideFrames.h"
#include <stdio.h>
#define REQUIRE(x) do{if(!(x)){printf("Fail at %d\n",__LINE__);return 1;}}while(0)
int main(void){
    for(int p=0;p<PetCount;p++)for(int page=0;page<2;page++){
        Motion test={.dog=petPlush[p],.catRest=petRest[p]&&!petPlush[p]};
        int total=0;
        for(int s=0;s<24;s++)total+=artHeights[p][s];
        REQUIRE(total==sheetRows(&test));
        int limit=page?240:sheetRows(&test)*12;
        int seen=0;
        for(int i=0;i<guideCount(p,page);i++){
            int id=guideID(p,page,i);
            REQUIRE(!(seen&(1<<id)));seen|=1<<id;
            for(int t=0;t<6336;t++){
                int frame=guideFrame(p,page,id,t);
                if(!page&&id==1){
                    int band=t/1584,phase=t*4/66%48,legacy=frame;
                    REQUIRE(!resolveStride(&legacy,0)&&legacy==192+phase);
                    REQUIRE(resolveStride(&frame,1)==(band<3));
                    REQUIRE(frame==(band==3?192:band*48)+phase);
                }
                else if(!page&&id>=19)REQUIRE(frame>=576+36*(id-19)&&frame<576+36*(id-18));
                else if(!page&&petTug[p]&&id==13)REQUIRE(frame>=540&&frame<576);
                else REQUIRE(frame>=0&&frame<limit);
            }
        }
    }
    REQUIRE(extraFrame(10,2,11)==StrideStart-1);
    REQUIRE(walkBand(0,16)==0&&walkBand(1,16)==1);
    REQUIRE(walkBand(1,29)==1&&walkBand(2,29)==2);
    REQUIRE(walkBand(2,60)==2&&walkBand(3,60)==3);
    int widths[]={52,68,84,104},rates[]={10,22,44,105};
    for(int p=0;p<PetCount;p++)for(int w=0;w<4;w++)for(int ms=8;ms<=32;ms*=2){
        Motion g={.slot=p+1,.dog=petPlush[p],.catRest=petRest[p]&&!petPlush[p],.width=widths[w]};
        long long t=1000;
        for(int b=0;b<4;b++){
            for(int elapsed=0;elapsed<2000;elapsed+=ms){
                int last=(int)g.phase;
                step(&g,t+=ms,rates[b]*ms*.001*widths[w]/68.,0,0,0);
                if(elapsed>800){
                    REQUIRE(g.row==1&&g.band==b);
                    REQUIRE(g.index==walkFrame(b,(int)g.phase));
                }
                if(g.row==1)REQUIRE(((int)g.phase-last+48)%48<=3);
            }
        }
        REQUIRE(g.right);
        step(&g,t+160,0,0,0,0);REQUIRE(g.row==0);
        step(&g,t+200,-1,0,0,1);REQUIRE(g.row==0);
    }
    Motion slow={.width=68};
    for(int t=1000;t<3500;t+=20){
        step(&slow,t,t%100?0:1,0,0,0);
        REQUIRE(slow.row==1&&slow.index>=StrideStart&&slow.index<StrideStart+48);
    }
    REQUIRE(slow.right);
    for(int t=3500;t<=3700;t+=100)step(&slow,t,-1,0,0,0);
    REQUIRE(!slow.right);
    puts("PASS: four strides across pets, sizes and frame rates, slow turn, stop and reduced motion");
    for(int p=0;p<PetCount;p++){
        Motion base={.slot=p+1,.dog=petPlush[p],.catRest=petRest[p]&&!petPlush[p]};
        for(int id=19;id<19+clipCount[p];id++)if(manualOnly[p][id]){
            Motion gag=base;
            int c=id-16;
            scene(&gag,c,0,1);
            step(&gag,1980,0,0,0,0);REQUIRE(gag.index==extraFrame(c,1,6));
            step(&gag,2760,0,0,0,0);REQUIRE(gag.index==extraFrame(c,2,0));
            step(&gag,3539,0,0,0,0);REQUIRE(gag.index==extraFrame(c,2,11));
            step(&gag,3540,0,0,0,0);REQUIRE(!gag.rest);
            scene(&gag,c,4000,1);
            step(&gag,5650,1,0,0,0);REQUIRE(!gag.rest&&!gag.preview);
        }
        for(int ticket=0;ticket<5*idleCount[p];ticket++){
            Motion q=base;q.roll=ticket;
            step(&q,29999,0,0,0,0);REQUIRE(q.rest==0);
            int c=ticket<4*idleCount[p]?idleScene[p][ticket/4]:-1;
            step(&q,30000,0,0,0,0);REQUIRE(q.rest==c);
            if(c<0){q.roll=0;step(&q,60000,0,0,0,0);REQUIRE(q.rest==-1);}
            if(c<3)continue;
            REQUIRE(!manualOnly[p][c+16]);
            int offset=576+(c-3)*36, ms=petTimes[p][c+16];
            REQUIRE(q.index==offset);
            step(&q,30624,0,0,0,0);REQUIRE(q.index==offset+12);
            step(&q,30704,0,0,0,0);REQUIRE(q.index==offset+12+80/ms%12);
            step(&q,32544,0,0,0,0);REQUIRE(q.index==offset+12+1920/ms%12);
            step(&q,60000,1,0,0,0);REQUIRE(q.index==offset+24);
            step(&q,60312,1,0,0,0);
            REQUIRE(!q.rest&&q.row==1&&q.index>=StrideStart&&q.index<StrideStart+48);
            scene(&q,c,61000,1);
            step(&q,61208,1,0,0,0);REQUIRE(q.index==offset+31);
        }
    }
    puts("PASS: roster, idle tickets, manual clips, interruption, wake and guide");
    Motion pull={.dog=1,.tug=1};
    step(&pull,0,0,0,1,0);
    for(int i=1;i<=6;i++)step(&pull,i*10,1,0,1,0);
    REQUIRE(pull.row==13&&pull.right&&pull.index==540);
    step(&pull,360,-3,0,1,0);REQUIRE(pull.right&&pull.index==552);
    step(&pull,1368,-20,0,1,0);REQUIRE(!pull.right&&pull.index==552);
    step(&pull,1370,0,0,0,0);REQUIRE(pull.row!=13&&pull.index<540);
    puts("PASS: native guides, limp drag, release, all actions and cursor frames");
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
    m.right=0; // Test ordinary strips here. Right-facing lettering uses the final two rows.
    for(int i=0;i<16;i++){
        play(&m,i,22000,3000);for(int j=0;j<2000;j+=5){step(&m,22000+j,0,0,0,0);
            REQUIRE((m.index>=0&&m.index<288)||(i==1&&m.index>=StrideStart&&m.index<StrideStart+144));}
    }
    Trail trail={0};
    for(int special=0;special<=1;special++){
        Motion cat={.catRest=special};
        REQUIRE(sheetRows(&cat)==(special?37:31));
        play(&cat,18,1000,960);
        for(int f=0;f<60;f++){
            step(&cat,1000+16*f,0,0,0,0);
            REQUIRE(cat.index==(special?360:288)+f);
        }
        cat.right=1;
        play(&cat,14,2200,1140);step(&cat,2200,0,0,0,0);
        REQUIRE(cat.index==sheetRows(&cat)*12-12);
        for(int j=0;j<10;j++){
            cat=(Motion){.catRest=special,.roll=j};
            step(&cat,29999,0,0,0,0);REQUIRE(cat.row==6);
            step(&cat,30000,0,0,0,0);
            if(!special||j>=8){REQUIRE(cat.row==6);continue;}
            int offset=j<4?0:12;
            REQUIRE(cat.index==312+offset);
            for(int k=0;k<24;k++){
                step(&cat,30624+160*k,0,0,0,0);
                REQUIRE(cat.index==288+offset+k%12);
            }
            step(&cat,35000,3,0,0,0);REQUIRE(cat.index==336+offset);
            step(&cat,35312,0,0,0,0);REQUIRE(!cat.rest);
        }
    }
    puts("PASS: cat atlas bounds, pounces, mirrored text, 30s idle, both rest loops and interruption");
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
    Motion dog={.dog=1,.chase=1,.tug=1};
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
