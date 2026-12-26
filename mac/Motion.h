// Pure motion controller. Time is monotonic milliseconds and distances are Mac screen points.
#include <math.h>
typedef struct {
    long long start,last,until,travel,lastFrame,turnTime,nextShake,downAt;
    int row,index,dir,turns,reverse,dragged,scroll;
    unsigned buttons;
    double speed,peak;
} Motion;
static const int durations[]={192,66,40,170,78,83,165,53,37,37,39,75,90,96,95,42};
static void play(Motion *m,int r,long long t,int delay){
    m->row=r;m->index=0;m->start=t;m->last=t;m->until=t+delay;
}
static void step(Motion *m,long long t,double dx,double dy,unsigned buttons,int calm){
    const double d=hypot(dx,dy);
    const unsigned newPress=buttons & ~m->buttons;
    const double dt=fmax(1,fmin(60,t-m->lastFrame));
    m->lastFrame=t;
    m->speed+=(16*d/dt-m->speed)*(1-exp(-dt/52.));
    if(newPress&7){
        m->downAt=t;m->dragged=0;
        play(m,(newPress&4)||((buttons&3)==3)?10:(newPress&2)?9:8,t,450);
    }else if(m->scroll&&!calm){
        m->reverse=m->scroll<0;
        if(m->row!=15||t>=m->until)play(m,15,t,504);
        m->last=t;
    }else if(d>.15&&(m->row==6||m->row==5)&&t>=m->until)play(m,7,t,590);
    m->scroll=0;m->buttons=buttons;
    if(!(buttons&1))m->dragged=0;
    if(d>.15){
        m->last=m->travel=t;
        if((buttons&1)&&d>1)m->dragged=1;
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
    int frame=(int)((t-m->start)/durations[m->row]%12);
    if(m->row==1||m->row==2)m->index=192+(m->row-1)*48+(int)((t-m->start)*4/durations[m->row]%48);
    else m->index=m->row*12+((m->row==15&&m->reverse)?11-frame:frame);
}
