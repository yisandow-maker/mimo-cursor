// Only the companion follows this bounded history. Never move or delay the system cursor.
using System;
using System.Drawing;
using System.IO;
sealed class Trail {
    struct Sample {
        public double S,X,Y;
        public Sample(double s,double x,double y){S=s;X=x;Y=y;}
    }
    const int Capacity=384;
    readonly Sample[] path=new Sample[Capacity];
    int first,count;
    Sample Get(int i){return path[(first+i)%Capacity];}
    static double Len(double x,double y){return Math.Sqrt(x*x+y*y);}
    void Push(double x,double y){
        var p=count>0?Get(count-1):new Sample();
        double s=count>0?p.S+Len(x-p.X,y-p.Y):0;
        if(count==Capacity){first=(first+1)%Capacity;count--;}
        path[(first+count++)%Capacity]=new Sample(s,x,y);
    }
    Sample OnPath(double s){
        int l=0,h=count-1;
        if(s<=Get(0).S)return Get(0);
        while(h-l>1){
            int mid=(l+h)/2;
            if(Get(mid).S<=s)l=mid;else h=mid;
        }
        Sample a=Get(l),b=Get(h);
        double k=Math.Min(1,(s-a.S)/Math.Max(.001,b.S-a.S));
        return new Sample(s,a.X+(b.X-a.X)*k,a.Y+(b.Y-a.Y)*k);
    }
    Rectangle screen;
    long last=-1,travel=-1000;
    double priorX,priorY,rate,lead,tau,grace;
    long pending=-1;
    bool waiting,slow,catching;
    long takeoff;
    double origin,flight,entry;
    int stepStart;
    // Use the same recorded path, but take a short independent step into
    // reach. Start and finish at different distances to leave a real pause.
    void CatchUp(long now,long age,Point p,int n,int edge,double end,double dt){
        double reach=.42*n+.32*edge+3;
        double room=(Spacing==0?.20:Spacing==2?.38:.27)*n;
        double trigger=Math.Max(12,room)+Math.Max(0,rate-.05)*100;
        progress=Math.Max(progress,Get(0).S);
        var at=Center(OnPath(progress),screen,n);
        double separation=Len(at.X-p.X,at.Y-p.Y);
        double goal=end-reach;
        if(!catching){
            double start=age>grace?6:trigger;
            if(waiting||separation<reach+start||goal-progress<start)return;
        }
        // Respect corners and retraced segments. Never step backwards just
        // to restore a nominal gap if the wand has come back toward the cat.
        goal=Park(goal,p,n,reach-5);
        if(goal<=progress||separation<reach-5){catching=false;return;}
        if(!catching){
            origin=progress;takeoff=Gait==0?now:now-(long)dt;
            flight=Math.Min(440,290+(goal-origin)*1.5);
            entry=Math.Min(2*(goal-origin),Pace*flight/16);
            // Select the reach once per step. Keep the same pose series
            // through acceleration and braking, then lead with the other paw.
            double length=(goal-origin+rate*flight)*68/n;
            walkBand=length<11?0:length<20?1:length<46?2:3;
            stepStart=stepStart==0?24:0;
            catching=true;
        }
        double u=Math.Min(1,(now-takeoff)/flight);
        double ease=u*u*(3-2*u);
        // Carry some velocity through a fast-to-slow transition. A folded
        // path can expose a distant target suddenly, so bound a single step.
        double aim=origin+(goal-origin)*ease+entry*u*(1-u)*(1-u);
        progress=Math.Min(progress+dt*.55,Math.Max(progress,Math.Min(goal,aim)));
        if(u>=1)catching=false;
    }
    double progress,lookX,stop,launch,coast;
    public int Spacing=1;
    public int Gait {get;private set;}
    public int Phase {get;private set;}
    double stride,pace;
    int walkBand;
    // Logical rows 50..61 are the three short-stride cycles, four rows each.
    public int Row {
        get {return (Gait==2?20:walkBand==3?16:50+walkBand*4)+Phase/12;}
    }
    void AdvanceFeet(double dt,int n){
        if(Gait==2){
            stride=(stride+.048*Math.Min(2.5,1.85+pace*.035)*Math.Min(dt,24))%48;
        }else{
            // Change distance per step, not playback speed. Match the 792 ms
            // walk cycle of the preview even on a 32 ms display timer.
            double speed=pace*62.5*68/n;
            // Overlap neighbouring bands so small changes don't swap poses.
            if(speed<(walkBand==0?17:13))walkBand=0;
            else if(speed<(walkBand<=1?31:25))walkBand=1;
            else if(speed<(walkBand<=2?64:52))walkBand=2;
            else walkBand=3;
            double hz=Math.Min(1.65,1.26+Math.Max(0,speed-40)*.0016);
            stride=(stride+.048*hz*dt)%48;
        }
        Phase=(int)stride;
    }
    long stepTime;
    int duration;
    int size;
    bool parked;
    public double Pace {get;private set;}
    public bool Flip {get;private set;}
    public bool Left {get;private set;}
    public bool Above {get;private set;}
    long lastPaw=-1000;
    double pawMix;
    public void Reset(){last=lastPaw=-1000;}
    public Point Settle(long t,Point wide,Point paw){
        double k=Math.Max(0,Math.Min(1,(t-travel-255)/120.0));
        // Ease away from the I-beam too, so the first slow step cannot
        // teleport from the paw pose back to the trail.
        if(t-lastPaw<350)k=Math.Max(k,pawMix-Math.Max(0,t-lastPaw)/100.0);
        lastPaw=t;pawMix=k;
        k=k*k*(3-2*k);
        return new Point((int)Math.Round(wide.X+(paw.X-wide.X)*k),(int)Math.Round(wide.Y+(paw.Y-wide.Y)*k));
    }
    static Point Center(Sample a,Rectangle b,int n){
        return new Point(Math.Max(b.Left+n/2,Math.Min(b.Right-n/2,(int)Math.Round(a.X))),
            Math.Max(b.Top+n/2,Math.Min(b.Bottom-n/2,(int)Math.Round(a.Y))));
    }
    // If the pointer stops on top of a retraced segment, find space back along that
    // same track once. Do not continuously reorient the cat on short reversals.
    double Park(double s,Point p,int n,double margin){
        var a=Center(OnPath(s),screen,n);
        if(Len(a.X-p.X,a.Y-p.Y)>=margin)return s;
        double min=Math.Max(Get(0).S,s-3*n);
        for(double k=s-3;k>=min;k-=3){
            a=Center(OnPath(k),screen,n);
            if(Len(a.X-p.X,a.Y-p.Y)>=margin+3)return k;
        }
        return s;
    }
    public int HuntFrame=-1;
    long huntStart=-1,ready,fastAt=-1000;
    double burst,spring,landing;
    int fastCount;
    Point aimAt;
    // A real sweep needs several fast samples. Arm once, wait for a brief
    // pause, and use the very same polyline for the leap and the landing.
    bool Hunt(long now,Point p,int n,double target,bool allowed,double delta,double dt){
        HuntFrame=-1;
        if(!allowed||now<ready||now-fastAt>145){burst=0;fastCount=0;}
        if(allowed&&now>=ready&&delta>=1.1*Math.Max(1,dt)){
            if(now-fastAt>55){burst=0;fastCount=0;}
            burst+=delta;fastCount++;fastAt=now;
        }
        if(huntStart<0&&allowed&&now>=ready&&fastCount>=3&&burst>=150
            &&now-travel>=24&&now-travel<85&&target-progress>=.55*n){
            Point cat=Center(OnPath(progress),screen,n);
            double d=Len(cat.X-p.X,cat.Y-p.Y);
            if(d>n*1.12&&d>(target-progress)*.72&&target-progress<6*n){
                spring=progress;landing=target;aimAt=p;
                huntStart=now;ready=now+8000;catching=slow=false;
            }
        }
        if(huntStart<0)return false;
        long age=now-huntStart;
        if(!allowed||Len(aimAt.X-p.X,aimAt.Y-p.Y)>Math.Max(20,n*.48)||age>=960){
            huntStart=-1;launch=progress;parked=false;
            // Resume from the visible pose, even if a click cancels midair.
            travel=now;waiting=false;
            return false;
        }
        HuntFrame=(int)(age/16);
        double t=Math.Max(0,Math.Min(1,(age-496)/240.0));
        double push=t*t*(3-2*t);
        progress=spring+(landing-spring)*push;
        launch=progress;parked=false;
        return true;
    }
    public Point Track(long now,Point p,Rectangle bounds,int n,int edge,bool wand,bool text=false,bool hunt=false){
        double gap=n*.48+edge*.55+2;
        bool fresh=last<0||screen!=bounds||now-last>350||size!=n;
        if(fresh){
            first=count=0;screen=bounds;size=n;progress=0;
            travel=-1000;last=now;launch=0;parked=waiting=false;stride=pace=0;Gait=Phase=0;stepTime=-1000;
            rate=lead=0;tau=48;grace=16;pending=-1;duration=text?235:340;walkBand=0;
            lastPaw=-1000;slow=catching=false;stepStart=0;
            huntStart=-1;fastAt=-1000;fastCount=0;burst=0;
            int sign=p.X+gap+n*.5<bounds.Right?1:-1;
            Push(p.X+sign*gap,p.Y);Push(p.X,p.Y);
            lookX=Get(0).X;Flip=Left=sign<0;Above=false;
        }
        double dt=Math.Min(40,Math.Max(0,now-last));last=now;
        Sample end=Get(count-1);
        // Start on net displacement, never on accumulated jitter. Once moving,
        // keep single-pixel samples but require intent before retracing a segment.
        double dx=p.X-end.X,dy=p.Y-end.Y,distance=Len(dx,dy);
        var before=Get(count-2);
        bool starting=now-travel>grace+duration;
        bool reverse=dx*(end.X-before.X)+dy*(end.Y-before.Y)<0;
        if(distance<1)pending=-1;
        else if(pending<0)pending=now;
        if(distance>=(starting||reverse?6:1)){
            double interval=Math.Max(1,starting?now-pending+dt:now-travel);
            double speed=distance/interval;
            // A long flick should not keep the slow-walk estimator saturated.
            rate=Math.Min(.32,starting?speed:rate+(speed-rate)*(1-Math.Exp(-interval/100)));
            pending=-1;
            double full=Math.Min(96,40+.65*n)*(Spacing==0?.55:Spacing==2?1.55:1);
            double scale=Math.Min(1,rate/.25);
            // Ease out of the long running gap when the pointer slows down.
            lead=Math.Max(full*scale,lead-.24*interval);
            tau=48+38*(1-scale);
            grace=16+Math.Min(184,(1-scale)*(54+1.8/Math.Max(.01,rate)));
            var here=OnPath(progress);
            waiting=Gait==0&&distance<gap&&Len(p.X-here.X,p.Y-here.Y)<gap-1
                &&dx*(here.X-end.X)+dy*(here.Y-end.Y)>0;
            // The returning pointer may pass through a waiting cat. Resume at
            // that intersection instead of doubling back over the same ground.
            if(Gait==0&&end.S-progress>gap+5){
                double k=((here.X-end.X)*dx+(here.Y-end.Y)*dy)/(distance*distance);
                if(k>=0&&k<=1&&Len(end.X+k*dx-here.X,end.Y+k*dy-here.Y)<3)
                    progress=end.S+k*distance;
            }
            Push(p.X,p.Y);end=Get(count-1);travel=now;parked=false;
        }
        double target=Math.Max(Get(0).S,end.S-gap);
        long age=now-travel;
        if(text||age==0){
            slow=!text&&rate<(slow?.165:.135);
            if(!slow)catching=false;
        }
        bool hunting=Hunt(now,p,n,target,hunt&&wand&&!text,age==0?distance:0,dt);
        age=now-travel;
        if(hunting){
            slow=catching=false;
        }else if(slow){
            CatchUp(now,age,p,n,edge,end.S,dt);
            launch=progress;parked=false;
        }else if(age==0){
            double diff=waiting?0:Math.Max(0,target-lead-progress);
            progress+=diff*(1-Math.Exp(-dt/tau));
            launch=progress=Math.Max(Get(0).S,progress);
            duration=text?235:340;
        }else{
            if(!parked){
                stop=waiting?launch:Park(target,p,n,.42*n+edge*(wand?.18:.13));
                coast=Math.Max(0,Math.Min(stop,target-lead)-launch);
                parked=true;
            }
            double k=Math.Max(0,Math.Min(1,(age-grace)/duration));
            double release=k*k*(6+k*(3*k-8));
            progress=launch+coast*(1-Math.Exp(-age/tau)*(1-k*k))
                      +(stop-launch-coast)*release;
        }
        // Estimate pace before rounding. Even a 10 px/s walk has many display
        // frames between visible pixel changes. Clamped edges must stay still.
        var sample=OnPath(progress);
        var c=Center(sample,bounds,n);
        double cx=Math.Max(bounds.Left+n/2,Math.Min(bounds.Right-n/2,sample.X));
        double cy=Math.Max(bounds.Top+n/2,Math.Min(bounds.Bottom-n/2,sample.Y));
        Pace=fresh?0:Len(priorX-cx,priorY-cy)*16/Math.Max(1,dt);
        priorX=cx;priorY=cy;
        if(Math.Abs(c.X-lookX)>=Math.Max(4,n*.06)){
            Flip=c.X>lookX;lookX=c.X;
        }
        if(p.X-c.X>n*.14)Left=true;
        else if(p.X-c.X< -n*.14)Left=false;
        if(p.Y-c.Y>n*.20)Above=true;
        else if(p.Y-c.Y< -n*.20)Above=false;
        if((Gait==0||parked&&age>grace&&Math.Abs(stop-progress)<1)&&Math.Abs(p.X-c.X)>n*.2)Flip=Left;
        pace+=(Pace-pace)*(1-Math.Exp(-dt/55));
        bool arrived=parked&&age>grace&&Math.Abs(stop-progress)<.5;
        if(Pace>.035)stepTime=now;
        if(hunting||slow&&!catching){Gait=0;pace=0;stepTime=-1000;}
        else if(slow){
            stride=(stepStart+24*(now-takeoff)/flight)%48;
            Phase=(int)stride;
            Gait=now==takeoff||now-stepTime>=100?0:1;
        }
        else if(arrived||now-stepTime>=100)Gait=0;
        else if(Gait!=0||pace>=.09){
            bool chase=parked&&age>=grace+32&&rate>=.18&&stop-launch>32&&stop-progress>9;
            Gait=chase||pace>=(Gait==2?8:13)?2:1;
            AdvanceFeet(dt,n);
        }
        return new Point(c.X-n/2,c.Y-n/2);
    }
    static void Check(bool ok){if(!ok)throw new InvalidOperationException("Trail placement");}
    static void TestHunt(){
        var b=new Rectangle(0,0,4000,800);
        foreach(int ms in new[]{8,16,32})
        foreach(int direction in new[]{-1,1})
        foreach(int interval in new[]{0,1,2}){
            var a=new Trail{Spacing=interval};
            var p=new Point(2000,400);
            int first=-1,prevX=0,baseX=0,landX=0;
            for(int t=0;t<=1440;t+=ms){
                if(t>0&&t<=320)p.Offset(2*direction*ms,0);
                var at=a.Track(t,p,b,68,32,true,false,true);
                if(t<=320)Check(a.HuntFrame<0);
                if(a.HuntFrame>=0){
                    if(first<0){first=t;baseX=at.X;}
                    if(t-first<496)Check(at.X==baseX);
                    else Check((at.X-prevX)*direction>=0);
                    if(t-first>=736)landX=at.X;
                    Check(a.HuntFrame<60);
                }
                prevX=at.X;
            }
            Check(first>=344&&first<=384&&Math.Abs(landX-baseX)>30);
            Check((p.X-landX-34)*direction==52&&a.HuntFrame<0);
            for(int t=1440+ms;t<=2080;t+=ms){
                if(t<=1760)p.Offset(-2*direction*ms,0);
                a.Track(t,p,b,68,32,true,false,true);
                Check(a.HuntFrame<0);
            }
        }
        // Interrupt the windup with a click, a fresh move or a text field.
        for(int kind=0;kind<5;kind++){
            var a=new Trail();var p=new Point(2200,400);
            for(int t=0;t<=800;t+=16){
                if(t<=320)p.Offset(kind==3?-5:-32,0);
                if(t==560&&kind==1)p.Offset(-80,0);
                bool text=kind==2&&t>=560;
                a.Track(t,p,b,68,32,!text,text,kind!=4&&(t<560||kind!=0));
                if(t==480)Check((a.HuntFrame>=0)==(kind<3));
                if(t>=560)Check(a.HuntFrame<0);
            }
        }
        using(var writer=new StreamWriter("pounce-path.csv")){
            var a=new Trail();var p=new Point(426,62);
            for(int t=0;t<3200;t+=16){
                if(t>=256&&t<448)p.Offset(-28,0);
                if(t>=1792&&t<2304)p.X=90+(t-1776)*406/512;
                if(t>=2304&&t<2464)p.Offset(-7,0);
                var at=a.Track(t,p,new Rectangle(0,0,536,124),84,32,true,false,true);
                writer.WriteLine("{0},{1},{2},{3},{4},{5},{6},{7}",p.X,at.X,at.Y,a.Gait,a.Phase,a.Row,a.HuntFrame,a.Flip?1:0);
            }
        }
    }
    public static void Test(){
        TestHunt();
        var bounds=new Rectangle(-1920,-200,1920,1080);
        foreach(int n in new[]{52,68,84,104,128,160})
        foreach(int edge in new[]{32,48,64,96}){
            var a=new Trail();long t=0;
            Point p=new Point(-1150,200),at;
            a.Track(0,p,bounds,n,edge,true);
            // A right angle must contain no displaced points or diagonal shortcuts.
            for(int i=0;i<120;i++){
                p.Offset(4,0);at=a.Track(t+=12,p,bounds,n,edge,true);
                Check(at.Y+n/2==p.Y);
                if(i>85)Check(at.X+n/2<p.X&&a.Flip);
            }
            for(int i=0;i<120;i++){
                p.Offset(0,4);at=a.Track(t+=12,p,bounds,n,edge,true);
                Check(at.Y+n/2==200||at.X+n/2==p.X);
                if(i==0)Check(at.Y+n/2==200&&at.X+n/2<p.X);
                if(i>85)Check(at.Y+n/2<p.Y);
            }
            for(int i=0;i<110;i++){
                p.Offset(0,-4);at=a.Track(t+=12,p,bounds,n,edge,true);
                Check(at.X+n/2==p.X);
                if(i>85)Check(at.Y+n/2>p.Y);
            }
            for(int i=0;i<520;i++){
                p.Offset(i%160<80?-4:4,0);at=a.Track(t+=12,p,bounds,n,edge,true);
                if(i>66)Check(at.Y+n/2==p.Y);
            }
            for(int i=0;i<48;i++)a.Track(t+=12,p,bounds,n,edge,true);
            var still=a.Track(t+=12,p,bounds,n,edge,true);
            for(int i=0;i<50;i++){
                var jitter=new Point(p.X+i%2,p.Y-i%2);
                Check(a.Track(t+=12,jitter,bounds,n,edge,true)==still);
            }
            foreach(int x in new[]{bounds.Left,bounds.Right-1})
            foreach(int y in new[]{bounds.Top,bounds.Bottom-1}){
                var corner=new Point(x,y);
                var cur=a.Track(t+=16,corner,bounds,n,edge,true);
                Check(bounds.Contains(new Rectangle(cur,new Size(n,n))));
            }
        }
        // Six sizes, three leads: settle without overshoot, including a mid-run restart.
        foreach(int n in new[]{52,68,84,104,128,160})
        foreach(int spacing in new[]{0,1,2}){
            var a=new Trail{Spacing=spacing};
            Point p=new Point(-500,250),cur=p;
            double gap=n*.48+19.6;
            long t=0;
            for(int i=0;i<=90;i++){
                cur=a.Track(t,p,bounds,n,32,true);
                if(i!=90){p.Offset(-6,0);t+=16;}
            }
            int moving=cur.X+n/2-p.X;
            Check(moving>gap+35);
            var prev=cur;
            bool ran=false;
            for(int i=1;i<=38;i++){
                cur=a.Track(t+i*16,p,bounds,n,32,true);
                Check(cur.X<=prev.X&&cur.X+n/2-p.X>=gap-1);
                if(i==7)Check(cur.X+n/2-p.X>=gap+20&&cur.X+n/2-p.X<moving-10);
                if(i>9&&a.Gait==2)ran=true;
                prev=cur;
            }
            Check(ran&&a.Gait==0&&Math.Abs(cur.X+n/2-p.X-gap)<=1);
            t+=608;
            for(int j=0;j<2;j++){
                for(int i=0;i<55;i++){
                    p.Offset(-5,0);
                    cur=a.Track(t+=16,p,bounds,n,32,true);
                    Check(cur.X<=prev.X);
                    prev=cur;
                }
                for(int i=0;i<15;i++)prev=a.Track(t+=16,p,bounds,n,32,true);
            }
            cur=a.Track(t+=16,p,bounds,n,32,false,true);
            Check(a.Settle(t+400,cur,p)==p);
        }
        // High speed sweeps and jittery frame intervals must not skip a leg cycle.
        foreach(int spacing in new[]{0,1,2}){
            var a=new Trail{Spacing=spacing}; long t=0;
            var b=new Rectangle(0,0,20000,400);
            var p=new Point(18500,200);
            a.Track(0,p,b,68,32,true);
            int previous=0,runs=0;
            for(int i=0;i<210;i++){
                int ms=new[]{8,9,16,7,21,8,33}[i%7];
                if(i<160)p.Offset(-3*ms,0);
                a.Track(t+=ms,p,b,68,32,true);
                int change=(a.Phase-previous+48)%48;
                Check(change<=Math.Ceiling(Math.Min(ms,24)*.12));
                if(a.Gait==2)runs++;
                previous=a.Phase;
            }
            Check(runs>130&&a.Gait==0);
        }
        // Reproduce the old stall around 100 ms after a flick. Each 32 ms
        // window must still cover ground until the final approach.
        foreach(int ms in new[]{8,16,32})
        foreach(int spacing in new[]{0,1,2})
        foreach(bool text in new[]{false,true}){
            var a=new Trail{Spacing=spacing};var p=new Point(3200,400);
            var b=new Rectangle(0,0,4000,800);
            int prevGap=0,window=0;
            for(int t=-640;t<=416;t+=ms){
                if(t<=0)p.Offset(-3*ms,0);
                Point at=a.Track(t+640,p,b,68,32,!text,text);
                int gap=at.X+34-p.X;
                if(t>0)Check(gap<=prevGap&&gap>=52);
                if(t>0&&t<=160&&t%32==0)Check(window-gap>=5&&a.Gait!=0);
                if(t%32==0)window=gap;
                if(t>=384)Check(gap==52&&a.Gait==0);
                prevGap=gap;
            }
        }
        // A flick easing into a slow walk must decelerate without a second burst.
        var mixed=new Trail();
        var field=new Rectangle(0,0,6000,800);
        int lastX=6000;
        for(int t=-640;t<=1600;t+=8){
            int x=2500-(t<=0?t*3:t/25);
            var at=mixed.Track(t+640,new Point(x,400),field,68,32,true);
            Check(at.X<=lastX);
            if(t>=240)Check(mixed.Gait!=2&&lastX-at.X<=5);
            if(t>=800)Check(at.X+34-x>=41&&at.X+34-x<=65);
            lastX=at.X;
        }
        // The wand must alternate between catching up and standing still
        // even as the pointer keeps moving. Text retains its continuous walk.
        foreach(int ms in new[]{8,16,32})
        foreach(int spacing in new[]{0,1,2})
        foreach(bool text in new[]{false,true}){
            var b=new Rectangle(0,0,4000,800);
            var a=new Trail{Spacing=spacing};
            Point start=a.Track(0,new Point(3000,400),b,68,32,!text,text);
            for(int t=ms;t<=1200;t+=ms){
                int j=t/80%2==0?2:-2;
                Check(a.Track(t,new Point(3000+j,400-j),b,68,32,!text,text)==start&&a.Gait==0);
            }
            foreach(int speed in new[]{10,20,40,80,120}){
                a.Reset();int phases=0,previous=0,prevX=4000;
                int rests=0,fastest=0,closest=4000,farthest=0,catches=0;
                bool walking=false;
                Point p=Point.Empty;
                for(int t=0;t<=4800;t+=ms){
                    p=new Point(3000-t*speed/1000,400);
                    var at=a.Track(t,p,b,68,32,!text,text);
                    Check(at.X<=prevX&&at.Y==366);
                    if(t>=1600){
                        if(text){
                            Check(a.Gait==1);
                            phases+=(a.Phase-previous+48)%48;
                            Check(a.Row-a.Phase/12==(speed==10?50:speed==20?54:speed==40?58:16));
                        }else{
                            int gap=at.X+34-p.X;
                            closest=Math.Min(closest,gap);farthest=Math.Max(farthest,gap);
                            if(a.Gait==0&&prevX==at.X)rests+=ms;
                            if(!walking&&a.Gait!=0)catches++;
                            walking=a.Gait!=0;
                            fastest=Math.Max(fastest,(prevX-at.X)*1000/ms);
                        }
                    }
                    previous=a.Phase;prevX=at.X;
                }
                if(text)Check(phases>=188&&phases<=222);
                else{
                    Check(catches>=1&&rests>=400&&fastest>speed*1.5);
                    Check(closest>=41&&closest<=44&&farthest>closest+9&&farthest<88);
                }
                for(int t=4800+ms;t<=5440;t+=ms)
                    prevX=a.Track(t,p,b,68,32,!text,text).X;
                int landed=prevX+34-p.X;
                Check((text?landed==52:landed>=41&&landed<=48)&&a.Gait==0);
            }
        }
        // Slow corners stay on the two segments, with no shortcut. After a
        // reversal through the cat, restart from the intersection.
        foreach(int ms in new[]{8,16,32}){
            var turn=new Trail();var back=new Trail();
            int front=0;
            for(int t=0;t<=8320;t+=ms){
                int d=t/20;
                var p=new Point(2000-Math.Min(160,d),400+Math.Max(0,d-160));
                var q=turn.Track(t,p,field,68,32,true);
                Check(q.Y+34==400||q.X+34==1840);
                if(t>=7000)Check(p.Y-q.Y-34>=40&&p.Y-q.Y-34<68);
                var r=new Point(2000+Math.Abs(160-d),400);
                int center=back.Track(t,r,field,68,32,true).X+34;
                if(t>0)Check(Math.Abs(center-front)<=Math.Ceiling(.55*ms));
                if(t>=7000)Check(r.X-center>=40&&r.X-center<68);
                front=center;
            }
        }
        using(var w=new StreamWriter("trail-path.csv")){
            var a=new Trail();var p=new Point(420,52);
            var b=new Rectangle(0,0,536,104);
            a.Track(0,p,b,68,32,true);
            for(int i=0;i<160;i++){
                if(i%80<40)p.Offset(i<80?-8:8,0);
                Point at=a.Track((i+1)*25,p,b,68,32,true);
                if(i==39)Check(at.X+34-p.X>=135);
                if(i==59)Check(at.X+34-p.X==52);
                if(i>=80)Check(at.X>=118);
                w.WriteLine("{0},{1},{2},{3},{4},{5},{6},{7}",p.X,p.Y,at.X,at.Y,a.Flip?1:0,a.Gait,a.Phase,a.Row);
            }
        }
    }
}
