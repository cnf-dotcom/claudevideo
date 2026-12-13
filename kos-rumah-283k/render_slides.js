// Renders the entrance animation of each slide (first 1.6s @30fps) to PNG frames.
const { chromium } = require('playwright');
const path = require('path');
const out = process.argv[2];
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  await p.goto('file://' + path.resolve(__dirname, 'slides.html'));
  await p.evaluate(() => document.fonts.ready);
  const FPS = 30, N = 48;
  for (let s = 0; s < 6; s++) {
    await p.evaluate(n => show(n), s);
    for (let f = 0; f < N; f++) {
      await p.evaluate(ms => seek(ms), (f * 1000) / FPS);
      await p.screenshot({ path: `${out}/s${s}_${String(f).padStart(3, '0')}.png` });
    }
  }
  await b.close();
})();
