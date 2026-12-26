// Compact compile-time AppKit declarations for a 64-bit cross build. On a Mac use the installed SDK.
#include <objc/NSObject.h>
typedef struct { double x,y; } NSPoint;
typedef struct { double width,height; } NSSize;
typedef struct { NSPoint origin;NSSize size; } NSRect;
extern void NSRectFillUsingOperation(NSRect rect,NSUInteger op);
static inline NSRect NSMakeRect(double x,double y,double w,double h){return (NSRect){{x,y},{w,h}};}
static inline NSPoint NSMakePoint(double x,double y){return (NSPoint){x,y};}
@class NSMenu,NSImage,NSMenuItem,NSStatusItem,NSTimer,NSScreen,NSStatusBarButton,NSNotification;
@interface NSString:NSObject
-(NSString*)stringByAppendingPathComponent:(NSString*)path;
@end
@interface NSArray:NSObject
-(NSUInteger)count;
-(id)objectAtIndex:(NSUInteger)i;
@end
@interface NSBundle:NSObject
+(NSBundle*)mainBundle;
-(NSString*)resourcePath;
@end
@interface NSWorkspace:NSObject
+(NSWorkspace*)sharedWorkspace;
-(BOOL)selectFile:(NSString*)file inFileViewerRootedAtPath:(NSString*)path;
@end
@interface NSProcessInfo:NSObject
+(NSProcessInfo*)processInfo;
-(double)systemUptime;
@end
@interface NSRunLoop:NSObject
+(NSRunLoop*)mainRunLoop;
-(void)addTimer:(NSTimer*)timer forMode:(NSString*)mode;
@end
extern NSString * const NSRunLoopCommonModes;
@interface NSTimer:NSObject
+(NSTimer*)timerWithTimeInterval:(double)t target:(id)o selector:(SEL)s userInfo:(id)i repeats:(BOOL)b;
@end
@interface NSApplication:NSObject
+(NSApplication*)sharedApplication;
-(void)setDelegate:(id)d;
-(BOOL)setActivationPolicy:(NSInteger)p;
-(void)run;
-(void)terminate:(id)sender;
@end
@interface NSColor:NSObject
+(NSColor*)clearColor;
@end
@interface NSImage:NSObject
-(instancetype)initWithContentsOfFile:(NSString*)path;
-(void)setSize:(NSSize)s;
-(void)setTemplate:(BOOL)v;
-(NSSize)size;
-(void)drawInRect:(NSRect)dest fromRect:(NSRect)source operation:(NSUInteger)op fraction:(double)opacity;
@end
@interface NSEvent:NSObject
+(NSPoint)mouseLocation;
+(NSUInteger)pressedMouseButtons;
+(id)addGlobalMonitorForEventsMatchingMask:(NSUInteger)mask handler:(void (^)(NSEvent*))handler;
+(void)removeMonitor:(id)m;
-(double)scrollingDeltaY;
@end
@interface NSCursor:NSObject
+(NSCursor*)currentSystemCursor;
+(NSCursor*)IBeamCursor;
+(NSCursor*)pointingHandCursor;
+(NSCursor*)crosshairCursor;
-(NSPoint)hotSpot;
-(NSImage*)image;
@end
@interface NSScreen:NSObject
+(NSArray*)screens;
-(NSRect)frame;
@end
@interface NSGraphicsContext:NSObject
+(void)saveGraphicsState;
+(void)restoreGraphicsState;
@end
@interface NSAffineTransform:NSObject
+(instancetype)transform;
-(void)translateXBy:(double)x yBy:(double)y;
-(void)scaleXBy:(double)x yBy:(double)y;
-(void)concat;
@end
@interface NSView:NSObject
-(instancetype)initWithFrame:(NSRect)r;
-(void)setNeedsDisplay:(BOOL)v;
@end
@interface NSPanel:NSObject
-(instancetype)initWithContentRect:(NSRect)r styleMask:(NSUInteger)style backing:(NSUInteger)b defer:(BOOL)d;
-(void)setOpaque:(BOOL)v;
-(void)setBackgroundColor:(NSColor*)c;
-(void)setHasShadow:(BOOL)v;
-(void)setIgnoresMouseEvents:(BOOL)v;
-(void)setHidesOnDeactivate:(BOOL)v;
-(void)setCollectionBehavior:(NSUInteger)m;
-(void)setLevel:(NSInteger)l;
-(void)setContentView:(NSView*)v;
-(void)setFrameOrigin:(NSPoint)p;
-(void)orderFrontRegardless;
-(void)orderOut:(id)sender;
@end
@interface NSMenu:NSObject
-(instancetype)initWithTitle:(NSString*)s;
-(NSMenuItem*)addItemWithTitle:(NSString*)s action:(SEL)a keyEquivalent:(NSString*)k;
-(void)addItem:(NSMenuItem*)i;
-(void)setDelegate:(id)d;
-(void)setAutoenablesItems:(BOOL)b;
@end
@interface NSMenuItem:NSObject
+(NSMenuItem*)separatorItem;
-(void)setTitle:(NSString*)s;
-(void)setHidden:(BOOL)b;
-(void)setTarget:(id)t;
-(void)setState:(NSInteger)v;
-(void)setTag:(NSInteger)t;
-(NSInteger)tag;
@end
@interface NSStatusBar:NSObject
+(NSStatusBar*)systemStatusBar;
-(NSStatusItem*)statusItemWithLength:(double)l;
@end
@interface NSStatusItem:NSObject
-(NSStatusBarButton*)button;
-(void)setMenu:(NSMenu*)m;
@end
@interface NSStatusBarButton:NSObject
-(void)setImage:(NSImage*)img;
-(void)setTitle:(NSString*)s;
-(void)setToolTip:(NSString*)s;
@end
