using System;
using System.Drawing;
using System.Runtime.InteropServices;
using System.Threading;
using System.Text;
using System.Windows.Automation;

// Sample a few points in reach, or one in front of the paws. Never enumerate
// windows or request names, values, text, images or interaction patterns.
interface IRoamTarget {
    Point Spot {get;}
    RoamTarget.Kind Current {get;}
}
sealed class RoamTarget : IRoamTarget {
    internal enum Kind { Empty, Item, Button, Scroll, Reading, Frame, Taskbar }
    [DllImport("user32")] static extern IntPtr WindowFromPoint(Point point);
    [DllImport("user32",CharSet=CharSet.Unicode)] static extern int GetClassName(IntPtr window,StringBuilder name,int length);
    [DllImport("user32")] static extern IntPtr GetAncestor(IntPtr window,uint flags);
    [DllImport("user32")] static extern bool GetWindowRect(IntPtr window,out Edges rect);
    [DllImport("user32")] static extern IntPtr GetForegroundWindow();
    [StructLayout(LayoutKind.Sequential)]
    struct Edges {public int left,top,right,bottom;}
    internal static IntPtr Root(Point p){return GetAncestor(WindowFromPoint(p),2);}
    static int busy;
    Point point;
    IntPtr window;
    volatile Kind kind;
    volatile bool pending;
    public Point Spot {get{return point;}}
    IntPtr control;
    public Kind Current {get{return window!=IntPtr.Zero&&WindowFromPoint(point)==control&&Root(point)==window?kind:Kind.Empty;}}
    static Kind NativeKind(IntPtr handle){
        var buffer=new StringBuilder(128);
        if(GetClassName(handle,buffer,buffer.Capacity)==0)return Kind.Empty;
        var name=buffer.ToString().ToUpperInvariant();
        if(name.StartsWith("WINDOWSFORMS10."))name=name.Split('.')[1];
        if(name=="BUTTON"||name=="SYSLINK")return Kind.Button;
        if(name=="EDIT"||name.StartsWith("RICHEDIT"))return Kind.Reading;
        if(name=="SCROLLBAR"||name=="MSCTLS_TRACKBAR32")return Kind.Scroll;
        return Kind.Empty;
    }

