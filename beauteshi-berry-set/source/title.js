const {chromium}=require('playwright');const fs=require('fs');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});
const f=fs.readFileSync('/home/user/claudevideo/kos-rumah-283k/fonts/Poppins-700.ttf').toString('base64');
await p.setContent(`<style>@font-face{font-family:P;src:url(data:font/ttf;base64,${f})}body{margin:0;background:transparent}
div{position:absolute;top:285px;width:1080px;text-align:center;font:700 74px/1.15 P;letter-spacing:-1px;color:#B0182F;text-shadow:0 0 26px rgba(255,240,244,.85),0 2px 3px rgba(255,255,255,.55);white-space:nowrap}
span{font-family:'Noto Color Emoji';font-size:70px;letter-spacing:0;margin-right:16px;text-shadow:none}</style><div><span>🍓</span>Beauté Shi Berry Set</div>`);
await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(300);
console.log(await p.evaluate(()=>{const r=document.createRange();r.selectNodeContents(document.querySelector('div'));const q=r.getBoundingClientRect();return [q.left,q.right,q.top,q.bottom]}));
await p.screenshot({path:'title.png',omitBackground:true});await b.close()})();
