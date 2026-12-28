// I-beam interaction. The companion adjusts its own position; the input cursor never moves.
using System;
using System.Drawing;

sealed class TextPaw {
    const int Length=48*30;
    bool active,holding,selecting,doubleTap;
    long start=-1,next,origin,pressed,previous;
    int count;
    Point downAt;
    public int Frame;
    public bool LeftSide,Above;
    public Point At;
    public void Reset(){active=false;holding=selecting=false;start=-1;}
    static int Round(double x){return (int)Math.Round(x,MidpointRounding.AwayFromZero);}
    void Begin(long t,bool two){
        start=t;doubleTap=two;
        next=t+Length+(two?5300:3650);
    }
    public bool Update(long t,Point p,Rectangle screen,int n,int edge,bool held,bool calm,bool left=false,bool above=false,int clearance=95){
        bool enter=!active||t-previous>250;
        previous=t;
        if(enter){
            Reset();active=true;origin=t;next=t+480;count=0;
        }
        // A brief click invites a quick pat. Selection and press-and-hold take priority.
        if(held){
            if(!holding){holding=true;downAt=p;pressed=t;}
            if(Math.Abs(p.X-downAt.X)>=3||Math.Abs(p.Y-downAt.Y)>=3||t-pressed>=160)
                selecting=true;
            if(selecting){start=-1;return false;}
        }else if(holding){
            if(selecting){origin=t;next=t+800;start=-1;}
            else if(!calm&&(start<0||t-start>=Length))Begin(t,true);
            holding=selecting=false;
        }
        if(calm){start=-1;next=t+520;Frame=0;}
        else{
            if(start>=0&&t-start>=Length){start=-1;origin=t;}
            if(t>=next&&!held)Begin(t,++count%2==0);
            if(start<0)Frame=(int)((t-origin)/100%24);
            else Frame=(doubleTap?72:24)+(int)((t-start)/30);
        }
        // Use hysteresis so a one-pixel move near the edge cannot repeatedly flip the cat.
        int right=screen.Right-p.X,bottom=screen.Bottom-p.Y;
        int roomX=Round(n*.85+edge*.18), roomY=Round(n*.60+edge*.33);
        int spareX=p.X-screen.Left,spareY=p.Y-screen.Top;
        if(right<roomX)LeftSide=true;
        else if(spareX<roomX)LeftSide=false;
        else if(enter||(left?spareX:right)>=roomX+n/4)LeftSide=left;
        if(bottom<roomY)Above=true;
        else if(spareY<roomY)Above=false;
        else if(enter||(above?spareY:bottom)>=roomY+n/4)Above=above;
        int x=p.X+Round(edge*(LeftSide?-3.0:5.0)/32);
        // For a large cat on a small cursor let the toes, not the pad center, meet the tip.
        int y=p.Y+(Above?-1:1)*Math.Max(Round(edge*10.0/32),Round(n*clearance/1000.0));
        At=new Point(x-Round(n*(LeftSide?111.0:17.0)/128),y-Round(n*(Above?100.0:44.0)/128));
        if(Above)Frame+=120;
        return true;
    }
    public static void Test(){
        var a=new TextPaw();
        Rectangle screen=new Rectangle(-1920,-100,1920,1080);
        Point p=new Point(-700,350);
        for(int t=0;t<13000;t+=10){
            if(!a.Update(t,p,screen,68,32,false,false))throw new Exception("unexpected hide");
            if(t==0&&a.Frame!=0||t==1080&&a.Frame!=44||t==5960&&a.Frame!=85||t==6350&&a.Frame!=98)
                throw new Exception("timing "+t+" / "+a.Frame);
        }
        a.Reset();
        a.Update(0,p,screen,68,32,true,false);
        a.Update(65,p,screen,68,32,false,false);
        if(a.Frame!=72)throw new Exception("short click");
        a.Update(80,p,screen,68,32,true,false);
        if(a.Update(96,new Point(p.X+4,p.Y),screen,68,32,true,false))throw new Exception("drag");
        if(!a.Update(130,p,screen,68,32,false,false)||a.Frame!=0)throw new Exception("release");
        for(int i=0;i<100;i++){
            a.Update(200+i*20,p,screen,68,32,false,true);
            if(a.Frame!=0)throw new Exception("quiet");
        }
        foreach(int n in new[]{52,68,84,104,128,160})
        foreach(int w in new[]{32,40,48,64,80,96})
        foreach(int x in new[]{screen.Left,screen.Right-1})
        foreach(int y in new[]{screen.Top,screen.Bottom-1}){
            a.Reset();p=new Point(x,y);
            for(int t=0;t<=1080;t+=30)a.Update(t,p,screen,n,w,false,false);
            int ax=a.At.X+Round((a.LeftSide?111:17)*n/128.0),ay=a.At.Y+Round((a.Above?100:44)*n/128.0);
            if(a.Frame%120!=44||!screen.Contains(ax,ay)||a.LeftSide!=(x==-1)||a.Above!=(y==979))
                throw new Exception("edge "+ax+","+ay);
        }
    }
}
