// node render.js <work_dir with bg/ fg/> <out_dir> [frame,frame,...]
const {chromium}=require('playwright'),fs=require('fs');
(async()=>{const [dir,out,list]=process.argv.slice(2);fs.mkdirSync(out,{recursive:true});
const n=fs.readdirSync(dir+'/fg').length,q=list?list.split(',').map(Number):[...Array(n).keys()];
const b=await chromium.launch({args:['--allow-file-access-from-files']});
await Promise.all([0,1,2].map(async()=>{const g=await b.newPage({viewport:{width:1080,height:1920}});
await g.goto('file://'+__dirname+'/intro.html');await g.evaluate(()=>document.fonts.load('900 100px M'));
while(q.length){const i=q.shift();await g.evaluate(([i,d])=>seek(i,d),[i,'file://'+dir]);
await g.screenshot({path:`${out}/${String(i).padStart(4,'0')}.jpg`,type:'jpeg',quality:96})}}));await b.close()})()
