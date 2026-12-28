// Keep the Schnauzer's mouth on the rabbit ear, including slow drags and direction changes.
using System;
using System.Drawing;

sealed class LimpDrag {
    Point start;
    int extreme;
    bool down,active;
    public bool Right {get;private set;}
    public void Reset(){down=active=false;}
    public bool Step(Point q,int dx,int dy,bool held,bool face){
        if(!held){Reset();return false;}
        if(!down){down=true;start=new Point(q.X-dx,q.Y-dy);Right=face;}
        if(!active){
            int x=q.X-start.X;
            if(Math.Abs(x)+Math.Abs(q.Y-start.Y)<6)return false;
            if(Math.Abs(x)>=3)Right=x>0;
            extreme=q.X;active=true;
        }
        if(Right?extreme-q.X>=14:q.X-extreme>=14){Right=!Right;extreme=q.X;}
        extreme=Right?Math.Max(extreme,q.X):Math.Min(extreme,q.X);
        return true;
    }
    public static Point Grip(Point q,Rectangle screen,int n,int k,ref bool right,int? gripY=null){
        // Pull from the free end of the toy, clear of the mouth and eyes.
        int tip=(int)Math.Round(n*8/128.0);
        if(q.X-screen.Left<n-tip&&right)right=false;
        if(screen.Right-q.X<n-tip&&!right&&q.X-screen.Left>=n-tip)right=true;
        double t=Math.Min(1,k/11.0);
        double anchor=gripY.HasValue?gripY.Value:83+7*t*t*(3-2*t);
        int h=(int)Math.Round(n*anchor/128.0);
        return new Point(Math.Max(screen.Left,Math.Min(screen.Right-n,q.X-(right?n-tip:tip))),
                         Math.Max(screen.Top,Math.Min(screen.Bottom-n,q.Y-h)));
    }
    public static void Test(){
        var a=new LimpDrag();var m=new Motion{dog=true,tug=true};
        var p=new Point(400,200);
        m.Click(8,0);
        for(int i=1;i<=20;i++){
            p.X++;
            bool drag=a.Step(p,1,0,true,false);
            m.Tick(i*10,1,0,drag,false);
            if(drag!=(i>=6)||m.row!=(i>=6?13:8))throw new Exception("Slow pull");
        }
        if(!a.Right||m.Slide(60)!=0||m.Slide(360)!=12||m.Slide(1368)!=12)throw new Exception("Pull loop");
        p.X-=5;a.Step(p,-5,0,true,false);if(!a.Right)throw new Exception("Grip jitter");
        p.X-=14;a.Step(p,-14,0,true,true);if(a.Right)throw new Exception("Grip reversal");
        m.Tick(1400,0,0,a.Step(p,0,0,false,false),false);
        if(m.row==13)throw new Exception("Release");
        var screen=new Rectangle(-1000,-500,2200,1500);
        foreach(int n in new[]{52,68,84,104,128,160})
        for(int k=0;k<36;k++)for(int i=0;i<2;i++){
            bool right=i==1;
            Point at=Grip(p,screen,n,k,ref right);
            if(Math.Abs(at.X+n*(right?120:8)/128.0-p.X)>.51)throw new Exception("Lost grip");
            double t=Math.Min(1,k/11.0);
            if(Math.Abs(at.Y+n*(83+7*t*t*(3-2*t))/128.0-p.Y)>.51)throw new Exception("Legacy grip Y");
            at=Grip(p,screen,n,k,ref right,16);
            if(Math.Abs(at.Y+n*16/128.0-p.Y)>.51)throw new Exception("Raised grip Y");
            at=Grip(screen.Location,screen,n,k,ref right,16);
            if(!screen.Contains(new Rectangle(at,new Size(n,n))))throw new Exception("Clipped drag");
        }
    }
}
