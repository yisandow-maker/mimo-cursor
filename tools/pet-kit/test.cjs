// Mutation checks against exported data, without executing the contents of a pet folder.
'use strict';
const assert=require('node:assert/strict');
const {check}=require('./pet-check.js');
const folder=require('./check.cjs');
function data(bytes) {return {size:bytes.length,arrayBuffer:()=>bytes};}
async function test(path) {
  const files=folder(path);
  const spec=JSON.parse(await files.get('pet.json').arrayBuffer());
  let count=0;
  async function reject(mutate,expected){
    const changed=new Map(files);
    const meta=structuredClone(spec);
    mutate(changed,meta);
    changed.set('pet.json',data(Buffer.from(JSON.stringify(meta))));
    const {errors}=await check(changed);
    assert.ok(errors.some(e=>e.includes(expected)),expected+' not reported: '+errors);
    count++;
  }
  assert.deepEqual((await check(files)).errors,[]);
  await reject((f,m)=>m.format=2,'format');
  await reject((f,m)=>{m.tug=false;m.tug_grip_y=16;},'tug_grip_y');
  await reject((f,m)=>{m.tug=true;m.tug_grip_y=128;},'tug_grip_y');
  await reject((f,m)=>m.clearance=0,'clearance');
  await reject((f,m)=>m.actions=['../outside'],'actions[0]');
  await reject((f,m)=>m.actions=['A','a'],'重名');
  await reject((f,m)=>m.actions=Array(9).fill('jump'),'最多 8');
  await reject((f,m)=>m.manual=[18],'manual');
  await reject((f,m)=>m.times.pop(),'times');
  await reject((f,m)=>m.covers[1]=-1,'covers[1]');
  await reject((f,m)=>m.labels[0]='','labels[0]');
  await reject((f,m)=>{m.tug=true;m.plush=false;},'plush');
  await reject((f,m)=>{m.plush=true;m.rest=false;},'rest');
  await reject((f,m)=>{m.plush=m.rest=true;m.chase=false;f.delete('sprites/turn.png');},'turn.png');
  await reject((f,m)=>{m.tug=m.plush=m.rest=true;f.delete('sprites/slide.png');},'slide.png');
  await reject(f=>f.delete('sprites/pounce.png'),'sprites/pounce.png');
  await reject(f=>f.set('sprites/paw.png',f.get('sprites/walk.png')),'1536 × 2560');
  await reject(f=>f.set('icons/tray.ico',data(Buffer.alloc(512))),'tray.ico');
  await reject(f=>f.set('cursors/ears.bin',data(Buffer.alloc(384,128))),'ears.bin');
  await reject(f=>f.set('cursors/Arrow.ani',data(Buffer.alloc(128))),'Arrow.ani');
  await reject(f=>f.set('cursors/Help.cur',data(Buffer.alloc(128))),'Help.cur');
  await reject(f=>f.set('pet.py',data(Buffer.from('raise Exception()'))),'pet.py');
  const broken=Buffer.from(await files.get('sprites/idle.png').arrayBuffer());
  broken[broken.length-30]^=1;
  await reject(f=>f.set('sprites/idle.png',data(broken)),'PNG 数据损坏');
  assert.ok((await check(files,'.hidden')).errors.length); count++;
  const dup=new Map(files);
  dup.set('pet.json',data(Buffer.from('{"format":1,'+JSON.stringify(spec).slice(1))));
  assert.ok((await check(dup)).errors.some(e=>e.includes('重复字段')));count++;
  console.log('PASS: '+count+' invalid folder checks');
}
test(process.argv[2]).catch(e=>{console.error(e);process.exitCode=1;});
