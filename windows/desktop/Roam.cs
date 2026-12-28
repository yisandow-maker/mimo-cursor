using System;
using System.Drawing;

// For(id) is generated from the individual pet definitions at build time.
sealed partial class RoamProfile {
    public readonly int Min,Max,Pounce,RestPercent,CursorPounce;
    public RoamProfile(int min,int max,int pounce,int rest,int cursorPounce){
        Min=min;Max=max;Pounce=pounce;RestPercent=rest;CursorPounce=cursorPounce;
    }
    public int Delay(Random rng){return rng.Next(Min,Max+1)*1000;}
}

// Motion uses pet centers in physical desktop pixels. Only the final draw uses
// the top-left corner. A route stays on the monitor where roaming was enabled.
sealed class Roam {
    readonly Random rng;
    readonly Rest scene=new Rest();
    readonly bool desktop;
    Rectangle area;
    int size,pet,action,lastScene,radius;
    bool calm,walking,manual,probed;
    Point center,origin,goal,pointer;
    IRoamTarget target;
    RoamProfile profile;
    RoamTarget.Search search;
    RoamTarget.Kind expected;
    long nextSearch;
    Point landing;
    bool spring,leaping;
    public bool Leaping {get{return leaping||parkour>=0;}}
    public bool Escaping {get;private set;}
    public bool Chasing {get;private set;}
    public int CursorOverride=-1;
    long reactionReady;
    bool closeEncounter,aimLocked;
    bool redirected;
    Point startledBy;
    double speed;
    long elapsed,duration,lastTick,nextPlan,nextInteraction;
    public Point At {get{return new Point(center.X-size/2,center.Y-size/2);}}
    public int Row,Frame;
    public bool Flip;
    public bool Walking {get{return walking;}}
    public Roam(Random random,bool desktop=false){rng=random;this.desktop=desktop;}
    public void Reset(){size=0;}

