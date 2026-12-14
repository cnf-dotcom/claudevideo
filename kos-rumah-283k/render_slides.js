// Renders the entrance animation of each slide (first 1.6s @30fps) to PNG frames.
const { chromium } = require('playwright');
const path = require('path');
const out = process.argv[2];
const theme = process.argv[3] || '';  // '', 'a' or 'b'
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  await p.goto('file://' + path.resolve(__dirname, 'slides.html') + (theme ? '#' + theme : ''));
  await p.evaluate(() => document.fonts.load('900 40px Poppins').then(() => document.fonts.load('900 40px Montserrat')));
  await p.evaluate(() => document.fonts.ready);
  await p.waitForFunction(() => [...document.images].every(i => i.complete));
  const FPS = 30, N = 48;
  for (let s = 0; s < 7; s++) {
    await p.evaluate(n => show(n), s);
    for (let f = 0; f < N; f++) {
      await p.evaluate(ms => seek(ms), (f * 1000) / FPS);
      await p.screenshot({ path: `${out}/s${s}_${String(f).padStart(3, '0')}.png` });
    }
  }
  await b.close();
})();
