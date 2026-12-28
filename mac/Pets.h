// Portable pet.json plus fixed image strips. No executable extensions or user code.
#include <sys/stat.h>
#include <string.h>
#include <stdint.h>
enum { PetLimit=10 };
static int PetCount, skin;
static int petRest[PetLimit],petPlush[PetLimit],petTug[PetLimit],petChase[PetLimit];
static int petPaper[PetLimit],petFloor[PetLimit],petGallery[PetLimit][27],petTimes[PetLimit][27],petCovers[PetLimit][27];
static int actionCount[PetLimit],idleCount[PetLimit],idleScene[PetLimit][10],manualOnly[PetLimit][27],clipCount[PetLimit],artHeights[PetLimit][24];
static NSString *petLabels[PetLimit][27],*guidePets[PetLimit],*libraryPath;
static BOOL libraryWarning;
typedef struct {
    NSString *key;
    NSDictionary *data;
    uint64_t stamp;
    int order,heights[24],gripY;
    NSImage *tray,*paw,*drag,*strides,*body[24],*extra[8];
} Pack;
static Pack *library[PetLimit];

static void freePack(Pack *p){
    if(!p)return;
    [p->key release];[p->data release];
    [p->tray release];[p->paw release];[p->drag release];[p->strides release];
    for(int i=0;i<24;i++)[p->body[i] release];
    for(int i=0;i<8;i++)[p->extra[i] release];
    free(p);
}
static BOOL makeFolder(NSString *path){
    return [[NSFileManager defaultManager]createDirectoryAtPath:path withIntermediateDirectories:YES attributes:nil error:NULL];
}
static BOOL prepareLibrary(void){
    NSFileManager *fm=[NSFileManager defaultManager];
    NSString *home=[NSHomeDirectory() stringByAppendingPathComponent:@"Library/Application Support/Mimo"];
    libraryPath=[[home stringByAppendingPathComponent:@"pets"] retain];
    NSString *marker=[home stringByAppendingPathComponent:@".initialized-v1"];
    if(!makeFolder(home))return NO;
    if(![fm fileExistsAtPath:libraryPath]&&![fm fileExistsAtPath:marker]){
        NSString *stage=[home stringByAppendingPathComponent:[NSString stringWithFormat:@".seed-%u",arc4random()]];
        if(![fm copyItemAtPath:resource(@"Starter") toPath:stage error:NULL]||
           ![fm moveItemAtPath:stage toPath:libraryPath error:NULL])return NO;
    }
    if(!makeFolder(libraryPath))return NO;
    return [fm fileExistsAtPath:marker]||[fm createFileAtPath:marker contents:nil attributes:nil];
}
static NSData *readAsset(NSString *path,int limit){
    struct stat file;
    if(lstat([path fileSystemRepresentation],&file)||!S_ISREG(file.st_mode)||file.st_size<1||file.st_size>limit)return nil;
    NSData *data=[NSData dataWithContentsOfFile:path];
    return [data length]==(NSUInteger)file.st_size?data:nil;
}
static NSImage *readPicture(NSString *dir,NSString *filename,int rows){
    NSData *data=readAsset([dir stringByAppendingPathComponent:filename],8388608);
    const unsigned char *b=[data bytes];
    NSUInteger n=[data length];
    if(n<32||memcmp(b,"\211PNG\r\n\032\n",8)||memcmp(b+n-8,"IEND",4))return nil;
    int w=rows?1536:40,h=rows?128*rows:40;
    if(b[16]||b[17]||b[20]||b[21]||b[18]*256+b[19]!=w||b[22]*256+b[23]!=h)return nil;
    NSImage *image=[[NSImage alloc]initWithData:data];
    if(![image isValid]){[image release];return nil;}
    [image setSize:(NSSize){rows?w:18,rows?h:18}];return image;
}
static BOOL validArray(id a,int limit){
    return [a isKindOfClass:[NSArray class]]&&[a count]<=(NSUInteger)limit;
}
static BOOL number(id v){return [v isKindOfClass:[NSNumber class]];}
static BOOL textField(id s,int limit){return [s isKindOfClass:[NSString class]]&&[s length]<=(NSUInteger)limit;}
static BOOL loadPack(Pack *p,NSString *dir){
    NSData *json=readAsset([dir stringByAppendingPathComponent:@"pet.json"],32768);
    if(!json)return NO;
    id d=[NSJSONSerialization JSONObjectWithData:json options:0 error:NULL];
    if(![d isKindOfClass:[NSDictionary class]])return NO;
    p->data=[d retain];
    NSString *nums[]={@"format",@"order",@"paper",@"floor",@"rest",@"plush",@"chase",@"tug"};
    for(int i=0;i<8;i++)if(!number([d objectForKey:nums[i]]))return NO;
    NSString *name=[d objectForKey:@"name"];
    if([[d objectForKey:@"format"]intValue]!=1||!textField(name,12)||![name length])return NO;
    p->order=[[d objectForKey:@"order"]intValue];
    NSArray *a=[d objectForKey:@"actions"],*labels=[d objectForKey:@"labels"],*times=[d objectForKey:@"times"];
    NSArray *covers=[d objectForKey:@"covers"],*manual=[d objectForKey:@"manual"];
    if(!validArray(a,8)||!validArray(manual,8)||!validArray(labels,27)||!validArray(times,27)||!validArray(covers,27))return NO;
    NSUInteger count=19+[a count];
    if([labels count]!=count||[times count]!=count||[covers count]!=count)return NO;
    for(NSUInteger i=0;i<count;i++){
        id time=[times objectAtIndex:i],cover=[covers objectAtIndex:i];
        if(!textField([labels objectAtIndex:i],48)||!number(time)||!number(cover)||
           [time intValue]<1||[time intValue]>10000||[cover intValue]<0||[cover intValue]>10000)return NO;
    }
    for(NSUInteger i=0;i<[manual count];i++){
        id v=[manual objectAtIndex:i];
        if(!number(v)||[v intValue]<19||[v intValue]>=(int)count)return NO;
    }
    int rest=[[d objectForKey:@"rest"]intValue],dog=[[d objectForKey:@"plush"]intValue];
    int tug=[[d objectForKey:@"tug"]intValue],chase=[[d objectForKey:@"chase"]intValue];
    id grip=[d objectForKey:@"tug_grip_y"];
    if(grip){
        if(!tug||!number(grip)||[grip intValue]<1||[grip intValue]>127||
           [grip doubleValue]!=[grip intValue])return NO;
        p->gripY=[grip intValue];
    }
    if((dog&&!rest)||((tug||chase)&&!dog))return NO;
    p->tray=readPicture(dir,@"icons/tray.png",0);
    p->paw=readPicture(dir,@"sprites/paw.png",20);
    if(!p->tray||!p->paw)return NO;
    // Older Mac-only folders could omit this strip. Keep their regular walk.
    NSString *steps=@"sprites/strides.png";
    if([[NSFileManager defaultManager]fileExistsAtPath:[dir stringByAppendingPathComponent:steps]]){
        p->strides=readPicture(dir,steps,12);
        if(!p->strides)return NO;
    }
    if(tug&&!(p->drag=readPicture(dir,@"sprites/slide.png",3)))return NO;
    NSString *keys[]={@"idle",@"walk",@"run",@"sit",@"loading",@"down",@"sleep",@"wake",@"left",@"right",@"both",@"tumble",@"spin",@"stretch",@"voice",@"roll",@"walking",@"running",@"rest",@"turn",@"tug",@"pounce",@"mirrored"};
    int rows[]={1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,4,4,6,4,4,5,2};
    for(int j=0,k=0;j<23;j++){
        if((j==18&&!rest)||((j==19||j==20)&&!dog))continue;
        p->heights[k]=rows[j];
        p->body[k]=readPicture(dir,[NSString stringWithFormat:@"sprites/%@.png",keys[j]],rows[j]);
        if(!p->body[k++])return NO;
    }
    for(NSUInteger i=0;i<[a count];i++){
        id key=[a objectAtIndex:i];
        if(!textField(key,100)||![key length]||strspn([key UTF8String],"abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_-")!=[key length])return NO;
        p->extra[i]=readPicture(dir,[NSString stringWithFormat:@"actions/%@.png",key],3);
        if(!p->extra[i])return NO;
    }
    return YES;
}
static void bindPack(int i,Pack *p){
    NSDictionary *d=p->data;
    NSString *label=[d objectForKey:@"name"];
    guidePets[i]=label;
    for(int j=0,n=2;j<i;j++)if([guidePets[j]isEqualToString:guidePets[i]]){
        guidePets[i]=[NSString stringWithFormat:@"%@%d",label,n++];j=-1;
    }
    [guidePets[i] retain];
    petRest[i]=!![[d objectForKey:@"rest"]intValue];petPlush[i]=!![[d objectForKey:@"plush"]intValue];
    petTug[i]=!![[d objectForKey:@"tug"]intValue];petChase[i]=!![[d objectForKey:@"chase"]intValue];
    petPaper[i]=[[d objectForKey:@"paper"]intValue];petFloor[i]=[[d objectForKey:@"floor"]intValue];
    memcpy(artHeights[i],p->heights,sizeof p->heights);
    clipCount[i]=(int)[[d objectForKey:@"actions"]count];
    for(int j=0;j<19+clipCount[i];j++){
        petLabels[i][j]=[[d objectForKey:@"labels"]objectAtIndex:j];
        petTimes[i][j]=[[[d objectForKey:@"times"]objectAtIndex:j]intValue];
        petCovers[i][j]=[[[d objectForKey:@"covers"]objectAtIndex:j]intValue];
        manualOnly[i][j]=0;
    }
    NSArray *manual=[d objectForKey:@"manual"];
    for(NSUInteger j=0;j<[manual count];j++)manualOnly[i][[[manual objectAtIndex:j]intValue]]=1;
    int g=0,n=0;
    for(int j=0;j<clipCount[i];j++)petGallery[i][g++]=19+j;
    if(petRest[i])for(int j=0;j<2;j++){petGallery[i][g++]=16+j;idleScene[i][n++]=j+1;}
    for(int j=0;j<clipCount[i];j++)if(!manualOnly[i][19+j])idleScene[i][n++]=j+3;
    petGallery[i][g++]=18;
    for(int j=0;j<16;j++)petGallery[i][g++]=j;
    actionCount[i]=g;idleCount[i]=n;
}
static BOOL scanLibrary(void){
    NSArray *names=[[[NSFileManager defaultManager]contentsOfDirectoryAtPath:libraryPath error:NULL]sortedArrayUsingSelector:@selector(compare:)];
    if(!names&&[[NSFileManager defaultManager]fileExistsAtPath:libraryPath])return NO;
    Pack *next[PetLimit]={0};int count=0;
    libraryWarning=NO;
    for(NSUInteger k=0;k<[names count];k++)@autoreleasepool{
        NSString *key=[names objectAtIndex:k];
        // Keep retired starter files intact when upgrading an existing library.
        if([key hasPrefix:@"."]||[key isEqualToString:@"ink"])continue;
        NSString *dir=[libraryPath stringByAppendingPathComponent:key];
        struct stat st;
        if(lstat([dir fileSystemRepresentation],&st)||!S_ISDIR(st.st_mode))continue;
        if(count>=PetLimit){libraryWarning=YES;break;}
        Pack *old=NULL;
        for(int j=0;j<PetCount;j++)if([library[j]->key isEqualToString:key])old=library[j];
        uint64_t stamp=st.st_ino;BOOL safe=YES;
        NSString *parts[]={@"pet.json",@"sprites",@"actions",@"icons"};
        for(int j=0;j<4;j++){
            NSString *path=[dir stringByAppendingPathComponent:parts[j]];
            if(lstat([path fileSystemRepresentation],&st)){if(j!=2)safe=NO;continue;}
            if(S_ISLNK(st.st_mode))safe=NO;
            stamp=stamp*31+st.st_mtimespec.tv_sec*1000000000ULL+st.st_mtimespec.tv_nsec+st.st_size;
        }
        Pack *item=old;
        if(!safe)libraryWarning=YES;
        else if(!old||stamp!=old->stamp){
            Pack *candidate=calloc(1,sizeof(Pack));
            if(candidate&&loadPack(candidate,dir)){
                candidate->key=[key retain];candidate->stamp=stamp;item=candidate;
            }else{freePack(candidate);libraryWarning=YES;}
        }
        if(item){
            int j=count++;
            while(j>0&&next[j-1]->order>item->order){next[j]=next[j-1];j--;}
            next[j]=item;
        }
    }
    if(count==PetCount&&!memcmp(next,library,sizeof next))return NO;
    NSString *keep=PetCount?[library[skin]->key retain]:nil;
    for(int i=0;i<PetCount;i++){
        [guidePets[i]release];guidePets[i]=nil;
        int j=0;while(j<count&&next[j]!=library[i])j++;
        if(j==count)freePack(library[i]);
    }
    memcpy(library,next,sizeof next);PetCount=count;skin=0;
    for(int i=0;i<count;i++){
        bindPack(i,library[i]);
        if([library[i]->key isEqualToString:@"ginger"])skin=i;
    }
    for(int i=0;i<count;i++)if(keep&&[library[i]->key isEqualToString:keep])skin=i;
    [keep release];return YES;
}
