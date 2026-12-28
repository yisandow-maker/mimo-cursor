// One data-only folder per companion. Files are never held open by the UI.
using System;
using System.IO;
using System.Drawing;
using System.Drawing.Imaging;
using System.Collections.Generic;
using System.Linq;
using System.Runtime.Serialization.Json;
using System.Text.RegularExpressions;

public sealed class PetSpec {
    public int format,order,clearance,paper,floor;
    public int? tug_grip_y;
    public string id,name,theme;
    public bool rest,plush,orange,chase,tug;
    public string[] labels,actions;
    public int[] times,covers,manual;

    internal static bool Key(string s){
        return s!=null && Regex.IsMatch(s,@"\A[a-zA-Z0-9_-]{1,100}\z");
    }
    internal void Validate(){
        int n=19+actions.Length;
        if(format!=1||!Key(id)||!Key(theme)||String.IsNullOrWhiteSpace(name)||name.Length>12||
           name.Any(Char.IsControl)||clearance<1||clearance>250||(plush&&!rest)||((chase||tug)&&!plush)||
           (tug_grip_y.HasValue&&(!tug||tug_grip_y.Value<1||tug_grip_y.Value>127))||
           n>27||actions.Any(x=>!Key(x))||actions.Distinct().Count()!=actions.Length||
           labels.Length!=n||labels.Any(x=>x==null||x.Length>48)||times.Length!=n||covers.Length!=n||
           times.Any(x=>x<1||x>10000)||covers.Any(x=>x<0||x>10000)||manual.Any(x=>x<19||x>=n))
            throw new InvalidDataException("宠物信息不完整");
    }
}

sealed class PetPack : IDisposable {
    public string key,stamp;
    public PetSpec spec;
    public Icon icon;
    public byte[] ears;
    public readonly Bitmap[] art=new Bitmap[8];
    public readonly Dictionary<string,byte[]> cursors=new Dictionary<string,byte[]>();
    const string Body="idle walk run sit loading down sleep wake left right both tumble spin stretch voice roll walking running";
    static byte[] Bytes(string path,int limit){
        var file=new FileInfo(path);
        if(!file.Exists||file.Length<=0||file.Length>limit||(file.Attributes&FileAttributes.ReparsePoint)!=0)
            throw new InvalidDataException(path);
        using(var input=file.OpenRead()){
            if(input.Length>limit)throw new InvalidDataException(path);
            byte[] bytes=new byte[input.Length];
            for(int i=0;i<bytes.Length;){
                int n=input.Read(bytes,i,bytes.Length-i);
                if(n==0)throw new EndOfStreamException();
                i+=n;
            }
            return bytes;
        }
    }
    static Bitmap Strip(string path,int rows){
        byte[] data=Bytes(path,8*1024*1024);
        if(data.Length<32||BitConverter.ToUInt32(data,0)!=0x474e5089||
           System.Net.IPAddress.NetworkToHostOrder(BitConverter.ToInt32(data,16))!=1536||
           System.Net.IPAddress.NetworkToHostOrder(BitConverter.ToInt32(data,20))!=rows*128||
           BitConverter.ToUInt32(data,data.Length-8)!=0x444e4549)throw new InvalidDataException(path);
        using(var stream=new MemoryStream(data,false))
        using(var image=Image.FromStream(stream,false,true)){
            if(image.Width!=1536||image.Height!=128*rows)throw new InvalidDataException(path);
            return new Bitmap(image);
        }
    }
    void Combine(int slot,string dir,int rows,IEnumerable<string> files){
        art[slot]=new Bitmap(1536,rows*128,PixelFormat.Format32bppPArgb);
        using(var g=Graphics.FromImage(art[slot])){
            int y=0;
            g.CompositingMode=System.Drawing.Drawing2D.CompositingMode.SourceCopy;
            foreach(var key in files){
                int h=slot==7?3:key=="walking"||key=="running"?4:key=="rest"?6:key=="mirrored"?2:key=="strides"?12:1;
                using(var im=Strip(Path.Combine(dir,key+".png"),h)){
                    g.DrawImageUnscaled(im,0,y);y+=im.Height;
                }
            }
            if(y!=rows*128)throw new InvalidDataException(dir);
        }
    }
    public static PetPack Read(DirectoryInfo dir,string stamp){
        var p=new PetPack{key=dir.Name,stamp=stamp};
        try{
            foreach(string sub in new[]{"","sprites","icons","cursors","actions"}){
                var d=new DirectoryInfo(Path.Combine(dir.FullName,sub));
                if(d.Exists&&(d.Attributes&FileAttributes.ReparsePoint)!=0)throw new InvalidDataException();
            }
            using(var s=new MemoryStream(Bytes(Path.Combine(dir.FullName,"pet.json"),32768)))
                p.spec=(PetSpec)new DataContractJsonSerializer(typeof(PetSpec)).ReadObject(s);
            var spec=p.spec;
            spec.Validate();
            string cur=Path.Combine(dir.FullName,"cursors");
            p.ears=Bytes(Path.Combine(cur,"ears.bin"),384);
            if(p.ears.Length!=384||p.ears.Any(x=>x>127))throw new InvalidDataException(cur);
            foreach(string filename in Catalog.CursorFiles){
                byte[] b=Bytes(Path.Combine(cur,filename),2097152);
                if(b.Length<64||BitConverter.ToUInt32(b,0)!=(filename.EndsWith(".ani")?0x46464952u:0x20000u))
                    throw new InvalidDataException(filename);
                p.cursors.Add(filename,b);
            }
            using(var s=new MemoryStream(Bytes(Path.Combine(dir.FullName,"icons","tray.ico"),1048576)))
            using(var icon=new Icon(s,System.Windows.Forms.SystemInformation.SmallIconSize)){
                p.icon=(Icon)icon.Clone();
                using(var test=new Icon(p.icon,64,64))using(var image=test.ToBitmap()){}
            }
            string a=Path.Combine(dir.FullName,"sprites");
            p.Combine(0,a,spec.rest?30:24,(Body+(spec.rest?" rest":"")).Split(' '));
            p.art[1]=Strip(Path.Combine(a,"paw.png"),20);
            p.Combine(2,a,14,new[]{"mirrored","strides"});
            p.art[3]=Strip(Path.Combine(a,"pounce.png"),5);
            if(spec.chase)p.art[4]=Strip(Path.Combine(a,"turn.png"),4);
            if(spec.plush)p.art[5]=Strip(Path.Combine(a,"tug.png"),4);
            if(spec.tug)p.art[6]=Strip(Path.Combine(a,"slide.png"),3);
            if(spec.actions.Length>0)p.Combine(7,Path.Combine(dir.FullName,"actions"),spec.actions.Length*3,spec.actions);
            return p;
        }catch{p.Dispose();throw;}
    }
    public void Dispose(){
        if(icon!=null)icon.Dispose();
        foreach(var image in art)if(image!=null)image.Dispose();
    }
}

