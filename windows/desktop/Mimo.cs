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
    public bool calm;
    public bool PreviewGait(long t){return (row==1||row==2)&&t<hold;}
    long sample=-1;
    int dir,turns,peak;
    public bool reverse,dog;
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
        if(now>=hold){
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
    readonly Motion motion=new Motion{dog=true};
    readonly Bitmap[] sheets=new Bitmap[14];
    long huntDemo=-1000;
    readonly TextPaw textPaw=new TextPaw();
    readonly Rest rest=new Rest();
    int previewRest;
    readonly System.Windows.Forms.Timer timer=new System.Windows.Forms.Timer();
    FramePulse pulse;
    readonly IntPtr hourglass=LoadCursor(IntPtr.Zero,32514),appStarting=LoadCursor(IntPtr.Zero,32650);
    NotifyIcon tray;
    ContextMenuStrip menu;
    bool paused,hidden,testing,dragging;
    int skin=4;
    readonly Ear ear;
    int mode;
    long lastDraw=-100;
    bool posted,partialWarned;
    bool settings;
    readonly ToolStripMenuItem display=new ToolStripMenuItem("指针显示");
    void SetMode(int which){
        mode=which;oldId=-1;
        if(mode==2)ear.Restore();
        for(int i=0;i<display.DropDownItems.Count;i++)
            ((ToolStripMenuItem)display.DropDownItems[i]).Checked=(int)display.DropDownItems[i].Tag==mode;
    }
    int pixels=68,oldId=-1;
    Point prev,drawn;
    IntPtr mem,original,buffer;
    readonly Dictionary<int,IntPtr> frames=new Dictionary<int,IntPtr>();
    readonly Queue<int> frameOrder=new Queue<int>();
    Volume mixer;float level;long nextAudio;
    long now{get{return clock.ElapsedMilliseconds;}}
    static Bitmap Sheet(string name){
        using(var s=Assembly.GetExecutingAssembly().GetManifestResourceStream(name))
        using(var img=new Bitmap(s)) return new Bitmap(img);
    }
    public Mimo(bool test) {
        testing=test;
        ear=new Ear(test);
        FormBorderStyle=FormBorderStyle.None; ShowInTaskbar=false;TopMost=true;
        AutoScaleMode=AutoScaleMode.None; StartPosition=FormStartPosition.Manual;
        Location=new Point(-20000,-20000);ClientSize=new Size(84,84);
        sheets[0]=Sheet("ink.png");sheets[1]=Sheet("ginger.png");
        sheets[2]=Sheet("ragdoll.png");sheets[3]=Sheet("silver.png");
        sheets[4]=Sheet("schnauzer.png");
        sheets[5]=Sheet("paw-black.png");sheets[6]=Sheet("paw-orange.png");
        sheets[7]=Sheet("paw-ragdoll.png");sheets[8]=Sheet("paw-silver.png");
        sheets[9]=Sheet("paw-schnauzer.png");
        sheets[10]=Sheet("facing.png");sheets[11]=Sheet("pounce.png");sheets[12]=Sheet("turn.png");sheets[13]=Sheet("tug.png");
        mem=CreateCompatibleDC(IntPtr.Zero);
        if(test)return;
        prev=Cursor.Position;
        menu=new ContextMenuStrip();
        foreach(string label in new[]{"动态公仔 + 雪纳瑞","仅指针（17 种状态）","耳尖融合","金色定位点","保留原箭头"}){
            int ix=new[]{3,4,0,1,2}[display.DropDownItems.Count];
            int index=display.DropDownItems.Count;
            display.DropDownItems.Add(label,null,delegate{SetMode(ix);});
            display.DropDownItems[index].Tag=ix;
        }
        SetMode(3);
        menu.Items.Add(display);
        var quiet=new ToolStripMenuItem("减少动作（停用扒拉、滚轮动作和指针摆动）"){CheckOnClick=true};
        quiet.CheckedChanged+=delegate{motion.calm=quiet.Checked;motion.Play(0,now,1);};
        menu.Items.Add(quiet);
        var cat=new ToolStripMenuItem("切换伙伴");
        var firstRest=new ToolStripMenuItem("叼公仔邀你抢");
        var secondRest=new ToolStripMenuItem("歪头听声");
        firstRest.Click+=delegate{previewRest=1;};
        secondRest.Click+=delegate{previewRest=2;};
        Action<int> selectCat=delegate(int next){
            skin=next;motion.dog=skin==4;
            display.DropDownItems[0].Text=motion.dog?"动态公仔 + 雪纳瑞":"动态逗猫棒 + 猫咪";
            for(int i=0;i<cat.DropDownItems.Count;i++)((ToolStripMenuItem)cat.DropDownItems[i]).Checked=i==skin;
            firstRest.Visible=secondRest.Visible=skin>=2;
            firstRest.Text=skin==4?"叼公仔邀你抢":skin==3?"猫碗举爪":"钻纸箱 · 倒着看你";
            secondRest.Text=skin==4?"歪头听声":skin==3?"舔鸡腿":"翻身 · 摊开晒肚皮";
            huntDemo=-1000;
            rest.Reset(now);previewRest=0;
            textPaw.Reset();motion.Play(motion.calm?0:12,now);
        };
        foreach(string name in new[]{"黑猫","橘猫","布偶","银渐层","雪纳瑞"}){
            int index=cat.DropDownItems.Count;
            var item=new ToolStripMenuItem(name){Checked=skin==index};
            item.Click+=delegate{selectCat(index);};
            cat.DropDownItems.Add(item);
        }
        menu.Items.Add(cat);
        var sizes=new ToolStripMenuItem("大小");
        foreach(int sz in new[]{52,68,84,104,128,160}){
            int n=sz;
            var opt=new ToolStripMenuItem(n+" px"){Checked=n==pixels};
            opt.Click+=delegate{pixels=n;foreach(ToolStripMenuItem a in sizes.DropDownItems)a.Checked=a==opt;};
            sizes.DropDownItems.Add(opt);
        }
        menu.Items.Add(sizes);
        var spacing=new ToolStripMenuItem("跟随距离");
        foreach(string label in new[]{"近一些","适中","远一些"}){
            int index=spacing.DropDownItems.Count;
            var opt=new ToolStripMenuItem(label){Checked=index==trail.Spacing};
            opt.Click+=delegate{
                trail.Spacing=index;
                foreach(ToolStripMenuItem item in spacing.DropDownItems)item.Checked=item==opt;
            };
            spacing.DropDownItems.Add(opt);
        }
        menu.Items.Add(spacing);
        var actions=new ToolStripMenuItem("试试动作");
        for(int i=0;i<16;i++){
            int ix=i;actions.DropDownItems.Add(Motion.names[ix],null,delegate{
                rest.Reset(now);previewRest=0;
                motion.Play(ix,now);
            });
        }
        actions.DropDownItems.Add("扭屁股扑击",null,delegate{
            rest.Reset(now);previewRest=0;motion.Play(0,now,1);
            huntDemo=now;pulse.Start();
        });
        actions.DropDownItems.Add(firstRest);
        actions.DropDownItems.Add(secondRest);
        actions.DropDownOpening+=delegate{
            actions.DropDownItems[5].Text=skin==4?"扒公仔进窝":Motion.names[5];
            actions.DropDownItems[6].Text=skin==4?"抱公仔睡觉":Motion.names[6];
            actions.DropDownItems[12].Text=skin==4?"开心摇尾":Motion.names[12];
            actions.DropDownItems[14].Text=skin==4?"汪一声":Motion.names[14];
            actions.DropDownItems[15].Text=skin==4?"追尾巴":Motion.names[15];
        };
        menu.Items.Add(actions);
        menu.Items.Add("添加七套系统指针…",null,delegate{
            settings=true;ear.Restore();
            try{InstallThemes();}finally{settings=false;}
        });
        menu.Items.Add(new ToolStripSeparator());
        pause=new ToolStripMenuItem("暂停并隐藏");
        pause.Click+=delegate{paused=!paused;if(paused)ear.Restore();pause.Text=paused?"继续跟随":"暂停并隐藏";};
        menu.Items.Add(pause);
        menu.Items.Add("退出 Mimo",null,delegate{Close();});
        tray=new NotifyIcon{Icon=Icon.ExtractAssociatedIcon(Application.ExecutablePath),Text="Mimo "+Application.ProductVersion+"  ·  双击换伙伴，右键设置",ContextMenuStrip=menu,Visible=true};
        tray.DoubleClick+=delegate{selectCat((skin+1)%cat.DropDownItems.Count);};
        buffer=Marshal.AllocHGlobal(128);
        RawDevice mouse=new RawDevice{page=1,usage=2,flags=0x100,target=Handle};
        if(!RegisterRawInputDevices(new[]{mouse},1,Marshal.SizeOf(mouse)))
            tray.ShowBalloonTip(3500,"Mimo","当前环境未启用拍爪和滚轮动作。",ToolTipIcon.Info);
        pulse=new FramePulse(Handle);
        timer.Interval=16;
        timer.Tick+=delegate{
            if(!pulse.Active||now-lastDraw>35)Tick(this,EventArgs.Empty);
        };
        timer.Start();
    }
    ToolStripMenuItem pause;
    const string schemeKey=@"Control Panel\Cursors\Schemes";
    static string[] roles="Arrow Help AppStarting Wait Crosshair IBeam NWPen No SizeNS SizeWE SizeNWSE SizeNESW SizeAll UpArrow Hand Pin Person".Split(' ');
    static string[] themeNames={"Mimo - Ink","Mimo - Ginger","Mimo - Wand","Mimo - Ragdoll 2","Mimo - Silver","Mimo - Schnauzer","Mimo - Plush"};
    static void Themes(bool write){
        string root=Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData),"Mimo","Pointers-1");
        using(var s=Assembly.GetExecutingAssembly().GetManifestResourceStream("themes.zip"))
        using(var zip=new ZipArchive(s,ZipArchiveMode.Read)){
            if(zip.Entries.Count!=85)throw new InvalidDataException();
            using(var live=Assembly.GetExecutingAssembly().GetManifestResourceStream("Live.zip"))
            using(var extra=new ZipArchive(live,ZipArchiveMode.Read))
            using(var plush=Assembly.GetExecutingAssembly().GetManifestResourceStream("Fetch.zip"))
            using(var fetch=new ZipArchive(plush,ZipArchiveMode.Read))
            for(int i=0;i<themeNames.Length;i++){
                string dir=i==0?"Ink":i==1?"Ginger":i==2?"Wand":i==3?"Ragdoll":i==4?"Silver":i==5?"Schnauzer":"Plush";
                string[] paths=new string[17];
                for(int j=0;j<17;j++){
                    string file=i==2||i==6?Ear.names[j]:roles[j]+(j==0||j==2||j==3||j==14?".ani":".cur");
                    var entry=i==2?extra.GetEntry(file):i==6?fetch.GetEntry(file):zip.GetEntry(dir+"/"+file);
                    if(entry==null||entry.Length<64)throw new InvalidDataException(file);
                    string path=paths[j]=Path.Combine(root,i==3?"Ragdoll-2":dir,file);
                    if(!write)continue;
                    Directory.CreateDirectory(Path.GetDirectoryName(path));
                    if(path.Contains(","))throw new IOException("方案路径中含有逗号。请从压缩包手动选择指针。");
                    using(var src=entry.Open())
                    using(var data=new MemoryStream()){
                        src.CopyTo(data);
                        var bytes=data.ToArray();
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
        if(MessageBox.Show("将公仔、逗猫棒、黑猫、橘猫、布偶、银渐层和雪纳瑞保存到当前用户的 %LOCALAPPDATA%\\Mimo\\Pointers-1，添加七套可选方案，并暂停跟随。原有方案保持不变。\n\n在接下来的“指针”页中选择 Mimo - Plush（动态公仔）、Mimo - Wand（动态逗猫棒）、Mimo - Ink（黑猫）、Mimo - Ginger（橘猫）、Mimo - Ragdoll 2（布偶）、Mimo - Silver（银渐层）或 Mimo - Schnauzer（雪纳瑞），点“应用”才会生效。继续吗？","Mimo · 添加 Windows 指针",MessageBoxButtons.OKCancel,MessageBoxIcon.Information)!=DialogResult.OK)return;
        try{
            Themes(true);paused=true;pause.Text="继续跟随";
            Process.Start(Path.Combine(Environment.SystemDirectory,"control.exe"),"main.cpl,,1");
        }catch(Exception e){MessageBox.Show(e.Message,"Mimo");}
    }
    protected override void WndProc(ref Message m){
        if(m.Msg==FramePulse.Message&&pulse!=null){
            pulse.Received();
            if(testing){TestFrame();return;}
            if(timer.Enabled&&now-lastDraw>=4)Tick(this,EventArgs.Empty);
            return;
        }
        if(m.Msg==0x84){m.Result=new IntPtr(-1);return;}
        if(m.Msg==255&&!testing&&!paused&&buffer!=IntPtr.Zero&&!menu.Visible){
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
    void Tick(object sender,EventArgs args){
        lastDraw=now;
        Info ci=new Info{size=Marshal.SizeOf(typeof(Info))};
        if(paused||settings||menu.Visible){
            rest.Reset(now);
            textPaw.Reset();
            ear.Restore();
            if(!hidden){Hide();hidden=true;}timer.Interval=60;return;
        }
        if(!GetCursorInfo(ref ci)||(ci.flags&1)==0){
            rest.Reset(now);
            if(!hidden){Hide();hidden=true;}timer.Interval=60;return;
        }
        bool normal=ci.cursor==Ear.Arrow;
        bool busy=ci.cursor==hourglass||ci.cursor==appStarting;
        bool text=ci.cursor==Ear.Beam,link=ci.cursor==Ear.Hand;
        int profile=(motion.dog?5:3)+(motion.calm?1:0);
        if(mode==3||mode==4){
            if(!ear.Apply(profile)){
                SetMode(2);
                tray.ShowBalloonTip(3800,"Mimo","未能加载动态指针，已保留原箭头。",ToolTipIcon.Info);
            }else if(ear.Partial&&!partialWarned){
                partialWarned=true;
                tray.ShowBalloonTip(4500,"Mimo","部分系统指针未能临时替换。可右键添加系统方案并手动选择。",ToolTipIcon.Info);
            }
            if(mode==4){
                rest.Reset(now);previewRest=0;
                if(!hidden){Hide();hidden=true;}timer.Interval=60;return;
            }
        }
        bool textMode=mode==3&&text&&!motion.Chasing(now);
        if(!textMode)textPaw.Reset();
        if(!normal&&!busy&&Ear.YieldToTool(ci.cursor,mode)){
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
            if(skin>=2)rest.Preview(now,previewRest);
            prev=q;previewRest=0;
        }
        bool wasResting=rest.Active;
        bool resting=rest.Step(now,q!=prev,skin>=2&&(!motion.calm||rest.Previewing)&&!busy&&Control.MouseButtons==MouseButtons.None,dog:motion.dog);
        if(resting){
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
            timer.Interval=16;dragging=false;prev=q;
            if(!textPaw.Update(now,q,Screen.FromPoint(q).Bounds,pixels,Ear.WandSize,
                    (Control.MouseButtons&MouseButtons.Left)!=0,motion.calm,trail.Left,trail.Above)){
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
        if((Control.MouseButtons&MouseButtons.Left)==0)dragging=false;
        else if(Math.Abs(dx)+Math.Abs(dy)>2)dragging=true;

        motion.Tick(now,dx,dy,dragging,busy);
        timer.Interval=motion.row==6?50:16;
        Rectangle bounds=Screen.FromPoint(q).Bounds;
        int n=pixels;
        Point at=followAt;
        int r=motion.row;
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
        if(r==15&&motion.dog){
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
        if(mode<2&&normal&&!ear.Apply(mode==1?2:skin==1?1:0)){
            SetMode(2);
            tray.ShowBalloonTip(3000,"Mimo","当前无法临时切换箭头，已保留原箭头。",ToolTipIcon.Info);
        }
    }
    void Render(Point at,int row,int frame,bool flip,int n){
        int id=((skin*2+(flip?1:0))*900+row*12+frame)*256+n;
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
                        int atlas=skin+(row>=24&&row<44?5:0);
                        int sourceRow=row>=44?row-20:row%24;
                        if(row>=71){
                            atlas=13;sourceRow=row-71;
                        }else if(row>=67){
                            atlas=12;sourceRow=row-67;
                        }else if(row>=62){
                            atlas=11;sourceRow=skin*5+row-62;
                        }else if(row>=50){
                            atlas=10;sourceRow=10+skin*12+row-50;
                        }else if(flip&&(row==6||row==14)){
                            atlas=10;sourceRow=skin*2+(row==14?1:0);flip=false;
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
            ear.Dispose();
            if(tray!=null){tray.Visible=false;tray.Dispose();}
            if(menu!=null)menu.Dispose();
            if(buffer!=IntPtr.Zero){Marshal.FreeHGlobal(buffer);buffer=IntPtr.Zero;}
            if(mem!=IntPtr.Zero){
                if(original!=IntPtr.Zero)SelectObject(mem,original);
                foreach(var image in frames.Values)DeleteObject(image);
                frames.Clear();frameOrder.Clear();DeleteDC(mem);mem=IntPtr.Zero;
            }
            foreach(var sheet in sheets)sheet.Dispose();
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
    [STAThread] static int Main(string[] args){
        try{SetProcessDpiAwarenessContext(new IntPtr(-4));}catch(EntryPointNotFoundException){SetProcessDPIAware();}
        Application.EnableVisualStyles();
        if(args.Length==1&&args[0]=="--check"){
            try{
                Motion.Test();TextPaw.Test();Rest.Test();Themes(false);Ear.Check();
                using(var app=new Mimo(true)){
                    Ear.Sample(app.sheets,Path.Combine(Environment.CurrentDirectory,"Live-test.png"));
                    Trail.Test();
                    for(int g=0;g<5;g++){
                        app.skin=g;
                        int rows=g>=2?50:44;
                        if(app.sheets[g].Height!=(rows-20)*128||app.sheets[g+5].Height!=20*128)
                            throw new Exception("Missing cat or text frames");
                        for(int j=0;j<rows*12;j++){
                            int n=new int[]{52,68,84,104,128,160}[j%6];
                            app.Render(new Point(-20000,-20000),j/12,j%12,j%2==0,n);
                            app.Render(new Point(-19999,-20000),j/12,j%12,j%2==0,n);
                        }
                        if(app.sheets[11].Height!=25*128)throw new Exception("Pounce atlas");
                        for(int k=0;k<60;k++)
                            app.Render(new Point(-20000,-20000),62+k/12,k%12,k%2==0,68);
                        if(g==4){
                            if(app.sheets[13].Height!=4*128)throw new Exception("Tug atlas");
                            for(int k=0;k<48;k++)app.Render(new Point(-20000,-20000),71+k/12,k%12,k%2==0,68);
                            if(app.sheets[12].Height!=4*128)throw new Exception("Turn atlas");
                            for(int k=0;k<48;k++)app.Render(new Point(-20000,-20000),67+k/12,k%12,k%2==0,68);
                        }
                        if(app.sheets[10].Height!=70*128)throw new Exception("Walk atlas");
                        for(int k=0;k<144;k++)
                            app.Render(new Point(-20000,-20000),50+k/12,k%12,k%2==0,68);
                        foreach(int row in new[]{6,14})for(int f=0;f<12;f++)
                            app.Render(new Point(-20000,-20000),row,f,true,68);
                    }
                    app.CheckPulse();
                }
                return 0;
            }catch(Exception e){Console.Error.WriteLine(e);return 1;}
        }
        bool fresh;
        using(var one=new Mutex(true,@"Local\Mimo.CatPointer.20261226",out fresh)){
            if(!fresh){MessageBox.Show("Mimo 已在运行。请先右键任务栏通知区的 Mimo 图标，选择「退出 Mimo」，再打开 Mimo "+Application.ProductVersion+"。","Mimo");return 0;}
            var app=new Mimo(false);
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
