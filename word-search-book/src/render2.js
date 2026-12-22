const {chromium}=require('playwright'),fs=require('fs'),http=require('http'),path=require('path');
const [,,mode,...a]=process.argv,dir=__dirname;
const srv=http.createServer((q,s)=>{const f=path.join(dir,decodeURIComponent(q.url.split('?')[0]));fs.readFile(f,(e,d)=>{if(e){s.writeHead(404);return s.end()}s.writeHead(200,{'content-type':f.endsWith('.js')?'text/javascript':f.endsWith('.html')?'text/html':'application/octet-stream'});s.end(d)})}).listen(0,async()=>{
 const P=srv.address().port,b=await chromium.launch({args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
 const list=mode=='test'?a.map((t,i)=>[+t,`t${i}.jpg`]):[...Array(360)].map((_,i)=>[i/30,`f${String(i).padStart(4,'0')}.jpg`]);
 const out=dir+(mode=='test'?'/test2/':'/frames2/');fs.mkdirSync(out,{recursive:true});let n=0;
 await Promise.all([...Array(mode=='test'?1:4)].map(async()=>{const p=await b.newPage({viewport:{width:1080,height:1920}});p.on('console',m=>console.log(m.text()));p.on('pageerror',e=>console.log('ERR',e.message));
  await p.goto(`http://localhost:${P}/scene2.html`);await p.waitForFunction('window.ready',null,{timeout:120000});
  while(n<list.length){const [t,f]=list[n++];const d=await p.evaluate(t=>{frame(t);return grab()},t);fs.writeFileSync(out+f,Buffer.from(d.split(',')[1],'base64'))}}));
 await b.close();srv.close()});
