// node composite.js CLIPDIR FRAMES3D OUTDIR [from-to | f1,f2]  -> 1080x1920 JPEG frames
const {chromium}=require('playwright'),fs=require('fs'),path=require('path');
(async()=>{const [,,clip,fr,out,range]=process.argv;const c=JSON.parse(fs.readFileSync(clip+'/timing.json'));fs.mkdirSync(out,{recursive:true});
const N=Math.round(c.camera.dur*30);let L=[];
if(!range)L=[...Array(N).keys()];else if(range.includes('-')){const[a,b]=range.split('-').map(Number);for(let i=a;i<=b;i++)L.push(i)}else L=range.split(',').map(Number);
const b=await chromium.launch({args:['--allow-file-access-from-files']});const p=await b.newPage({viewport:{width:1080,height:1920}});
await p.goto('file://'+path.resolve(__dirname,'overlay.html'));await p.evaluate(c=>init(c),c);
for(const f of L){const n=String(f).padStart(4,'0')+'.png';const src=path.resolve(fr,n);if(!fs.existsSync(src))throw Error('missing '+src);
await p.evaluate(([t,s])=>seek(t,s),[f/30,'file://'+src]);await p.screenshot({path:`${out}/${String(f).padStart(4,'0')}.jpg`,type:'jpeg',quality:96})}
await b.close()})().catch(e=>{console.error(e);process.exit(1)});
