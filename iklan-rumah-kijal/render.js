// Render ad.html to frames.
//   node render.js frames <outdir> <fps> <scale> [workers]   -> f_00000.jpg ... (32 s)
//   node render.js stills <outdir> t1,t2,...                 -> still_<t>.png at full size
const { chromium } = require('playwright');
const path = require('path');
const [mode, out, a3, a4, a5] = process.argv.slice(2);
const TOTAL = 32;
async function page(b, scale) {
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: scale });
  await p.goto('file://' + path.resolve(__dirname, process.env.HTML || 'ad.html'));
  await p.evaluate(() => Promise.all([...document.fonts].map(f => f.load().catch(() => {}))));
  await p.evaluate(() => document.fonts.ready);
  // make sure every background photo is decoded before the first shot
  await p.evaluate(async () => {
    const urls = new Set();
    document.querySelectorAll('[style*="background-image"]').forEach(e => { const m = e.style.backgroundImage.match(/url\("?(.*?)"?\)/); if (m) urls.add(m[1]); });
    await Promise.all([...urls].map(u => new Promise(r => { const i = new Image(); i.onload = i.onerror = r; i.src = u; })));
    await Promise.all([...document.images].map(i => i.decode().catch(() => {})));
  });
  return p;
}
(async () => {
  const b = await chromium.launch();
  if (mode === 'stills') {
    const p = await page(b, 1);
    for (const t of a3.split(',').map(Number)) {
      await p.evaluate(t => render(t), t);
      await p.waitForTimeout(30);
      await p.screenshot({ path: `${out}/still_${t.toFixed(2)}.png` });
    }
  } else {
    const fps = +a3, scale = +a4, W = +(a5 || 4), n = Math.round(TOTAL * fps);
    await Promise.all([...Array(W)].map(async (_, w) => {
      const p = await page(b, scale);
      for (let f = w; f < n; f += W) {
        await p.evaluate(t => render(t), f / fps);
        await p.screenshot({ path: `${out}/f_${String(f).padStart(5, '0')}.jpg`, type: 'jpeg', quality: 93 });
      }
    }));
  }
  await b.close();
})();
