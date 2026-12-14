// Renders the overlay cards. Usage: node render_cards.js <out_dir> [preview]
// Without "preview": transparent PNGs for compositing. With "preview": over Eugene's photo.
const { chromium } = require('playwright'); const path = require('path');
(async () => {
  const out = process.argv[2] || '.', preview = process.argv[3] === 'preview';
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  for (const card of ['logo', 'title', 'steps', 'cta', 'end']) {
    await p.goto('file://' + path.resolve(__dirname, 'cards.html') + `?card=${card}${preview ? '&bg=1' : ''}`);
    await p.evaluate(() => document.fonts.ready);
    await p.screenshot({ path: path.join(out, `card_${card}.png`), omitBackground: !preview });
  }
  await b.close();
})();
