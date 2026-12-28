// Local AppKit companion guide. The existing Buddy timer drives only visible previews.
#include "GuideFrames.h"
#define FollowKey (PetCount+2)
#define PauseKey (FollowKey+1)
#define ReplayKey (FollowKey+2)
#define FolderKey (FollowKey+3)
#define TileKey (FollowKey+4)
static NSString *guideToolsText[]={
    @"正常选择",@"帮助选择",@"后台工作",@"忙",@"精确选择",@"文本选择",@"手写",@"不可用",@"垂直缩放",
    @"水平缩放",@"左上至右下",@"右上至左下",@"移动",@"候选选择",@"链接选择",@"位置选择",@"人员选择"};
static NSString *guideTitle(int page,int key){
    if(page)return guideToolsText[key];
    return petLabels[skin][key];
}
static NSRect boxAt(double x,double y,double w,double h){return NSMakeRect(x,620-y-h,w,h);}
static int columns(int page){return actionCount[skin]>19&&!page?7:5;}
static NSRect guideBox(int i,int page){
    if(i<2)return boxAt(376+i*116,10,110,50);
    if(i<FollowKey)return boxAt(26+(i-2)*(940/PetCount),83,940/PetCount-12,48);
    if(i==FollowKey)return boxAt(818,13,136,44);
    if(i==PauseKey)return boxAt(91,525,114,46);
    if(i==ReplayKey)return boxAt(217,525,86,46);
    if(i==FolderKey)return boxAt(164,17,132,36);
    int k=i-TileKey;
    int cols=columns(page);
    return boxAt(384+k%cols*(cols==7?82:116),150+k/cols*114,cols==7?77:106,104);
}
static NSColor *paintColor(int rgb){
    return [NSColor colorWithSRGBRed:((rgb>>16)&255)/255.0 green:((rgb>>8)&255)/255.0 blue:(rgb&255)/255.0 alpha:1];
}
static void plate(NSRect r,int radius,int color){
    [paintColor(color)setFill];
    [[NSBezierPath bezierPathWithRoundedRect:r xRadius:radius yRadius:radius]fill];
}
static void word(NSString *text,int size,int color,int cx,int cy){
    NSFont *font=size<=13?[NSFont systemFontOfSize:size]:[NSFont boldSystemFontOfSize:size];
    NSDictionary *style=@{NSFontAttributeName:font,NSForegroundColorAttributeName:paintColor(color)};
    NSSize s=[text sizeWithAttributes:style];
    [text drawAtPoint:NSMakePoint(round(cx-s.width/2),round(620-cy-s.height/2)) withAttributes:style];
}
static void thumbnail(NSImage *image,int columns,int rows,int cell,int frame,int x,int y,int n){
    NSRect source=NSMakeRect(cell*(frame%columns),cell*(rows-1-frame/columns),cell,cell);
    [image drawInRect:boxAt(x,y,n,n) fromRect:source operation:2 fraction:1.0];
}
@interface GuideView:NSView {
    Buddy *owner;NSImage **faces,*cursors;
    int page,pick,pet,last,hover,hoverFrame;
    long long started,frozen;
    BOOL off,stopped;
}
@end
@implementation GuideView
-(void)setup:(Buddy*)target faces:(NSImage**)icons{
    owner=target;faces=icons;pet=-1;hover=-1;
    cursors=picture(@"guide.png",1152,1920);
}
-(void)dealloc{[cursors release];[super dealloc];}
-(BOOL)acceptsFirstResponder{return YES;}
-(void)resetRoster{pet=-1;pick=0;hover=-1;[self setNeedsDisplay:YES];}
-(void)restart{started=clockMS();stopped=NO;last=-1;[self setNeedsDisplay:YES];}
-(void)sync:(BOOL)paused{
    off=paused;
    if(skin!=pet){pet=skin;pick=0;hover=-1;[self restart];}
    [self setNeedsDisplay:YES];
}
-(BOOL)still{return page&&pick!=0&&pick!=1&&pick!=2&&pick!=4;}
-(long long)age{return stopped?frozen:clockMS()-started;}
-(int)frameAt:(int)i{return guideFrame(skin,page,guideID(skin,page,i),[self age]);}
-(int)hit:(NSPoint)p{
    for(int i=0;i<guideCount(skin,page)+TileKey+1;i++){
        if((i==PauseKey||i==ReplayKey)&&[self still])continue;
        if(over(guideBox(i,page),p))return i;
    }
    return -1;
}
-(void)advance{
    NSPoint m=[[self window]mouseLocationOutsideOfEventStream];
    int nowHover=[self hit:m];
    if(nowHover!=hover){hover=nowHover;[self setNeedsDisplay:YES];}
    if(stopped)return;
    int f=[self frameAt:pick];
    if(f!=last){last=f;[self setNeedsDisplayInRect:boxAt(26,150,342,446)];}
    if(hover>=TileKey&&hover<TileKey+guideCount(skin,page)){
        int n=[self frameAt:hover-TileKey];
        if(n!=hoverFrame){hoverFrame=n;[self setNeedsDisplayInRect:guideBox(hover,page)];}
    }
}
-(void)press:(int)i{
    if(i<0||!PetCount)return;
    if(i==FolderKey){[owner openFolder:nil];return;}
    if(i<2){page=i;pick=0;hover=-1;}
    else if(i<PauseKey){[owner guideChoose:i-2];return;}
    else if(i==PauseKey){
        if([self still])return;
        if(stopped)started=clockMS()-frozen;else frozen=[self age];
        stopped=!stopped;[self setNeedsDisplay:YES];return;
    }else if(i>=TileKey){
        int n=guideCount(skin,page);
        if(i-TileKey==n){
            int next;
            do{next=(pick+1+(int)arc4random_uniform(n-1))%n;}while(manualOnly[skin][guideID(skin,page,next)]);
            pick=next;
        }else pick=i-TileKey;
    }
    [self restart];
}
-(void)mouseDown:(NSEvent*)event{[self press:[self hit:[event locationInWindow]]];}
-(void)keyDown:(NSEvent*)event{
    if(!PetCount)return;
    int code=[event keyCode],n=guideCount(skin,page);
    if(code==53){[[self window]performClose:nil];return;}
    if(code==49){[self press:PauseKey];return;}
    int delta=code==123?-1:code==124?1:code==125?columns(page):code==126?-columns(page):0;
    if(delta)[self press:TileKey+(pick+delta+n)%n];
}
-(void)art:(int)f x:(int)x y:(int)y size:(int)n{
    int rows=20;
    NSImage *image=page?cursors:resolveArt(&f,&rows);
    thumbnail(image,12,rows,page?96:128,f,x,y,n);
}
-(void)drawRect:(NSRect)r{
    if(!PetCount)return;
    const int ink=0x28241f,gray=0x766e64;
    plate(r,0,0xffffff);
    if(r.origin.y+r.size.height>482){
        thumbnail(faces[0],1,1,18,0,26,15,38);word(@"Mimo",27,ink,110,34);
        plate(guideBox(FolderKey,page),18,hover==FolderKey?0xffbb47:0xf6f3ed);
        word(@"打开宠物文件夹",13,ink,230,35);
        plate(boxAt(26,66,928,1),0,0xeeeae4);
        word(@"动作图鉴",16,page?gray:ink,431,35);word(@"指针图鉴",16,page?ink:gray,547,35);
        plate(boxAt(398+116*page,61,66,5),2,0xffbb47);
        word(@"桌面跟随",13,gray,867,35);
        plate(boxAt(911,23,42,24),12,off?0xcac8c4:ink);
        plate(boxAt(off?914:932,26,18,18),9,off?0xffffff:0xffbb47);
        for(int j=0;j<PetCount;j++){
            plate(guideBox(j+2,page),20,j==skin?ink:hover==j+2?0xefeae0:0xf7f6f2);
            thumbnail(faces[j],1,1,18,0,26+j*(940/PetCount)+(940/PetCount-12)/2-41,92,30);
            word(guidePets[j],15,j==skin?0xffffff:ink,26+j*(940/PetCount)+(940/PetCount-12)/2+16,107);
        }
    }
    if(r.origin.x<370){
        int key=guideID(skin,page,pick);
        [NSGraphicsContext saveGraphicsState];
        NSRect stage=boxAt(26,150,342,446);
        [[NSBezierPath bezierPathWithRoundedRect:stage xRadius:26 yRadius:26]addClip];
        plate(stage,0,petPaper[skin]);
        [paintColor(petFloor[skin])setFill];
        [[NSBezierPath bezierPathWithOvalInRect:boxAt(-182,436,760,400)]fill];
        word(@"✦",26,0xffffff,84,300);word(@"✦",14,0xffffff,106,279);
        word(@"✦",22,0xffffff,303,362);word(@"✦",12,0xffffff,315,337);
        word(guideTitle(page,key),28,ink,197,201);
        NSString *caption=page?(isDog()?@"小兔公仔 · 指针预览":@"逗猫棒 · 指针预览"):
            manualOnly[skin][key]?@"专属彩蛋 · 仅手动点播":(key>=16&&key!=18)?@"静止 30 秒后有机会出现":key==18?@"快速划过一段距离再停住":@"动作演示";
        BOOL pull=!page&&petTug[skin]&&key==13;
        if(!page&&key==1&&library[skin]->strides)caption=@"从小步到大步 · 四档步幅";
        if(pull)caption=@"按住左键拖动，松手就松口";
        word(caption,13,0x62513f,197,238);
        int n=page?152:256;
        int dx=pull?(int)(17*cos(6.2831853*([self age]%2600)/2600)):0;
        [self art:[self frameAt:pick] x:197-n/2+dx y:382-n/2 size:n];
        if([self still])word(@"静态指针",15,ink,197,548);
        else{
            plate(guideBox(PauseKey,page),23,ink);plate(guideBox(ReplayKey,page),23,0xfff9ec);
            word(stopped?@"▶  播放":@"Ⅱ  暂停",15,0xffffff,148,548);word(@"重播",15,ink,260,548);
        }
        [NSGraphicsContext restoreGraphicsState];
    }
    int count=guideCount(skin,page);
    if(r.origin.x+r.size.width<=375)return;
    for(int i=0;i<=count;i++){
        NSRect box=guideBox(TileKey+i,page);
        if(![self needsToDrawRect:box])continue;
        int x=box.origin.x,y=150+i/columns(page)*114,mid=x+box.size.width/2;
        if(i==pick){
            plate(box,17,ink);plate(boxAt(x+2,y+2,box.size.width-4,100),15,petPaper[skin]);
        }else plate(box,17,hover==TileKey+i?0xf2eee5:0xf9f8f5);
        if(i==count){word(@"⚄",38,ink,mid,y+40);word(@"随机看看",13,ink,mid,y+84);continue;}
        int key=guideID(skin,page,i),n=page?48:74;
        int pose=page?0:key>=16?petCovers[skin][key]:durations[key]*(key==11?8:key==15?4:key>=8&&key<=10?2:5);
        int f=hover==TileKey+i&&!manualOnly[skin][key]?[self frameAt:i]:guideFrame(skin,page,key,pose);
        [self art:f x:mid-n/2 y:y+39-n/2 size:n];
        word(guideTitle(page,key),i==pick?14:13,ink,mid,y+84);
    }
}
@end
