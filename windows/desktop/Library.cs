// Seed once into the user's library. Scan without holding files open or executing pet code.
using System;
using System.IO;
using System.IO.Compression;
using System.Reflection;
using System.Linq;
using System.Collections.Generic;

static class Library {
    public static string Root;
    public static void Prepare(string home){
        Root=Path.Combine(home,"pets");
        Directory.CreateDirectory(home);
        string marker=Path.Combine(home,".initialized-v1");
        if(!Directory.Exists(Root)&&!File.Exists(marker)){
            string stage=Path.Combine(home,".seed-"+Guid.NewGuid().ToString("N"));
            using(var s=Assembly.GetExecutingAssembly().GetManifestResourceStream("starter.zip"))
            using(var zip=new ZipArchive(s,ZipArchiveMode.Read))
            foreach(var entry in zip.Entries){
                string path=Path.Combine(stage,entry.FullName);
                Directory.CreateDirectory(Path.GetDirectoryName(path));
                using(var src=entry.Open())
                using(var dest=File.Create(path))src.CopyTo(dest);
            }
            Directory.Move(stage,Root);
        }
        Directory.CreateDirectory(Root);
        if(!File.Exists(marker))File.WriteAllText(marker,"1");
    }
    static string Stamp(DirectoryInfo dir){
        var info=new FileInfo(Path.Combine(dir.FullName,"pet.json"));
        if(!info.Exists||info.Length>32768)return "";
        var s=new System.Text.StringBuilder();
        s.Append(dir.CreationTimeUtc.Ticks).Append(':').Append(info.LastWriteTimeUtc.Ticks).Append(':').Append(info.Length);
        foreach(string child in new[]{"sprites","actions","icons","cursors"})
            s.Append(':').Append(Directory.GetLastWriteTimeUtc(Path.Combine(dir.FullName,child)).Ticks);
        return s.ToString();
    }
    public sealed class Scan {
        public PetPack[] next;
        public string warning="";
        public void Discard(PetPack[] keep){
            foreach(var p in next.Except(keep))p.Dispose();
        }
    }
    public static Scan Read(PetPack[] current){
        var found=new List<PetPack>();
        var result=new Scan();
        string[] dirs;
        try{dirs=Directory.GetDirectories(Root);}
        catch(DirectoryNotFoundException){dirs=new string[0];}
        catch(IOException){return null;}
        catch(UnauthorizedAccessException){return null;}
        // Existing pets take precedence when the single-page gallery is full.
        var currentPaths=new HashSet<string>(current.Select(p=>Path.Combine(Root,p.key)));
        dirs=dirs.OrderBy(x=>!currentPaths.Contains(x)).ThenBy(x=>x,StringComparer.Ordinal).ToArray();
        foreach(string path in dirs){
            var dir=new DirectoryInfo(path);
            // Ignore the retired starter ID without deleting files in existing libraries.
            if(dir.Name.StartsWith(".")||dir.Name=="ink")continue;
            PetPack old=current.FirstOrDefault(p=>p.key==dir.Name);
            if(found.Count>=Catalog.Limit){result.warning="最多显示 10 只伙伴";break;}
            try{
                if((dir.Attributes&FileAttributes.ReparsePoint)!=0)continue;
                string stamp=Stamp(dir);
                if(stamp.Length==0)throw new InvalidDataException();
                if(old!=null&&old.stamp==stamp){found.Add(old);continue;}

                var pet=PetPack.Read(dir,stamp);
                found.Add(pet);
            }catch(Exception){
                if(old!=null)found.Add(old);
                result.warning="等待完整的宠物包 · "+dir.Name;
            }
        }
        var sorted=found.OrderBy(p=>p.spec.order).ThenBy(p=>p.key!=p.spec.id)
                        .ThenBy(p=>p.key,StringComparer.Ordinal).ToArray();
        result.next=sorted;
        return result;
    }
}
