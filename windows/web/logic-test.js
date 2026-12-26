// Pure JS unit tests for the standalone animation controller, using in-memory fake clock and event targets. No browser or OS input.
const vm=require('node:vm'),fs=require('node:fs'),assert=require('node:assert/strict')
let time=0,raf,draw=0;
class El{
 constructor(){this.style={};this.classList={toggle:(key,on)=>this[key]=on};this.clientHeight=420;this.clientWidth=880;this.offsetWidth=128;this.children=[]}
 append(...c){this.children.push(...c)}
 replaceChildren(){this.children=[]}
 setPointerCapture(){}
 addEventListener(event,cb){this[event]=cb}
 contains(el){return el===this}
 closest(){return null}
 getBoundingClientRect(){return {width:880,height:420,left:0,top:0}}
 getContext(){return {clearRect(){},save(){},scale(){},translate(){},restore(){},drawImage(img,x,y){assert(x>=0&&x<1536&&y>=0&&y<img.height)}}}
}
let el={},nav=[new El,new El,new El,new El],colors=[new El,new El,new El,new El,new El];
const doc={documentElement:{clientWidth:1200,clientHeight:780},querySelector(s){return el[s]??=new El},querySelectorAll(s){return s.startsWith('nav')?nav:colors},createElement(){return new El}}
const script=fs.readFileSync(__dirname+'/../../work/windows/play.js','utf8');
doc.querySelector('#status').textContent=fs.readFileSync(__dirname+'/play.html','utf8').match(/id="status">([^<]*)</)[1];
class Sheet {
 naturalWidth=1536
 set src(data){
   const png=data.split(',')[1]
   this.height=png.startsWith('@')?30*128:Buffer.from(png.slice(0,32),'base64').readUInt32BE(20)
 }
}
const context={Math:Object.assign(Object.create(Math),{random:()=>draw}),performance:{now:()=>time},document:doc,requestAnimationFrame:cb=>raf=cb,Image:Sheet}
vm.runInNewContext(script,context)
for(const ms of [8,16,32])for(const wand of [false,true]){
 const quiet=context.follower()
 for(let t=0;t<=1500;t+=ms){
   const d=t/80%2<1?2:-2
   const a=quiet.track(t,2800+d,250+d,68,4000,600,wand)
   assert.equal(a.gait,0)
 }
 for(const speed of [10,20,40,80,120]){
   const trail=context.follower()
   let previous=4000,phase=0,progress=0,rests=0,peak=0,minGap=4000,maxGap=0
   for(let t=0;t<=5440;t+=ms){
     const x=3000-Math.floor(Math.min(4800,t)*speed/1000)
     const at=trail.track(t,x,250,68,4000,600,wand)
     assert(at.left<=previous+.001)
     if(t>=1600&&t<=4800){
       if(wand){
         if(!at.gait&&at.left===previous)rests+=ms
         peak=Math.max(peak,(previous-at.left)*1000/ms)
         minGap=Math.min(minGap,at.left+34-x);maxGap=Math.max(maxGap,at.left+34-x)
       }else{
         assert.equal(at.gait,1)
         assert.equal(at.row-Math.floor(at.phase/12),speed===10?50:speed===20?54:speed===40?58:16)
         progress+=(at.phase-phase+48)%48
         if(speed===40)assert(Math.abs(at.left+34-x-68)<2)
       }
     }
     if(t>=5400)assert.equal(at.gait,0)
     previous=at.left;phase=at.phase
   }
   if(wand){
     assert(rests>=400&&peak>speed*1.5)
     assert(minGap>=41&&minGap<44&&maxGap>minGap+9&&maxGap<80)
   }else assert(progress>=188&&progress<=222)
 }
}
const stage=el['#field'],grid=el['#grid'],ball=el['#yarn'];
function tick(t,expected){time=t;raf(t);if(expected)assert.equal(el['#status'].textContent,expected)}
tick(0,'待机');assert(el['#kitty'].key.includes('/4/'));assert.equal(grid.children.length,12);
tick(3700,'坐下');tick(12100,'扒公仔进窝');tick(13100,'抱公仔睡觉')
let e={target:stage,clientX:317,clientY:215,preventDefault(){}};
stage.onpointermove(e);tick(13120,'醒来');
tick(14000);stage.onpointermove(e);tick(14010,'走路');
assert.equal(el['#tip'].style.visibility,'hidden');
el['#showTip'].checked=true;tick(14010);assert.equal(stage.quiet,true);
el['#showTip'].checked=false;assert(!el['#kitty'].style.transform.includes('NaN'));
e.clientX+=80;stage.onpointermove(e);tick(14020,'奔跑');
for(let j=0;j<3;j++){time=14030+j*500;stage.onpointerdown({...e,button:j});tick(14050+j*500,['左爪','双爪','右爪'][j])}
stage.onpointerdown({...e,target:ball});e.clientX=190;stage.onpointermove(e);tick(16000,'伸懒腰');assert.equal(ball.style.left,'190px');stage.onpointerup(e)
stage.wheel({...e,deltaY:120});tick(16050,'追尾巴');assert.equal(el['#kitty'].key,'67/3/4/true');
stage.wheel({...e,deltaY:-120});tick(16052,'追尾巴');assert.equal(el['#kitty'].key,'70/11/4/false');
colors[1].onclick();tick(16100,'呼噜转身');assert.equal(grid.children.at(-1).children[1].textContent,'换成布偶')
stage.wheel({...e,deltaY:120});tick(16102,'打滚');assert(el['#kitty'].key.startsWith('15/0/1/'));
nav[1].onclick();assert.equal(grid.children.length,17);tick(16500)
assert.equal(grid.children[16].children[1].textContent,'扭屁股扑击')
nav[2].onclick();assert.equal(el['#guide'].hidden,false)
nav[3].onclick();tick(16700);assert.equal(el['#catalog'].hidden,false);
let old=el['#loading'].style.cursor;tick(17100);assert.notEqual(el['#loading'].style.cursor,old);
assert(el['#paw'].style.cursor.endsWith('11 3,auto'));assert(el['#waiting'].style.cursor.endsWith('16 16,auto'));
let box=el['#probe input'],pat=el['#pat'];box.onpointerenter(e);tick(18180);
assert.equal(pat.key,'1-44');assert.equal(pat.hidden,false);
box.onpointerdown(e);box.onpointermove({...e,clientX:e.clientX+9});tick(18230);assert.equal(pat.hidden,true);
box.onpointerup(e);tick(18260);assert.equal(pat.hidden,false);
box.onpointerdown(e);box.onpointerup(e);tick(18650);assert.equal(pat.key,'1-85');
box.onpointerleave();tick(18800);assert.equal(pat.hidden,true);
nav[0].onclick();assert.equal(stage.hidden,false)
colors[2].onclick();nav[1].onclick();tick(18900);assert.equal(grid.children.length,19)
assert.equal(grid.children[16].children[1].textContent,'钻纸箱')
assert.equal(grid.children[17].children[1].textContent,'摊开晒肚皮')
assert(grid.children[16].children[0].key.startsWith('24/'))
nav[3].onclick();box.onpointerenter(e);tick(19980);assert.equal(pat.key,'2-44')
colors[0].onclick();nav[1].onclick();tick(20300);assert.equal(grid.children.length,17)
nav[0].onclick();colors[2].onclick();tick(50299,'睡觉');tick(50300,'钻纸箱')
assert(el['#kitty'].key.startsWith('26/0/'));tick(50924);assert(el['#kitty'].key.startsWith('24/0/'))
tick(70000,'钻纸箱');stage.onpointermove(e);tick(70001,'爬出纸箱');assert(el['#kitty'].key.startsWith('28/0/'))
tick(70315,'待机');draw=.5;tick(100000,'摊开晒肚皮')
tick(100208);stage.onpointermove(e);tick(100209,'翻身起来');assert(el['#kitty'].key.startsWith('29/7/'))
tick(100600,'待机');draw=.95;tick(130210,'睡觉');draw=.5;tick(195000,'睡觉')
stage.onpointermove(e);tick(225000,'摊开晒肚皮');stage.onpointerdown({...e,button:0});tick(225001,'左爪')
colors[3].onclick();nav[1].onclick();tick(time+200)
assert.equal(grid.children.length,19)
assert.equal(grid.children[16].children[1].textContent,'猫碗举爪')
assert.equal(grid.children[17].children[1].textContent,'舔鸡腿')
nav[3].onclick();box.onpointerleave();box.onpointerenter(e);tick(time+1080)
assert.equal(pat.key,'3-44');box.onpointerleave()
for(const [ticket,name,exit] of [[.2,'猫碗举爪','跳出猫碗'],[.65,'舔鸡腿','放下后腿']]){
 nav[0].onclick();draw=ticket;tick(time+29999,'睡觉');tick(time+1,name)
 const loop=ticket<.4?24:25
 assert(el['#kitty'].key.startsWith((loop+2)+'/0/3/'))
 tick(time+624,name);assert(el['#kitty'].key.startsWith(loop+'/0/3/'))
 for(let i=1;i<=12;i++){
  tick(time+160,name);assert(el['#kitty'].key.startsWith(loop+'/'+(i%12)+'/3/'))
 }
 stage.onpointermove(e);tick(time+1,exit)
 assert(el['#kitty'].key.startsWith((loop+4)+'/0/3/'))
 tick(time+315,'待机')
}
colors[4].onclick();nav[1].onclick();tick(time+200)
for(const [row,name] of [[12,'开心摇尾'],[14,'汪一声'],[16,'叼公仔邀你抢'],[17,'歪头听声']]){
 assert.equal(grid.children[row].children[1].textContent,name)
}
nav[3].onclick();box.onpointerenter(e);tick(time+1080)
assert.equal(pat.key,'4-44');box.onpointerleave()
for(const [ticket,name,exit] of [[.2,'叼公仔邀你抢','放下公仔'],[.65,'歪头听声','竖起耳朵']]){
 nav[0].onclick();draw=ticket;tick(time+29999,'抱公仔睡觉');tick(time+1,name)
 const loop=ticket<.4?24:25
 assert(el['#kitty'].key.startsWith((loop+2)+'/0/4/'))
 tick(time+624,name)
 if(loop===24){
  for(let i=1;i<=48;i++){
   tick(time+40,name);assert(el['#kitty'].key.startsWith((71+Math.floor(i%48/12))+'/'+i%12+'/4/'))
  }
 }else for(let i=1;i<=12;i++){
  tick(time+160,name);assert(el['#kitty'].key.startsWith(loop+'/'+(i%12)+'/4/'))
 }
 stage.onpointermove(e);tick(time+1,exit)
 assert(el['#kitty'].key.startsWith((loop+4)+'/0/4/'))
 tick(time+315,'待机')
}
for(let g=0;g<5;g++){
 nav[0].onclick();colors[g].onclick();tick(time+1500);
 let X=240,Y=128;
 function step(dx,dy){
   X+=dx;Y+=dy;time+=16;stage.onpointermove({...e,clientX:X,clientY:Y});tick(time);
   let kitty=el['#kitty'],[x,y]=kitty.style.transform.match(/-?\d+/g).map(Number);
   return [x+64,y+64,kitty.key.endsWith('/true')];
 }
 step(0,0);
 for(let i=0;i<80;i++){
   const [x,y,flip]=step(5,0);assert.equal(y,128);
   if(i>56)assert(x<X-160&&flip)
 }
 for(let i=0;i<40;i++){
   const [x,y]=step(0,5);
   if(!i)assert(x<X&&y===128);
   assert(x===640||y===128);
 }
 for(let i=0;i<40;i++){
   const [x,y]=step(0,-5);assert.equal(x,640);
   if(i>25)assert(y>Y)
 }
 for(let i=0;i<80;i++){
   const [x,y,flip]=step(-5,0);
   if(i>44)assert(x>X+160&&!flip&&y===128)
 }
 for(let i=0;i<40;i++){
   const [x,y]=step(4,4);
   if(i>34)assert.equal(x-240,y-128)
 }
 const gapNow=()=>{const [a,b]=el['#kitty'].style.transform.match(/-?\d+/g).map(Number);return Math.hypot(a+64-X,b+64-Y)};
 const moving=gapNow();assert(moving>=170);
 for(let i=0;i<38;i++){
   tick(time+16);
   if(i===6){assert(gapNow()>130&&gapNow()<moving-20);assert(el['#kitty'].key.match(/^2[0-3]\//))}
   if(i===18)assert(gapNow()>=80&&gapNow()<95);
 }
 assert(Math.abs(gapNow()-81)<2);
 const frozen=el['#kitty'].style.transform;tick(time+32);assert.equal(el['#kitty'].style.transform,frozen)
 for(let i=0;i<12;i++)step(32,0);
 tick(time+32,'扭屁股扑击')
 const launch=gapNow()
 assert(el['#kitty'].key.startsWith('62/0/'))
 for(let i=1;i<=32;i++){
   tick(time+32)
   if(i<16)assert.equal(gapNow(),launch)
   if(i===20)assert(gapNow()<launch-10&&gapNow()>82)
   if(i===24)assert(el['#kitty'].key.startsWith('66/'))
 }
 assert(Math.abs(gapNow()-81)<2)
 // Repeat during cooldown: the usual flick response must still be smooth.
 for(let i=0;i<12;i++)step(-32,0)
 let previous=gapNow()
 for(let i=1;i<=12;i++){
   tick(time+32)
   let gap=gapNow()
   if(i<=5)assert(previous-gap>=5)
   assert(gap<=previous&&gap>=80)
   previous=gap
 }
 assert(Math.abs(previous-81)<2)
}
nav[0].onclick();colors[4].onclick();
for(const deltaY of [-120,120]){
 stage.wheel({...e,deltaY});
 for(let i=0;i<48;i++){
   if(i===8)stage.wheel({...e,deltaY});
   tick(time+(i?16:0),'追尾巴');
   assert.equal(el['#kitty'].key,[67+Math.floor(i/12),i%12,4,deltaY>0].join('/'));
 }
 tick(time+16,'待机');
}
console.log('PASS: 5 skins x right-angle, reversal, diagonal and stop, rest timing, interruption, tab selection, 16 frame rows + box, belly, bowl, hind paw grooming, plush tug, sleep & head tilt, timeouts, text paw hover, double tap, text selection hide, simulated pointer motion, clicks, drag and wheel')
