// node overlay.js <v|h> <out_dir> [frames,comma]
const {chromium}=require('playwright'),path=require('path'),fs=require('fs');
(async()=>{const [,,f,out,fr]=process.argv;fs.mkdirSync(out,{recursive:true});
const b=await chromium.launch({args:['--allow-file-access-from-files']});
const [w,h]=f=='v'?[1080,1920]:[1920,1080];const p=await b.newPage({viewport:{width:w,height:h}});
await p.goto('file://'+path.resolve(__dirname,'overlay.html')+'#'+f);await p.evaluate(()=>document.fonts.ready);
const F=fr?fr.split(',').map(Number):[...Array(600)].map((_,i)=>i+1);
for(const n of F){await p.evaluate(t=>draw(t),(n-1)/30);await p.screenshot({path:`${out}/${String(n).padStart(4,'0')}.png`,omitBackground:true})}
await b.close()})();
