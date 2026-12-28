// Mimo · native Windows teaser wand with an independently rendered click-through cat.
using System;
using System.Diagnostics;
using System.Drawing;
using System.Drawing.Drawing2D;
using System.Drawing.Imaging;
using System.Reflection;
using System.Runtime.InteropServices;
using System.Windows.Forms;
using System.ComponentModel;
using System.Threading;
using System.IO;
using System.IO.Compression;
using Microsoft.Win32;
using System.Collections.Generic;

// One outstanding UI frame at most. Wake only during motion and its follow-through.
sealed class FramePulse : IDisposable {
    public const int Message=0x8000+87;
    [DllImport("kernel32",EntryPoint="CreateWaitableTimerExW")]
    static extern IntPtr CreateTimer(IntPtr attr,IntPtr name,uint flags,uint access);
    [DllImport("kernel32")] static extern bool SetWaitableTimer(IntPtr h,ref long due,int ms,IntPtr cb,IntPtr arg,bool resume);
    [DllImport("kernel32")] static extern uint WaitForSingleObject(IntPtr h,uint ms);
    [DllImport("kernel32")] static extern bool CloseHandle(IntPtr h);
    [DllImport("user32")] static extern bool PostMessage(IntPtr h,int msg,IntPtr w,IntPtr l);
    readonly IntPtr hwnd,alarm;
    readonly Thread worker;
    readonly AutoResetEvent wake=new AutoResetEvent(false);
    int pending;
    long until;
    volatile bool quit;
    public FramePulse(IntPtr window){
        hwnd=window;
        try{alarm=CreateTimer(IntPtr.Zero,IntPtr.Zero,2,0x100002);}
        catch(EntryPointNotFoundException){return;}
        if(alarm==IntPtr.Zero)return;
        worker=new Thread(Loop){IsBackground=true,Name="Mimo frames"};
        worker.Start();
    }
    public bool Active{get{return !quit&&worker!=null&&Stopwatch.GetTimestamp()<Interlocked.Read(ref until);}}
    public bool Start(){
        if(worker==null||quit)return false;
        long t=Stopwatch.GetTimestamp();
        if(Interlocked.Exchange(ref until,t+Stopwatch.Frequency*3/4)<=t)wake.Set();
        return true;
    }
    public void Received(){Interlocked.Exchange(ref pending,0);}
    void Loop(){
        long period=Stopwatch.Frequency/120;
        while(!quit){
            wake.WaitOne();
            long next=Stopwatch.GetTimestamp();
            while(Active){
                if(Interlocked.Exchange(ref pending,1)==0&&!PostMessage(hwnd,Message,IntPtr.Zero,IntPtr.Zero))Received();
                long t=Stopwatch.GetTimestamp();
                next+=period;
                if(next<=t)next=t+period;
                long due=-Math.Max(1,(next-t)*10000000/Stopwatch.Frequency);
                if(!SetWaitableTimer(alarm,ref due,0,IntPtr.Zero,IntPtr.Zero,false)||WaitForSingleObject(alarm,100)!=0){
                    quit=true;return;
                }
            }
        }
    }
    public void Dispose(){
        quit=true;wake.Set();
        if(worker!=null)worker.Join();
        if(alarm!=IntPtr.Zero)CloseHandle(alarm);
        wake.Dispose();
    }
}

class Motion {
    public static readonly int[] period={192,66,40,170,78,83,165,53,37,37,39,75,90,96,95,42,175};
    public static readonly string[] names={"待机","走路","奔跑","坐下","加载","趴下","睡觉","醒来","左爪","右爪","双爪","转圈摔倒","呼噜转身","伸懒腰","喵一声","打滚","倒看纸箱"};
    public int row,frame,phase;
    public static int SlideFrame(long t){
        return t<300?(int)(t/25):12+(int)((t-300)/42%24);
    }
    public int Slide(long t){return SlideFrame(Math.Max(0,t-start));}
    public bool calm;
    public bool PreviewGait(long t){return (row==1||row==2)&&t<hold;}
    long sample=-1;
    int dir,turns,peak;
    public bool reverse,dog,tug;
    const int ChaseMs=48*16;
    public bool Chasing(long t){return dog&&row==15&&t<hold;}
    long start,hold,last,travel=-1000,turnTime=-1000,untilShake,press;
    double speed;
    public bool faceRight;
    void Set(int r,long now) { if(row!=r){row=r;start=now;frame=0;} }
    public void Play(int r,long now,int ms=0){
        row=r; start=now; frame=0;hold=now+(ms>0?ms:dog&&r==15?ChaseMs:period[r]*12);
        if(dog&&r==15)reverse=false;
        last=now;
    }
    public void Wheel(int dz,long now){
        if(dz==0)return;
        if(dog){
            bool right=dz<0;
            if(!Chasing(now))Play(15,now);
            else if(right!=reverse){
                // Mirror around the forward pose so the nose stays near its previous position.
                start=now-(ChaseMs+32-(now-start)%ChaseMs)%ChaseMs;
            }
            reverse=right;
            last=now;
            hold=start+((now-start+100)/ChaseMs+1)*ChaseMs;
            return;
        }
        reverse=dz<0;
        if(row!=15||now>=hold)Play(15,now);
        else hold=start+((now-start)/504+1)*504;
    }
    public void Click(int button,long now){
        press=now; Play(button,now);
    }
    public void Tick(long now,int dx,int dy,bool drag,bool busy){
        double distance=Math.Sqrt((double)dx*dx+(double)dy*dy);
        bool move=distance>0;
        double dt=sample<0?16:Math.Max(1,Math.Min(36,now-sample));sample=now;
        speed+=(distance*16/dt-speed)*(1-Math.Exp(-dt/48.0));
        if(move||drag||busy){
            if((row==6||row==5)&&now>=hold)Play(7,now,530);
            last=now;
        }
        if(move){
            travel=now;
            if(Math.Abs(dx)>=3)faceRight=dx>0;
            int delta=Math.Abs(dx)>=Math.Abs(dy)?dx:dy;
            int direction=Math.Sign(delta)*(Math.Abs(dx)>=Math.Abs(dy)?1:2);
            if(now-turnTime>600){turns=0;peak=0;}
            if(direction==-dir && Math.Abs(delta)>=4 && now-turnTime>=45){
                turns++;turnTime=now;
            }
            if(Math.Abs(delta)>=4){dir=direction;peak=Math.Max(Math.Abs(delta),peak);}
            if(!calm&&turns>=4&&now>=untilShake&&!drag){
                Play(peak>=32?11:12,now);untilShake=now+1600;turns=0;peak=0;
            }
        }
        if(tug&&drag&&!busy){
            // A deliberate drag takes over from the short left-paw click.
            hold=now;Set(13,now);
        }else if(now>=hold){
            long idle=now-last;
            bool running=speed>=(row==2?9:17);
            int next=busy?4:drag&&now-press>300?13:now-travel<125?(calm?0:running?2:1):idle>=13000?6:idle>=12000?5:idle>=3600?3:0;
            Set(next,now);
        }
        frame=(int)((now-start)/period[row]%12);
        phase=(int)((now-start)*4/period[row]%48);
        if(dog&&row==15){
            phase=(int)((now-start)/16%48);
            frame=phase/4;
        }else if(row==15 && reverse)frame=11-frame;
    }
    public static void Test(){
        var m=new Motion();
        m.Tick(0,0,0,false,false);m.Expect(0);
        m.Tick(4000,0,0,false,false);m.Expect(3);
        m.Tick(12200,0,0,false,false);m.Expect(5);
        m.Tick(14000,0,0,false,false);m.Expect(6);
        m.Tick(15000,2,0,false,false);m.Expect(7);
        m.Tick(16000,4,0,false,false);m.Expect(1);
        m.Tick(16030,80,0,false,false);m.Expect(2);
        m.Tick(16200,0,0,false,true);m.Expect(4);
        for(int b=8;b<=10;b++){m.Click(b,17000+b);m.Expect(b);}
        m.Tick(18000,4,0,true,false);m.Expect(13);
        m.Wheel(-1,19000);m.Tick(19001,0,0,false,false);m.Expect(15);
        if(m.frame!=11)throw new Exception("wheel direction");
        LimpDrag.Test();
        m=new Motion{dog=true};
        m.Wheel(120,0);
        for(int j=0;j<48;j++){
            m.Tick(j*16,0,0,false,false);
            if(!m.Chasing(j*16)||m.reverse||m.phase!=j)throw new Exception("chase left");
        }
        m.Tick(768,0,0,false,false);m.Expect(0);
        m.Wheel(-120,900);m.Wheel(-120,932);m.Tick(1060,0,0,false,false);
        if(!m.reverse||m.phase!=10)throw new Exception("chase right");
        m.Wheel(120,1060);m.Tick(1060,0,0,false,false);
        if(m.reverse||m.phase!=40)throw new Exception("chase turn");
        m.Click(8,1070);if(m.Chasing(1070))throw new Exception("chase interrupt");
        foreach(int v in new int[]{8,55}){
            m=new Motion();
            for(int j=0;j<6;j++)m.Tick(j*90,j%2==0?v:-v,0,false,false);
            m.Expect(v==8?12:11);
        }
        m.Play(14,1000);m.Expect(14);
        m=new Motion();m.Play(1,0);
        for(int k=0;k<48;k++){m.Tick((k*66+3)/4,1,0,false,false);if(m.phase!=k)throw new InvalidOperationException();}
        m=new Motion{calm=true};m.Tick(100,100,0,false,false);m.Expect(0);
    }
    void Expect(int x){if(row!=x)throw new Exception("Motion "+x+" -> "+row);}
}