    static double Distance(Point a,Point b){
        double dx=a.X-b.X,dy=a.Y-b.Y;
        return Math.Sqrt(dx*dx+dy*dy);
    }
    // Closest approach along the entire segment, not just its destination.
    static double Clearance(Point a,Point b,Point mouse){
        double x=b.X-a.X,y=b.Y-a.Y,dx=mouse.X-a.X,dy=mouse.Y-a.Y;
        double t=Math.Max(0,Math.Min(1,(dx*x+dy*y)/Math.Max(1,x*x+y*y)));
        dx-=x*t;dy-=y*t;
        return Math.Sqrt(dx*dx+dy*dy);
    }
    Point RandomSpot(){
        return new Point(area.Left+size/2+rng.Next(Math.Max(1,area.Width-size+1)),
                         area.Top+size/2+rng.Next(Math.Max(1,area.Height-size+1)));
    }
    void Start(Rectangle bounds,int n,int skin,bool quiet,long now){
        area=bounds;size=n;pet=skin;calm=quiet;lastTick=now;
        radius=Math.Min(Math.Max(150,n*5/2),Math.Min(area.Width,area.Height)/4);
        center=RandomSpot();
        for(int i=0;i<16&&Distance(center,pointer)<radius;i++)center=RandomSpot();
        nextInteraction=reactionReady=0;
        closeEncounter=false;
        Personality();
        Walk();
    }
    void Personality(){
        profile=RoamProfile.For(Catalog.pets[pet].spec.id);
        lastScene=-1;nextSearch=lastTick+profile.Delay(rng);
    }
    Point Destination(){
        double start=Distance(center,pointer);
        double minimum=Math.Min(radius,start);
        double wanted=size*(3+rng.NextDouble()*7);
        Point best=center;
        double bestScore=double.NegativeInfinity;
        for(int i=0;i<36;i++){
            Point candidate=RandomSpot();
            double gap=Clearance(center,candidate,pointer);
            double end=Distance(candidate,pointer);
            double length=Distance(center,candidate);
            // A mouse that moved on top of the pet should cause an outward
            // escape, even if no full buffer fits on a small display.
            double score=-Math.Abs(length-wanted);
            if(gap+.01<minimum||end<radius)
                score-=100000+(minimum-gap)*100+Math.Max(0,radius-end)*20;
            if(length<size*1.5)score-=size*4;
            if(score>bestScore){best=candidate;bestScore=score;}
        }
        return best;
    }
    void Walk(){
        CancelVisit();
        Route(Destination());
    }
    void CancelVisit(){
        search=null;expected=RoamTarget.Kind.Empty;spring=leaping=false;target=null;
        Escaping=Chasing=false;parkour=-1;
    }
    // Prefer an outward path with room to finish. Along a wall, a tangent
    // is safer than turning straight across the mouse to reach open space.
    Point EscapeGoal(){
        double angle=Math.Atan2(center.Y-pointer.Y,center.X-pointer.X);
        if(center==pointer)angle=rng.NextDouble()*Math.PI*2;
        double distance=size*(3.4+.65*rng.NextDouble());
        double gap=Distance(center,pointer),bestScore=double.NegativeInfinity;
        Point best=center;
        for(int i=0;i<32;i++){
            double a=angle+i*Math.PI/16;
            int x=center.X+(int)Math.Round(distance*Math.Cos(a));
            int y=center.Y+(int)Math.Round(distance*Math.Sin(a));
            var end=new Point(Math.Max(area.Left+size/2,Math.Min(area.Right-size/2,x)),
                              Math.Max(area.Top+size/2,Math.Min(area.Bottom-size/2,y)));
            double loss=gap-Clearance(center,end,pointer);
            double score=Distance(end,pointer)+Distance(center,end)*.4-3*loss;
            if(score>bestScore){best=end;bestScore=score;}
        }
        return best;
    }
    void StartEscape(bool redirect){
        // A pet already walking away can accelerate without flipping twice.
        if(!walking||leaping)Flip=pointer.X>center.X;
        CancelVisit();scene.Reset(0);
        walking=true;Escaping=true;redirected=redirect;
        startledBy=pointer;origin=center;goal=EscapeGoal();
        elapsed=0;
        // Differentiate the short sprint from a normal walk. Smaller pets
        // travel fewer pixels, but take the same number of strides.
        duration=320+(long)(1000*Distance(origin,goal)/(size*5.2));
        reactionReady=lastTick+2400;
        nextSearch=Math.Max(nextSearch,lastTick+3000);
    }
    Point InBounds(Point p){
        return new Point(Math.Max(area.Left+size/2,Math.Min(area.Right-size/2,p.X)),
                         Math.Max(area.Top+size/2,Math.Min(area.Bottom-size/2,p.Y)));
    }
    void StartChase(){
        CancelVisit();scene.Reset(0);
        walking=true;Chasing=true;aimLocked=false;elapsed=0;
        reactionReady=lastTick+2400;
        nextSearch=Math.Max(nextSearch,lastTick+3200);
    }
    bool ChaseStep(long dt){
        // A short pursuit, never an unbounded return to follow mode.
        if(!leaping){
            double distance=Distance(center,pointer);
            if(Math.Abs(pointer.X-center.X)>size*.1)Flip=pointer.X>center.X;
            if(elapsed<620&&(elapsed<260||distance>size*1.3)){
                double stride=size*4.8*Math.Min(1,elapsed/160.0)*dt/1000;
                double advance=Math.Min(stride,Math.Max(0,distance-size*1.18));
                if(advance>.5){
                    center=InBounds(Along(center,pointer,advance/distance));
                    int phase=(int)(elapsed*48/440%48);
                    Row=20+phase/12;Frame=phase%12;
                }else{Row=0;Frame=0;}
                return true;
            }
            origin=center;leaping=true;BeginClip(18);
        }
        // Track the lure while crouching, then commit to a single landing
        // just short of its hotspot. No midair steering or cursor injection.
        if(!aimLocked){
            double distance=Distance(origin,pointer);
            if(Math.Abs(pointer.X-origin.X)>size*.1)Flip=pointer.X>origin.X;
            double reach=Math.Max(0,Math.Min(size*2.6,distance-size*.52));
            landing=InBounds(Along(origin,pointer,reach/Math.Max(1,distance)));
            aimLocked=elapsed>=496;
        }
        center=LeapPosition();
        if(elapsed<960){Pose();return true;}
        reactionReady=lastTick+2400;
        Walk();
        return false;
    }
    Point LeapPosition(){
        double t=Math.Max(0,Math.Min(1,(elapsed-496)/240.0));
        return Along(origin,landing,t*t*(3-2*t));
    }
    bool PointerStep(long dt){
        double gap=Distance(center,pointer);
        double trigger=Math.Min(size*1.55,radius*.8);
        if(Chasing)return ChaseStep(dt);
        if(gap>trigger*1.25)closeEncounter=false;
        if(!Escaping){
            if(calm||manual||closeEncounter||gap>trigger||lastTick<reactionReady)return false;
            closeEncounter=true;
            int chance=CursorOverride<0?profile.CursorPounce:CursorOverride;
            if(chance>0&&rng.Next(100)<chance){
                StartChase();
                return ChaseStep(0);
            }
            StartEscape(false);
        }
        // If the pointer cuts across the sprint, take one fresh route.
        // Never restart the animation every frame while being chased.
        if(elapsed>180&&elapsed<duration&&!redirected&&
           (Clearance(center,goal,pointer)+size*.15<Math.Min(gap,trigger)||
            Distance(pointer,goal)<trigger*.8))StartEscape(true);
        const int windup=100,accel=200,brake=360;
        long t=elapsed-(redirected?0:windup);
        if(t<0){
            Row=0;Frame=0;return true;
        }
        if(t>=duration){
            center=goal;
            if(t-duration<480&&Distance(center,pointer)>trigger){
                Flip=startledBy.X>center.X;Row=0;Frame=(int)((t-duration)/160);return true;
            }
            Walk();return false;
        }
        if(goal.X!=origin.X)Flip=goal.X>origin.X;
        double up=Math.Min(accel,duration*.32),down=Math.Min(brake,duration*.48);
        double left=duration-t,total=duration-(up+down)*.5;
        double travel=t<up?t*t/(2*up):left<down?total-left*left/(2*down):t-up/2;
        center=Along(origin,goal,travel/total);
        double speedRatio=Math.Min(1,Math.Min(t/up,left/down));
        int phase=(int)(t*48/440%48);
        Row=(speedRatio<.34?16:20)+phase/12;
        Frame=phase%12;
        return true;
    }
    void Route(Point end){
        scene.Reset(0);walking=true;elapsed=0;manual=false;
        origin=center;goal=end;probed=false;
        speed=(calm ? .48 : .85+rng.NextDouble()*.33)*size;
        duration=400+(long)(1000*Distance(origin,goal)/speed);
        nextPlan=lastTick+350;
    }
    Point LandingAt(Point spot){
        int x=spot.X+(spot.X>=center.X?-1:1)*size*3/5;
        return new Point(Math.Max(area.Left+size/2,Math.Min(area.Right-size/2,x)),
                         Math.Max(area.Top+size/2,Math.Min(area.Bottom-size/2,spot.Y)));
    }
    bool Reachable(Point spot){
        Point end=LandingAt(spot);
        double length=Distance(center,end);
        return area.Width>=size&&area.Height>=size&&length>=size*1.65&&length<=size*14&&
               Distance(spot,pointer)>=radius&&Clearance(center,end,pointer)>=radius+2;
    }
    static Point Along(Point a,Point b,double t){
        return new Point(a.X+(int)Math.Round((b.X-a.X)*t),a.Y+(int)Math.Round((b.Y-a.Y)*t));
    }
    void Approach(IRoamTarget found,bool pounce){
        if(found==null||!Reachable(found.Spot))return;
        var kind=found.Current;
        if(kind==RoamTarget.Kind.Empty)return;
        target=found;
        expected=kind;landing=LandingAt(found.Spot);
        double length=Distance(center,landing);
        spring=pounce&&kind!=RoamTarget.Kind.Reading&&Math.Abs(landing.X-center.X)>length*.40;
        // The walk, spring and landing share a single validated line.
        Route(spring?Along(center,landing,1-Math.Min(.65,size*1.45/length)):landing);
        probed=true;
    }
    void Seek(long now){
        if(search==null){
            if(now<nextSearch||now<nextInteraction||expected!=RoamTarget.Kind.Empty||
               !walking||probed||duration-elapsed<1500||Distance(center,pointer)<radius)return;
            nextSearch=now+profile.Delay(rng);
            search=new RoamTarget.Search(area,center,size,rng,now);
        }
        RoamTarget found;
        if(!search.Poll(now,Reachable,out found))return;
        search=null;
        Approach(found,rng.Next(100)<profile.Pounce);
    }
    bool SafeVisit(){
        return target!=null&&target.Current==expected&&Distance(target.Spot,pointer)>=radius&&
               Clearance(center,landing,pointer)>=radius-1;
    }
    Point Contact(){
        int reach=size*3/5;
        if(goal.Y==area.Bottom-size/2)return new Point(goal.X,area.Bottom+2);
        if(goal.Y==area.Top+size/2)return new Point(goal.X,area.Top-3);
        if(goal.X==area.Right-size/2)return new Point(area.Right+2,goal.Y);
        if(goal.X==area.Left+size/2)return new Point(area.Left-3,goal.Y);
        return new Point(goal.X+(goal.X>origin.X?reach:-reach),goal.Y);
    }
    // A one-shot gallery clip can also supply the two leaps of a free roam.
    // It never enters Rest's random pool. The ordinary prank remains manual.
    int parkour=-1;
    long nextParkour;
    public static int ParkourId(int skin){
        var spec=Catalog.pets[skin].spec;
        int clip=Array.IndexOf(spec.actions,"parkour");
        return spec.id=="silver"&&clip>=0&&Catalog.Manual(skin,19+clip)?19+clip:-1;
    }
    bool StartParkour(){
        if(calm||manual||lastTick<nextParkour||lastTick<reactionReady)return false;
        int clip=ParkourId(pet);
        if(clip<0||rng.Next(100)>=15)return false;
        int stride=size*13/4;
        var end=new Point(center.X+(Flip?stride:-stride),center.Y);
        if(end!=InBounds(end)||Clearance(center,end,pointer)<radius+2)return false;
        origin=center;goal=end;parkour=clip;elapsed=0;
        nextParkour=lastTick+90000;
        return true;
    }
    bool ParkourStep(){
        if(Clearance(center,goal,pointer)<radius||elapsed>=1800){
            Walk();
            return false;
        }
        // At 60/50/40 ms per frame, only travel during the airborne poses.
        int k=elapsed<720?(int)(elapsed/60):elapsed<1320?12+(int)((elapsed-720)/50):24+(int)((elapsed-1320)/40);
        double first=Math.Min(1,Math.Max(0,(elapsed-720)/500.0));
        double second=Math.Min(1,Math.Max(0,(elapsed-1320)/280.0));
        center=Along(origin,goal,.60*first+.40*second);
        Row=Rest.Extra(parkour-16,k/12);
        Frame=k%12;
        return true;
    }
    void Stop(){
        walking=false;elapsed=0;search=null;
        if(!calm&&target!=null&&lastTick>=nextInteraction&&Distance(center,pointer)>=radius){
            if(spring&&SafeVisit()){
                origin=center;leaping=true;
                BeginClip(18);
                return;
            }
            int clip=RoamTarget.ActionFor(target.Current,pet,rng,expected==RoamTarget.Kind.Empty?profile.Pounce:0);
            if(clip>=0){
                nextInteraction=lastTick+18000;
                CancelVisit();
                BeginClip(clip);
                return;
            }
        }
        CancelVisit();
        if(StartParkour())return;
        int[] pool=Catalog.scenes[pet];
        int pick=calm ? (rng.Next(2)==0?0:3) : rng.Next(10);
        if(pick>=6&&pool.Length>0){
            int index=rng.Next(pool.Length);
            if(index==lastScene&&pool.Length>1)index=(index+1)%pool.Length;
            lastScene=index;
            BeginClip(pool[index]+16);
        }else if(pick<=2){
            action=3;duration=rng.Next(5500,12500)*(calm?3:1)*profile.RestPercent/100;
        }else if(pick==3||pick==6){
            action=5;duration=rng.Next(12000,26000)*(calm?2:1)*profile.RestPercent/100;
        }else{
            BeginClip(pick==4&&!Catalog.tug[pet]?13:pick==5?12:pick==7?15:0);
        }
    }
    public void Play(int id){CancelVisit();manual=true;BeginClip(id);}
    void BeginClip(int id){
        walking=false;elapsed=0;action=id;scene.Reset(0);
        if(id==18)duration=960;
        else if(id>=16){
            scene.Preview(0,id-16,Catalog.Manual(pet,id));
            duration=long.MaxValue;
        }else duration=Catalog.tug[pet]&&id==13?2320:
            Catalog.chase[pet]&&id==15?768:Motion.period[id]*12;
    }
    public void Step(Rectangle bounds,int n,int skin,bool quiet,long now,Point mouse){
        pointer=mouse;
        if(n!=size||bounds!=area)Start(bounds,n,skin,quiet,now);
        long delta=Math.Max(0,Math.Min(100,now-lastTick));
        lastTick=now;elapsed+=delta;
        if(pet!=skin||calm!=quiet){pet=skin;calm=quiet;Personality();Walk();}
        if(PointerStep(delta))return;
        if(expected!=RoamTarget.Kind.Empty&&!SafeVisit())Walk();
        if(!manual&&now>=nextPlan){
            double gap=Distance(center,pointer);
            if(walking){
                if(Clearance(center,goal,pointer)+2<Math.Min(gap,radius*.9)||
                   Distance(goal,pointer)<radius*.9)Walk();
            }else if(gap<radius*.85)Walk();
        }
        if(desktop&&!calm&&!manual)Seek(now);
        if(walking&&desktop&&!calm&&!probed&&search==null&&duration-elapsed<=1800&&now>=nextInteraction){
            probed=true;
            Point contact=Contact();
            if(Distance(contact,pointer)>radius*.8)target=RoamTarget.Probe(contact,area);
        }
        if(walking&&elapsed>=duration){
            center=goal;Stop();
        }
        if(parkour>=0&&ParkourStep())return;
        if(leaping){
            // Match the existing 60-frame pounce: crouch, launch at frame 31,
            // make contact at frame 46, then settle before strolling again.
            center=LeapPosition();
            if(elapsed>=960){
                nextInteraction=now+18000;CancelVisit();
                BeginClip(0);
            }
        }
        if(!walking){
            if(scene.Active&&scene.Step(elapsed,false,true,dog:Catalog.plush[pet],pet:pet)){
                Row=scene.Row;Frame=scene.Frame;return;
            }
            if(elapsed<duration&&duration!=long.MaxValue){
                Pose();return;
            }
            Walk();
        }
        // Ease both ends of the leg while preserving the 48-frame walk cycle.
        double ramp=Math.Min(400,duration/2.0);
        long remaining=duration-elapsed;
        double travel=elapsed<ramp?elapsed*elapsed/(2*ramp):
            remaining<ramp?duration-ramp-remaining*remaining/(2*ramp):elapsed-ramp/2;
        double u=travel/(duration-ramp);
        center=Along(origin,goal,u);
        if(center.X!=origin.X)Flip=goal.X>origin.X;
        double pace=speed*68/size*Math.Min(1,Math.Min(elapsed,remaining)/ramp);
        int phase=(int)(elapsed*48/792%48);
        Row=(pace<15?50:pace<28?54:pace<60?58:16)+phase/12;
        Frame=phase%12;
    }
    void Pose(){
        int id=action;
        if(id==5){
            if(elapsed<996)id=5;
            else if(duration-elapsed<=636)id=7;
            else id=6;
        }
        if(id==18||id==15&&Catalog.chase[pet]){
            int k=(int)(elapsed/16);
            Row=(id==18?62:67)+k/12;Frame=k%12;
        }else if(id==13&&Catalog.tug[pet]){
            int k=Motion.SlideFrame(elapsed);Row=75+k/12;Frame=k%12;
        }else if(id==1||id==2){
            int k=(int)(elapsed*4/Motion.period[id]%48);
            Row=(id==1?16:20)+k/12;Frame=k%12;
        }else{
            Row=id;
            long t=id==7&&action==5?elapsed-duration+636:elapsed;
            Frame=(int)(t/Motion.period[id]%12);
        }
    }

