// Mimo for macOS. Public AppKit APIs, no changes to the system pointer or input delivery.
#ifdef MIMO_CROSS
#include "CocoaTypes.h"
#else
#import <Cocoa/Cocoa.h>
#endif
#include <stdlib.h>
static NSString *resource(NSString *name){
    return [[[NSBundle mainBundle] resourcePath] stringByAppendingPathComponent:name];
}
#include "Pets.h"
#include "Motion.h"
static NSImage *picture(NSString *name,int w,int h){
    NSImage *im=[[NSImage alloc] initWithContentsOfFile:resource(name)];
    [im setSize:(NSSize){w,h}];return im;
}
static long long clockMS(void){return (long long)([NSProcessInfo processInfo].systemUptime*1000);}
static int scrollStep;
static NSImage *strips[24],*toys,*charms,*paws,*slide,*clips[8];
static int flip,pat;
static BOOL isDog(void){return petPlush[skin];}
static void loadArt(Motion *m){
    *m=(Motion){.dog=isDog(),.catRest=petRest[skin]&&!isDog(),.slot=skin+1,
                .chase=petChase[skin],.tug=petTug[skin]};
    Pack *p=library[skin];
    memcpy(clips,p->extra,sizeof clips);
    memcpy(strips,p->body,sizeof strips);
    slide=p->drag;paws=p->paw;
}
// Resolve the same virtual frame number for the floating pet and its gallery.
static NSImage *resolveArt(int *frame,int *rows){
    if(resolveStride(frame,library[skin]->strides!=nil)){*rows=12;return library[skin]->strides;}
    if(*frame>=ExtraStart){
        int clip=(*frame-ExtraStart)/36;
        if(clip>=clipCount[skin])return nil;
        *frame=(*frame-ExtraStart)%36;*rows=3;
        return clips[clip];
    }
    if(*frame>=SlideStart){*frame-=SlideStart;*rows=3;return slide;}
    for(int i=0;i<24&&artHeights[skin][i];i++){
        *rows=artHeights[skin][i];
        if(*frame<12*(*rows))return strips[i];
        *frame-=12*(*rows);
    }
    return nil;
}
static int catIndex,feather,showWand=1,catWidth=68,wandType,toyOnly;
static double offsetX,offsetY,toyX,toyY;
@interface PlayView:NSView
@end
@implementation PlayView
-(BOOL)isOpaque{return NO;}
-(void)drawPet{
    int f=catIndex;
    int rows=20;
    NSImage *image=pat?paws:resolveArt(&f,&rows);
    NSRect source=NSMakeRect(128*(f%12),128*(rows-1-f/12),128,128);
    if(flip){
        [NSGraphicsContext saveGraphicsState];
        NSAffineTransform *tr=[NSAffineTransform transform];
        [tr translateXBy:2*offsetX+catWidth yBy:0];[tr scaleXBy:-1 yBy:1];[tr concat];
    }
    [image drawInRect:NSMakeRect(offsetX,offsetY,catWidth,catWidth)
                     fromRect:source operation:2 fraction:1.0];
    if(flip)[NSGraphicsContext restoreGraphicsState];
}
-(void)drawRect:(NSRect)rect{
    NSRectFillUsingOperation(rect,0);
    if(!PetCount)return;
    if(!toyOnly)[self drawPet];
    BOOL pulling=catIndex>=SlideStart&&catIndex<ExtraStart;
    if(showWand&&(toyOnly||!pulling)){
        NSRect tile=NSMakeRect(64*(feather%6),64*(15-4*wandType-feather/6),64,64);
        [(isDog()?charms:toys) drawInRect:NSMakeRect(toyX,toyY,28,28) fromRect:tile operation:2 fraction:1.0];
    }
}
@end

