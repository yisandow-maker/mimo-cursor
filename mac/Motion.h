// Pure motion controller. Time is monotonic milliseconds and distances are Mac screen points.
#include <math.h>
#ifndef __OBJC__
#include "Catalog.h"
#endif

// Interpolate the recent pointer path. Catch up quickly at slow speeds.
// Keep a bounded separation so the toy and dog share one transparent panel.
typedef struct {double x,y; long long t;} Sample;
typedef struct {Sample history[16];int count;double side;} Trail;
static Sample follow(Trail *path,double x,double y,long long t,int immediate,int right){
    Sample now={x,y,t},p=now;
    Sample *s=path->history;
    int n=path->count;
    if(n&&t-s[n-1].t>200)n=0;
    double dt=n?t-s[n-1].t:16;
    double side=right?-1:1;
    if(!n||immediate)path->side=side;
    else path->side+=(side-path->side)*(1-exp(-dt/68.));
    if(n==16){for(int j=1;j<16;j++)s[j-1]=s[j];n--;}
    s[n++]=now;path->count=n;
    if(immediate)return now;
    long long target=t-110;
    for(int j=n-2;j>=0;j--){
        if(s[j].t<=target&&s[j+1].t>s[j].t){
            double a=(target-s[j].t)/(double)(s[j+1].t-s[j].t);
            p.x=s[j].x+(s[j+1].x-s[j].x)*a;p.y=s[j].y+(s[j+1].y-s[j].y)*a;
            break;
        }
        p=s[j];
    }
    double distance=hypot(p.x-x,p.y-y);
    double k=distance>115?115/distance:fmin(1,distance/45);
    p.x=x+(p.x-x)*k;p.y=y+(p.y-y)*k;
    return p;
}
typedef struct {
    long long start,last,until,travel,lastFrame,turnTime,nextShake,downAt;
    int row,index,dir,turns,reverse,dragged,scroll;
    unsigned buttons;
    double speed,peak;
    int dog,catRest,slot,tug,chase,right,rest,preview,exitFrame,roll;
    long long began,leave,burst,cooldown;
    double sprint,dragX,dragY;
    int width,band;
    double phase,walkSpeed,turnDX;
} Motion;
static int slideFrame(long long t){return t<300?(int)(t/25):12+(int)((t-300)/42%24);}
// The dog has two extra 48-frame strips.
static int jumpStart(const Motion *m){return m->dog?456:m->catRest?360:288;}
static int labelStart(const Motion *m){return jumpStart(m)+60;}
static inline int sheetRows(const Motion *m){return labelStart(m)/12+2;}
static const int durations[]={192,66,40,170,78,83,165,53,37,37,39,75,90,96,95,42};
static void play(Motion *m,int r,long long t,int delay){
    m->rest=m->preview=0;
    m->row=r;m->index=0;m->start=t;m->last=t;m->until=t+delay;
}
// Extras are indexed within the current pet, beyond the built-in animation range.
// Reserve all eight optional clips even when the current pack has fewer.
enum { ExtraStart=576, StrideStart=ExtraStart+8*36 };
enum { SlideStart=540 };
static int walkFrame(int band,int phase){
    return (band==3?192:StrideStart+48*band)+phase;
}
// Map virtual walking frames back to the local PNG. Missing short steps
// on a legacy pack keep the same foot phase on walking.png.
static int resolveStride(int *frame,int hasStrides){
    if(*frame<StrideStart)return 0;
    *frame-=StrideStart;
    if(hasStrides)return 1;
    *frame=walkFrame(3,*frame%48);
    return 0;
}
// Windows Trail.AdvanceFeet uses the same overlapping speed bands in units
// of a 68-point companion. Keep the phase when changing stride or running.
static int walkBand(int previous,double speed){
    if(speed<(previous==0?17:13))return 0;
    if(speed<(previous<=1?31:25))return 1;
    if(speed<(previous<=2?64:52))return 2;
    return 3;
}
static void advanceFeet(Motion *m,double dt){
    double speed=m->walkSpeed*68/(m->width?m->width:68);
    m->band=walkBand(m->band,speed);
    double hz=m->row==2?fmin(2.5,1.85+m->speed*.035):
              fmin(1.65,1.26+fmax(0,speed-40)*.0016);
    m->phase=fmod(m->phase+.048*hz*dt,48.);
    m->index=m->row==2?240+(int)m->phase:walkFrame(m->band,(int)m->phase);
}
static int extraFrame(int choice,int phase,int f){return ExtraStart+(choice-3)*36+phase*12+f;}
// Hand approaches, the cat blushes, then bolts. No looping idle or get-up strip.
enum { PrankDuration=2760+12*65 };
static int prankFrame(int sceneId,long long age){
    int k=age<1200?(int)(age/100):age<2760?12+(int)((age-1200)/130):
          age<PrankDuration?24+(int)((age-2760)/65):35;
    return extraFrame(sceneId,k/12,k%12);
}
// Input resumes from the
// corresponding exit pose even if the dog was still getting up.
static void scene(Motion *m,int choice,long long t,int preview){
    m->rest=choice;m->began=t;m->preview=preview;m->leave=-1;
}
static int resting(Motion *m,long long t,int moved,int calm){
    int pet=m->slot-1;
    int count=pet>=0?idleCount[pet]:(m->dog||m->catRest?2:0);
    if(!count&&!m->preview)return 0;
    if(calm&&!m->preview)m->rest=0;
    if(moved&&m->rest<0)m->rest=0;
    if(!calm&&!m->rest&&!moved&&!m->buttons&&t-m->last>=30000)
        scene(m,m->roll<4*count?(pet>=0?idleScene[pet][m->roll/4]:1+m->roll/4):-1,t,0);
    if(m->rest<=0)return 0;
    long long age=t-m->began;
    if(pet>=0&&m->rest>=3&&manualOnly[pet][m->rest+16]){
        if(moved||age>=PrankDuration){play(m,0,t,0);return 0;}
        m->row=16;m->index=prankFrame(m->rest,age);return 1;
    }
    int limit=4600;
    if(m->leave<0&&(moved||(m->preview&&age>=limit))){
        m->leave=m->preview&&age>=limit?m->began+limit:t;
        m->exitFrame=age<624?11-(int)(age/52):0;
    }
    m->row=m->rest>=3?16:15+m->rest;
    if(m->leave>=0){
        int f=m->exitFrame+(int)((t-m->leave)/26);
        if(f>=12){play(m,0,t,0);return 0;}
        m->index=m->rest>=3?extraFrame(m->rest,2,f):336+(m->rest-1)*12+f;
    }else if(m->rest>=3){
        m->index=age<624?extraFrame(m->rest,0,(int)(age/52)):extraFrame(m->rest,1,(int)((age-624)/petTimes[pet][m->rest+16]%12));
    }else if(age<624)m->index=312+(m->rest-1)*12+(int)(age/52);
    else if(m->dog&&m->rest==1)m->index=408+(int)((age-624)/40%48);
    else m->index=288+(m->rest-1)*12+(int)((age-624)/160%12);
    return 1;
}
static void step(Motion *m,long long t,double dx,double dy,unsigned buttons,int calm){
    const double d=hypot(dx,dy);
    const int moved=d>.01;
    const unsigned newPress=buttons & ~m->buttons;
    const double dt=fmax(1,fmin(60,t-m->lastFrame));
    m->lastFrame=t;
    // Slow mouse movement can arrive as one point every six display ticks.
    // Filter that quantization separately from the fast run/pounce detector.
    if(t-m->travel>200){m->walkSpeed=0;m->turnDX=0;m->band=0;}
    m->walkSpeed+=(1000*d/dt-m->walkSpeed)*(1-exp(-dt/180.));
    m->speed+=(16*d/dt-m->speed)*(1-exp(-dt/52.));
    if(newPress&7){
        m->downAt=t;m->dragged=0;
        play(m,(newPress&4)||((buttons&3)==3)?10:(newPress&2)?9:8,t,450);
    }else if(m->scroll&&!calm){
        int right=m->scroll<0;
        if(m->row!=15||t>=m->until)play(m,15,t,m->chase?768:504);
        else if(m->chase){
            if(right!=m->reverse)m->start=t-(800-(t-m->start)%768)%768;
            m->until=m->start+((t-m->start+100)/768+1)*768;
        }
        m->reverse=right;
        m->last=t;
    }else if(moved&&(m->row==6||m->row==5)&&t>=m->until)play(m,7,t,590);
    int scrolled=m->scroll!=0;
    m->scroll=0;m->buttons=buttons;
    if(resting(m,t,moved||buttons||scrolled,calm))return;
    if(!(m->tug&&(buttons&1))){
        if(dx*m->turnDX<0)m->turnDX=0;
        m->turnDX+=dx;
        if(fabs(m->turnDX)>2){m->right=m->turnDX>0;m->turnDX=0;}
    }
    if(!calm&&!buttons&&!scrolled&&m->row<=2&&t>=m->until){
        if(t-m->burst>165){m->burst=t;m->sprint=0;}
        if(d<220)m->sprint+=d;
        if(m->sprint>210&&m->speed>19&&t>=m->cooldown){
            play(m,18,t,960);m->cooldown=t+8000;m->sprint=0;
        }
    }else m->sprint=0;
    if(!(buttons&1))m->dragged=0;
    if(m->tug&&(buttons&1)){
        if(newPress&1)m->dragX=m->dragY=0;
        else{m->dragX+=dx;m->dragY+=dy;}
        if(!m->dragged&&fabs(m->dragX)+fabs(m->dragY)>=6){
            if(fabs(m->dragX)>=3)m->right=m->dragX>0;
            m->dragged=1;m->dragX=0;
        }
        if(m->dragged){
            if(fabs(m->dragX)>=14)m->right=m->dragX>0;
            if(m->right==(m->dragX>0))m->dragX=0;
            if(m->row!=13)play(m,13,t,0);
            m->last=t;m->turns=0;m->index=SlideStart+slideFrame(t-m->start);
            return;
        }
    }
    if(moved){
        m->last=m->travel=t;
        if(!m->tug&&(buttons&1)&&d>1)m->dragged=1;
        if(fabs(dx)>=2){
            int sign=dx<0?-1:1;
            if(t-m->turnTime>550){m->turns=0;m->peak=0;}
            if(m->dir==-sign&&t-m->turnTime>50){m->turns++;m->turnTime=t;}
            m->dir=sign;m->peak=fmax(m->peak,d*16/dt);
            if(m->turns>=4&&!calm&&!buttons&&t>m->nextShake){
                play(m,m->peak>30?11:12,t,m->peak>30?900:1080);
                m->nextShake=t+1600;m->turns=0;
            }
        }
    }
    if(buttons)m->last=t;
    if(t>=m->until){
        long long still=t-m->last;
        int r=m->dragged?13:t-m->travel<125&&!calm?(m->speed>(m->row==2?9:16)?2:1):
              still>=13000?6:still>=12000?5:still>=3600?3:0;
        if(r!=m->row){m->row=r;m->start=t;}
    }
    if(m->dog&&m->row==19){
        long long age=t-m->start;
        m->index=age<996?60+(int)(age/83):age<3200?(m->right?516:72)+(int)((age-996)/165%12):84+(int)((age-3200)/53%12);
        return;
    }
    if(m->row==18){m->index=jumpStart(m)+(int)((t-m->start)/16%60);return;}
    if(m->chase&&m->row==15){m->index=360+(int)((t-m->start)/16%48);return;}
    if(m->row==1||m->row==2){advanceFeet(m,dt);return;}
    int frame=(int)((t-m->start)/durations[m->row]%12);
    m->index=m->row*12+((m->row==15&&m->reverse)?11-frame:frame);
    if(m->right&&(m->row==6||m->row==14))
        m->index=labelStart(m)+(m->row==6?0:12)+frame;
}
