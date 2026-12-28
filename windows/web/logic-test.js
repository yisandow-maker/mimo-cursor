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
const roster=JSON.parse(fs.readFileSync(__dirname+'/../../work/windows/catalog.json','utf8')).pets
let el={},nav=[new El,new El,new El,new El],colors=roster.map(()=>new El);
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
let stage=el['#field'],grid=el['#grid'],ball=el['#yarn'];
function tick(t,expected){time=t;raf(t);if(expected)assert.equal(el['#status'].textContent,expected)}
// Test the actual generated roster before running the frozen v1.6.0 behavior fixtures.
for (const [i,pet] of roster.entries()){
 colors[i].onclick();nav[1].onclick()
 assert.deepEqual(grid.children.map(b=>b.children[1].textContent),pet.gallery.slice().sort((a,b)=>a-b).map(id=>pet.labels[id]))
 for(const b of grid.children)b.onclick()
 for(const age of [0,148,630,1230,2500,2780,3190,3600])tick(age)
}
console.log('PASS: gallery bounds and playback across',roster.length,'companions')
if(roster.map(p=>p.id).join()!=='ginger,qiuqiu,silver,schnauzer' || roster[1].gallery.length!==25)process.exit(0)
time=0;draw=0
el={};nav=[new El,new El,new El,new El];colors=roster.map(()=>new El)
doc.querySelector('#status').textContent='待机'
const fresh={...context}
vm.runInNewContext(script,fresh)
stage=el['#field'];grid=el['#grid'];ball=el['#yarn']
tick(0,'待机');assert(el['#kitty'].key.includes('/0/'));assert.equal(grid.children.length,12);
colors[3].onclick();nav[0].onclick();
tick(3700,'坐下');tick(12100,'扒公仔进窝');tick(13100,'抱公仔睡觉')
let e={target:stage,clientX:317,clientY:215,preventDefault(){}};
stage.onpointermove(e);tick(13120,'醒来');
tick(14000);stage.onpointermove(e);tick(14010,'走路');
assert.equal(el['#tip'].style.visibility,'hidden');
el['#showTip'].checked=true;tick(14010);assert.equal(stage.quiet,true);
el['#showTip'].checked=false;assert(!el['#kitty'].style.transform.includes('NaN'));
e.clientX+=80;stage.onpointermove(e);tick(14020,'奔跑');
for(let j=0;j<3;j++){time=14030+j*500;stage.onpointerdown({...e,button:j});tick(14050+j*500,['左爪','双爪','右爪'][j])}
stage.onpointerdown({...e,target:ball});e.clientX=190;stage.onpointermove(e);tick(15990,'耍赖拔河');
assert.equal(ball.style.left,'190px');assert.equal(ball.style.visibility,'hidden');
assert.match(el['#kitty'].key,/^7[67]\//);
e.clientX=260;stage.onpointermove(e);tick(16000,'耍赖拔河');assert(el['#kitty'].key.endsWith('/true'));
stage.onpointerup(e);assert.equal(ball.style.visibility,'');
stage.wheel({...e,deltaY:120});tick(16050,'追尾巴');assert.equal(el['#kitty'].key,'67/3/3/true');
stage.wheel({...e,deltaY:-120});tick(16052,'追尾巴');assert.equal(el['#kitty'].key,'70/11/3/false');
colors[0].onclick();tick(16100,'呼噜转身');assert.equal(grid.children.at(-1).children[1].textContent,'换成布偶')
stage.wheel({...e,deltaY:120});tick(16102,'打滚');assert(el['#kitty'].key.startsWith('15/0/0/'));
nav[1].onclick();assert.equal(grid.children.length,19);tick(16500)
assert.equal(grid.children[16].children[1].textContent,'大爷坐')
assert.equal(grid.children[17].children[1].textContent,'头顶毛球')
assert.equal(grid.children[18].children[1].textContent,'扭屁股扑击')
nav[2].onclick();assert.equal(el['#guide'].hidden,false)
nav[3].onclick();tick(16700);assert.equal(el['#catalog'].hidden,false);
let old=el['#loading'].style.cursor;tick(17100);assert.notEqual(el['#loading'].style.cursor,old);
assert(el['#paw'].style.cursor.endsWith('11 3,auto'));assert(el['#waiting'].style.cursor.endsWith('16 16,auto'));
let box=el['#probe input'],pat=el['#pat'];box.onpointerenter(e);tick(18180);
assert.equal(pat.key,'0-44');assert.equal(pat.hidden,false);
box.onpointerdown(e);box.onpointermove({...e,clientX:e.clientX+9});tick(18230);assert.equal(pat.hidden,true);
box.onpointerup(e);tick(18260);assert.equal(pat.hidden,false);
box.onpointerdown(e);box.onpointerup(e);tick(18650);assert.equal(pat.key,'0-85');
box.onpointerleave();tick(18800);assert.equal(pat.hidden,true);
nav[0].onclick();assert.equal(stage.hidden,false)
colors[1].onclick();nav[1].onclick();tick(18900);assert.equal(grid.children.length,25)
assert.equal(grid.children[16].children[1].textContent,'钻纸箱')
assert.equal(grid.children[17].children[1].textContent,'摊开晒肚皮')
assert(grid.children[16].children[0].key.startsWith('24/'))
nav[3].onclick();box.onpointerenter(e);tick(19980);assert.equal(pat.key,'1-44')
colors[0].onclick();nav[1].onclick();tick(20300);assert.equal(grid.children.length,roster[0].gallery.length)
nav[0].onclick();colors[1].onclick();tick(50299,'睡觉');tick(50300,'钻纸箱')
assert(el['#kitty'].key.startsWith('26/0/'));tick(50924);assert(el['#kitty'].key.startsWith('24/0/'))
tick(70000,'钻纸箱');stage.onpointermove(e);tick(70001,'爬出纸箱');assert(el['#kitty'].key.startsWith('28/0/'))
tick(70315,'待机');draw=.2;tick(100000,'摊开晒肚皮')
tick(100208);stage.onpointermove(e);tick(100209,'翻身起来');assert(el['#kitty'].key.startsWith('29/7/'))
tick(100600,'待机');draw=.95;tick(130210,'睡觉');draw=.2;tick(195000,'睡觉')
stage.onpointermove(e);tick(225000,'摊开晒肚皮');stage.onpointerdown({...e,button:0});tick(225001,'左爪')
for(const [i,name] of ['枕着书睡觉','蹲盆里','板鸭趴','踩奶','扒拉猫抓板'].entries()){
 nav[1].onclick();tick(time+5);const offset=i+(i>=3?1:0),tile=grid.children[19+offset],first=78+offset*3
 assert.equal(tile.children[1].textContent,name)
 assert(tile.children[0].key.startsWith((first+1)+'/'))
 nav[0].onclick();draw=(10+4*i)/35;tick(time+29999,'睡觉');tick(time+1,name)
 assert(el['#kitty'].key.startsWith(first+'/0/'))
 tick(time+624,name);assert(el['#kitty'].key.startsWith((first+1)+'/0/'))
 tick(time+80,name);assert(el['#kitty'].key.startsWith((first+1)+(i===4?'/1/':'/0/')))
 tick(time+15920,name);stage.onpointermove(e);tick(time+1)
 assert(el['#kitty'].key.startsWith((first+2)+'/0/'))
 tick(time+315,'待机')
}
colors[2].onclick();nav[1].onclick();tick(time+200)
const silver=roster[2]
assert.equal(grid.children.length,silver.gallery.length)
assert.equal(grid.children[16].children[1].textContent,'猫碗举爪')
assert.equal(grid.children[17].children[1].textContent,'舔鸡腿')
for(const id of silver.manual){
 const tile=grid.children[id],row=78+3*(id-19)
 assert(!silver.idle.includes(id))
 tile.onclick();tick(time+1);assert(tile.children[0].key.startsWith(row+'/0/2/'))
 tick(time+1200);assert(tile.children[0].key.startsWith((row+1)+'/0/2/'))
 tick(time+1560);assert(tile.children[0].key.startsWith((row+2)+'/0/2/'))
}
nav[3].onclick();box.onpointerleave();box.onpointerenter(e);tick(time+1080)
assert.equal(pat.key,'2-44');box.onpointerleave()
for(const [index,id] of silver.idle.entries()){
 const name=silver.labels[id],exit=silver.exits[id]
 nav[0].onclick();draw=.8*(index+.5)/silver.idle.length;tick(time+29999,'睡觉');tick(time+1,name)
 const enter=id<19?id+10:78+3*(id-19)
 const loop=id<19?id+8:enter+1
 const leave=id<19?id+12:enter+2
 assert(el['#kitty'].key.startsWith(enter+'/0/2/'))
 tick(time+624,name);assert(el['#kitty'].key.startsWith(loop+'/0/2/'))
 for(let i=1;i<=12;i++){
  tick(time+silver.times[id],name);assert(el['#kitty'].key.startsWith(loop+'/'+(i%12)+'/2/'))
 }
 stage.onpointermove(e);tick(time+1,exit)
 assert(el['#kitty'].key.startsWith(leave+'/0/2/'))
 tick(time+315,'待机')
}
colors[0].onclick();
for(const [ticket,name,exit] of [[.2,'大爷坐','收起后脚'],[.65,'头顶毛球','躲开毛球']]){
 nav[0].onclick();draw=ticket;tick(time+29999,'睡觉');tick(time+1,name)
 const loop=ticket<.4?24:25
 assert(el['#kitty'].key.startsWith((loop+2)+'/0/0/'))
 tick(time+624,name);assert(el['#kitty'].key.startsWith(loop+'/0/0/'))
 for(let i=1;i<=12;i++){
  tick(time+160,name);assert(el['#kitty'].key.startsWith(loop+'/'+(i%12)+'/0/'))
 }
 stage.onpointermove(e);tick(time+1,exit)
 assert(el['#kitty'].key.startsWith((loop+4)+'/0/0/'))
 tick(time+315,'待机')
}
colors[3].onclick();nav[1].onclick();tick(time+200)
for(const [row,name] of [[12,'开心摇尾'],[14,'汪一声'],[16,'叼公仔邀你抢'],[17,'歪头听声']]){
 assert.equal(grid.children[row].children[1].textContent,name)
}
nav[3].onclick();box.onpointerenter(e);tick(time+1080)
assert.equal(pat.key,'3-44');box.onpointerleave()
// Use the middle of each ticket range so a new idle does not change the test target.
const dog=roster[3]
for(const [index,id] of dog.idle.entries()){
 const name=dog.labels[id],exit=dog.exits[id],ticket=.8*(index+.5)/dog.idle.length
 nav[0].onclick();draw=ticket;tick(time+29999,'抱公仔睡觉');tick(time+1,name)
 const enter=id<19?id+10:78+3*(id-19)
 const loop=id<19?id+8:enter+1
 const leave=id<19?id+12:enter+2
 assert(el['#kitty'].key.startsWith(enter+'/0/3/'))
 tick(time+624,name)
 if(id===16){
  for(let i=1;i<=48;i++){
   tick(time+40,name);assert(el['#kitty'].key.startsWith((71+Math.floor(i%48/12))+'/'+i%12+'/3/'))
  }
 }else for(let i=1;i<=12;i++){
  tick(time+dog.times[id],name);assert(el['#kitty'].key.startsWith(loop+'/'+(i%12)+'/3/'))
 }
 stage.onpointermove(e);tick(time+1,exit)
 assert(el['#kitty'].key.startsWith(leave+'/0/3/'))
 tick(time+315,'待机')
}
for(let g=0;g<roster.length;g++){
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
nav[0].onclick();colors[3].onclick();
for(const deltaY of [-120,120]){
 stage.wheel({...e,deltaY});
 for(let i=0;i<48;i++){
   if(i===8)stage.wheel({...e,deltaY});
   tick(time+(i?16:0),'追尾巴');
   assert.equal(el['#kitty'].key,[67+Math.floor(i/12),i%12,3,deltaY>0].join('/'));
 }
 tick(time+16,'待机');
}
colors[1].onclick();nav[1].onclick();tick(time+1)
const prank=grid.children[22]
assert.equal(prank.children[1].textContent,'露馅了')
prank.onmouseenter();tick(time+1584);assert(prank.children[0].key.startsWith('88/11/'))
prank.onclick();tick(time+1980);assert(prank.children[0].key.startsWith('88/6/'))
tick(time+780);assert(prank.children[0].key.startsWith('89/0/'))
tick(time+780);assert(prank.children[0].key.startsWith('88/11/'))
console.log('PASS: kneading, scratcher, manual Qiuqiu prank, 4 skins x right-angle, reversal, diagonal and stop, rest timing, interruption, tab selection, 16 frame rows + box, belly, bowl, hind paw grooming, plush tug, sleep & head tilt, timeouts, text paw hover, double tap, text selection hide, simulated pointer motion, clicks, drag and wheel')