@class GuideView;
@interface Buddy:NSObject
#ifndef MIMO_CROSS
<NSApplicationDelegate,NSMenuDelegate>
#endif
{
    NSPanel *panel;PlayView *canvas;NSStatusItem *status;NSMenu *menu;
    NSImage *portraits[PetLimit];
    NSWindow *book;GuideView *guide;NSMenuItem *pauseItem;
    id wheel;Motion motion;NSPoint prev;NSPoint prevPos;NSRect area;
    BOOL paused,insideMenu,shown,calm;int dirty;
    NSMenuItem *warning;
    long long checkLibrary,checkCursor,checkScreen;int role;
    NSMenuItem *widthItems[4],*companions[PetLimit],*actions[13],*toyItem,*soundItem;
    long long textSince;
    Trail trail;
}
-(void)guideChoose:(int)index;
-(void)openFolder:(id)sender;
-(void)color:(NSMenuItem*)sender;
-(void)togglePause:(NSMenuItem*)sender;
@end
static int sizes[]={52,68,84,104};
static BOOL sameLocation(NSPoint a,NSPoint b){return a.x==b.x&&a.y==b.y;}
static BOOL over(NSRect a,NSPoint p){
    return p.x>=a.origin.x&&p.y>=a.origin.y&&p.x<a.origin.x+a.size.width&&p.y<a.origin.y+a.size.height;
}
static int activeRole(void){
    // Cursor identification is best-effort. Some macOS releases return nil or an application-specific copy.
    if(![NSCursor respondsToSelector:@selector(currentSystemCursor)])return 0;
#pragma clang diagnostic push
#pragma clang diagnostic ignored "-Wdeprecated-declarations"
    NSCursor *c=[NSCursor currentSystemCursor];
#pragma clang diagnostic pop
    if(!c)return 0;
    if(c==[NSCursor IBeamCursor])return 1;
    if(c==[NSCursor pointingHandCursor])return 2;
    if(c==[NSCursor crosshairCursor])return 3;
    NSPoint p=[c hotSpot];NSSize s=[[c image] size];
    if(s.height>0&&s.width>0){
        if(p.y<5&&p.x>=9&&p.x<=14)return 2;
        if(fabs(p.x-s.width*.5)<=1&&fabs(p.y-s.height*.5)<=1)return 1;
    }
    return 0;
}
#include "GuideView.h"
@implementation Buddy
-(void)openFolder:(id)sender{
    (void)sender;makeFolder(libraryPath);
    [[NSWorkspace sharedWorkspace]openURL:[NSURL fileURLWithPath:libraryPath]];
}
-(void)openGuide:(id)sender{
    if(!PetCount){[self openFolder:nil];return;}
    (void)sender;
    if(!book){
        NSRect bounds=NSMakeRect(0,0,980,620);
        book=[[NSWindow alloc]initWithContentRect:bounds styleMask:7 backing:2 defer:NO];
        [book setReleasedWhenClosed:NO];[book setTitle:@"Mimo  ·  伙伴图鉴"];
        guide=[[GuideView alloc]initWithFrame:bounds];
        [guide setup:self faces:portraits];[book setContentView:guide];[book center];
    }
    [guide sync:paused];
    if([book isMiniaturized])[book deminiaturize:nil];
    [[NSApplication sharedApplication]activateIgnoringOtherApps:YES];
    [book makeKeyAndOrderFront:nil];[book makeFirstResponder:guide];
}
-(BOOL)applicationShouldHandleReopen:(NSApplication*)app hasVisibleWindows:(BOOL)visible{
    (void)app;(void)visible;[self openGuide:nil];return YES;
}
-(void)guideChoose:(int)index{
    if(index<PetCount)[self color:companions[index]];
    else [self togglePause:pauseItem];
}
-(NSMenuItem*)item:(NSString*)name action:(SEL)action{
    NSMenuItem *it=[menu addItemWithTitle:name action:action keyEquivalent:@""];
    [it setTarget:self];return it;
}
-(void)hide{
    if(shown){[panel orderOut:nil];shown=NO;}
}
-(void)menuWillOpen:(NSMenu*)m{(void)m;insideMenu=YES;[self hide];}
-(void)menuDidClose:(NSMenu*)m{(void)m;insideMenu=NO;prev=[NSEvent mouseLocation];dirty=1;}
-(void)togglePause:(NSMenuItem*)sender{
    paused=!paused;[sender setTitle:paused?@"继续跟随":@"暂停并隐藏"];
    [guide sync:paused];
    if(paused)[self hide];else play(&motion,0,clockMS(),0);
}
-(void)updateMenu{
    if(!PetCount)return;
    [guide sync:paused];
    for(int j=0;j<PetCount;j++)[companions[j] setState:j==skin];
    NSStatusBarButton *button=[status button];
    [button setImage:portraits[skin]];
    [button setTitle:portraits[skin]?@"":@"Mimo"];
    [button setToolTip:[companions[skin] title]];
    [actions[0] setTitle:petLabels[skin][16]];[actions[1] setTitle:petLabels[skin][17]];
    [actions[0] setHidden:!petRest[skin]];[actions[1] setHidden:!petRest[skin]];
    [actions[2] setHidden:!isDog()];
    for(int j=5;j<13;j++){
        [actions[j] setHidden:j-5>=clipCount[skin]];
        if(j-5<clipCount[skin])[actions[j] setTitle:petLabels[skin][j+14]];
    }
    [actions[3] setTitle:petLabels[skin][15]];
    [toyItem setTitle:isDog()?@"显示小兔公仔":@"显示逗猫棒挂件"];
    [soundItem setTitle:isDog()?@"汪一声（无声）":@"喵一声（无声）"];
}
-(void)color:(NSMenuItem*)sender{
    skin=(int)[sender tag];
    loadArt(&motion);[self updateMenu];
    catIndex=pat=0;trail=(Trail){0};textSince=0;
    play(&motion,calm?0:12,clockMS(),calm?0:1080);dirty=1;
}
-(void)demo:(NSMenuItem*)sender{
    int n=(int)[sender tag];long long now=clockMS();
    play(&motion,0,now,0);
    if(n<=2)scene(&motion,n,now,1);
    if(n==3)play(&motion,19,now,3700);
    if(n==4){motion.reverse=0;play(&motion,15,now,petChase[skin]?768:504);}
    if(n==5)play(&motion,18,now,960);
    if(n>=6&&n<6+clipCount[skin])scene(&motion,n-3,now,1);
    dirty=1;
}
-(void)quiet:(NSMenuItem*)sender{
    calm=!calm;[sender setState:calm];play(&motion,0,clockMS(),0);dirty=1;
}
-(void)wand:(NSMenuItem*)sender{showWand=!showWand;[sender setState:showWand];dirty=1;}
-(void)changeSize:(NSMenuItem*)sender{
    int i=(int)[sender tag];if(i<0||i>=4)return;
    catWidth=sizes[i];for(int j=0;j<4;j++)[widthItems[j] setState:i==j];dirty=1;
}
-(void)meow:(id)sender{(void)sender;play(&motion,14,clockMS(),1140);}
-(void)reveal:(id)sender{
    (void)sender;[[NSWorkspace sharedWorkspace] selectFile:resource(isDog()?@"Plush.cape":@"Mimo.cape") inFileViewerRootedAtPath:@""];
}
-(void)quit:(id)sender{(void)sender;[[NSApplication sharedApplication] terminate:nil];}
-(void)applicationWillTerminate:(NSNotification*)note{
    (void)note;if(wheel)[NSEvent removeMonitor:wheel];
    [book release];[guide release];
    for(int j=0;j<PetCount;j++){freePack(library[j]);[guidePets[j]release];}
    [libraryPath release];
}
-(void)refreshPets:(BOOL)first{
    BOOL changed=scanLibrary();
    [warning setHidden:PetCount&&!libraryWarning];
    [warning setTitle:!PetCount?@"放入宠物文件夹即可开始":PetCount>=PetLimit?@"最多显示 10 只伙伴":@"等待完整的宠物包"];
    if(!first&&!changed)return;
    for(int i=0;i<PetLimit;i++){
        [companions[i]setHidden:i>=PetCount];
        portraits[i]=i<PetCount?library[i]->tray:nil;
        if(i<PetCount)[companions[i]setTitle:guidePets[i]];
    }
    for(int j=0;j<13;j++)[actions[j]setHidden:!PetCount];
    [soundItem setHidden:!PetCount];[toyItem setHidden:!PetCount];
    [guide resetRoster];
    if(PetCount){
        [self color:companions[skin]];
        play(&motion,0,clockMS(),0);
    }else{
        [self hide];[book performClose:nil];
        [[status button]setImage:nil];[[status button]setTitle:@"Mimo"];
        [[status button]setToolTip:@"打开宠物文件夹"];
    }
}
-(void)applicationDidFinishLaunching:(NSNotification*)note{
    (void)note;
    if(!prepareLibrary())libraryWarning=YES;
    charms=picture(@"charms.png",384,1024);
    toys=picture(@"toys.png",384,1024);
    status=[[[NSStatusBar systemStatusBar] statusItemWithLength:-1.0] retain];
    menu=[[NSMenu alloc]initWithTitle:@"Mimo"];[menu setDelegate:self];[menu setAutoenablesItems:NO];
    [self item:@"打开伙伴图鉴" action:@selector(openGuide:)];
    [menu addItem:[NSMenuItem separatorItem]];
    [self item:@"打开宠物文件夹" action:@selector(openFolder:)];
    warning=[self item:@"请检查宠物文件夹" action:NULL];
    [warning setEnabled:NO];
    for(int j=0;j<PetLimit;j++){
        companions[j]=[self item:@"" action:@selector(color:)];
        [companions[j]setTag:j];
    }
    [menu addItem:[NSMenuItem separatorItem]];
    toyItem=[self item:@"显示小兔公仔" action:@selector(wand:)];[toyItem setState:1];
    [self item:@"减少动作" action:@selector(quiet:)];
    soundItem=[self item:@"汪一声（无声）" action:@selector(meow:)];
    NSString *demos[]={@"待机",@"待机",@"抱公仔睡觉",@"追尾巴",@"扭屁股扑击"};
    for(int j=0;j<13;j++){
        actions[j]=[self item:(j<5?demos[j]:@"待机") action:@selector(demo:)];[actions[j] setTag:j+1];
    }
    [menu addItem:[NSMenuItem separatorItem]];
    [self refreshPets:YES];
    NSString *labels[]={@"小号 · 52",@"标准 · 68",@"大号 · 84",@"特大 · 104"};
    for(int j=0;j<4;j++){
        widthItems[j]=[self item:labels[j] action:@selector(changeSize:)];
        [widthItems[j]setTag:j];[widthItems[j]setState:j==1];
    }
    [menu addItem:[NSMenuItem separatorItem]];
    [self item:@"在访达中显示 Mousecape 主题" action:@selector(reveal:)];
    pauseItem=[self item:@"暂停并隐藏" action:@selector(togglePause:)];
    [self item:@"退出 Mimo" action:@selector(quit:)];[status setMenu:menu];
    NSRect frame=NSMakeRect(0,0,384,384);
    panel=[[NSPanel alloc] initWithContentRect:frame styleMask:128 backing:2 defer:NO];
    [panel setOpaque:NO];[panel setBackgroundColor:[NSColor clearColor]];
    [panel setIgnoresMouseEvents:YES];[panel setHasShadow:NO];[panel setHidesOnDeactivate:NO];
    [panel setCollectionBehavior:1|8|64|256];[panel setLevel:24];
    canvas=[[PlayView alloc]initWithFrame:frame];[panel setContentView:canvas];
    wheel=[[NSEvent addGlobalMonitorForEventsMatchingMask:1UL<<22 handler:^(NSEvent *e){
        double d=[e scrollingDeltaY];if(fabs(d)>.05)scrollStep=d<0?-1:1;
    }] retain];
    prev=[NSEvent mouseLocation];long long now=clockMS();motion.last=motion.start=now;
    NSTimer *timer=[NSTimer timerWithTimeInterval:1.0/60 target:self selector:@selector(tick:) userInfo:nil repeats:YES];
    [[NSRunLoop mainRunLoop]addTimer:timer forMode:NSRunLoopCommonModes];
    [self tick:timer];
}
-(void)tick:(NSTimer*)timer{
    (void)timer;
    if(!insideMenu&&clockMS()>=checkLibrary){
        checkLibrary=clockMS()+1200;
        [self refreshPets:NO];
    }
    if(!PetCount){scrollStep=0;return;}
    NSPoint q=[NSEvent mouseLocation];long long t=clockMS();
    BOOL inGuide=NO;
    if([book isVisible]&&![book isMiniaturized]){
        [guide advance];
        if(over([book frame],q)){
            NSInteger hit=[NSWindow windowNumberAtPoint:q belowWindowWithWindowNumber:0];
            if(shown&&hit==[panel windowNumber])
                hit=[NSWindow windowNumberAtPoint:q belowWindowWithWindowNumber:hit];
            inGuide=hit==[book windowNumber];
        }
    }
    if(paused||insideMenu){scrollStep=0;return;}
    unsigned keys=(unsigned)([NSEvent pressedMouseButtons]&7);
    if(toyOnly!=inGuide){
        dirty=1;toyOnly=inGuide;trail=(Trail){0};textSince=0;prev=q;
        motion.dragged=0;motion.dragX=motion.dragY=0;motion.sprint=motion.speed=0;
        motion.walkSpeed=motion.turnDX=0;motion.travel=t-200;motion.buttons=keys;
        play(&motion,0,t,0);
    }
    if(inGuide){
        scrollStep=0;prev=q;motion.buttons=keys;
        if(!showWand){[self hide];return;}
    }
    if(t>=checkCursor){role=activeRole();checkCursor=t+95;}
    if(!over(area,q)||t>checkScreen){
        NSArray *screens=[NSScreen screens];
        for(NSUInteger i=0;i<[screens count];i++){
            NSScreen *s=[screens objectAtIndex:i];NSRect box=[s frame];
            if(over(box,q)){area=box;break;}
        }checkScreen=t+1500;
    }
    motion.scroll=scrollStep;scrollStep=0;
    if(!inGuide){
        if(idleCount[skin]&&!motion.rest&&t-motion.last>=30000)motion.roll=(int)arc4random_uniform(idleCount[skin]*5);
        if(role!=1)textSince=0;
        else if(!textSince)textSince=t;
        motion.width=catWidth;
        step(&motion,t,q.x-prev.x,q.y-prev.y,keys,calm);prev=q;
        if(role==3||(role==1&&(keys&1))){[self hide];return;}
    }
    int next=inGuide?0:motion.index;
    int kind=inGuide?0:role==1?1:role==2?2:0;
    int frame=calm||kind==1?0:(int)(t/(kind==2?67:50)%24);
    int usePaw=!inGuide&&role==1&&motion.row<4;
    int mirror=petChase[skin]&&motion.row==15?motion.reverse:motion.right&&(next<labelStart(&motion)||next>=ExtraStart);
    double n=catWidth;
    double left=area.origin.x,bottom=area.origin.y,right=left+area.size.width,top=bottom+area.size.height;
    double wx=q.x+10,wy=q.y-32;
    if(wx+28>right)wx=q.x-35;
    if(wy<bottom)wy=q.y+7;
    double x=wx,y=wy;
    if(!inGuide){
        Sample loc=follow(&trail,q.x,q.y,t,calm||usePaw,motion.right);
        double gap=showWand?29:10;
        x=loc.x-n*.5+trail.side*(n*.5+gap);y=loc.y-n-6;
        if(petTug[skin]&&motion.row==13){
            mirror=motion.right;
            if(q.x-left<n*.9375)mirror=NO;
            if(right-q.x<n*.9375)mirror=YES;
            x=q.x-n*(mirror?120:8)/128.;
            double u=fmin(1,(next-SlideStart)/11.);
            int fixedY=library[skin]->gripY;
            double gripY=fixedY?fixedY:83+7*u*u*(3-2*u);
            y=q.y-n*(128-gripY)/128.;
        }
        if(motion.row==18){
            int phase=next-jumpStart(&motion);
            double jump=fmin(1,fmin(phase/12.,fmax(0,(46-phase)/15.)));
            x+=(motion.right?-1:1)*jump*n*.62;
        }
        if(usePaw){
            mirror=q.x+n>right;
            int above=q.y-n*.74<bottom;
            long long age=t-textSince,cycle=(age+4800)%5280;
            next=calm?0:cycle<1440?24+48*(int)(((age+4800)/5280)%2)+(int)(cycle/30):(int)(age/100%24);
            if(above)next+=120;
            wx=q.x-14;wy=q.y+(above?0:-27);
            x=q.x-n*(mirror?111:17)/128.;y=q.y+(above?14:-14)-n*(above?28:84)/128.;
        }
    }
    x=round(fmax(left,fmin(right-n,x)));y=round(fmax(bottom,fmin(top-n,y)));
    wx=round(fmax(left,fmin(right-28,wx)));wy=round(fmax(bottom,fmin(top-28,wy)));
    NSPoint origin=NSMakePoint(round(fmin(x,wx)-4),round(fmin(y,wy)-4));
    if(!sameLocation(origin,prevPos)||!shown){[panel setFrameOrigin:origin];prevPos=origin;}
    x-=origin.x;y-=origin.y;wx-=origin.x;wy-=origin.y;
    if(!shown||dirty||catIndex!=next||flip!=mirror||pat!=usePaw||wandType!=kind||(showWand&&frame!=feather)||x!=offsetX||y!=offsetY||wx!=toyX||wy!=toyY){
        flip=mirror;pat=usePaw;
        toyX=wx;toyY=wy;
        catIndex=next;wandType=kind;feather=frame;offsetX=x;offsetY=y;dirty=0;
        [canvas setNeedsDisplay:YES];
    }
    if(!shown){[panel orderFrontRegardless];shown=YES;}
}
@end
int main(void){
    @autoreleasepool{
        NSApplication *app=[NSApplication sharedApplication];
        [app setActivationPolicy:1];
        Buddy *buddy=[Buddy new];[app setDelegate:buddy];[app run];
        [buddy release];
    }return 0;
}