static class Catalog {
    public const int Limit=10;
    public static readonly string[] CursorFiles="Arrow.ani Help.cur AppStarting.ani Wait.ani Crosshair.cur IBeam.cur NWPen.cur No.cur SizeNS.cur SizeWE.cur SizeNWSE.cur SizeNESW.cur SizeAll.cur UpArrow.cur Hand.ani Pin.cur Person.cur".Split(' ');
    public static PetPack[] pets=new PetPack[0];
    public static int Size { get{return pets.Length;} }
    public static int Default;
    public static string[] name,Themes;
    public static int[] paper,floor,clearance;
    public static bool[] plush,orange,rest,chase,tug;
    public static string[][] labels;
    public static int[][] times,covers,gallery,manual,scenes;
    public static bool Manual(int pet,int id){return Array.IndexOf(manual[pet],id)>=0;}
    public static readonly Dictionary<string,PetPack> schemes=new Dictionary<string,PetPack>(StringComparer.OrdinalIgnoreCase);
    public static void Apply(PetPack[] next){
        pets=next;
        Default=Math.Max(0,Array.FindIndex(next,p=>p.key=="ginger"));
        var specs=Array.ConvertAll(next,p=>p.spec);
        paper=Array.ConvertAll(specs,p=>p.paper);
        floor=Array.ConvertAll(specs,p=>p.floor);
        clearance=Array.ConvertAll(specs,p=>p.clearance);
        plush=Array.ConvertAll(specs,p=>p.plush);
        orange=Array.ConvertAll(specs,p=>p.orange);
        rest=Array.ConvertAll(specs,p=>p.rest);
        chase=Array.ConvertAll(specs,p=>p.chase);
        tug=Array.ConvertAll(specs,p=>p.tug);
        labels=Array.ConvertAll(specs,p=>p.labels);
        times=Array.ConvertAll(specs,p=>p.times);
        covers=Array.ConvertAll(specs,p=>p.covers);
        manual=Array.ConvertAll(specs,p=>p.manual);
        gallery=new int[Size][];scenes=new int[Size][];name=new string[Size];
        var used=new HashSet<string>();
        var dirs=new List<string>();
        schemes.Clear();
        for(int i=0;i<Size;i++){
            var p=specs[i];
            var extras=Enumerable.Range(19,p.actions.Length);
            var pair=Enumerable.Range(16,p.rest?2:0);
            gallery[i]=extras.Concat(pair).Concat(new[]{18}).Concat(Enumerable.Range(0,16)).ToArray();
            scenes[i]=pair.Select(x=>x-15).Concat(extras.Where(x=>!Manual(i,x)).Select(x=>x-16)).ToArray();
            name[i]=p.name;
            for(int n=2;!used.Add(name[i]);n++)name[i]=p.name+n;
            string theme=p.theme;
            if(next[i].key!=p.id||schemes.ContainsKey(theme)||Regex.IsMatch(theme,@"^(wand|plush|ragdoll-2|con|prn|aux|nul|com[0-9]|lpt[0-9])$",RegexOptions.IgnoreCase)){
                using(var hash=System.Security.Cryptography.SHA256.Create())
                    theme="Pet-"+BitConverter.ToString(hash.ComputeHash(System.Text.Encoding.UTF8.GetBytes(next[i].key)),0,8).Replace("-","");
                while(schemes.ContainsKey(theme))theme+="-2";
            }
            schemes.Add(theme,next[i]);
            dirs.Add(theme);
        }
        dirs.Insert(Math.Min(2,Size),"Wand");dirs.Add("Plush");Themes=dirs.ToArray();
    }
}