    internal static Kind Classify(ControlType type){
        if(type==ControlType.ListItem||type==ControlType.TreeItem||type==ControlType.Image)return Kind.Item;
        if(type==ControlType.Button||type==ControlType.Hyperlink||type==ControlType.TabItem||
           type==ControlType.CheckBox||type==ControlType.MenuItem)return Kind.Button;
        if(type==ControlType.ScrollBar||type==ControlType.Slider||type==ControlType.Thumb)return Kind.Scroll;
        if(type==ControlType.Edit||type==ControlType.Document)return Kind.Reading;
        if(type==ControlType.TitleBar)return Kind.Frame;
        return Kind.Empty;
    }
    public static RoamTarget Probe(Point p,Rectangle area){
        var result=new RoamTarget{point=p,window=Root(p),control=WindowFromPoint(p)};
        if(result.window==IntPtr.Zero)return result;
        if(!area.Contains(p)){
            if(System.Windows.Forms.Screen.FromPoint(p).Bounds.Contains(p)&&
               System.Windows.Forms.Screen.FromPoint(p).WorkingArea==area)result.kind=Kind.Taskbar;
            return result;
        }
        result.kind=NativeKind(result.control);
        if(result.kind!=Kind.Empty)return result;
        Edges b;
        if(GetWindowRect(result.window,out b)&&
           (p.X-b.left<14||b.right-p.X<14||p.Y-b.top<32||b.bottom-p.Y<14))result.kind=Kind.Frame;
        // Providers can be slow or unavailable. Never wait on the animation
        // thread, and never queue more work behind a blocked provider.
        if(Interlocked.CompareExchange(ref busy,1,0)==0){
            result.pending=true;
            ThreadPool.QueueUserWorkItem(delegate{
                try{
                    var element=AutomationElement.FromPoint(new System.Windows.Point(p.X,p.Y));
                    Kind hit=Classify(element.Current.ControlType);
                    if(hit!=Kind.Empty)result.kind=hit;
                }catch(Exception){ /* Keep the geometric fallback. */ }
                finally{Interlocked.Exchange(ref busy,0);result.pending=false;}
            });
        }
        return result;
    }
    // One bounded search, advanced by the animation timer. Prefer small
    // objects to large document surfaces. Never wait for another application.
    internal sealed class Search {
        readonly Rectangle area;
        readonly long deadline;
        readonly System.Collections.Generic.Queue<Point> spots=new System.Collections.Generic.Queue<Point>();
        RoamTarget probe,fallback;
        public Search(Rectangle area,Point from,int n,Random rng,long now){
            this.area=area;deadline=now+3000;
            var screen=System.Windows.Forms.Screen.FromPoint(from).Bounds;
            int dx=Math.Min(9*n,area.Width/2),dy=Math.Min(7*n,area.Height/2);
            int x=Math.Max(area.Left+n,Math.Min(area.Right-n,from.X+rng.Next(-dx,dx+1)));
            int y=Math.Max(area.Top+n,Math.Min(area.Bottom-n,from.Y+rng.Next(-dy,dy+1)));
            // Nearby control, a toolbar, the desktop icon column and a border.
            spots.Enqueue(new Point(x,y));
            spots.Enqueue(new Point(area.Left+rng.Next(area.Width),area.Top+rng.Next(18,76)));
            spots.Enqueue(new Point(area.Left+rng.Next(24,64),y));
            Edges frame;
            if(GetWindowRect(GetForegroundWindow(),out frame)){
                var b=Rectangle.Intersect(area,Rectangle.FromLTRB(frame.left,frame.top,frame.right,frame.bottom));
                if(b.Width>n*2&&b.Height>n*2){
                    if(rng.Next(2)==0)spots.Enqueue(new Point(b.Right-10,rng.Next(b.Top+n,b.Bottom-n)));
                    else spots.Enqueue(new Point(rng.Next(b.Left+n,b.Right-n),b.Top+16));
                }
            }
            if(screen.Bottom>area.Bottom)spots.Enqueue(new Point(x,area.Bottom+2));
            else if(screen.Top<area.Top)spots.Enqueue(new Point(x,area.Top-3));
            else if(screen.Left<area.Left)spots.Enqueue(new Point(area.Left-3,y));
            else if(screen.Right>area.Right)spots.Enqueue(new Point(area.Right+2,y));
        }
        public bool Poll(long now,Func<Point,bool> reachable,out RoamTarget result){
            result=null;
            if(probe!=null){
                if(probe.pending&&now<deadline)return false;
                Kind hit=probe.Current;
                if(hit!=Kind.Empty&&reachable(probe.point)){
                    if(hit!=Kind.Reading){result=probe;return true;}
                    fallback=probe;
                }
                probe=null;
            }
            while(spots.Count>0&&now<deadline){
                Point p=spots.Dequeue();
                if(!reachable(p))continue;
                probe=Probe(p,area);
                return false;
            }
            result=fallback;return true;
        }
    }

    // Only IDs from the installed pack are eligible. No special-case pet IDs.
    public static int ActionFor(Kind hit,int pet,Random rng,int pounce=0){
        switch(hit){
            case Kind.Item:return rng.Next(100)<pounce?18:10;
            case Kind.Button:return 8+rng.Next(2);
            case Kind.Scroll:return 15;
            case Kind.Frame:return Catalog.tug[pet]?10:13;
            case Kind.Reading:
                int book=Array.IndexOf(Catalog.pets[pet].spec.actions,"book");
                return book>=0&&!Catalog.Manual(pet,19+book)?19+book:3;
            case Kind.Taskbar:
                return Catalog.rest[pet]?16+rng.Next(2):12;
            default:return -1;
        }
    }
}