// Only read the output device's volume level. No audio stream is opened.
[ComImport,Guid("BCDE0395-E52F-467C-8E3D-C4579291692E")] class DeviceEnumerator {}
[ComImport,Guid("A95664D2-9614-4F35-A746-DE8DB63617E6"),InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
interface Devices {void Skip();void GetDefaultAudioEndpoint(int flow,int role,out Device d);}
[ComImport,Guid("D666063F-1587-4E43-81F1-B948E807363F"),InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
interface Device {void Activate(ref Guid id,int ctx,IntPtr activation,[MarshalAs(UnmanagedType.IUnknown)]out object o);}
[ComImport,Guid("5CDF2C82-841E-4546-9722-0CF74078229A"),InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
interface Volume {
    void A();void B();void C();void D();void E();void F();void GetMasterVolumeLevelScalar(out float v);
}
class Mimo:Form{
    const string OverlayTitle="Mimo.CatPointer.20261226.Overlay";
    [DllImport("user32",CharSet=CharSet.Unicode)] static extern IntPtr FindWindow(string cls,string title);
    [DllImport("user32",CharSet=CharSet.Unicode)] static extern int RegisterWindowMessage(string name);
    [DllImport("user32")] static extern bool PostMessage(IntPtr hwnd,int message,IntPtr w,IntPtr l);
    static readonly int GuideMessage=RegisterWindowMessage(OverlayTitle+".OpenGuide");
    [StructLayout(LayoutKind.Sequential)] struct RawDevice {public ushort page,usage;public uint flags;public IntPtr target;}
    [StructLayout(LayoutKind.Sequential)] struct Info {public int size,flags;public IntPtr cursor;public Point pos;}
    [StructLayout(LayoutKind.Sequential,Pack=1)] struct Blend {public byte op,flags,opacity,alpha;}
    [DllImport("user32")] static extern bool RegisterRawInputDevices(RawDevice[] dev,uint n,int size);
    [DllImport("user32")] static extern uint GetRawInputData(IntPtr input,uint command,IntPtr data,ref uint len,uint header);
    [DllImport("user32")] static extern bool GetCursorInfo(ref Info info);
    [DllImport("user32")] static extern bool SetWindowPos(IntPtr hwnd,IntPtr after,int x,int y,int width,int height,int flags);
    [DllImport("user32")] static extern IntPtr LoadCursor(IntPtr h,int id);
    [DllImport("user32")] static extern bool SetProcessDpiAwarenessContext(IntPtr value);
    [DllImport("user32")] static extern bool SetProcessDPIAware();
    [DllImport("user32",SetLastError=true)] static extern bool UpdateLayeredWindow(IntPtr wnd,IntPtr dc,ref Point at,ref Size size,IntPtr mem,ref Point origin,int key,ref Blend blend,int flags);
    [DllImport("gdi32")] static extern IntPtr CreateCompatibleDC(IntPtr dc);
    [DllImport("gdi32")] static extern bool DeleteDC(IntPtr dc);
    [DllImport("gdi32")] static extern IntPtr SelectObject(IntPtr dc,IntPtr obj);
    [DllImport("gdi32")] static extern bool DeleteObject(IntPtr obj);
    protected override CreateParams CreateParams {
        get{var cp=base.CreateParams; cp.ExStyle|=0x80000|0x20|0x80|0x08000000;return cp;}
    }
    protected override bool ShowWithoutActivation{get{return true;}}
    readonly Stopwatch clock=Stopwatch.StartNew();
    readonly Motion motion=new Motion();
    Bitmap[] sheets;
    readonly LimpDrag pull=new LimpDrag();
    long huntDemo=-1000;
    readonly TextPaw textPaw=new TextPaw();
    readonly Rest rest=new Rest();
    int previewRest;
    readonly System.Windows.Forms.Timer timer=new System.Windows.Forms.Timer();
    FramePulse pulse;
    readonly IntPtr hourglass=LoadCursor(IntPtr.Zero,32514),appStarting=LoadCursor(IntPtr.Zero,32650);
    static string[] companions {get{return Catalog.name;}}
    Icon[] trayIcons;
    readonly NotifyIcon tray=new NotifyIcon();
    void SyncTray(){
        tray.Icon=trayIcons[skin];
        tray.Text="Mimo "+Application.ProductVersion+" · "+companions[skin]+(roaming?" · 自由闲逛":"")+" · 双击打开图鉴，右键菜单";
    }
    void CheckTray(int expected){
        if(skin!=expected||tray.Icon!=trayIcons[expected]||!tray.Text.Contains(companions[expected])||tray.Visible)
            throw new Exception("Tray mismatch: "+companions[expected]);
    }
    ContextMenuStrip menu;
    bool paused,hidden,testing,dragging;
    int skin=Catalog.Default;
    static int Facing {get{return 2*Catalog.Size;}}
    static int Pounce {get{return 3*Catalog.Size;}}
    static int Chase {get{return 4*Catalog.Size;}}
    static int Tug {get{return 5*Catalog.Size;}}
    static int Slide {get{return 6*Catalog.Size;}}
    static int Extras {get{return 7*Catalog.Size;}}
    readonly Ear ear;
    int mode;
    long lastDraw=-100;
    bool posted,partialWarned;
    bool settings;
    readonly ToolStripMenuItem display=new ToolStripMenuItem("指针显示");
    readonly ToolStripMenuItem spacing=new ToolStripMenuItem("跟随距离");
    readonly ToolStripMenuItem roamItem=new ToolStripMenuItem("自由闲逛（与鼠标分离）");
    readonly ToolStripMenuItem chances=new ToolStripMenuItem("追扑鼠标概率");
    void SyncChance(){
        var pet=Catalog.pets[skin];
        int preset=RoamProfile.For(pet.spec.id).CursorPounce;
        int choice=preferences.Chance(pet.key);
        roam.CursorOverride=choice;
        chances.Text="追扑鼠标概率 · "+companions[skin].Replace("&","&&")+" "+(choice<0?preset:choice)+"%";
        chances.DropDownItems[0].Text="性格默认（"+preset+"%）";
        foreach(ToolStripMenuItem item in chances.DropDownItems)item.Checked=(int)item.Tag==choice;
    }
    readonly Roam roam=new Roam(new Random(),true);
    bool roaming;
    Point roamMonitor;
    int requested=-1;
    readonly DesktopPreferences preferences=DesktopPreferences.Load();
    readonly ToolStripMenuItem sizes=new ToolStripMenuItem("大小");
    readonly ToolStripMenuItem quiet=new ToolStripMenuItem("减少动作（停用扒拉、滚轮动作、指针摆动和物件互动）"){CheckOnClick=true};
    void SavePreferences(){
        if(!preferences.Save())PreferenceWarning();
    }
    static int SavedPet(){
        string key=DesktopPreferences.Read(DesktopPreferences.PetFile);
        int index=Array.FindIndex(Catalog.pets,p=>String.Equals(p.key,key,StringComparison.OrdinalIgnoreCase));
        return index>=0?index:Catalog.Default;
    }
    void ChoosePet(int index){
        selectCat(index);
        // Both the guide and tray choose through this handler. Automatic
        // fallback while a pack is missing must not replace a saved choice.
        if(!DesktopPreferences.Write(DesktopPreferences.PetFile,Catalog.pets[index].key))PreferenceWarning();
    }
    static bool SavedRoam(){
        return DesktopPreferences.Read(DesktopPreferences.ModeFile)=="roam";
    }
    void SetRoaming(bool value,bool save){
        if(roaming!=value){
            ear.Restore();trail.Reset();pull.Reset();textPaw.Reset();rest.Reset(now);
            dragging=false;previewRest=0;huntDemo=-1000;requested=-1;
            prev=Cursor.Position;motion.Play(0,now,1);oldId=-1;
            roaming=value;roamItem.Checked=value;spacing.Enabled=!value;
            SyncPointerMenu();
            if(value){roamMonitor=prev;roam.Reset();}
            if(Catalog.Size>0)SyncTray();
            if(guide!=null)guide.Sync(skin,paused,roaming);
        }
        if(save&&!DesktopPreferences.Write(DesktopPreferences.ModeFile,value?"roam":"follow"))PreferenceWarning();
    }
    void SetPaused(bool value){
        paused=preferences.Paused=value;
        if(paused)ear.Restore();
        pause.Text=paused?"继续显示":"暂停并隐藏";
        if(guide!=null)guide.Sync(skin,paused,roaming);
        SavePreferences();
    }
    void PreferenceWarning(){
        tray.ShowBalloonTip(3000,"Mimo","本次选择已生效，但无法保存。",ToolTipIcon.Info);
    }
    void SetMode(int which){
        mode=which;oldId=-1;
        if(mode==2)ear.Restore();
        SyncPointerMenu();
    }
    void SyncPointerMenu(){
        foreach(ToolStripMenuItem item in display.DropDownItems){
            int id=(int)item.Tag;
            item.Enabled=!roaming||id==3||id==2;
            item.Checked=id==(roaming&&mode!=2?3:mode);
        }
    }
    void ApplyPointerSuite(){
        int profile=(Catalog.plush[skin]?5:3)+(motion.calm?1:0);
        if(!ear.Apply(profile)){
            SetMode(2);
            tray.ShowBalloonTip(3800,"Mimo","未能加载动态指针，已保留原箭头。",ToolTipIcon.Info);
        }else if(ear.Partial&&!partialWarned){
            partialWarned=true;
            tray.ShowBalloonTip(4500,"Mimo","部分系统指针未能临时替换。可右键添加系统方案并手动选择。",ToolTipIcon.Info);
        }
    }
    int pixels=68,oldId=-1;
    Point prev,drawn;
    IntPtr mem,original,buffer;
    readonly Dictionary<int,IntPtr> frames=new Dictionary<int,IntPtr>();
    readonly Queue<int> frameOrder=new Queue<int>();
    Volume mixer;float level;long nextAudio;
    long now{get{return clock.ElapsedMilliseconds;}}
    internal static string ActionLabel(int pet,int id){return Catalog.labels[pet][id];}
    Guide guide;
    readonly ToolStripMenuItem cat=new ToolStripMenuItem("切换伙伴");
    Guide NewGuide(){
        return new Guide(sheets,trayIcons,companions,skin,paused,roaming,
            delegate(int i){cat.DropDownItems[i].PerformClick();},delegate{pause.PerformClick();},
            delegate(bool value){SetRoaming(value,true);});
    }
    void TrayDoubleClick(object sender,MouseEventArgs e){
        if(e.Button==MouseButtons.Left)OpenGuide();
    }
    void OpenGuide(){
        if(Catalog.Size==0){OpenFolder();return;}
        if(guide==null){
            guide=NewGuide();
            guide.FormClosed+=delegate{guide=null;};
        }
        if(testing)return;
        if(guide.WindowState==FormWindowState.Minimized)guide.WindowState=FormWindowState.Normal;
        if(!guide.Visible)guide.Show();
        guide.Activate();
    }
    bool InGuide(){
        // Hover works before a click. A window covering the guide must still
        // receive normal desktop behavior, even inside the guide's bounds.
        return guide!=null&&guide.Visible&&guide.WindowState!=FormWindowState.Minimized
            &&RoamTarget.Root(Cursor.Position)==guide.Handle;
    }
    internal static Bitmap Sheet(string name){
        using(var s=Assembly.GetExecutingAssembly().GetManifestResourceStream(name))
        using(var img=new Bitmap(s)) return new Bitmap(img);
    }
    Action<int> selectCat;
    readonly System.Windows.Forms.Timer libraryTimer=new System.Windows.Forms.Timer{Interval=1200};
    readonly ToolStripMenuItem statusItem=new ToolStripMenuItem(){Enabled=false,Visible=false};
    bool scanning;
    Library.Scan waiting;
    void ReadLibrary(object sender,EventArgs args){
        if(menu.Visible||settings||scanning)return;
        if(waiting!=null){ApplyRoster(waiting);waiting=null;return;}
        scanning=true;
        var before=Catalog.pets;
        ThreadPool.QueueUserWorkItem(delegate{
            var scan=Library.Read(before);
            try{
                BeginInvoke((MethodInvoker)delegate{
                    scanning=false;
                    if(scan==null)return;
                    if(IsDisposed){scan.Discard(before);return;}
                    if(menu.Visible||settings){waiting=scan;return;}
                    ApplyRoster(scan);
                });
            }catch(InvalidOperationException){if(scan!=null)scan.Discard(before);}
        });
    }
    internal static void OpenFolder(){
        try{
            Directory.CreateDirectory(Library.Root);
            Process.Start(new ProcessStartInfo(Library.Root){UseShellExecute=true,Verb="open"});
        }catch(Exception e){MessageBox.Show(e.Message,"Mimo");}
    }
    void Choices(){
        while(cat.DropDownItems.Count>0)cat.DropDownItems[0].Dispose();
        foreach(string name in companions){
            int index=cat.DropDownItems.Count;
            var item=new ToolStripMenuItem(name.Replace("&","&&")){Checked=skin==index};
            item.Click+=delegate{ChoosePet(index);};
            cat.DropDownItems.Add(item);
        }
        cat.Enabled=Catalog.Size>0;
        chances.Enabled=Catalog.Size>0;
        actions.Enabled=Catalog.Size>0;
        if(Catalog.Size>0)selectCat(skin);
        else{
            chances.Text="追扑鼠标概率";
            tray.Icon=SystemIcons.Application;
            tray.Text="Mimo · 打开宠物文件夹，放入一只伙伴";
        }
    }
    void ApplyRoster(Library.Scan scan){
        statusItem.Text=scan.warning.Replace("&","&&");
        statusItem.Visible=scan.warning.Length>0;
        var previous=Catalog.pets;
        if(System.Linq.Enumerable.SequenceEqual(previous,scan.next))return;
        string keep=previous.Length>0?previous[skin].key:null;
        ear.Restore();
        if(original!=IntPtr.Zero){SelectObject(mem,original);original=IntPtr.Zero;}
        foreach(var image in frames.Values)DeleteObject(image);
        frames.Clear();frameOrder.Clear();oldId=-1;trail.Reset();roam.Reset();
        Catalog.Apply(scan.next);
        skin=Array.FindIndex(scan.next,p=>p.key==keep);
        if(skin<0)skin=SavedPet();
        LoadSheets();
        if(guide!=null){
            if(Catalog.Size==0){var closing=guide;guide=null;closing.Close();closing.Dispose();}
            else guide.Reload(sheets,trayIcons,companions);
        }
        Choices();
        if(Catalog.Size==0&&!testing){Hide();hidden=true;}
        foreach(var p in System.Linq.Enumerable.Except(previous,scan.next))p.Dispose();
    }
    void LoadSheets(){
        trayIcons=Array.ConvertAll(Catalog.pets,p=>p.icon);
        sheets=new Bitmap[8*Catalog.Size];
        for(int j=0;j<Catalog.Size;j++)
            for(int k=0;k<8;k++)sheets[k*Catalog.Size+j]=Catalog.pets[j].art[k];
    }
    readonly ToolStripMenuItem actions=new ToolStripMenuItem("试试动作");
    // Exercise actual background scans, UI callbacks and file moves in a private library.
    static void LibraryTest(string home){
        using(var app=new Mimo(true)){
            int originalCount=Catalog.Size;
            var handle=app.Handle;
            app.guide=app.NewGuide();
            app.guide.FormClosed+=delegate{app.guide=null;};
            app.libraryTimer.Interval=100;
            app.libraryTimer.Tick+=app.ReadLibrary;
            app.libraryTimer.Start();
            Action<int> wait=delegate(int count){
                var timeout=Stopwatch.StartNew();
                do{
                    Application.DoEvents();Thread.Sleep(10);
                    if(timeout.ElapsedMilliseconds>15000)throw new Exception("Library count "+Catalog.Size+" expected "+count);
                }while(app.scanning||Catalog.Size!=count||app.cat.DropDownItems.Count!=count);
                if(count>0){
                    app.CheckTray(app.skin);
                    app.Render(new Point(-20000,-20000),0,0,false,68);
                }
            };
            string key=Catalog.pets[app.skin].key;
            string outside=Path.Combine(home,"away"), source=Path.Combine(Library.Root,key);
            var stillHere=Catalog.pets[app.skin];
            var manifest=Path.Combine(source,"pet.json");
            var backup=File.ReadAllBytes(manifest);
            File.WriteAllText(manifest,"{invalid");
            var delay=Stopwatch.StartNew();
            while(delay.ElapsedMilliseconds<350){Application.DoEvents();Thread.Sleep(10);}
            if(app.statusItem.Text.Length==0||Catalog.pets[app.skin]!=stillHere)throw new Exception("Damaged metadata replaced a valid pet");
            File.WriteAllBytes(manifest,backup);
            Directory.Move(source,outside);
            wait(originalCount-1);
            string dest=Path.Combine(Library.Root,"新伙伴 副本");
            Directory.CreateDirectory(dest);
            File.Copy(Path.Combine(outside,"pet.json"),Path.Combine(dest,"pet.json"));
            File.WriteAllText(Path.Combine(dest,"pet.py"),"raise RuntimeError()");
            var deadline=Stopwatch.StartNew();
            while(deadline.ElapsedMilliseconds<450){Application.DoEvents();Thread.Sleep(10);}
            if(Catalog.Size!=originalCount-1||app.statusItem.Text.Length==0)throw new Exception("Partial folder");
            foreach(var path in Directory.GetDirectories(outside))
                Directory.Move(path,Path.Combine(dest,Path.GetFileName(path)));
            wait(originalCount);
            int added=Array.FindIndex(Catalog.pets,p=>p.key=="新伙伴 副本");
            app.cat.DropDownItems[added].PerformClick();app.CheckTray(added);
            if(SavedPet()!=added)throw new Exception("Lost Unicode folder selection");
            Themes(false);
            if(originalCount<10){
                string other=Path.Combine(Library.Root,"另一只");
                foreach(var path in Directory.GetFiles(dest,"*",SearchOption.AllDirectories)){
                    string file=other+path.Substring(dest.Length);
                    Directory.CreateDirectory(Path.GetDirectoryName(file));File.Copy(path,file);
                }
                wait(originalCount+1);
                if(Catalog.pets[app.skin].key!="新伙伴 副本"||SavedPet()!=app.skin||companions.Length!=new HashSet<string>(companions).Count)
                    throw new Exception("Lost selection or duplicate menu entry");
                Directory.Move(other,Path.Combine(home,"extra"));
                wait(originalCount);
            }
            if(app.guide!=null){app.guide.Check();}
            Directory.Move(Library.Root,Path.Combine(home,"removed"));
            wait(0);
            if(app.guide!=null)throw new Exception("Stale guide after last removal");
            Library.Prepare(home);
            if(Directory.GetDirectories(Library.Root).Length!=0)throw new Exception("Reseeded deleted pets");
            Directory.Move(Path.Combine(home,"removed","新伙伴 副本"),source);
            wait(1);
            if(Catalog.pets[0].key!=key)throw new Exception("Wrong fallback");
            Themes(false);
        }
    }
    public Mimo(bool test,bool forceRoam=false) {
        testing=test;
        skin=SavedPet();
        pixels=preferences.Pixels;
        trail.Spacing=preferences.Spacing;
        motion.calm=quiet.Checked=preferences.Quiet;
        paused=preferences.Paused;
        ear=new Ear(test);
        FormBorderStyle=FormBorderStyle.None; ShowInTaskbar=false;TopMost=true;
        AutoScaleMode=AutoScaleMode.None; StartPosition=FormStartPosition.Manual;
        Location=new Point(-20000,-20000);ClientSize=new Size(84,84);
        LoadSheets();
        mem=CreateCompatibleDC(IntPtr.Zero);
        menu=new ContextMenuStrip();
        foreach(string label in new[]{"动态逗猫棒 + 猫咪","仅指针（17 种状态）","耳尖融合","金色定位点","保留原箭头"}){
            int ix=new[]{3,4,0,1,2}[display.DropDownItems.Count];
            int index=display.DropDownItems.Count;
            display.DropDownItems.Add(label,null,delegate{
                SetMode(ix);preferences.Pointer=ix;SavePreferences();
            });
            display.DropDownItems[index].Tag=ix;
        }
        SetMode(preferences.Pointer);
        menu.Items.Add(display);
        quiet.CheckedChanged+=delegate{
            motion.calm=preferences.Quiet=quiet.Checked;motion.Play(0,now,1);SavePreferences();
        };
        menu.Items.Add(quiet);
        menu.Items.Insert(0,new ToolStripMenuItem("打开伙伴图鉴",null,delegate{OpenGuide();}));
        menu.Items.Insert(1,new ToolStripSeparator());
        roamItem.Click+=delegate{SetRoaming(!roaming,true);};
        menu.Items.Insert(2,roamItem);
        foreach(int value in new[]{-1,0,10,20,30,40,50,60,70,80,90,100}){
            int percent=value;
            var option=new ToolStripMenuItem(percent<0?"性格默认":percent==0?"0%（总是跑开）":
                percent==100?"100%（总是追扑）":percent+"%"){Tag=percent};
            option.Click+=delegate{
                preferences.SetChance(Catalog.pets[skin].key,percent);
                SyncChance();SavePreferences();
            };
            chances.DropDownItems.Add(option);
        }
        menu.Items.Insert(3,chances);
        var firstRest=new ToolStripMenuItem();
        var secondRest=new ToolStripMenuItem();
        firstRest.Click+=delegate{if(roaming)requested=16;else previewRest=1;};
        secondRest.Click+=delegate{if(roaming)requested=17;else previewRest=2;};
        selectCat=delegate(int next){
            requested=-1;
            skin=next;motion.dog=Catalog.chase[skin];motion.tug=Catalog.tug[skin];pull.Reset();dragging=false;
            SyncTray();SyncChance();
            display.DropDownItems[0].Text=Catalog.plush[skin]?"动态公仔 + "+companions[skin]:"动态逗猫棒 + 猫咪";
            for(int i=0;i<cat.DropDownItems.Count;i++)((ToolStripMenuItem)cat.DropDownItems[i]).Checked=i==skin;
            firstRest.Visible=secondRest.Visible=Catalog.rest[skin];
            firstRest.Text=ActionLabel(skin,16);
            secondRest.Text=ActionLabel(skin,17);
            if(guide!=null)guide.Sync(skin,paused,roaming);
            huntDemo=-1000;
            rest.Reset(now);previewRest=0;
            textPaw.Reset();motion.Play(motion.calm?0:12,now);
        };
        menu.Items.Add(cat);
        menu.Items.Add("打开宠物文件夹",null,delegate{OpenFolder();});
        menu.Items.Add(statusItem);
        foreach(int sz in DesktopPreferences.Sizes){
            int n=sz;
            var opt=new ToolStripMenuItem(n+" px"){Checked=n==pixels};
            opt.Click+=delegate{
                pixels=preferences.Pixels=n;
                foreach(ToolStripMenuItem a in sizes.DropDownItems)a.Checked=a==opt;
                SavePreferences();
            };
            sizes.DropDownItems.Add(opt);
        }
        menu.Items.Add(sizes);
        foreach(string label in new[]{"近一些","适中","远一些"}){
            int index=spacing.DropDownItems.Count;
            var opt=new ToolStripMenuItem(label){Checked=index==trail.Spacing};
            opt.Click+=delegate{
                trail.Spacing=preferences.Spacing=index;
                foreach(ToolStripMenuItem item in spacing.DropDownItems)item.Checked=item==opt;
                SavePreferences();
            };
            spacing.DropDownItems.Add(opt);
        }
        menu.Items.Add(spacing);

        for(int i=0;i<16;i++){
            int ix=i;actions.DropDownItems.Add(Motion.names[ix],null,delegate{
                if(roaming){requested=ix;return;}
                rest.Reset(now);previewRest=0;
                motion.Play(ix,now,Catalog.tug[skin]&&ix==13?2320:0);
            });
        }
        actions.DropDownItems.Add("扭屁股扑击",null,delegate{
            if(roaming){requested=18;return;}
            rest.Reset(now);previewRest=0;motion.Play(0,now,1);
            huntDemo=now;pulse.Start();
        });
        actions.DropDownItems.Add(firstRest);
        actions.DropDownItems.Add(secondRest);
        actions.DropDownOpening+=delegate{
            while(actions.DropDownItems.Count>19){
                var item=actions.DropDownItems[19];
                actions.DropDownItems.RemoveAt(19);
                item.Dispose();
            }
            firstRest.Visible=secondRest.Visible=Catalog.rest[skin];
            for(int i=19;i<Catalog.labels[skin].Length;i++){
                int choice=i-16;
                actions.DropDownItems.Add(ActionLabel(skin,i),null,delegate{if(roaming)requested=choice+16;else previewRest=choice;});
            }
            for(int i=0;i<16;i++)actions.DropDownItems[i].Text=ActionLabel(skin,i);
        };
        menu.Items.Add(actions);
        Choices();motion.Play(0,now,1);
        menu.Items.Add("添加系统指针…",null,delegate{
            settings=true;ear.Restore();
            try{InstallThemes();}finally{settings=false;}
        });
        menu.Items.Add(new ToolStripSeparator());
        pause=new ToolStripMenuItem(paused?"继续显示":"暂停并隐藏");
        pause.Click+=delegate{SetPaused(!paused);};
        menu.Items.Add(pause);
        menu.Items.Add("退出 Mimo",null,delegate{Close();});
        tray.ContextMenuStrip=menu;
        tray.MouseDoubleClick+=TrayDoubleClick;
        SetRoaming(forceRoam||SavedRoam(),false);
        if(test){
            int initial=skin;
            CheckTray(initial);
            TrayDoubleClick(tray,new MouseEventArgs(MouseButtons.Right,2,0,0,0));
            if(guide!=null||tray.ContextMenuStrip!=menu)throw new Exception("Tray menu");
            TrayDoubleClick(tray,new MouseEventArgs(MouseButtons.Left,2,0,0,0));
            if(guide==null||skin!=initial)throw new Exception("Double click must only open guide");
            guide.Dispose();guide=null;
            var handles=new HashSet<IntPtr>();
            for(int i=0;i<companions.Length;i++){
                if(!handles.Add(trayIcons[i].Handle))throw new Exception("Duplicate tray icon");
                cat.DropDownItems[i].PerformClick();
                CheckTray(i);
                if(SavedPet()!=i)throw new Exception("Pet not remembered");
            }
            cat.DropDownItems[initial].PerformClick();
            return;
        }
        prev=Cursor.Position;
        Text=OverlayTitle;
        tray.Visible=true;
        buffer=Marshal.AllocHGlobal(128);
        RawDevice mouse=new RawDevice{page=1,usage=2,flags=0x100,target=Handle};
        if(!RegisterRawInputDevices(new[]{mouse},1,Marshal.SizeOf(mouse)))
            tray.ShowBalloonTip(3500,"Mimo","当前环境未启用拍爪和滚轮动作。",ToolTipIcon.Info);
        pulse=new FramePulse(Handle);
        timer.Interval=16;
        timer.Tick+=delegate{
            if(!pulse.Active||now-lastDraw>35)Tick(this,EventArgs.Empty);
        };
        libraryTimer.Tick+=ReadLibrary;
        libraryTimer.Start();
        timer.Start();
    }
    ToolStripMenuItem pause;
    const string schemeKey=@"Control Panel\Cursors\Schemes";
    static string[] roles="Arrow Help AppStarting Wait Crosshair IBeam NWPen No SizeNS SizeWE SizeNWSE SizeNESW SizeAll UpArrow Hand Pin Person".Split(' ');
    static string[] themeNames {get{return Array.ConvertAll(Catalog.Themes,d=>"Mimo - "+(d=="Ragdoll"?"Ragdoll 2":d));}}
    static void Themes(bool write){
        string root=Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData),"Mimo","Pointers-1");
        {
            var themeNames=Mimo.themeNames;
            using(var live=Assembly.GetExecutingAssembly().GetManifestResourceStream("Live.zip"))
            using(var extra=new ZipArchive(live,ZipArchiveMode.Read))
            using(var plush=Assembly.GetExecutingAssembly().GetManifestResourceStream("Fetch.zip"))
            using(var fetch=new ZipArchive(plush,ZipArchiveMode.Read))
            for(int i=0;i<themeNames.Length;i++){
                string dir=Catalog.Themes[i];
                string[] paths=new string[17];
                for(int j=0;j<17;j++){
                    string file=dir=="Wand"||dir=="Plush"?Ear.names[j]:roles[j]+(j==0||j==2||j==3||j==14?".ani":".cur");
                    byte[] bytes;
                    if(dir=="Wand"||dir=="Plush"){
                        var entry=(dir=="Wand"?extra:fetch).GetEntry(file);
                        if(entry==null||entry.Length<64)throw new InvalidDataException(file);
                        using(var src=entry.Open())
                        using(var data=new MemoryStream()){src.CopyTo(data);bytes=data.ToArray();}
                    }else bytes=Catalog.schemes[dir].cursors[file];
                    string path=paths[j]=Path.Combine(root,dir=="Ragdoll"?"Ragdoll-2":dir,file);
                    if(!write)continue;
                    Directory.CreateDirectory(Path.GetDirectoryName(path));
                    if(path.Contains(","))throw new IOException("方案路径中含有逗号。请从压缩包手动选择指针。");
                    {
                        if(File.Exists(path)){
                            if(!System.Linq.Enumerable.SequenceEqual(File.ReadAllBytes(path),bytes))
                                throw new IOException("同名指针已经修改，已跳过覆盖。");
                        }else File.WriteAllBytes(path,bytes);
                    }
                }
                if(write)using(var key=Registry.CurrentUser.CreateSubKey(schemeKey)){
                    string value=string.Join(",",paths);
                    object existing=key.GetValue(themeNames[i]);
                    if(existing!=null && !value.Equals(existing))
                        throw new IOException("有其他同名方案，已跳过覆盖。");
                    key.SetValue(themeNames[i],value,RegistryValueKind.String);
                }
            }
        }
    }
    void InstallThemes(){
        if(MessageBox.Show("将 "+string.Join("、",themeNames)+" 保存到当前用户的 %LOCALAPPDATA%\\Mimo\\Pointers-1，添加可选方案并暂停跟随。原有方案保持不变。\\n\\n在接下来的“指针”页中选择方案，点“应用”才会生效。继续吗？","Mimo · 添加 Windows 指针",MessageBoxButtons.OKCancel,MessageBoxIcon.Information)!=DialogResult.OK)return;
        try{
            Themes(true);SetPaused(true);
            Process.Start(Path.Combine(Environment.SystemDirectory,"control.exe"),"main.cpl,,1");
        }catch(Exception e){MessageBox.Show(e.Message,"Mimo");}
    }
    protected override void WndProc(ref Message m){
        if(GuideMessage!=0&&m.Msg==GuideMessage&&!testing&&timer.Enabled){
            OpenGuide();return;
        }
        if(m.Msg==FramePulse.Message&&pulse!=null){
            pulse.Received();
            if(testing){TestFrame();return;}
            if(timer.Enabled&&now-lastDraw>=4)Tick(this,EventArgs.Empty);
            return;
        }
        if(m.Msg==0x84){m.Result=new IntPtr(-1);return;}
        if(m.Msg==255&&!roaming&&Catalog.Size>0&&!testing&&!paused&&buffer!=IntPtr.Zero&&!menu.Visible&&!InGuide()){
            uint len=128,head=(uint)(8+2*IntPtr.Size);
            uint got=GetRawInputData(m.LParam,0x10000003,buffer,ref len,head);
            if(got<=128&&got>=head+8&&Marshal.ReadInt32(buffer)==0){
                int f=(ushort)Marshal.ReadInt16(buffer,(int)head+4);
                if((f&0xc15)!=0)rest.Reset(now);
                if(!motion.calm&&(f&0x400)!=0)motion.Wheel(Marshal.ReadInt16(buffer,(int)head+6),now);
                if((f&21)!=0)motion.Click((f&16)!=0?10:(f&1)!=0?8:9,now);
                // Coalesce high-polling-rate input and always read the latest OS position.
                if(mode!=4&&!pulse.Start()&&!posted&&now-lastDraw>=7){
                    posted=true;
                    BeginInvoke((MethodInvoker)delegate{
                        posted=false;
                        if(!IsDisposed&&timer.Enabled&&now-lastDraw>=7)Tick(this,EventArgs.Empty);
                    });
                }
            }
        }
        base.WndProc(ref m);
    }
    void Audio(){
        if(now<nextAudio)return;
        nextAudio=now+260;
        try{
            if(mixer==null){
                Device d;var e=(Devices)new DeviceEnumerator();e.GetDefaultAudioEndpoint(0,0,out d);
                Guid id=typeof(Volume).GUID;object v;d.Activate(ref id,23,IntPtr.Zero,out v);
                mixer=(Volume)v;mixer.GetMasterVolumeLevelScalar(out level);
                Marshal.ReleaseComObject(d);Marshal.ReleaseComObject(e);
            }else{
                float v;mixer.GetMasterVolumeLevelScalar(out v);
                if(Math.Abs(v-level)>.001&&motion.row!=14){rest.Reset(now);motion.Play(14,now);}
                level=v;
            }
        }catch(COMException){mixer=null;nextAudio=now+8000;}
    }
    readonly Trail trail=new Trail();
    bool SuppressOverlay(bool overGuide){
        bool suspended=Catalog.Size==0||paused||settings||menu.Visible;
        if(!suspended&&!overGuide)return false;
        pull.Reset();dragging=false;
        rest.Reset(now);
        textPaw.Reset();
        // The guide can change pets while the desktop sprite is hidden.
        // Release the tug marker and keep the selected cursor profile live.
        if(suspended||mode==2)ear.Restore();
        else if(roaming||mode>=3){
            if(!ear.GripMarker(false))ear.Restore();
            ApplyPointerSuite();
        }else ApplyTip();
        if(!hidden){Hide();hidden=true;}
        timer.Interval=60;
        return true;
    }
    void Tick(object sender,EventArgs args){
        lastDraw=now;
        if(SuppressOverlay(InGuide()))return;
        if(roaming){
            if(mode!=2)ApplyPointerSuite();
            var work=Screen.FromPoint(roamMonitor).WorkingArea;
            roamMonitor=new Point(work.Left+work.Width/2,work.Top+work.Height/2);
            var mouse=Cursor.Position;
            roam.Step(work,pixels,skin,motion.calm,lastDraw,mouse);
            if(requested>=0){
                roam.Play(requested);requested=-1;
                roam.Step(work,pixels,skin,motion.calm,lastDraw,mouse);
            }
            if(hidden){hidden=false;oldId=-1;Show();}
            timer.Interval=roam.Leaping||roam.Escaping||roam.Chasing?16:roam.Walking?24:32;
            Render(roam.At,roam.Row,roam.Frame,roam.Flip,pixels);
            return;
        }
        Info ci=new Info{size=Marshal.SizeOf(typeof(Info))};
        if(!GetCursorInfo(ref ci)||(ci.flags&1)==0){
            if(!ear.GripMarker(false))ear.Restore();
            pull.Reset();
            rest.Reset(now);
            if(!hidden){Hide();hidden=true;}timer.Interval=60;return;
        }
        bool normal=ci.cursor==Ear.Arrow;
        bool busy=ci.cursor==hourglass||ci.cursor==appStarting;
        bool text=ci.cursor==Ear.Beam,link=ci.cursor==Ear.Hand;
        if((!normal||mode!=3||!motion.tug)&&!ear.GripMarker(false))ear.Restore();
        if(mode==3||mode==4){
            ApplyPointerSuite();
            if(mode==4){
                pull.Reset();
                rest.Reset(now);previewRest=0;
                if(!hidden){Hide();hidden=true;}timer.Interval=60;return;
            }
        }
        bool textMode=mode==3&&text&&!motion.Chasing(now);
        if(!textMode)textPaw.Reset();
        if(!normal&&!busy&&Ear.YieldToTool(ci.cursor,mode)){
            pull.Reset();
            if(!hidden){Hide();hidden=true;}
            rest.Reset(now);dragging=false;timer.Interval=16;return;
        }
        Point q=ci.pos;
        if(q!=prev&&!pulse.Active)pulse.Start();
        if(hidden)trail.Reset();
        bool demo=now-huntDemo<960;
        bool canHunt=!demo&&!motion.calm&&!rest.Active&&motion.row<=2&&!motion.PreviewGait(now)
            &&Control.MouseButtons==MouseButtons.None&&previewRest==0;
        Point followAt=trail.Track(now,q,Screen.FromPoint(q).Bounds,pixels,Ear.WandSize,
            mode==3&&!textMode&&!link&&!busy,textMode,canHunt);
        if(!textMode)Audio();
        if(previewRest!=0){
            if(Catalog.scenes[skin].Length>0||previewRest>=3)rest.Preview(now,previewRest,Catalog.Manual(skin,previewRest+16));
            prev=q;previewRest=0;
        }
        bool wasResting=rest.Active;
        bool resting=rest.Step(now,q!=prev,(Catalog.scenes[skin].Length>0||rest.Previewing)&&(!motion.calm||rest.Previewing)&&!busy&&Control.MouseButtons==MouseButtons.None,dog:Catalog.plush[skin],pet:skin);
        if(resting){
            if(!ear.GripMarker(false))ear.Restore();
            textPaw.Reset();prev=q;dragging=false;
            motion.Play(0,now,1);
            if(hidden){hidden=false;oldId=-1;Show();}
            timer.Interval=16;
            var position=followAt;
            Render(position,rest.Row,rest.Frame,trail.Flip,pixels);
            if(oldId<0)ear.Restore();
            return;
        }
        if(wasResting&&motion.row==0)motion.Play(0,now,1);
        if(textMode){
            pull.Reset();
            timer.Interval=16;dragging=false;prev=q;
            if(!textPaw.Update(now,q,Screen.FromPoint(q).Bounds,pixels,Ear.WandSize,
                    (Control.MouseButtons&MouseButtons.Left)!=0,motion.calm,trail.Left,trail.Above,Catalog.clearance[skin])){
                if(!hidden){Hide();hidden=true;}return;
            }
            if(hidden){hidden=false;oldId=-1;Show();}
            var pawAt=trail.Settle(now,followAt,textPaw.At);
            if(!motion.calm&&trail.Gait>0&&pawAt==followAt)
                Render(followAt,trail.Row,trail.Phase%12,trail.Flip,pixels);
            else Render(pawAt,24+textPaw.Frame/12,textPaw.Frame%12,pawAt==textPaw.At?textPaw.LeftSide:trail.Flip,pixels);
            if(oldId<0)ear.Restore();
            return;
        }
        if(hidden){prev=q;hidden=false;oldId=-1;Show();}
        int dx=q.X-prev.X,dy=q.Y-prev.Y;prev=q;
        bool held=(Control.MouseButtons&MouseButtons.Left)!=0;
        if(motion.tug)dragging=pull.Step(q,dx,dy,held&&!busy,trail.Flip);
        else if(!held)dragging=false;
        else if(Math.Abs(dx)+Math.Abs(dy)>2)dragging=true;

        motion.Tick(now,dx,dy,dragging,busy);
        timer.Interval=motion.row==6?50:16;
        Rectangle bounds=Screen.FromPoint(q).Bounds;
        int n=pixels;
        Point at=followAt;
        int r=motion.row;
        if(!ear.GripMarker(mode==3&&normal&&r==13&&motion.tug))SetMode(2);
        bool flip=trail.Flip;
        // Fused modes keep their ear anchor through a resize; switching to
        // the trailing position for just one frame would make the cat jump.
        if(mode<2&&!busy){
            flip=motion.faceRight;
            // Keep the selected tip on the exact physical click pixel. Face inward near a screen edge.
            if(q.X>bounds.Right-n*3/4)flip=true;
            else if(q.X<bounds.Left+n*3/4)flip=false;
            Point tip=r==16?new Point(n/2,n/8):Ear.Anchor(r,motion.frame,flip,n,skin);
            at=new Point(q.X-tip.X,q.Y-tip.Y);
            if(q.Y>bounds.Bottom-n*2/5)at.Y=bounds.Bottom-n;
        }
        int hunt=demo?(int)((now-huntDemo)/16):trail.HuntFrame;
        if(r==13&&motion.tug){
            int k=motion.Slide(now);
            if(mode>=2){
                if(dragging)flip=pull.Right;
                at=LimpDrag.Grip(q,bounds,n,k,ref flip,Catalog.pets[skin].spec.tug_grip_y);
            }
            Render(at,75+k/12,k%12,flip,n);
        }else if(r==15&&motion.dog){
            Render(at,67+motion.phase/12,motion.phase%12,motion.reverse,n);
        }else if(hunt>=0&&hunt<60&&mode>=2&&r<=2&&!busy&&Control.MouseButtons==MouseButtons.None){
            if(demo){
                // For a stationary preview, back up during the crouch then
                // spring toward the current pointer without moving it.
                double k=Math.Min(1,Math.Min(hunt/12.0,Math.Max(0,(46-hunt)/15.0)));
                at.X=Math.Max(bounds.Left,Math.Min(bounds.Right-n,at.X+(int)((flip?-1:1)*n*.88*k*k*(3-2*k))));
            }
            Render(at,62+hunt/12,hunt%12,flip,n);
        }else if((mode==3||mode==2)&&r<=2&&!motion.calm&&!motion.PreviewGait(now)){
            if(trail.Gait>0)Render(at,trail.Row,trail.Phase%12,flip,n);
            else Render(at,0,r==0?motion.frame:0,flip,n);
        }else if((mode==3||mode==2)&&(r==1||r==2)){
            Render(at,16+(r-1)*4+motion.phase/12,motion.phase%12,flip,n);
        }else Render(at,r==16?44:r,motion.frame,flip,n);
        if(oldId<0){
            ear.Restore();return;
        }
        if(mode<2&&normal)ApplyTip();
    }
    void ApplyTip(){
        if(!ear.Apply(mode==1?2:Catalog.orange[skin]?1:0)){
            SetMode(2);
            tray.ShowBalloonTip(3000,"Mimo","当前无法临时切换箭头，已保留原箭头。",ToolTipIcon.Info);
        }
    }
    internal static int SpriteRow(int skin,ref int row){
        if(row>=78){row-=78;return Extras+skin;}
        if(row>=75){row-=75;return Slide+skin;}
        if(row>=71){row-=71;return Tug+skin;}
        if(row>=67){row-=67;return Chase+skin;}
        if(row>=62){row-=62;return Pounce+skin;}
        if(row>=50){row-=48;return Facing+skin;}
        if(row>=44){row-=20;return skin;}
        if(row>=24){row-=24;return skin+Catalog.Size;}
        return skin;
    }
    static int FrameKey(int skin,int row,int frame,bool flip,int n){
        // Keep the flip bit independent of the number of rows in this pet.
        return (((row*12+frame)*Catalog.Size+skin)*2+(flip?1:0))*256+n;
    }
    void Render(Point at,int row,int frame,bool flip,int n){
        int id=FrameKey(skin,row,frame,flip,n);
        if(id==oldId&&at==drawn)return;
        if(id==oldId&&SetWindowPos(Handle,IntPtr.Zero,at.X,at.Y,0,0,0x15)){
            drawn=at;return;
        }
        if(id!=oldId){
            IntPtr next;
            if(!frames.TryGetValue(id,out next)){
                using(var b=new Bitmap(n,n,PixelFormat.Format32bppPArgb)){
                    using(var g=Graphics.FromImage(b)){
                        g.InterpolationMode=InterpolationMode.HighQualityBicubic;
                        g.PixelOffsetMode=PixelOffsetMode.Half;
                        int sourceRow=row;
                        int atlas=SpriteRow(skin,ref sourceRow);
                        if(flip&&(row==6||row==14)){
                            atlas=Facing+skin;sourceRow=row==14?1:0;flip=false;
                        }
                        g.DrawImage(sheets[atlas],new Rectangle(0,0,n,n),frame*128,sourceRow*128,128,128,GraphicsUnit.Pixel);
                    }
                    if(flip)b.RotateFlip(RotateFlipType.RotateNoneFlipX);
                    next=b.GetHbitmap(Color.FromArgb(0));
                }
                frames.Add(id,next);
                frameOrder.Enqueue(id);
            }
            IntPtr old=SelectObject(mem,next);
            if(original==IntPtr.Zero)original=old;
            // Drop the oldest bitmap only after switching away from it.
            if(frameOrder.Count>224){
                int victim=frameOrder.Dequeue();
                DeleteObject(frames[victim]);frames.Remove(victim);
            }
        }
        Size size=new Size(n,n);Point src=Point.Empty;Blend blend=new Blend{opacity=255,alpha=1};
        if(!UpdateLayeredWindow(Handle,IntPtr.Zero,ref at,ref size,mem,ref src,0,ref blend,2)){
            oldId=-1;if(testing)throw new Win32Exception();return;
        }
        drawn=at;oldId=id;
    }
    protected override void Dispose(bool disposing){
        if(disposing){
            if(pulse!=null){pulse.Dispose();pulse=null;}
            timer.Dispose();
            if(guide!=null)guide.Dispose();
            ear.Dispose();
            tray.Visible=false;tray.Dispose();
            libraryTimer.Dispose();
            if(waiting!=null)waiting.Discard(Catalog.pets);
            if(menu!=null)menu.Dispose();
            if(buffer!=IntPtr.Zero){Marshal.FreeHGlobal(buffer);buffer=IntPtr.Zero;}
            if(mem!=IntPtr.Zero){
                if(original!=IntPtr.Zero)SelectObject(mem,original);
                foreach(var image in frames.Values)DeleteObject(image);
                frames.Clear();frameOrder.Clear();DeleteDC(mem);mem=IntPtr.Zero;
            }
            foreach(var pet in Catalog.pets)pet.Dispose();
        }
        base.Dispose(disposing);
    }
    readonly List<double> intervals=new List<double>();
    long lastStamp;
    void TestFrame(){
        long stamp=Stopwatch.GetTimestamp();
        if(lastStamp!=0)intervals.Add((stamp-lastStamp)*1000.0/Stopwatch.Frequency);
        lastStamp=stamp;
        int i=intervals.Count%48;
        Render(new Point(-20000+i,-20000),20+i/12,i%12,false,68);
    }
    void CheckPulse(){
        using(var finish=new System.Windows.Forms.Timer{Interval=1050})
        using(var context=new ApplicationContext()){
            finish.Tick+=delegate{context.ExitThread();};
            int baseline=0;
            timer.Interval=16;timer.Tick+=delegate{baseline++;};timer.Start();
            pulse=new FramePulse(Handle);
            bool enabled=pulse.Start();
            finish.Start();Application.Run(context);timer.Stop();
            if(frames.Count>224||pulse.Active)throw new Exception("Frame cache or idle timer");
            intervals.Sort();
            if(enabled&&intervals.Count<10)throw new Exception("No frame pulses");
            File.WriteAllText("cadence.txt",enabled?String.Format(
                "Hidden window: {0} intervals in 750 ms active window, median {1:F2} ms, p95 {2:F2} ms. Idle stopped. Forms timer: {3} ticks in ~1050 ms. Cache: {4}.",
                intervals.Count,intervals[intervals.Count/2],intervals[intervals.Count*95/100],baseline,frames.Count):"Fallback timer");
        }
    }
    void CheckGuideHover(){
        if(InGuide())throw new Exception("Invisible guide captured mouse");
        int initial=skin,originalMode=mode;
        foreach(bool free in new[]{true,false}){
            SetRoaming(free,false);
            string saved=DesktopPreferences.Read(DesktopPreferences.SettingsFile);
            for(int i=0;i<Catalog.Size;i++){
                selectCat(i);
                foreach(int choice in new[]{3,4,2,0,1,3}){
                    SetMode(choice);
                    int suite=Catalog.plush[i]?5:3;
                    int expected=free||choice>=3?suite:choice==1?2:Catalog.orange[i]?1:0;
                    if(!SuppressOverlay(true)||!hidden||paused||roaming!=free||
                        (choice==2?ear.Applied:!ear.MatchesProfile(expected)))
                        throw new Exception("Guide hover pointer profile");
                }
                if(Catalog.plush[i]&&(!ear.GripMarker(true)||!SuppressOverlay(true)||!ear.MatchesProfile(5)))
                    throw new Exception("Guide retained drag marker");
            }
            if(DesktopPreferences.Read(DesktopPreferences.SettingsFile)!=saved)
                throw new Exception("Guide hover changed preferences");
            if(SuppressOverlay(false))throw new Exception("Guide exit blocked desktop");
            SetPaused(true);
            if(!SuppressOverlay(true)||ear.Applied||!SuppressOverlay(false)||!paused)
                throw new Exception("Guide exit cleared desktop pause");
            SetPaused(false);
        }
        selectCat(initial);SetMode(originalMode);
    }
    // Close the first window and reconstruct from disk using only the isolated test library.
    static void CheckRestart(int pet){
        Catalog.Apply(Library.Read(new PetPack[0]).next);
        using(var next=new Mimo(true)){
            next.CheckTray(pet);
            if(next.roam.CursorOverride!=100||!((ToolStripMenuItem)next.chances.DropDownItems[11]).Checked)
                throw new Exception("Cursor chance not restored");
            next.chances.DropDownItems[0].PerformClick();
            if(next.roam.CursorOverride!=-1||DesktopPreferences.Load().Chance(Catalog.pets[pet].key)!=-1)
                throw new Exception("Could not restore personality");
            if(next.pixels!=128||next.trail.Spacing!=2||next.mode!=1||!next.motion.calm||
               !next.roaming||!next.paused||!next.quiet.Checked||!next.roamItem.Checked||
               next.pause.Text!="继续显示"||!((ToolStripMenuItem)next.sizes.DropDownItems[4]).Checked||
               !((ToolStripMenuItem)next.spacing.DropDownItems[2]).Checked||
               !((ToolStripMenuItem)next.display.DropDownItems[0]).Checked)
                throw new Exception("Desktop preferences not restored");
            next.pause.PerformClick();
            next.roamItem.PerformClick();
            if(!((ToolStripMenuItem)next.display.DropDownItems[3]).Checked)
                throw new Exception("Lost follow cursor while roaming");
            next.quiet.PerformClick();
            next.display.DropDownItems[4].PerformClick();
            var prefs=DesktopPreferences.Load();
            if(prefs.Quiet||prefs.Paused||prefs.Pointer!=2||prefs.Spacing!=2||prefs.Pixels!=128||SavedRoam())
                throw new Exception("Could not update restored choices");
        }
        File.WriteAllText(DesktopPreferences.SettingsFile,"pixels=9999\nspacing=bad\npointer=-1\nquiet=1\npaused=4");
        var safe=DesktopPreferences.Load();
        if(safe.Pixels!=68||safe.Spacing!=1||safe.Pointer!=3||!safe.Quiet||safe.Paused)
            throw new Exception("Invalid setting affected another preference");
    }
    [STAThread] static int Main(string[] args){
        try{SetProcessDpiAwarenessContext(new IntPtr(-4));}catch(EntryPointNotFoundException){SetProcessDPIAware();}
        Application.EnableVisualStyles();
        if(args.Length==1&&(args[0]=="--check"||args[0]=="--check-library")){
            string testHome=Path.Combine(Path.GetTempPath(),"MimoTest-"+Guid.NewGuid().ToString("N"));
            try{
                Library.Prepare(testHome);
                Catalog.Apply(Library.Read(Catalog.pets).next);
                if(Catalog.Size==0)throw new Exception("No valid starter packs");
                if(args[0]=="--check-library"){LibraryTest(testHome);return 0;}
                Motion.Test();TextPaw.Test();Rest.Test();Roam.Test();Themes(false);Ear.Check();
                File.WriteAllText(DesktopPreferences.PetFile,"missing-pet");
                if(SavedPet()!=Catalog.Default)throw new Exception("Missing pet fallback");
                int restored=(Catalog.Default+1)%Catalog.Size;
                File.WriteAllText(DesktopPreferences.PetFile,Catalog.pets[restored].key);
                using(var app=new Mimo(true)){
                    app.CheckTray(restored);
                    using(app.guide=app.NewGuide()){
                        app.guide.Check();
                        app.CheckGuideHover();
                    }
                    app.guide=null;
                    app.roamItem.PerformClick();
                    if(!app.roaming||!app.display.Enabled||app.spacing.Enabled)throw new Exception("Roam tray");
                    for(int i=0;i<Catalog.Size;i++){
                        app.cat.DropDownItems[i].PerformClick();
                        foreach(bool quiet in new[]{false,true}){
                            app.motion.calm=quiet;
                            app.ApplyPointerSuite();
                            if(!app.ear.MatchesProfile((Catalog.plush[i]?5:3)+(quiet?1:0)))
                                throw new Exception("Wrong roam pointer");
                        }
                    }
                    app.motion.calm=false;
                    app.SetMode(2);
                    if(app.ear.Applied)throw new Exception("Original pointer");
                    app.SetMode(3);
                    app.ApplyPointerSuite();
                    app.pause.PerformClick();
                    if(app.ear.Applied)throw new Exception("Paused pointer");
                    app.pause.PerformClick();
                    app.actions.DropDownItems[3].PerformClick();
                    if(app.requested!=3)throw new Exception("Roam preview");
                    app.roamItem.PerformClick();
                    if(app.roaming||app.requested!=-1||!app.display.Enabled||!app.spacing.Enabled)throw new Exception("Follow tray");
                    Ear.Sample(app.sheets,Path.Combine(Environment.CurrentDirectory,"Live-test.png"));
                    Trail.Test();
                    for(int g=0;g<Catalog.Size;g++){
                        app.skin=g;
                        app.SyncTray();
                        int rows=Catalog.rest[g]?50:44;
                        if(app.sheets[g].Height!=(rows-20)*128||app.sheets[g+Catalog.Size].Height!=20*128)
                            throw new Exception("Missing cat or text frames");
                        for(int j=0;j<rows*12;j++){
                            int n=new int[]{52,68,84,104,128,160}[j%6];
                            app.Render(new Point(-20000,-20000),j/12,j%12,j%2==0,n);
                            app.Render(new Point(-19999,-20000),j/12,j%12,j%2==0,n);
                        }
                        int extras=Catalog.labels[g].Length-19;
                        if(extras>0){
                            if(app.sheets[Extras+g].Height!=extras*384)throw new Exception("Companion atlas");
                            if(FrameKey(g,96,0,false,68)==FrameKey(g,0,0,true,68))throw new Exception("Frame collision");
                            for(int k=0;k<extras*36;k++)for(int face=0;face<2;face++)
                                app.Render(new Point(-20000,-20000),78+k/12,k%12,face!=0,68);
                        }
                        if(app.sheets[Pounce+g].Height!=5*128)throw new Exception("Pounce atlas");
                        for(int k=0;k<60;k++)
                            app.Render(new Point(-20000,-20000),62+k/12,k%12,k%2==0,68);
                        if(Catalog.tug[g]){
                            if(app.sheets[Slide+g].Height!=3*128)throw new Exception("Drag atlas");
                            if(FrameKey(g,75,0,false,68)==FrameKey(g,0,0,true,68))
                                throw new Exception("Pull collides with mirrored idle");
                            foreach(int size in new[]{52,104})
                            for(int k=0;k<36;k++)for(int face=0;face<2;face++)
                                app.Render(new Point(-20000,-20000),75+k/12,k%12,face!=0,size);
                            }
                        if(Catalog.plush[g]){
                            if(app.sheets[Tug+g].Height!=4*128)throw new Exception("Tug atlas");
                            for(int k=0;k<48;k++)app.Render(new Point(-20000,-20000),71+k/12,k%12,k%2==0,68);
                            }
                        if(Catalog.chase[g]){
                            if(app.sheets[Chase+g].Height!=4*128)throw new Exception("Turn atlas");
                            for(int k=0;k<48;k++)app.Render(new Point(-20000,-20000),67+k/12,k%12,k%2==0,68);
                        }
                        if(app.sheets[Facing+g].Height!=14*128)throw new Exception("Walk atlas");
                        for(int k=0;k<144;k++)
                            app.Render(new Point(-20000,-20000),50+k/12,k%12,k%2==0,68);
                        foreach(int row in new[]{6,14})for(int f=0;f<12;f++)
                            app.Render(new Point(-20000,-20000),row,f,true,68);
                    }
                    app.CheckPulse();
                    if(Catalog.Size>1){
                        app.cat.DropDownItems[(restored+1)%Catalog.Size].PerformClick();
                        app.chances.DropDownItems[1].PerformClick();
                        if(app.roam.CursorOverride!=0)throw new Exception("Disable cursor chase");
                    }
                    app.cat.DropDownItems[restored].PerformClick();
                    if(app.roam.CursorOverride!=-1)throw new Exception("Cursor chance leaked between pets");
                    app.chances.DropDownItems[11].PerformClick();
                    app.sizes.DropDownItems[4].PerformClick();
                    app.spacing.DropDownItems[2].PerformClick();
                    app.display.DropDownItems[3].PerformClick();
                    app.quiet.PerformClick();
                    app.roamItem.PerformClick();
                    app.pause.PerformClick();
                }
                CheckRestart(restored);
                return 0;
            }catch(Exception e){Console.Error.WriteLine(e);return 1;}
            finally{if(Directory.Exists(testHome))Directory.Delete(testHome,true);}
        }
        bool fresh;
        using(var one=new Mutex(true,@"Local\Mimo.CatPointer.20261226",out fresh)){
            if(!fresh){
                var window=FindWindow(null,OverlayTitle);
                if(window==IntPtr.Zero||GuideMessage==0||!PostMessage(window,GuideMessage,IntPtr.Zero,IntPtr.Zero))
                    MessageBox.Show("Mimo 已在运行，请从托盘打开。","Mimo");
                return 0;
            }
            Library.Scan initial;
            try{
                Library.Prepare(Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData),"Mimo"));
                initial=Library.Read(Catalog.pets);
                if(initial==null)throw new IOException("无法打开宠物文件夹");
                Catalog.Apply(initial.next);
            }catch(Exception e){MessageBox.Show(e.Message,"Mimo");return 1;}
            var app=new Mimo(false,Array.IndexOf(args,"--roam")>=0);
            app.ApplyRoster(initial);
            try{
                Application.ThreadException+=delegate(object sender,ThreadExceptionEventArgs e){
                    app.timer.Stop();app.ear.Restore();app.Close();
                };
                AppDomain.CurrentDomain.ProcessExit+=delegate{app.ear.Restore();};
                AppDomain.CurrentDomain.UnhandledException+=delegate{app.ear.Restore();};
                Application.Run(app);
            }finally{app.ear.Restore();if(!app.IsDisposed)app.Dispose();}
        }
        return 0;
    }
}
