// Temporary Windows cursor suite. No registry writes. Self-test consumes copies only.
using System;
using System.Drawing;
using System.Drawing.Drawing2D;
using System.Drawing.Imaging;
using System.Runtime.InteropServices;
using System.ComponentModel;
using System.Reflection;
using System.IO;
using System.IO.Compression;
using System.Collections.Generic;

sealed class Ear:IDisposable {
    [StructLayout(LayoutKind.Sequential)]
    struct IconData {public int isIcon,x,y;public IntPtr mask,color;}
    [DllImport("user32")] static extern IntPtr LoadCursor(IntPtr app,int id);
    [DllImport("user32")] static extern IntPtr CopyImage(IntPtr image,int type,int width,int height,int flags);
    [DllImport("user32")] static extern bool SetSystemCursor(IntPtr h,int id);
    [DllImport("user32")] static extern bool SystemParametersInfo(int action,int param,IntPtr value,int flags);
    [DllImport("user32")] static extern bool GetIconInfo(IntPtr handle,out IconData data);
    [DllImport("user32")] static extern IntPtr CreateIconIndirect(ref IconData data);
    [DllImport("user32",SetLastError=true)] static extern IntPtr CreateIconFromResourceEx(byte[] bits,uint size,bool icon,uint version,int w,int h,uint flags);
    [DllImport("user32")] static extern bool DestroyIcon(IntPtr h);
    [DllImport("user32")] static extern bool DestroyCursor(IntPtr h);
    [DllImport("user32")] static extern bool DrawIconEx(IntPtr dc,int x,int y,IntPtr h,int cx,int cy,int step,IntPtr brush,int flags);
    [DllImport("gdi32")] static extern bool DeleteObject(IntPtr h);
    [DllImport("user32")] static extern int GetSystemMetrics(int id);
    public static IntPtr Arrow {get{return LoadCursor(IntPtr.Zero,32512);}}
    public static IntPtr Beam {get{return LoadCursor(IntPtr.Zero,32513);}}
    public static IntPtr Hand {get{return LoadCursor(IntPtr.Zero,32649);}}
    // Windows Control Panel order. Four optional roles are independently capability-checked.
    static readonly int[] roles={32512,32651,32650,32514,32515,32513,32631,32648,32645,32644,32642,32643,32646,32516,32649,32671,32672};
    internal static readonly string[] names="Arrow.ani Help.cur AppStarting.ani Wait.ani Crosshair.cur IBeam.cur NWPen.cur No.cur SizeNS.cur SizeWE.cur SizeNWSE.cur SizeNESW.cur SizeAll.cur UpArrow.cur Hand.ani Pin.cur Person.cur".Split(' ');
    readonly IntPtr[] saved=new IntPtr[roles.Length];
    readonly bool[] changed=new bool[roles.Length];
    public bool Partial{get;private set;}
    static bool Matches(IntPtr h,int slot){
        return h!=IntPtr.Zero&&h==LoadCursor(IntPtr.Zero,roles[slot]);
    }
    // Called for non-arrow, non-busy cursors. A resize border can last a
    // single frame. Leave the OS cursor alone and keep the cat on its path.
    public static bool YieldToTool(IntPtr h,int mode){
        if(mode==3)return Matches(h,4)||Matches(h,6)||Matches(h,13); // crosshair, pen, up arrow
        if(mode==2)return false;
        if(mode<2){
            for(int slot=8;slot<=12;slot++)if(Matches(h,slot))return false; // resize or move
        }
        return true;
    }
    static readonly Dictionary<string,byte[]> assets=Extract("Live.zip"),dogAssets=Extract("Fetch.zip");
    static Dictionary<string,byte[]> Extract(string resource){
        var items=new Dictionary<string,byte[]>();
        using(var s=Assembly.GetExecutingAssembly().GetManifestResourceStream(resource))
        using(var z=new ZipArchive(s,ZipArchiveMode.Read)){
            foreach(string file in names){
                using(var entry=z.GetEntry(file).Open())
                using(var buffer=new MemoryStream()){
                    entry.CopyTo(buffer);items.Add(file,buffer.ToArray());
                }
            }
        }
        return items;
    }
    int style=-1;
    bool gripping;
    // The system cursor always covers the overlay. During a pull leave only
    // the small hotspot marker and let the muzzle sprite own the entire toy.
    public bool GripMarker(bool on){
        if(gripping==on)return true;
        if(!Applied||(style!=5&&style!=6))return false;
        IntPtr h=on?Make(2):Wand(WandSize,style==6?"Plush.cur":names[0],true);
        if(h==IntPtr.Zero||!Swap(h,0))return false;
        gripping=on;
        return true;
    }
    readonly bool simulate;
    int swaps;
    public bool Applied{get{return saved[0]!=IntPtr.Zero;}}
    internal bool MatchesProfile(int profile){return Applied&&style==profile&&!gripping;}
    public Ear(bool dryRun){simulate=dryRun;}

