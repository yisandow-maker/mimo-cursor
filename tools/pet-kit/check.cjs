// Read-only validation for exported folders, including links browsers cannot identify.
'use strict';
const fs=require('node:fs');
const path=require('node:path');
const {check}=require('./pet-check.js');

function folder(root) {
  const files=new Map();
  function visit(key) {
    const file=path.join(root,key), info=fs.lstatSync(file);
    if (info.isSymbolicLink()) throw Error('不能包含符号链接或目录联接 '+file);
    if (info.isDirectory()) {
      for (const name of fs.readdirSync(file)) visit(key?key+'/'+name:name);
    } else if (info.isFile()) {
      files.set(key,{size:info.size, arrayBuffer:()=>fs.promises.readFile(file)});
    } else throw Error('需要普通文件 '+file);
  }
  visit('');
  return files;
}
async function main(args) {
  if(!args.length) throw Error('用法  node tools/pet-kit/check.cjs <单只宠物目录> ...');
  for (const root of args) {
    const result=await check(folder(root),path.basename(path.resolve(root)));
    console.log(root,result.errors.length?'不通过':'通过',result.count||0,'个要求文件');
    for(const msg of result.warnings) console.warn('建议',msg);
    for(const msg of result.errors) console.error('错误',msg);
    if(result.errors.length)process.exitCode=1;
  }
}
if(require.main===module)main(process.argv.slice(2)).catch(e=>{console.error(e.message);process.exitCode=1;});
module.exports=folder;
