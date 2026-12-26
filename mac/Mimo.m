// Mimo for macOS. Public AppKit APIs, no changes to the system pointer or input delivery.
#ifdef MIMO_CROSS
#include "CocoaTypes.h"
#else
#import <Cocoa/Cocoa.h>
#endif
#include "Motion.h"
static NSString *resource(NSString *name){
    return [[[NSBundle mainBundle] resourcePath] stringByAppendingPathComponent:name];
}
static NSImage *picture(NSString *name,int w,int h){
    NSImage *im=[[NSImage alloc] initWithContentsOfFile:resource(name)];
    [im setSize:(NSSize){w,h}];return im;
}
static long long clockMS(void){return (long long)([NSProcessInfo processInfo].systemUptime*1000);}
static int scrollStep;
static NSImage *sprites[2],*toys;
static int catIndex,ginger,feather,showWand=1,catWidth=68,wandType;
static double offsetX,offsetY,toyX,toyY;
@interface PlayView:NSView
@end
@implementation PlayView
-(BOOL)isOpaque{return NO;}
-(void)drawRect:(NSRect)rect{
    NSRectFillUsingOperation(rect,0);
    int f=catIndex;
    NSRect source=NSMakeRect(128*(f%12),128*(23-f/12),128,128);
    [sprites[ginger] drawInRect:NSMakeRect(offsetX,offsetY,catWidth,catWidth)
                    fromRect:source operation:2 fraction:1.0];
    if(showWand&&toyX<124&&toyY>0){
        NSRect tile=NSMakeRect(64*(feather%6),64*(15-4*wandType-feather/6),64,64);
        [toys drawInRect:NSMakeRect(toyX,toyY,28,28) fromRect:tile operation:2 fraction:1.0];
    }
}
@end

@interface Buddy:NSObject
#ifndef MIMO_CROSS
<NSApplicationDelegate,NSMenuDelegate>
#endif
{
    NSPanel *panel;PlayView *canvas;NSStatusItem *status;NSMenu *menu;
    id wheel;Motion motion;NSPoint prev;NSPoint prevPos;NSRect area;
    BOOL paused,insideMenu,shown,calm;int dirty;
    long long checkCursor,checkScreen;int role;
    NSMenuItem *widthItems[4];
}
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
@implementation Buddy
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
    if(paused)[self hide];else play(&motion,0,clockMS(),0);
}
-(void)color:(NSMenuItem*)sender{
    ginger=!ginger;[sender setTitle:ginger?@"切换为黑猫":@"切换为橘猫"];
    play(&motion,calm?0:12,clockMS(),calm?0:1080);dirty=1;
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
    (void)sender;[[NSWorkspace sharedWorkspace] selectFile:resource(@"Mimo.cape") inFileViewerRootedAtPath:@""];
}
-(void)quit:(id)sender{(void)sender;[[NSApplication sharedApplication] terminate:nil];}
-(void)applicationWillTerminate:(NSNotification*)note{(void)note;if(wheel)[NSEvent removeMonitor:wheel];}
-(void)applicationDidFinishLaunching:(NSNotification*)note{
    (void)note;
    sprites[0]=picture(@"ink.png",1536,3072);
    sprites[1]=picture(@"ginger.png",1536,3072);
    toys=picture(@"toys.png",384,1024);
    status=[[[NSStatusBar systemStatusBar] statusItemWithLength:-1.0] retain];
    NSImage *glyph=picture(@"bar.png",20,18);
    [glyph setTemplate:YES];
    if(glyph)[[status button] setImage:glyph];else [[status button]setTitle:@"Mimo"];
    [[status button]setToolTip:@"Mimo · 猫咪指针"];
    menu=[[NSMenu alloc]initWithTitle:@"Mimo"];[menu setDelegate:self];[menu setAutoenablesItems:NO];
    [self item:@"切换为橘猫" action:@selector(color:)];
    [[self item:@"显示逗猫棒挂件" action:@selector(wand:)] setState:1];
    [self item:@"减少动作" action:@selector(quiet:)];
    [self item:@"喵一声（无声）" action:@selector(meow:)];
    [menu addItem:[NSMenuItem separatorItem]];
    NSString *labels[]={@"小号 · 52",@"标准 · 68",@"大号 · 84",@"特大 · 104"};
    for(int j=0;j<4;j++){
        widthItems[j]=[self item:labels[j] action:@selector(changeSize:)];
        [widthItems[j]setTag:j];[widthItems[j]setState:j==1];
    }
    [menu addItem:[NSMenuItem separatorItem]];
    [self item:@"在访达中显示 Mousecape 主题" action:@selector(reveal:)];
    [self item:@"暂停并隐藏" action:@selector(togglePause:)];
    [self item:@"退出 Mimo" action:@selector(quit:)];[status setMenu:menu];
    NSRect frame=NSMakeRect(0,0,152,132);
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
    if(paused||insideMenu){scrollStep=0;return;}
    NSPoint q=[NSEvent mouseLocation];long long t=clockMS();
    unsigned keys=(unsigned)([NSEvent pressedMouseButtons]&7);
    if(t>=checkCursor){role=activeRole();checkCursor=t+95;}
    if(!over(area,q)||t>checkScreen){
        NSArray *screens=[NSScreen screens];
        for(NSUInteger i=0;i<[screens count];i++){
            NSScreen *s=[screens objectAtIndex:i];NSRect box=[s frame];
            if(over(box,q)){area=box;break;}
        }checkScreen=t+1500;
    }
    motion.scroll=scrollStep;scrollStep=0;
    step(&motion,t,q.x-prev.x,q.y-prev.y,keys,calm);prev=q;
    if(role==3||(role==1&&(keys&1))){[self hide];return;}
    int next=role==1?36:motion.index;
    int kind=role==1?1:role==2?2:0;
    int frame=calm||kind==1?0:(int)(t/(kind==2?67:50)%24);
    NSPoint origin=NSMakePoint(round(q.x+9),round(q.y-127));
    double x=showWand?24:8,y=125-catWidth-(role?16:3);
    double horizontal=fmax(0,origin.x+x+catWidth-area.origin.x-area.size.width);
    x-=horizontal;y-=fmin(27,horizontal);
    if(origin.y+y<area.origin.y)y=area.origin.y-origin.y;
    if(horizontal>0||origin.y+96<area.origin.y){
        double ox=origin.x,oy=origin.y;
        origin.x=fmin(origin.x,area.origin.x+area.size.width-152);
        origin.y=fmax(origin.y,area.origin.y);
        x+=ox-origin.x;y+=oy-origin.y;
    }
    if(!sameLocation(origin,prevPos)||!shown){[panel setFrameOrigin:origin];prevPos=origin;}
    double wx=round(q.x+12)-origin.x,wy=round(q.y-31)-origin.y;
    if(!shown||dirty||catIndex!=next||wandType!=kind||(showWand&&frame!=feather)||x!=offsetX||y!=offsetY||wx!=toyX||wy!=toyY){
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