    static void Free(IconData data){
        if(data.mask!=IntPtr.Zero)DeleteObject(data.mask);
        if(data.color!=IntPtr.Zero)DeleteObject(data.color);
    }
    public static int WandSize { get { return Math.Max(32,Math.Min(96,GetSystemMetrics(13))); } }
    static IntPtr Wand(int size,string file="Wand.cur",bool dog=false){
        var source=dog?dogAssets:assets;
        using(Stream s=source.ContainsKey(file)?(Stream)new MemoryStream(source[file],false):Assembly.GetExecutingAssembly().GetManifestResourceStream(file))
        using(var reader=new BinaryReader(s)){
            if(file.EndsWith(".ani")){
                byte[] raw=reader.ReadBytes((int)s.Length);
                return CreateIconFromResourceEx(raw,(uint)raw.Length,false,0x30000,size,size,0);
            }
            if(reader.ReadUInt16()!=0||reader.ReadUInt16()!=2)throw new InvalidDataException();
            int n=reader.ReadUInt16(),offset=0,count=0,best=999;
            byte[] tip=null;
            for(int i=0;i<n;i++){
                int edge=reader.ReadByte();reader.ReadBytes(3);
                byte[] xy=reader.ReadBytes(4);
                int len=reader.ReadInt32(),start=reader.ReadInt32();
                if(edge>=size&&edge<best){best=edge;offset=start;count=len;tip=xy;}
            }
            if(tip==null)throw new InvalidDataException();
            s.Position=offset;
            byte[] resource=new byte[4+count];
            Array.Copy(tip,resource,4);Array.Copy(reader.ReadBytes(count),0,resource,4,count);
            return CreateIconFromResourceEx(resource,(uint)resource.Length,false,0x30000,size,size,0);
        }
    }
    static IntPtr Make(int which){
        if(which==3)return Wand(WandSize);
        int n=Math.Max(32,Math.Min(256,GetSystemMetrics(13)));
        using(var b=new Bitmap(n,n,PixelFormat.Format32bppArgb)){
            using(var g=Graphics.FromImage(b)){
                g.SmoothingMode=SmoothingMode.AntiAlias;
                float k=Math.Min(2f,n/32f);
                g.ScaleTransform(k,k);
                using(var ink=new SolidBrush(Color.FromArgb(12,11,16)))
                using(var fill=new SolidBrush(which==1?Color.FromArgb(244,154,65):Color.FromArgb(12,11,16)))
                using(var gold=new SolidBrush(Color.FromArgb(255,199,73))){
                    if(which==2){
                        g.FillEllipse(Brushes.White,1,1,9,9);
                        g.FillEllipse(ink,2,2,7,7);
                        g.FillEllipse(gold,3.35f,3.35f,4.3f,4.3f);
                    }else{
                        g.SmoothingMode=SmoothingMode.None;
                        PointF[] tip={new PointF(5.5f,2f),new PointF(8.6f,10),new PointF(3.4f,10)};
                        g.FillPolygon(fill,tip);
                    }
                }
            }
            IntPtr h=b.GetHicon();IconData data;
            try{
                if(!GetIconInfo(h,out data))return IntPtr.Zero;
                try{
                    data.isIcon=0;float k=Math.Min(2f,n/32f);
                    data.x=(int)(5.5*k);data.y=(int)((which==2?5.5:2.5)*k);
                    return CreateIconIndirect(ref data);
                }finally{Free(data);}
            }finally{DestroyIcon(h);}
        }
    }
    bool Swap(IntPtr h,int slot){
        if(simulate){swaps++;DestroyCursor(h);return true;}
        return SetSystemCursor(h,roles[slot]);
    }
    public bool Apply(int which){
        if(style==which&&Applied)return true;
        bool set=which>=3;
        if(Applied&&(style>=3)!=set)Restore();
        int n=set?roles.Length:1;
        IntPtr[] handles=new IntPtr[n];
        Partial=false;
        try{
            // A missing optional role must not prevent the other styles from loading.
            for(int i=0;i<n;i++){
                string file=names[i];
                if(which==4&&i==0)file="Wand.cur";
                if(which==4&&i==14)file="Link.cur";
                if(which==6&&i==0)file="Plush.cur";
                if(which==6&&i==14)file="DogLink.cur";
                handles[i]=set?Wand(WandSize,file,which>=5):Make(which);
                if(saved[i]==IntPtr.Zero){
                    IntPtr current=LoadCursor(IntPtr.Zero,roles[i]);
                    if(current!=IntPtr.Zero)saved[i]=CopyImage(current,2,0,0,0);
                }
                if(handles[i]==IntPtr.Zero||saved[i]==IntPtr.Zero){
                    if(i==0){Restore();return false;}
                    Partial=true;
                }
            }
            for(int i=0;i<n;i++){
                if(saved[i]==IntPtr.Zero||handles[i]==IntPtr.Zero)continue;
                IntPtr h=handles[i];handles[i]=IntPtr.Zero;
                if(Swap(h,i)){changed[i]=true;continue;}
                if(i==0){Restore();return false;}
                Partial=true;
            }
            style=which;gripping=false;return true;
        }finally{foreach(var h in handles)if(h!=IntPtr.Zero)DestroyCursor(h);}
    }
    public void Restore(){
        bool reload=false;style=-1;gripping=false;
        for(int i=roles.Length-1;i>=0;i--){
            IntPtr back=System.Threading.Interlocked.Exchange(ref saved[i],IntPtr.Zero);
            if(back==IntPtr.Zero)continue;
            if(!changed[i])DestroyCursor(back);
            else if(!Swap(back,i))reload=true;
            changed[i]=false;
        }
        if(reload&&!simulate)SystemParametersInfo(0x0057,0,IntPtr.Zero,0);
    }
    public void Dispose(){Restore();}
    // Render real native tip handles to an offscreen preview. Does not change the active system pointer.
    public static void Sample(Bitmap[] cats,string path){
        using(var b=new Bitmap(600,224))
        using(var g=Graphics.FromImage(b)){
            g.Clear(Color.White);
            using(var bg=new SolidBrush(Color.FromArgb(48,47,53)))g.FillRectangle(bg,0,112,600,112);
            g.InterpolationMode=InterpolationMode.HighQualityBicubic;g.PixelOffsetMode=PixelOffsetMode.Half;
            for(int i=0;i<8;i++){
                int col=i%4,row=new int[]{0,1,8,3}[col],f=col==1?3:col==2?5:0,n=col==3?84:68;
                int edge=col==3?48:32;
                Point q=new Point(150*col+23,112*(i/4)+33);
                Point pos=new Trail().Track(0,q,new Rectangle(0,0,1200,900),n,edge,col<2);
                int skin=i/4%Catalog.Size;
                g.DrawImage(cats[skin],new Rectangle(pos.X,pos.Y,n,n),f*128,row*128,128,128,GraphicsUnit.Pixel);
                IntPtr h=Wand(edge,new[]{"Wand.ani","Wand.ani","Text.cur","Link.ani"}[col]);IconData d;
                if(!GetIconInfo(h,out d))throw new Win32Exception();
                IntPtr dc=g.GetHdc();
                try{
                    if(!DrawIconEx(dc,q.X-d.x,q.Y-d.y,h,0,0,col==1?12:0,IntPtr.Zero,3))throw new Win32Exception();
                }finally{g.ReleaseHdc(dc);Free(d);DestroyCursor(h);}
            }
            b.Save(path,ImageFormat.Png);
        }
    }
    public static Point Anchor(int r,int f,bool flip,int n,int skin=0){
        var ears=Catalog.pets[skin].ears;
        int i=(r*12+f)*2;
        int x=flip?127-ears[i]:ears[i];
        return new Point((int)((x+.5)*n/128),(int)((ears[i+1]+.5)*n/128));
    }
    public static void Check(){
        foreach(int id in new[]{32644,32645,32642,32643,32646}){
            IntPtr cursor=LoadCursor(IntPtr.Zero,id);
            for(int mode=0;mode<4;mode++)
                if(cursor==IntPtr.Zero||YieldToTool(cursor,mode))
                    throw new InvalidOperationException("Hidden on window edge: "+id+" mode "+mode);
        }
        if(!YieldToTool(LoadCursor(IntPtr.Zero,32515),3)||!YieldToTool(LoadCursor(IntPtr.Zero,32516),3)
            ||YieldToTool(Beam,3)||YieldToTool(Hand,3)||!YieldToTool(Beam,0)||!YieldToTool(Hand,1))
            throw new InvalidOperationException("Tool cursor visibility");
        foreach(bool dog in new[]{false,true}){
        byte[] offsets=new byte[34];
        using(var xy=Assembly.GetExecutingAssembly().GetManifestResourceStream(dog?"Fetch-xy.bin":"Live-xy.bin")){
            if(xy.Read(offsets,0,34)!=34)throw new InvalidDataException();
        }
        foreach(string file in names)
        foreach(int sz in new[]{32,48,64,96}){
            IntPtr native=Wand(sz,file,dog);IconData data;
            if(native==IntPtr.Zero||!GetIconInfo(native,out data))throw new Win32Exception();
            try{
                int pos=2*Array.IndexOf(names,file);
                double x=offsets[pos]/4.0,y=offsets[pos+1]/4.0;
                if(Math.Abs(data.x-x*sz/32)>1||Math.Abs(data.y-y*sz/32)>1)throw new InvalidDataException(file);
                if(file.EndsWith(".ani")){
                    int count=0;
                    using(var b=new Bitmap(sz,sz))
                    using(var g=Graphics.FromImage(b)){
                        int[] first=new int[sz*sz];
                        for(int frame=0;frame<24;frame++){
                            g.Clear(Color.White);
                            IntPtr dc=g.GetHdc();
                            bool drawn=DrawIconEx(dc,0,0,native,sz,sz,frame,IntPtr.Zero,3);
                            g.ReleaseHdc(dc);
                            if(!drawn)throw new InvalidDataException("Missing animation "+file);
                            bool changed=false;
                            for(int j=0;j<first.Length;j++){
                                int value=b.GetPixel(j%sz,j/sz).ToArgb();
                                if(frame==0)first[j]=value;
                                else if(first[j]!=value)changed=true;
                            }
                            if(changed)count++;
                        }
                    }
                    if(count<10)throw new InvalidDataException("Insufficient animation "+file+" "+count);
                }
            }finally{Free(data);DestroyCursor(native);}
        }
        }
        foreach(int size in new int[]{32,40,48,64,80,96}){
            IntPtr h=Wand(size);IconData info;
            if(h==IntPtr.Zero||!GetIconInfo(h,out info))throw new Win32Exception();
            try{
                if(info.isIcon!=0||Math.Abs(info.x-size*5/32.0)>1||info.x!=info.y)
                    throw new InvalidDataException("Wand hotspot "+size+" => "+info.x+","+info.y);
            }finally{Free(info);DestroyCursor(h);}
        }
        for(int i=0;i<3;i++){
            IntPtr h=Make(i); IconData d;
            if(h==IntPtr.Zero||!GetIconInfo(h,out d))throw new Win32Exception();
            try{if(d.isIcon!=0||d.x<4||d.y<1||d.color==IntPtr.Zero)throw new InvalidDataException();}
            finally{Free(d);DestroyCursor(h);}
        }
        using(var a=new Ear(true)){
            if(!a.Apply(0)||!a.Apply(0)||a.swaps!=1)throw new InvalidOperationException();
            if(!a.Apply(1)||!a.Apply(2)||a.swaps!=3)throw new InvalidOperationException();
            a.Restore();a.Restore();
            if(a.Applied||a.swaps!=4)throw new InvalidOperationException();
            if(!a.Apply(0))throw new InvalidOperationException();
            a.Dispose();if(a.Applied||a.swaps!=6)throw new InvalidOperationException();
            if(!a.Apply(3)||!a.Apply(3))throw new InvalidOperationException();
            a.Restore();if(a.Applied||a.swaps!=40||a.Partial)throw new InvalidOperationException("restore "+a.swaps);
            if(!a.Apply(4)||!a.Apply(3))throw new InvalidOperationException();
            a.Restore();if(a.Applied||a.swaps!=91||a.Partial)throw new InvalidOperationException("restore "+a.swaps);
            if(!a.Apply(5)||a.Partial||!a.Apply(6)||a.Partial||!a.Apply(3))throw new InvalidOperationException("Fetch");
            a.Restore();if(a.Applied||a.swaps!=159||a.Partial)throw new InvalidOperationException("restore "+a.swaps);
            foreach(int profile in new[]{5,6}){
                if(!a.Apply(profile))throw new InvalidOperationException("Dog cursor");
                int before=a.swaps;
                if(!a.GripMarker(true)||!a.GripMarker(true)||!a.GripMarker(false)||!a.GripMarker(false)
                   ||a.swaps!=before+2||!a.GripMarker(true))throw new InvalidOperationException("Drag marker");
                a.Restore();
                if(a.gripping||a.Applied||a.swaps!=before+20)throw new InvalidOperationException("Drag restore");
            }
        }
        for(int skin=0;skin<Catalog.Size;skin++)for(int i=0;i<192;i++)foreach(int n in new int[]{52,68,84,104,128,160}){
            var p=Anchor(i/12,i%12,false,n,skin);var q=Anchor(i/12,i%12,true,n,skin);
            if(Math.Abs(p.X+q.X-n)>1||p.Y!=q.Y||p.Y<1||p.Y>=n)throw new InvalidDataException();
        }
    }
}
