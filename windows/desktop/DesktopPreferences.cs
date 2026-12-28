using System;
using System.IO;
using System.Globalization;
using System.Collections.Generic;
using System.Text;

// Store choices, not transient playback, missing-pack fallbacks or cursor errors.
sealed class DesktopPreferences {
    public static readonly int[] Sizes={52,68,84,104,128,160};
    public int Pixels=68,Spacing=1,Pointer=3;
    public bool Quiet,Paused;
    readonly Dictionary<string,int> chances=new Dictionary<string,int>(StringComparer.OrdinalIgnoreCase);
    public int Chance(string key){
        int percent;
        return chances.TryGetValue(key,out percent)?percent:-1;
    }
    public void SetChance(string key,int percent){
        if(percent<0)chances.Remove(key);
        else if(percent<=100)chances[key]=percent;
    }

    static string Local(string file){
        return Path.Combine(Path.GetDirectoryName(Library.Root),file);
    }
    public static string SettingsFile {get{return Local("desktop-settings.ini");}}
    public static string PetFile {get{return Local("selected-pet.txt");}}
    public static string ModeFile {get{return Local("desktop-mode.txt");}}
    public static string Read(string path){
        try{
            var file=new FileInfo(path);
            if(file.Exists&&file.Length<=65536)return File.ReadAllText(path);
        }catch(IOException){}catch(UnauthorizedAccessException){}
        return "";
    }
    public static bool Write(string path,string data){
        string temp=path+"."+Guid.NewGuid().ToString("N")+".tmp";
        try{
            File.WriteAllText(temp,data);
            if(File.Exists(path))File.Replace(temp,path,null);
            else File.Move(temp,path);
            return true;
        }catch(IOException){}catch(UnauthorizedAccessException){}
        try{File.Delete(temp);}catch(IOException){}catch(UnauthorizedAccessException){}
        return false;
    }
    public static DesktopPreferences Load(){
        var prefs=new DesktopPreferences();
        using(var input=new StringReader(Read(SettingsFile))){
            string line;
            while((line=input.ReadLine())!=null){
                // A valid Windows folder name can itself contain '='.
                int split=line.LastIndexOf('=');
                int value;
                if(split<1||!int.TryParse(line.Substring(split+1),NumberStyles.None,CultureInfo.InvariantCulture,out value))continue;
                string name=line.Substring(0,split);
                if(name.StartsWith("chase:",StringComparison.Ordinal)&&name.Length>6)
                    prefs.SetChance(name.Substring(6),value);
                switch(name){
                    case "pixels":if(Array.IndexOf(Sizes,value)>=0)prefs.Pixels=value;break;
                    case "spacing":if(value>=0&&value<=2)prefs.Spacing=value;break;
                    case "pointer":if(value>=0&&value<=4)prefs.Pointer=value;break;
                    case "quiet":if(value==0||value==1)prefs.Quiet=value==1;break;
                    case "paused":if(value==0||value==1)prefs.Paused=value==1;break;
                }
            }
        }
        return prefs;
    }
    public bool Save(){
        var text=new StringBuilder();
        text.AppendFormat(CultureInfo.InvariantCulture,
            "pixels={0}\r\nspacing={1}\r\npointer={2}\r\nquiet={3}\r\npaused={4}\r\n",
            Pixels,Spacing,Pointer,Quiet?1:0,Paused?1:0);
        foreach(var pair in chances)
            text.AppendFormat(CultureInfo.InvariantCulture,"chase:{0}={1}\r\n",pair.Key,pair.Value);
        return Write(SettingsFile,text.ToString());
    }
}