    sealed class TestObject:IRoamTarget {
        public Point Spot {get;set;}
        public RoamTarget.Kind Current {get;set;}
    }
    static void CheckVisit(int p){
        var bounds=new Rectangle(0,0,1600,900);
        var mouse=new Point(800,800);
        for(int scenario=0;scenario<7;scenario++){
            var r=new Roam(new Random(142)){CursorOverride=0};
            r.Step(bounds,68,p,false,0,mouse);
            if(r.nextSearch<r.profile.Min*1000||r.nextSearch>r.profile.Max*1000)throw new Exception("Seek timer");
            r.center=new Point(300,320);
            var item=new TestObject{Spot=new Point(780,320),Current=RoamTarget.Kind.Button};
            if(r.Reachable(mouse))throw new Exception("Target near pointer");
            r.Approach(item,scenario!=1);
            if(r.expected!=item.Current||r.spring==(scenario==1))throw new Exception("Target selection");
            if(scenario==2)item.Current=RoamTarget.Kind.Empty;
            long t=0;
            while(r.walking&&r.target!=null&&t<12000){
                t+=16;r.Step(bounds,68,p,scenario==3,t,mouse);
            }
            if(scenario==2||scenario==3){
                if(!r.walking||r.target!=null||r.leaping)throw new Exception("Visit cancellation");
                continue;
            }
            if(scenario==1){
                if(r.leaping||r.Row<8||r.Row>9||r.nextInteraction<=t)throw new Exception("Gentle visit");
                continue;
            }
            if(!r.leaping||r.Row!=62)throw new Exception("No launch");
            Point start=r.center;
            if(scenario>=4){
                if(scenario==4)item.Current=RoamTarget.Kind.Empty;
                if(scenario==5)r.Play(12);
                r.Step(bounds,68,p,false,t+16,scenario==6?r.landing:mouse);
                if(r.leaping||r.target!=null||r.center!=start)throw new Exception("Late cancellation");
                continue;
            }
            for(int i=1;i<=60;i++){
                r.Step(bounds,68,p,false,t+16*i,mouse);
                if(i<=31&&r.center!=start||i>=46&&r.center!=r.landing||
                    i>31&&i<46&&(r.center.X<=start.X||r.center.X>=r.landing.X))
                    throw new Exception("Pounce travel");
                if(i<60&&(r.Row!=62+i/12||r.Frame!=i%12))throw new Exception("Pounce frame");
            }
            if(r.leaping||r.target!=null||r.nextInteraction<t+18000)throw new Exception("Pounce recovery");
        }
    }
    static void CheckParkour(int p,int n){
        int id=ParkourId(p);
        if(id<0)return;
        var area=new Rectangle(-1800,-80,1800,1020);
        var far=new Point(-100,760);
        for(int scenario=0;scenario<5;scenario++){
            var draw=new EncounterRandom();
            var r=new Roam(draw);
            r.Step(area,n,p,false,0,far);
            r.center=new Point(-900,320);
            r.Flip=scenario%2==0;
            Point start=r.center;
            draw.ticket=15;
            if(r.StartParkour())throw new Exception("Parkour lottery");
            draw.ticket=0;
            r.pointer=new Point(start.X+(r.Flip?3:-3)*n,start.Y);
            if(r.StartParkour())throw new Exception("Blocked parkour");
            r.pointer=far;
            r.center=new Point(r.Flip?-n:-1800+n,start.Y);
            if(r.StartParkour())throw new Exception("Parkour edge");
            r.center=start;
            r.Stop();
            if(r.parkour!=id)throw new Exception("Missing parkour");
            Point end=r.goal;
            for(int t=0;t<=1800;t+=20){
                if(t==900&&scenario==3)r.Play(12);
                r.Step(area,n,p,t==900&&scenario==2,t,t==900&&scenario==4?end:far);
                if(t==900&&scenario>=2&&scenario<=4){
                    if(r.parkour>=0)throw new Exception("Parkour interrupted");
                    break;
                }
                if(t==1800){
                    if(!r.Walking||r.center!=end||r.StartParkour())throw new Exception("Parkour recovery");
                    break;
                }
                int expected=t<720?t/60:t<1320?12+(t-720)/50:24+(t-1320)/40;
                if(!r.Leaping||r.Frame!=expected%12||r.Row!=Rest.Extra(id-16,expected/12))
                    throw new Exception("Parkour timing");
                if(r.parkour!=id||!area.Contains(new Rectangle(r.At,new Size(n,n)))||
                   (t<=720&&r.center!=start)||(t>=1600&&r.center!=end))
                    throw new Exception("Parkour pose");
            }
        }
    }
    static void CheckEscape(int pet,int n){
        var bounds=new Rectangle(-1800,-120,1800,1060);
        var far=new Point(-1780,-100);
        var r=new Roam(new Random(73)){CursorOverride=0};
        r.Step(bounds,n,pet,false,0,far);
        r.center=new Point(-1000,400);
        Point start=r.center;
        var mouse=new Point(start.X-n,start.Y);
        r.BeginClip(5);
        r.Step(bounds,n,pet,false,20,mouse);
        if(!r.Escaping||r.center!=start||r.Flip)throw new Exception("Escape reaction");
        int runFrames=0,slowStart=0,fast=0;
        bool lookedBack=false;
        for(int age=20;age<=1800;age+=20){
            Point before=r.center;
            r.Step(bounds,n,pet,false,20+age,mouse);
            if(age==200)slowStart=r.center.X-start.X;
            if(age==400)fast=r.center.X;
            if(age==500&&r.center.X-fast<=slowStart*2)throw new Exception("Missing acceleration");
            if(!r.Escaping)break;
            if(r.center.X<before.X||Distance(r.center,before)>n*.11+2)throw new Exception("Escape jump");
            if(r.Row>=20&&r.Row<24){
                if(!r.Flip||r.Frame<0||r.Frame>=12)throw new Exception("Escape gait");
                runFrames++;
            }
            lookedBack|=runFrames>0&&r.Row==0&&!r.Flip;
        }
        if(runFrames<15||!lookedBack||r.Escaping||Distance(start,r.center)<n*3)
            throw new Exception("Escape or look-back missing");
        r.Step(bounds,n,pet,false,1900,r.center);
        if(r.Escaping)throw new Exception("Repeated escape during cooldown");
        r.Step(bounds,n,pet,false,3000,r.center);
        if(!r.Escaping)throw new Exception("Escape did not rearm");
        Point block=r.goal;
        for(int t=3020;t<=3340;t+=20)r.Step(bounds,n,pet,false,t,block);
        if(!r.redirected||r.goal==block)throw new Exception("Blocked escape");
        r.Play(12);r.Step(bounds,n,pet,false,3360,r.center);
        if(r.Escaping||r.Row!=12)throw new Exception("Manual preview interrupted");
        r.Step(bounds,n,pet,true,7000,r.center);
        if(r.Escaping)throw new Exception("Quiet sprint");
        foreach(int x in new[]{bounds.Left+n/2,bounds.Right-n/2})
        foreach(int y in new[]{bounds.Top+n/2,bounds.Bottom-n/2}){
            r.Reset();r.Step(bounds,n,pet,false,0,far);
            r.center=new Point(x,y);
            var near=new Point(x+(x<-900?1:-1)*n/2,y+(y<400?1:-1)*n/2);
            for(int t=16;t<=2000;t+=16){
                r.Step(bounds,n,pet,false,t,near);
                if(!bounds.Contains(new Rectangle(r.At,new Size(n,n))))throw new Exception("Escape outside screen");
            }
            if(Distance(r.center,near)<n*2)throw new Exception("Trapped in corner");
        }
    }
    sealed class EncounterRandom:Random {
        public int ticket;
        public override int Next(int maxValue){
            return maxValue==100?ticket:base.Next(maxValue);
        }
    }
    static void CheckChase(int pet,int n){
        var area=new Rectangle(-1600,-100,1600,1050);
        var r=new Roam(new Random(55)){CursorOverride=100};
        Point start=new Point(-1250,380);
        var draw=new EncounterRandom();
        var natural=new Roam(draw);
        for(int ticket=0;ticket<100;ticket++){
            draw.ticket=ticket;
            natural.Reset();
            natural.Step(area,n,pet,false,0,new Point(-100,80));
            natural.center=start;
            natural.Step(area,n,pet,false,16,start);
            if(natural.Chasing!=(ticket<natural.profile.CursorPounce)||natural.Chasing==natural.Escaping)
                throw new Exception("Cursor reaction probability");
        }
        r.Step(area,n,pet,false,0,new Point(-100,80));
        r.center=start;
        r.BeginClip(3);
        bool ran=false;
        int jumps=0;
        Point locked=Point.Empty;
        for(int t=0;t<=2000;t+=16){
            var mouse=new Point(start.X+n+(int)(Math.Min(t,740)*n*.005),start.Y);
            if(t>1200)mouse=new Point(-1599,0);
            r.Step(area,n,pet,false,t+16,mouse);
            if(!area.Contains(new Rectangle(r.At,new Size(n,n)))||r.Escaping)
                throw new Exception("Invalid chase bounds or reaction");
            if(r.Chasing&&r.Row>=20&&r.Row<24)ran=true;
            if(r.Chasing&&r.leaping){
                if(r.Row!=62+r.elapsed/192||r.Frame!=r.elapsed/16%12)
                    throw new Exception("Cursor pounce frame");
                if(r.elapsed==0)jumps++;
                if(r.aimLocked){
                    if(locked==Point.Empty)locked=r.landing;
                    if(locked!=r.landing)throw new Exception("Changed course midair");
                }
            }
        }
        if(!ran||jumps!=1||locked.X<start.X+2*n||r.Chasing||r.leaping)
            throw new Exception("Cursor chase did not finish once");
        r.Step(area,n,pet,false,2400,r.center);
        if(r.Chasing||r.Escaping)throw new Exception("Cursor reaction cooldown");
        r.Step(area,n,pet,false,5000,r.center);
        if(!r.Chasing)throw new Exception("Second encounter");
        r.Step(area,n,pet,true,5016,r.center);
        if(r.Chasing||r.Escaping)throw new Exception("Quiet mode did not interrupt");
        // One draw even if the pointer stays on top of the pet beyond cooldown.
        r.Reset();r.Step(area,n,pet,false,0,new Point(-100,80));r.center=start;
        for(int t=16;t<=5200;t+=16){
            r.Step(area,n,pet,false,t,r.center);
            if(t>1800&&(r.Chasing||r.Escaping))throw new Exception("Repeated contact");
        }
    }
    static void EscapePreview(){
        var r=new Roam(new Random(34)){CursorOverride=0};
        var area=new Rectangle(0,0,1080,860);
        r.Step(area,84,0,false,0,new Point(16,430));
        r.center=new Point(220,430);r.Flip=false;r.BeginClip(0);
        using(var path=new System.IO.StreamWriter("escape-path.csv")){
            for(int t=0;t<1920;t+=20){
                double u=Math.Min(1,Math.Max(0,(t-120)/580.0));
                Point mouse=new Point(16+(int)(140*u*u*(3-2*u)),430);
                r.Step(area,84,0,false,t,mouse);
                path.WriteLine("{0},{1},{2},{3},{4},{5}",mouse.X,r.At.X,r.At.Y-366,r.Flip?1:0,r.Row,r.Frame);
            }
        }
        r.Reset();r.CursorOverride=100;
        r.Step(area,84,0,false,0,new Point(480,430));
        r.center=new Point(142,430);r.Flip=true;r.BeginClip(0);
        using(var path=new System.IO.StreamWriter("chase-cursor.csv")){
            for(int t=0;t<2180;t+=20){
                double u=Math.Min(1,Math.Max(0,(t-80)/380.0));
                double v=Math.Min(1,Math.Max(0,(t-460)/480.0));
                var mouse=new Point(480-(int)(217*u*u*(3-2*u))+(int)(273*v),430);
                r.Step(area,84,0,false,t,mouse);
                path.WriteLine("{0},{1},{2},{3},{4},{5}",mouse.X,r.At.X,r.At.Y-366,r.Flip?1:0,r.Row,r.Frame);
            }
        }
    }
    // Simulate a full hour for each pet and size, including a stationary
    // central cursor, monitors left of the primary screen and moving obstacles.
    public static void Test(){
        EscapePreview();
        var bounds=new Rectangle(-1680,-80,1680,1020);
        var mouse=new Point(-840,430);
        if(Clearance(new Point(0,0),new Point(300,0),new Point(115,0))>1e-6)
            throw new Exception("Crossed pointer");
        if(RoamTarget.Classify(System.Windows.Automation.ControlType.Button)!=RoamTarget.Kind.Button||
           RoamTarget.Classify(System.Windows.Automation.ControlType.ListItem)!=RoamTarget.Kind.Item||
           RoamTarget.Classify(System.Windows.Automation.ControlType.Document)!=RoamTarget.Kind.Reading||
           RoamTarget.Classify(System.Windows.Automation.ControlType.ScrollBar)!=RoamTarget.Kind.Scroll)
            throw new Exception("Control mapping");
        for(int p=0;p<Catalog.Size;p++){
            CheckVisit(p);
            var r=new Roam(new Random(18));
            foreach(RoamTarget.Kind kind in Enum.GetValues(typeof(RoamTarget.Kind))){
                int id=RoamTarget.ActionFor(kind,p,r.rng);
                if(kind==RoamTarget.Kind.Empty?id!=-1:Array.IndexOf(Catalog.gallery[p],id)<0||Catalog.Manual(p,id))
                    throw new Exception("Unavailable or manual interaction");
            }
            foreach(int n in new[]{52,68,160}){
                CheckParkour(p,n);
                CheckEscape(p,n);
                CheckChase(p,n);
                r.Reset();
                bool slept=false,played=false,interior=false;
                int quadrants=0;
                for(int t=0;t<3600000;t+=40){
                    Point before=r.At;
                    bool vaulting=r.parkour>=0;
                    r.Step(bounds,n,p,false,t,mouse);
                    if(!bounds.Contains(new Rectangle(r.At,new Size(n,n))))throw new Exception("Roam bounds");
                    if(t>0&&(Math.Abs(before.X-r.At.X)>n*(vaulting ? .19 : .05)+2||Math.Abs(before.Y-r.At.Y)>n*.05+2))
                        throw new Exception("Roam discontinuity");
                    if(Distance(r.center,mouse)<r.radius-2)throw new Exception("Unsafe path "+n+" "+t);
                    quadrants|=1<<((r.center.X>mouse.X?1:0)+(r.center.Y>mouse.Y?2:0));
                    interior|=Math.Abs(r.center.X-mouse.X)<480&&Math.Abs(r.center.Y-mouse.Y)<300;
                    slept|=r.Row==6;
                    played|=r.scene.Active;
                    if(r.scene.Active&&Catalog.Manual(p,r.action))throw new Exception("Automatic manual clip");
                }
                if(!interior||!slept||quadrants!=15||played!=(Catalog.scenes[p].Length>0))
                    throw new Exception("Roam coverage "+p+" "+n+" quadrants "+quadrants);
                Point obstacle=r.center;
                for(int t=3600000;t<3610000;t+=40)r.Step(bounds,n,p,false,t,obstacle);
                if(Distance(r.center,obstacle)<r.radius-2)throw new Exception("Did not leave pointer");
                r.Walk();
                obstacle=r.goal;
                for(int t=3610000;t<3611000;t+=40)r.Step(bounds,n,p,false,t,obstacle);
                if(r.goal==obstacle||Distance(r.goal,obstacle)<r.radius-1)throw new Exception("No detour");
            }
            r.Reset();
            r.Step(bounds,68,p,false,0,mouse);
            long time=0;
            foreach(int id in Catalog.gallery[p]){
                r.Play(id);
                for(int t=0;t<=5100&&!r.walking;t+=16){
                    r.Step(bounds,68,p,false,time,mouse);time+=16;
                    int row=r.Row;
                    int sheet=Mimo.SpriteRow(p,ref row)/Catalog.Size;
                    if(row<0||r.Frame<0||r.Frame>=12||(row+1)*128>Catalog.pets[p].art[sheet].Height)
                        throw new Exception("Roam clip "+id);
                }
                if(!r.walking)throw new Exception("Roam resume");
            }
            var compact=new Rectangle(320,0,360,560);
            for(int t=0;t<180000;t+=80){
                Point moving=new Point(320+t/6%360,t/8%560);
                r.Step(compact,160,p,true,time+t,moving);
                if(r.scene.Active||!compact.Contains(new Rectangle(r.At,new Size(160,160))))
                    throw new Exception("Quiet mode or display change");
            }
        }
    }
}
