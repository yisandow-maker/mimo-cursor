// One draw per idle spell. Input can interrupt any part of the animation.
using System;
sealed class Rest {
    const int Delay=30000, Enter=52, Exit=26, Loop=160;
    static readonly int[] Pair={1,2};
    bool manual;
    readonly Random rng=new Random();
    long still, began, leaving=-1, demoUntil;
    int choice=-1, skip;
    public int Row,Frame;
    public bool Active { get { return choice>0; } }
    public bool Previewing { get { return demoUntil!=0; } }
    public void Reset(long t){
        still=t;choice=-1;leaving=-1;demoUntil=0;skip=0;
    }
    public void Preview(long t,int type,bool once=false){
        manual=once;
        Reset(t);choice=type;began=t;demoUntil=t+(manual?PrankDuration:4600);
    }
    // One continuous take: reach and lift, embarrassed glance, then bolt.
    public const int PrankDuration=2760+12*65;
    public static int PrankFrame(long age){
        return age<1200?(int)(age/100):age<2760?12+(int)((age-1200)/130):24+Math.Min(11,(int)((age-2760)/65));
    }
    public bool Step(long t,bool moved,bool enabled,int ticket=-1,bool dog=false,int pet=-1){
        if(!enabled){Reset(t);return false;}
        if(moved){
            still=t;
            if(!Active){Reset(t);return false;}
        }
        if(choice<0 && t-still>=Delay){
            var pool=pet<0?Pair:Catalog.scenes[pet];
            int draw=ticket<0?rng.Next(pool.Length*5):ticket;
            choice=draw<pool.Length*4?pool[draw/4]:0;
            manual=false;
            began=t;
        }
        if(!Active)return false;
        long elapsed=t-began;
        if(manual){
            if(moved||t>=demoUntil){Reset(t);return false;}
            int frame=PrankFrame(elapsed);
            Row=Extra(choice,frame/12);Frame=frame%12;
            return true;
        }
        if(leaving<0 && (moved || (Previewing && t>=demoUntil))){
            leaving=t;
            // During a partial roll, start recovery at the corresponding pose.
            skip=Math.Max(0,11-(int)Math.Min(11,elapsed/Enter));
        }
        if(leaving>=0){
            int index=skip+(int)((t-leaving)/Exit);
            if(index>=12){Reset(Previewing?t:still);return false;}
            Row=choice>=3?Extra(choice,2):47+choice;Frame=index;
        }else if(elapsed<12*Enter){
            Row=choice>=3?Extra(choice,0):45+choice;Frame=(int)(elapsed/Enter);
        }else if(dog&&choice==1){
            int phase=(int)((elapsed-12*Enter)/40%48);
            Row=71+phase/12;Frame=phase%12;
        }else{
            Row=choice>=3?Extra(choice,1):43+choice;Frame=(int)((elapsed-12*Enter)/(choice<3?Loop:Catalog.times[pet][choice+16])%12);
        }
        return true;
    }
    public static int Extra(int choice,int phase){return 78+3*(choice-3)+phase;}
    static void Assert(bool ok){if(!ok)throw new InvalidOperationException("Rest timing");}
    public static void Test(){
        var a=new Rest();
        // The prank is manual only and runs once before getting up.
        a.Preview(0,6,true);
        Assert(a.Step(1980,false,true)&&a.Row==88&&a.Frame==6);
        Assert(a.Step(2760,false,true)&&a.Row==89&&a.Frame==0);
        Assert(a.Step(3539,false,true)&&a.Row==89&&a.Frame==11);
        Assert(!a.Step(3540,false,true)&&!a.Previewing);
        a.Preview(0,6,true);
        Assert(!a.Step(1650,true,true)&&!a.Previewing);
        for(int pet=0;pet<Catalog.Size;pet++)
        for(int draw=0;draw<Catalog.scenes[pet].Length*5;draw++){
            var pool=Catalog.scenes[pet];
            a.Reset(0);
            Assert(!a.Step(29999,false,true,draw,false,pet));
            Assert(a.Step(30000,false,true,draw,false,pet)==(draw<pool.Length*4));
            if(draw>=pool.Length*4){Assert(!a.Step(60000,false,true,0,false,pet));continue;}
            int scene=pool[draw/4];
            Assert(a.choice==scene);
            if(scene<=2)continue;
            Assert(!Catalog.Manual(pet,scene+16));
            int first=78+3*(scene-3);
            Assert(a.Row==first&&a.Frame==0);
            Assert(a.Step(30624,false,true,pet:pet)&&a.Row==first+1&&a.Frame==0);
            int ms=Catalog.times[pet][scene+16];
            Assert(a.Step(30704,false,true,pet:pet)&&a.Frame==80/ms%12);
            Assert(a.Step(32544,false,true,pet:pet)&&a.Row==first+1&&a.Frame==1920/ms%12);
            Assert(a.Step(42000,true,true)&&a.Row==first+2&&a.Frame==0);
            Assert(!a.Step(42312,true,true));
            a.Preview(0,scene);
            Assert(a.Step(208,true,true)&&a.Row==first+2&&a.Frame==7);
            Assert(!a.Step(209,false,false));
        }
        a.Preview(0,1);
        for(int k=0;k<96;k++){
            Assert(a.Step(624+k*40,false,true,-1,true));
            Assert(a.Row==71+k%48/12&&a.Frame==k%12);
        }
        Assert(a.Step(4500,true,true,-1,true)&&a.Row==48);
        Assert(!a.Step(4812,true,true,-1,true));
        for(int i=0;i<10;i++){
            a.Reset(0);
            Assert(!a.Step(29999,false,true,i));
            Assert(a.Step(30000,false,true,i)==(i<8));
            if(i>=8){
                Assert(!a.Step(120000,false,true,0));
                Assert(!a.Step(120001,true,true));
                Assert(!a.Step(150000,false,true,0));
                Assert(a.Step(150001,false,true,0));
                continue;
            }
            int k=i<4?0:1;
            Assert(a.Row==46+k&&a.Frame==0);
            Assert(a.Step(30624,false,true)&&a.Row==44+k);
            Assert(a.Step(90000,false,true)&&a.Row==44+k);
            Assert(a.Step(90001,true,true)&&a.Row==48+k&&a.Frame==0);
            Assert(a.Step(90290,true,true)&&a.Frame==11);
            Assert(!a.Step(90313,true,true));
            a.Preview(0,k+1);
            Assert(a.Step(4650,false,true)&&a.Row==48+k);
            Assert(!a.Step(5000,false,true));
            a.Preview(0,k+1);
            Assert(a.Step(208,true,true)&&a.Row==48+k&&a.Frame==7);
            Assert(!a.Step(209,false,false));
            Assert(!a.Step(30208,false,true));
        }
    }
}
