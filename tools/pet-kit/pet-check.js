// Mimo portable folder v1. Shared by the local file picker and the Node CLI.
// Treat every input as data. Never load code or construct paths from the manifest.
'use strict';
const MimoPack = (() => {
  const base = 'idle walk run sit loading down sleep wake left right both tumble spin stretch voice roll'.split(' ');
  const cursors = 'Arrow.ani Help.cur AppStarting.ani Wait.ani Crosshair.cur IBeam.cur NWPen.cur No.cur SizeNS.cur SizeWE.cur SizeNWSE.cur SizeNESW.cur SizeAll.cur UpArrow.cur Hand.ani Pin.cur Person.cur'.split(' ');
  const key = s => typeof s === 'string' && /^[A-Za-z0-9_-]{1,100}$/.test(s);
  const device = /^(con|prn|aux|nul|com\d|lpt\d)$/i;
  const int = (n, a, b) => Number.isInteger(n) && n >= a && n <= b;
  const text = (s, max) => typeof s === 'string' && s.length <= max && !/[\u0000-\u001f\u007f-\u009f]/.test(s);
  function metadata(p, bad, warn) {
    if (!p || typeof p !== 'object' || Array.isArray(p)) { bad('根节点应是 JSON 对象'); return; }
    const flags = ['rest','plush','orange','chase','tug'];
    const fields = [...flags,'id','theme','name','order','format','paper','floor','clearance','tug_grip_y','labels','times','covers','manual','actions'];
    for (const f of Object.keys(p)) if (!fields.includes(f)) bad('未知字段 '+f+'，请检查拼写或移除');
    if (p.format !== 1) bad('format 必须为整数 1');
    for (const f of ['id','theme']) if (!key(p[f]) || device.test(p[f])) bad(f+' 应为 1–100 位英文字母、数字、下划线或短横线，避开系统设备名');
    if (/^(wand|plush|ragdoll-2)$/i.test(p.theme)) bad('theme 与系统预留方案重名');
    if (!text(p.name,12) || !p.name.trim()) bad('name 不能为空，不超过 12 个 UTF-16 单元');
    else if (p.name.length > 6) warn('name 较长，建议缩短至 6 字以内以适应图鉴');
    if (!int(p.order,-2147483648,2147483647)) bad('order 应为 32 位有符号整数');
    for (const f of ['paper','floor']) if (!int(p[f],0,0xffffff)) bad(f+' 应为 0–16777215 的 RGB 整数');
    if (!int(p.clearance,1,250)) bad('clearance 应为 1–250 的整数');
    for (const f of flags) if (typeof p[f] !== 'boolean') bad(f+' 必须为 true 或 false');
    if ('tug_grip_y' in p && (!p.tug || !int(p.tug_grip_y,1,127))) bad('tug_grip_y 应为 1–127 的整数，且需要 tug');
    if (p.plush && !p.rest) bad('plush 需要 rest 为 true');
    if ((p.tug || p.chase) && !p.plush) bad('tug 或 chase 需要 plush 为 true');
    if (!Array.isArray(p.actions) || p.actions.length > 8) { bad('actions 应为数组，最多 8 项'); return; }
    const seen = new Set();
    p.actions.forEach((v,i) => {
      if (!key(v) || device.test(v)) bad('actions['+i+'] 只填合法的文件名主体，不含目录和扩展名');
      else if (seen.has(v.toLowerCase())) bad('actions['+i+'] 与另一动作重名，大小写也不能冲突');
      else seen.add(v.toLowerCase());
    });
    const n = 19+p.actions.length;
    for (const f of ['labels','times','covers']) {
      if (!Array.isArray(p[f]) || p[f].length !== n) { bad(f+' 需要 '+n+' 项，含 19 个固定位置'); continue; }
      p[f].forEach((v,i) => {
        const at = f+'['+i+']';
        if (f === 'times' && !int(v,1,10000)) bad(at+' 应为 1–10000 毫秒');
        if (f === 'covers' && !int(v,0,10000)) bad(at+' 应为 0–10000 毫秒');
        if (f === 'labels') {
          if (!text(v,48)) bad(at+' 应为不超过 48 个 UTF-16 单元的文字');
          else if ((i===16 || i===17) && !p.rest) {
            if (v !== '') bad(at+' 未启用 rest 时请填空字符串并保留位置');
          } else if (!v.trim()) bad(at+' 缺少动作名称');
        }
      });
    }
    if (!Array.isArray(p.manual) || p.manual.some(i=>!int(i,19,n-1)) || new Set(p.manual).size!==p.manual.length)
      bad('manual 只填不重复的附加动作编号，从 19 开始，没有就填 []');
  }

  function expected(p) {
    const rows = Object.fromEntries(base.map(k=>[k,1]));
    Object.assign(rows,{walking:4,running:4,mirrored:2,pounce:5,paw:20,strides:12});
    if (p.rest===true) rows.rest=6;
    if (p.plush===true) Object.assign(rows,{turn:4,tug:4});
    if (p.tug===true) rows.slide=3;
    const files = new Map([['pet.json',null],['icons/tray.png',0],['icons/tray.ico',null],['cursors/ears.bin',null]]);
    for (const name of cursors) files.set('cursors/'+name,null);
    for (const [k,n] of Object.entries(rows)) files.set('sprites/'+k+'.png',n);
    if (Array.isArray(p.actions)) for (const id of p.actions.slice(0,8)) if (key(id)) files.set('actions/'+id+'.png',3);
    return files;
  }

  const tag = (b,i) => String.fromCharCode(...b.subarray(i,i+4));
  function ensure(ok,why) { if (!ok) throw new Error(why); }
  function icon(v,cur) {
    const n=v.getUint16(4,true);
    ensure(v.getUint16(0,true)===0 && v.getUint16(2,true)===(cur?2:1) && n>0 && 6+16*n<=v.byteLength,'图标或指针目录损坏');
    for(let i=6;i<6+n*16;i+=16) {
      const w=v.getUint8(i)||256, h=v.getUint8(i+1)||256;
      const len=v.getUint32(i+8,true), off=v.getUint32(i+12,true);
      ensure(len>=16 && off>=6+n*16 && off+len<=v.byteLength,'图像数据缺失或截断');
      if(cur) ensure(v.getUint16(i+4,true)<w && v.getUint16(i+6,true)<h,'点击热点超出画布');
      const magic=v.getUint32(off);
      ensure(magic===0x89504e47 || [12,40,52,56,108,124].includes(v.getUint32(off,true)),'缺少 PNG 或 DIB 图像头');
    }
  }
  function ani(b,v) {
    ensure(tag(b,0)==='RIFF' && tag(b,8)==='ACON' && v.getUint32(4,true)+8===b.length,'ANI 文件头或长度有误');
    let frames=0, count=0;
    function chunks(start,end,inside) {
      for (let i=start;i<end;) {
        const type=tag(b,i), len=v.getUint32(i+4,true), pos=i+8;
        ensure(pos+len+(len%2)<=end,'ANI 数据块越界');
        if (!inside && type==='anih' && len>=36) count=v.getUint32(pos+4,true);
        if (!inside && type==='LIST' && tag(b,pos)==='fram') chunks(pos+4,pos+len,true);
        if (inside && type==='icon') {icon(new DataView(b.buffer,b.byteOffset+pos,len),true);frames++;}
        i=pos+len+(len%2);
      }
    }
    chunks(12,b.length,false);
    ensure(count>0 && count===frames,'ANI 声明的帧数和实际帧数不同');
  }
  const crcTable = Array.from({length:256},(_,c)=>{
    for(let j=0;j<8;j++) c=(c>>>1)^((c&1)?0xedb88320:0);
    return c;
  });
  async function png(b,v,rows) {
    ensure(tag(b,0)==='\x89PNG' && v.getUint32(4)===0x0d0a1a0a && tag(b,12)==='IHDR','必须为 PNG');
    const w=v.getUint32(16),h=v.getUint32(20);
    ensure(w===(rows?1536:40) && h===(rows?128*rows:40),'应为 '+(rows?'1536 × '+128*rows:'40 × 40')+'，实际 '+w+' × '+h);
    const parts=[];
    let end=false;
    for(let i=8;i<b.length;) {
      const len=v.getUint32(i),type=tag(b,i+4),last=i+8+len;
      ensure(last+4<=b.length,'PNG 数据截断');
      let crc=-1;
      for(let k=i+4;k<last;k++)crc=crcTable[(crc^b[k])&255]^(crc>>>8);
      ensure(((crc^-1)>>>0)===v.getUint32(last),'PNG 数据损坏，请重新导出');
      ensure(type!=='acTL','请把动画排在静态 PNG 网格中，不能使用 APNG');
      if (type==='IDAT') parts.push(b.subarray(i+8,last));
      if (type==='IEND') {end=last+4===b.length && len===0;break;}
      i=last+4;
    }
    ensure(end && parts.length,'PNG 文件不完整或末尾夹有数据');
    if (typeof document==='undefined') {
      require('node:zlib').inflateSync(Buffer.concat(parts),{maxOutputLength:w*h*9+65536});
    } else {
      const image=await createImageBitmap(new Blob([b],{type:'image/png'}));
      image.close();
    }
  }
  async function check(files, folderName) {
    const errors=[], warnings=[];
    if (folderName && (folderName.startsWith('.') || /[\\/:*?"<>|]|[ .]$/.test(folderName) || device.test(folderName.split('.')[0])))
      errors.push('请更换宠物文件夹名，避免隐藏目录或系统保留名');
    async function read(k,limit) {
      const f=files.get(k);
      ensure(f,'缺少文件，请核对路径和大小写');
      ensure(f.size>0 && f.size<=limit,'文件为空或超过 '+limit+' 字节');
      return new Uint8Array(await f.arrayBuffer());
    }
    let p;
    try {
      const data=await read('pet.json',32768);
      ensure(!(data[0]===239 && data[1]===187 && data[2]===191),'请保存为无 BOM 的 UTF-8');
      const source=new TextDecoder('utf-8',{fatal:true}).decode(data);
      p=JSON.parse(source);
      // A v1 manifest is flat. Match complete quoted tokens so escaped quotes in labels are safe.
      const keys=new Set();
      for (const match of source.matchAll(/("(?:\\.|[^"\\])*")(\s*:)?/g)) if(match[2]){
        const field=JSON.parse(match[1]);
        ensure(!keys.has(field),'重复字段 '+field);
        keys.add(field);
      }
      metadata(p,s=>errors.push('pet.json · '+s),s=>warnings.push('pet.json · '+s));
    } catch(e) {
      errors.push('pet.json · '+e.message);
      if (!files.has('pet.json')) errors.push('请选择单只宠物文件夹，打开后应直接看到 pet.json');
      return {errors,warnings};
    }
    if (!p || typeof p!=='object' || Array.isArray(p)) return {errors,warnings};
    const required=expected(p);
    for (const [k,rows] of required) {
      if(k==='pet.json') continue;
      try {
        const b=await read(k,rows!==null?8388608:k.endsWith('.ico')?1048576:2097152);
        const v=new DataView(b.buffer,b.byteOffset,b.byteLength);
        if(rows!==null) await png(b,v,rows);
        else if(k.endsWith('.bin')) ensure(b.length===384 && b.every(x=>x<128),'应为 384 字节，每个坐标为 0–127');
        else if(k.endsWith('.ico')) icon(v,false);
        else {
          ensure(b.length>=64,'文件不足 64 字节');
          if(k.endsWith('.ani')) ani(b,v);else icon(v,true);
        }
      }catch(e){errors.push(k+' · '+e.message);}
    }
    for(const k of files.keys()) if(!required.has(k) && !/(^|\/)(\.DS_Store|Thumbs\.db|desktop\.ini)$/i.test(k))
      errors.push(k+' · 不属于本包，请移到发布文件夹外');
    return {errors,warnings, count:required.size, name:typeof p.name==='string'?p.name:''};
  }
  return {check,expected};
})();
if(typeof module!=='undefined') module.exports=MimoPack;
