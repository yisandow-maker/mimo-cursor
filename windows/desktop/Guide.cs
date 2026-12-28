// Offline companion guide. The desktop owns the sprite sheets and the selected companion.
using System;
using System.Diagnostics;
using System.Drawing;
using System.Drawing.Drawing2D;
using System.Drawing.Text;
using System.Windows.Forms;
using System.IO;

sealed class Guide : Form {
    const int W=980,H=620,MarginX=26,TopY=150,Stage=342,Pitch=116,Row=114;
    const int Ink=0x28241f,Muted=0x766e64,Honey=0xffbb47;
    static readonly int[] Tools={0,2,3,5,14,1,4,6,7,15,16,8,9,10,11,12,13};
    static readonly string[] ToolNames="正常选择 帮助选择 后台工作 忙 精确选择 文本选择 手写 不可用 垂直缩放 水平缩放 左上至右下 右上至左下 移动 候选选择 链接选择 位置选择 人员选择".Split(' ');
    static readonly string[] ToolHints="移动和单击鼠标|查看帮助|后台正在处理任务|等待操作完成|对准一个点|选取或编辑文字|使用画笔书写|当前位置不可操作|拖动上下边缘|拖动左右边缘|拖动左上或右下角|拖动右上或左下角|拖动对象|向上指示目标|悬停在链接上|选择地图上的位置|选择联系人".Split('|');
    static readonly string[] Hints="停下鼠标，等它追上来|小幅移动鼠标|快速移动鼠标|停一会儿，坐下来等你|程序正在忙|准备睡觉了|停下鼠标约 13 秒|睡着时动一下鼠标|单击鼠标左键|单击鼠标右键|按下鼠标中键|快速来回晃动鼠标|轻轻来回晃动鼠标|按住鼠标拖动|调整系统音量|滚动鼠标滚轮|静止 30 秒后有机会出现|静止 30 秒后有机会出现|快速划过一段距离再停住".Split('|');
    Bitmap[] sheets;
    Icon[] icons;
    Bitmap[] faces=new Bitmap[Catalog.Size];
    string[] names;
    readonly Action<int> choose;
    readonly Action toggle;
    readonly Action<bool> setRoaming;
    readonly Bitmap tools;
    readonly Timer render=new Timer{Interval=16};
    // Use the Windows link role so the active wand/plush also appears on tiles.
    readonly Cursor linkCursor=new Cursor(Ear.Hand);
    readonly Stopwatch age=new Stopwatch();
    readonly Random rng=new Random();
    readonly StringFormat centered=new StringFormat{Alignment=StringAlignment.Center,LineAlignment=StringAlignment.Center,FormatFlags=StringFormatFlags.NoWrap};
    readonly Font[] fonts=new Font[6];
    readonly int[] lastFrame=new int[2];
    int skin=-1,tab,pick,hover=-1,focus=-1;
    bool paused,roaming;
    float scale=1;
    int Toggle{get{return 2+Catalog.Size;}}
    int PauseKey{get{return 3+Catalog.Size;}}
    int Replay{get{return 4+Catalog.Size;}}
    int FolderKey{get{return 5+Catalog.Size;}}
    int FollowKey{get{return 6+Catalog.Size;}}
    int RoamKey{get{return 7+Catalog.Size;}}
    int Tiles{get{return 8+Catalog.Size;}}
    int Columns{get{return Count>19?7:5;}}
    int Count{get{return tab==1?Tools.Length:Catalog.gallery[skin].Length;}}
    int Id(int index){return tab==1?Tools[index]:Catalog.gallery[skin][index];}
    string Label(int id){return tab==1?ToolNames[id]:Mimo.ActionLabel(skin,id);}
    public Guide(Bitmap[] sheets,Icon[] icons,string[] names,int skin,bool paused,bool roaming,Action<int> choose,Action toggle,Action<bool> setRoaming){
        this.setRoaming=setRoaming;
        this.sheets=sheets;this.icons=icons;this.names=names;this.choose=choose;this.toggle=toggle;
        tools=Mimo.Sheet("guide.png");
        for(int j=0;j<faces.Length;j++)
            using(var big=new Icon(icons[j],64,64))faces[j]=big.ToBitmap();
        Text="Mimo  ·  伙伴图鉴";AutoScaleMode=AutoScaleMode.None;
        BackColor=Color.White;DoubleBuffered=true;FormBorderStyle=FormBorderStyle.FixedSingle;
        MaximizeBox=false;StartPosition=FormStartPosition.Manual;
        int[] sizes={13,13,15,16,28,27};
        for(int i=0;i<sizes.Length;i++)fonts[i]=new Font(i==5?"Segoe UI":"Microsoft YaHei UI",sizes[i],i==0?FontStyle.Regular:FontStyle.Bold,GraphicsUnit.Pixel);
        var rect=Screen.FromPoint(Cursor.Position).WorkingArea;
        using(var g=CreateGraphics())scale=Math.Min(g.DpiX/96f,Math.Min((rect.Width-30f)/W,(rect.Height-84f)/H));
        ClientSize=new Size((int)(W*scale),(int)(H*scale));
        Location=new Point(rect.X+(rect.Width-Width)/2,rect.Y+(rect.Height-Height)/2);
        Sync(skin,paused,roaming);
        render.Tick+=delegate{
            if(WindowState==FormWindowState.Minimized||!age.IsRunning)return;
            int f=Frame(Id(pick),age.ElapsedMilliseconds);
            if(f!=lastFrame[0]){lastFrame[0]=f;RefreshArea(MarginX,TopY,Stage,446);}
            if(hover>=Tiles&&hover<Tiles+Count){
                int m=Frame(Id(hover-Tiles),age.ElapsedMilliseconds);
                if(m!=lastFrame[1]){lastFrame[1]=m;InvalidateBox(hover);}
            }
        };
        VisibleChanged+=delegate{render.Enabled=Visible;};
        age.Start();
    }
    public void Reload(Bitmap[] images,Icon[] badges,string[] labels){
        foreach(var face in faces)face.Dispose();
        sheets=images;icons=badges;names=labels;skin=-1;
        faces=new Bitmap[icons.Length];
        for(int j=0;j<faces.Length;j++)
            using(var big=new Icon(icons[j],64,64))faces[j]=big.ToBitmap();
    }
    public void Sync(int next,bool off,bool free){
        if(next!=skin){
            skin=next;Icon=icons[skin];pick=0;hover=focus=-1;age.Restart();
        }
        paused=off;roaming=free;Invalidate();
    }
    void RefreshArea(int x,int y,int w,int h){
        Invalidate(Rectangle.Ceiling(new RectangleF(x*scale-2,y*scale-2,w*scale+4,h*scale+4)));
    }
    void InvalidateBox(int i){
        if(i<0)return;
        var b=Box(i);RefreshArea(b.X,b.Y,b.Width,b.Height);
    }
    Rectangle Box(int i){
        if(i<2)return new Rectangle(376+i*116,10,110,50);
        if(i<Toggle){int w=940/Catalog.Size;return new Rectangle(26+(i-2)*w,83,w-12,48);}
        if(i==Toggle)return new Rectangle(818,13,136,44);
        if(i==PauseKey)return new Rectangle(91,525,114,46);
        if(i==Replay)return new Rectangle(217,525,86,46);
        if(i==FolderKey)return new Rectangle(164,17,132,36);
        if(i==FollowKey||i==RoamKey)return new Rectangle(i==FollowKey?632:722,17,90,36);
        int k=i-Tiles;
        int pitch=Columns==7?82:Pitch;
        return new Rectangle(384+k%Columns*pitch,TopY+k/Columns*Row,Columns==7?77:106,104);
    }
    bool StaticTool{get{return tab==1&&pick!=0&&pick!=1&&pick!=2&&pick!=4;}}
    int Hit(Point at){
        for(int i=0;i<Tiles+1+Count;i++)if((i!=PauseKey&&i!=Replay||!StaticTool)&&Box(i).Contains((int)(at.X/scale),(int)(at.Y/scale)))return i;
        return -1;
    }
    void Hover(int i){
        if(hover==i)return;
        InvalidateBox(hover);hover=i;InvalidateBox(i);
        Cursor=i<0?Cursors.Default:linkCursor;
    }
    protected override void OnMouseMove(MouseEventArgs e){Hover(Hit(e.Location));}
    protected override void OnMouseLeave(EventArgs e){Hover(-1);}
    protected override void OnMouseClick(MouseEventArgs e){
        if(e.Button==MouseButtons.Left){focus=-1;Press(Hit(e.Location));}
    }
    protected override bool ProcessCmdKey(ref Message msg,Keys key){
        if(key==Keys.Escape){Close();return true;}
        if(key==Keys.Tab||key==(Keys.Shift|Keys.Tab)){
            int n=Count+Tiles+1;
            do{focus=(Math.Max(focus,key==Keys.Tab?-1:0)+(key==Keys.Tab?1:n-1))%n;}
            while(StaticTool&&(focus==PauseKey||focus==Replay));
            Invalidate();return true;
        }
        if(key==Keys.Enter||key==Keys.Space){Press(focus<0?PauseKey:focus);return true;}
        int step=key==Keys.Right?1:key==Keys.Left?-1:key==Keys.Down?Columns:key==Keys.Up?-Columns:0;
        if(step!=0){focus=Tiles+(pick+Count+step)%Count;Press(focus);return true;}
        return base.ProcessCmdKey(ref msg,key);
    }
    void Press(int i){
        if(i<0)return;
        if(i==FolderKey){Mimo.OpenFolder();return;}
        if(i==FollowKey||i==RoamKey){setRoaming(i==RoamKey);return;}
        if((i==PauseKey||i==Replay)&&StaticTool)return;
        if(i<2){tab=i;pick=0;}
        else if(i<Toggle){choose(i-2);return;}
        else if(i==Toggle){toggle();return;}
        else if(i==PauseKey){if(age.IsRunning)age.Stop();else age.Start();Invalidate();return;}
        else if(i==Tiles+Count){
            int next;
            do{next=(pick+1+rng.Next(Count-1))%Count;}while(Catalog.Manual(skin,Id(next)));
            pick=next;
        }else if(i>=Tiles)pick=i-Tiles;
        age.Restart();Invalidate();
    }
    // Use elapsed time, including the enter and exit strips for special poses.
    int Frame(int id,long t){
        if(tab==1){
            int n=id==0?0:id==2?1:id==3?2:id==14?3:-1;
            return (Catalog.plush[skin]?120:0)+(n<0?96+id:24*n+(int)(t*60/(id==14?4000:3000)%24));
        }
        if(Catalog.tug[skin]&&id==13){
            long step=t%2600;
            return 75*12+Motion.SlideFrame(step<2316?step:Math.Max(0,2599-step));
        }
        if(Catalog.Manual(skin,id))return Rest.Extra(id-16,0)*12+Rest.PrankFrame(t%(Rest.PrankDuration+180));
        if(id>=19){
            int dt=(int)(t%3300);
            if(dt<624)return Rest.Extra(id-16,0)*12+dt/52;
            if(dt<2544)return Rest.Extra(id-16,1)*12+(dt-624)/Catalog.times[skin][id]%12;
            return Rest.Extra(id-16,2)*12+Math.Min(11,(dt-2544)/26);
        }
        if(id==18)return 62*12+Math.Min(59,(int)(t%1630/16));
        if(id>=16){
            int dt=(int)(t%3300),r=id-16;
            if(dt<624)return (46+r)*12+dt/52;
            if(dt<2544)return Catalog.plush[skin]&&r==0?71*12+(dt-624)/40:(44+r)*12+(dt-624)/160;
            return (48+r)*12+Math.Min(11,(dt-2544)/26);
        }
        if(id==15&&Catalog.chase[skin])return 67*12+(int)(t/16%48);
        int ms=Motion.period[id];
        if(id==1||id==2)return (id==1?16:20)*12+(int)(t*4/ms%48);
        return id*12+(int)(t/ms%12);
    }
    void Sprite(Graphics g,int id,long t,int x,int y,int side){
        int f=Frame(id,t);
        if(tab==1){
            g.DrawImage(tools,new Rectangle(x,y,side,side),96*(f%12),96*(f/12),96,96,GraphicsUnit.Pixel);
        }else{
            int col=f%12,row=f/12;
            int atlas=Mimo.SpriteRow(skin,ref row);
            g.DrawImage(sheets[atlas],new Rectangle(x,y,side,side),col*128,row*128,128,128,GraphicsUnit.Pixel);
        }
    }
    static Color C(int rgb){return Color.FromArgb(unchecked((int)0xff000000)|rgb);}
    static GraphicsPath Round(Rectangle r,int radius){
        var p=new GraphicsPath();int d=radius*2;
        p.AddArc(r.Left,r.Top,d,d,180,90);p.AddArc(r.Right-d,r.Top,d,d,270,90);
        p.AddArc(r.Right-d,r.Bottom-d,d,d,0,90);p.AddArc(r.Left,r.Bottom-d,d,d,90,90);p.CloseFigure();return p;
    }
    void Fill(Graphics g,Rectangle r,int radius,int color,int border=-1){
        using(var p=Round(r,radius))using(var b=new SolidBrush(C(color))){
            g.FillPath(b,p);
            if(border>=0)using(var pen=new Pen(C(border),2))g.DrawPath(pen,p);
        }
    }
    void Word(Graphics g,string s,int font,int color,int x,int y,int w,int h){
        using(var b=new SolidBrush(C(color)))g.DrawString(s,fonts[font],b,new RectangleF(x,y,w,h),centered);
    }
    void Spark(Graphics g,int x,int y,int s){
        using(var b=new SolidBrush(Color.FromArgb(212,255,255,255)))
            g.FillPolygon(b,new[]{new Point(x,y-s),new Point(x+3,y-3),new Point(x+s,y),new Point(x+3,y+3),new Point(x,y+s),new Point(x-3,y+3),new Point(x-s,y),new Point(x-3,y-3)});
    }
    void Header(Graphics g){
        g.DrawImage(faces[0],new Rectangle(26,15,38,38));
        Word(g,"Mimo",5,Ink,65,7,86,52);
        var folder=Box(FolderKey);
        Fill(g,folder,18,hover==FolderKey?Honey:0xf6f3ed);
        Word(g,"打开宠物文件夹",1,Ink,folder.X,folder.Y,folder.Width,folder.Height);
        using(var pen=new Pen(C(0xeeeae4)))g.DrawLine(pen,26,66,954,66);
        for(int i=0;i<2;i++){
            var b=Box(i);Word(g,i==0?"动作图鉴":"指针图鉴",3,i==tab||hover==i?Ink:Muted,b.X,b.Y,b.Width,b.Height);
            if(i==tab)Fill(g,new Rectangle(b.X+22,61,66,5),2,Honey);
        }
        Fill(g,new Rectangle(630,15,184,40),20,0xf6f3ed);
        for(int key=FollowKey;key<=RoamKey;key++){
            var b=Box(key);
            bool selected=roaming==(key==RoamKey);
            if(selected||hover==key)Fill(g,b,18,selected?Honey:0xefeae0);
            Word(g,key==RoamKey?"自由闲逛":"跟随鼠标",selected?1:0,selected||hover==key?Ink:Muted,b.X,b.Y,b.Width,b.Height);
        }
        Word(g,"桌面显示",0,hover==Toggle?Ink:Muted,827,14,80,42);
        Fill(g,new Rectangle(911,23,42,24),12,paused?0xcac8c4:Ink);
        Fill(g,new Rectangle(paused?914:932,26,18,18),9,paused?0xffffff:Honey);
        for(int i=0;i<Catalog.Size;i++){
            var r=Box(i+2);
            Fill(g,r,20,skin==i?Ink:hover==i+2?0xefeae0:0xf7f6f2);
            int w=Math.Min(r.Width-8,35+names[i].Length*18);
            int x=r.X+(r.Width-w)/2;
            g.DrawImage(faces[i],new Rectangle(x,r.Y+9,30,30));
            Word(g,names[i],2,i==skin?0xffffff:Ink,x+35,r.Y,w-35,r.Height);
        }
    }
    void Preview(Graphics g,long elapsed){
        int id=Id(pick);
        var stage=new Rectangle(MarginX,TopY,Stage,446);
        var state=g.Save();
        Fill(g,stage,26,Catalog.paper[skin]);
        using(var path=Round(stage,26))g.SetClip(path,CombineMode.Intersect);
        using(var b=new SolidBrush(C(Catalog.floor[skin])))g.FillEllipse(b,-182,436,760,400);
        using(var b=new SolidBrush(Color.FromArgb(68,255,255,255)))
            for(int y=164;y<436;y+=20)for(int x=40;x<364;x+=20)g.FillEllipse(b,x,y,3,3);
        Spark(g,84,300,15);Spark(g,106,279,7);Spark(g,303,362,13);Spark(g,315,337,6);
        Word(g,Label(id),4,Ink,MarginX,178,Stage,46);
        Word(g,tab==1?ToolHints[id]:Catalog.tug[skin]&&id==13?"按住左键拖动，松手就松口":id==Roam.ParkourId(skin)?"闲逛时偶尔触发，也可点播":Catalog.Manual(skin,id)?"专属彩蛋 · 仅手动点播":Hints[id>=19?16:id],0,0x62513f,MarginX,226,Stage,24);
        int n=tab==1?152:256;
        int drift=tab==0&&Catalog.tug[skin]&&id==13?(int)(17*Math.Cos(2*Math.PI*(elapsed%2600)/2600)):0;
        Sprite(g,id,elapsed,197-n/2+drift,382-n/2,n);
        g.Restore(state);
        if(StaticTool){
            Word(g,"静态指针",2,Ink,MarginX,525,Stage,46);return;
        }
        bool run=age.IsRunning;
        Fill(g,Box(PauseKey),23,hover==PauseKey?0x49413b:Ink);
        if(run){
            g.FillRectangle(Brushes.White,117,541,4,14);g.FillRectangle(Brushes.White,124,541,4,14);
        }else g.FillPolygon(Brushes.White,new[]{new Point(118,540),new Point(118,556),new Point(131,548)});
        Word(g,run?"暂停":"播放",2,0xffffff,135,525,52,46);
        Fill(g,Box(Replay),23,hover==Replay?0xffffff:0xfff9ec);
        Word(g,"重播",2,Ink,217,525,86,46);
    }
    void Tile(Graphics g,int i){
        Rectangle b=Box(i+Tiles);
        int x=b.X,y=b.Y;
        bool active=i==pick,over=hover==i+Tiles;
        Fill(g,b,17,active?Catalog.paper[skin]:over?0xf2eee5:0xf9f8f5,active?Ink:-1);
        if(i==Count){
            var state=g.Save();
            g.TranslateTransform(x+b.Width/2,y+40);g.RotateTransform(-14);
            Fill(g,new Rectangle(-16,-16,32,32),7,Ink);
            foreach(int k in new[]{-7,7})foreach(int h in new[]{-7,7})g.FillEllipse(Brushes.White,k-2,h-2,4,4);
            g.FillEllipse(Brushes.Gold,-3,-3,6,6);g.Restore(state);
            Word(g,"随机看看",1,Ink,x,y+71,b.Width,26);return;
        }
        int id=Id(i);
        int n=tab==1?48:74;
        long pose=tab==1?0:id>=16?Catalog.covers[skin][id] : Motion.period[id]*(id==11?8:id==15?4:id>=8&&id<=10?2:5);
        Sprite(g,id,over&&!Catalog.Manual(skin,id)?age.ElapsedMilliseconds:pose,x+b.Width/2-n/2,y+39-n/2,n);
        Word(g,Label(id),active?1:0,Ink,x,y+71,b.Width,26);
    }
    protected override void OnPaint(PaintEventArgs e){PaintGuide(e.Graphics,age.ElapsedMilliseconds);}
    void PaintGuide(Graphics g,long elapsed){
        g.ScaleTransform(scale,scale);
        g.SmoothingMode=SmoothingMode.AntiAlias;g.PixelOffsetMode=PixelOffsetMode.Half;
        g.InterpolationMode=InterpolationMode.HighQualityBicubic;g.TextRenderingHint=TextRenderingHint.ClearTypeGridFit;
        var clip=g.ClipBounds;
        if(clip.Top<135)Header(g);
        if(clip.Left<370&&clip.Bottom>=TopY)Preview(g,elapsed);
        for(int i=0;i<=Count;i++)if(clip.IntersectsWith(Box(i+Tiles)))Tile(g,i);
        if(focus>=0&&(!StaticTool||focus<PauseKey||focus>Replay))using(var p=Round(Box(focus),16))using(var pen=new Pen(C(0xa16629),2)){
            pen.DashStyle=DashStyle.Dot;g.DrawPath(pen,p);
        }
    }
    protected override void Dispose(bool disposing){
        if(disposing){
            foreach(var face in faces)face.Dispose();
            render.Dispose();tools.Dispose();centered.Dispose();linkCursor.Dispose();
            foreach(var f in fonts)f.Dispose();
        }
        base.Dispose(disposing);
    }
    public void Check(){
        Hover(Tiles);
        if(Cursor.Handle!=Ear.Hand)throw new Exception("Guide link cursor");
        Hover(-1);
        if(Cursor.Handle!=Ear.Arrow)throw new Exception("Guide arrow cursor");
        if(tools.Width!=1152||tools.Height!=1920)throw new Exception("Cursor atlas");
        using(var image=new Bitmap(W,H)){
            scale=1;ClientSize=image.Size;
            for(int c=0;c<Catalog.Size;c++){
                if(Hit(new Point((int)(210*scale),(int)(34*scale)))!=FolderKey)throw new Exception("Library button");
                var button=Box(2+c);
                if(Hit(new Point(button.X+4,button.Y+4))!=2+c)throw new Exception("Companion hit test");
                Press(2+c);
                if(skin!=c)throw new Exception("Selection");
                for(int page=0;page<2;page++){
                    Press(page);
                    for(int i=0;i<=Count;i++){
                        int key=i+Tiles;
                        if(Box(key).Right>W||Box(key).Bottom>H)throw new Exception("Guide bounds");
                        if(Hit(new Point(Box(key).X+45,Box(key).Y+45))!=key)throw new Exception("Guide hit test");
                        if(i==Count)continue;
                        Press(key);
                        for(int t=0;t<3720;t+=13){
                            int f=Frame(Id(i),t),r=f/12;
                            if(page==0){
                                int a=Mimo.SpriteRow(c,ref r);
                                if((r+1)*128>sheets[a].Height)throw new Exception("Guide frame");
                            }else if(f>=240)throw new Exception("Cursor frame");
                        }
                    }
                    Press(Tiles+Count);
                    if(Catalog.Manual(skin,Id(pick)))throw new Exception("Unexpected prank");
                    Press(Tiles);Press(PauseKey);
                    if(age.IsRunning)throw new Exception("Pause");
                    Press(Replay);
                    if(!age.IsRunning)throw new Exception("Replay");
                    using(var g=Graphics.FromImage(image)){
                        g.Clear(Color.White);PaintGuide(g,1350);
                    }
                    image.Save("guide-"+c+"-"+page+".png");
                }
            }
            if(Hit(new Point(765,35))!=RoamKey||Hit(new Point(676,35))!=FollowKey)throw new Exception("Mode hit test");
            Press(RoamKey);if(!roaming)throw new Exception("Roam");
            using(var g=Graphics.FromImage(image)){g.Clear(Color.White);PaintGuide(g,1350);}
            image.Save("guide-roam.png");
            Press(Toggle);if(!paused||!roaming)throw new Exception("Desktop pause");Press(Toggle);
            Press(FollowKey);if(roaming||paused)throw new Exception("Follow");
            Press(2+Catalog.Default);
        }
    }
}
