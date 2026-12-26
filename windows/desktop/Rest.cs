// One draw per idle spell. Input can interrupt any part of the animation.
using System;
sealed class Rest {
    const int Delay=30000, Enter=52, Exit=26, Loop=160;
    readonly Random rng=new Random();
    long still, began, leaving=-1, demoUntil;
    int choice=-1, skip;
    public int Row,Frame;
    public bool Active { get { return choice>0; } }
    public bool Previewing { get { return demoUntil!=0; } }
    public void Reset(long t){
        still=t;choice=-1;leaving=-1;demoUntil=0;skip=0;
    }
    public void Preview(long t,int type){
        Reset(t);choice=type;began=t;demoUntil=t+4600;
    }
    public bool Step(long t,bool moved,bool enabled,int ticket=-1,bool dog=false){
        if(!enabled){Reset(t);return false;}
        if(moved){
            still=t;
            if(!Active){Reset(t);return false;}
        }
        if(choice<0 && t-still>=Delay){
            int draw=ticket<0?rng.Next(10):ticket;
            choice=draw<4?1:draw<8?2:0;
            began=t;
        }
        if(!Active)return false;
        long elapsed=t-began;
        if(leaving<0 && (moved || (Previewing && t>=demoUntil))){
            leaving=t;
            // During a partial roll, start recovery at the corresponding pose.
            skip=Math.Max(0,11-(int)Math.Min(11,elapsed/Enter));
        }
        if(leaving>=0){
            int index=skip+(int)((t-leaving)/Exit);
            if(index>=12){Reset(Previewing?t:still);return false;}
            Row=47+choice;Frame=index;
        }else if(elapsed<12*Enter){
            Row=45+choice;Frame=(int)(elapsed/Enter);
        }else if(dog&&choice==1){
            int phase=(int)((elapsed-12*Enter)/40%48);
            Row=71+phase/12;Frame=phase%12;
        }else{
            Row=43+choice;Frame=(int)((elapsed-12*Enter)/Loop%12);
        }
        return true;
    }
    static void Assert(bool ok){if(!ok)throw new InvalidOperationException("Rest timing");}
    public static void Test(){
        var a=new Rest();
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
