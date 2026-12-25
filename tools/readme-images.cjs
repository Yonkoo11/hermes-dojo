// Builds the README pictures from real captures of docs/index.html.
//   npm i --no-save playwright-core && node tools/readme-images.cjs
// Output: assets/readme/*.png, each a rounded card on the page's own ground colour.
const { chromium } = require('playwright-core');
const path = require('path');
const fs = require('fs');

const ROOT = path.resolve(__dirname, '..');
const OUT = path.join(ROOT, 'assets', 'readme');
const SHOTS = [
  { name: 'hero', selector: '.hero' },
  { name: 'loop', selector: 'section.section >> nth=0' },
  { name: 'results', selector: '#results' },
];

async function frame(browser, png, file) {
  const page = await browser.newPage({ deviceScaleFactor: 1 });
  const src = `data:image/png;base64,${png.toString('base64')}`;
  await page.setContent(
    `<body style="margin:0;background:transparent"><div id="card" style="display:inline-block;
      margin:24px;padding:28px;border-radius:20px;background:#09090e;
      box-shadow:0 12px 32px rgba(0,0,0,.28)"><img src="${src}" style="display:block;width:1120px"></div></body>`
  );
  await page.locator('img').evaluate((img) => img.decode());
  const box = await page.locator('#card').boundingBox();
  await page.setViewportSize({ width: Math.ceil(box.width + 48), height: Math.ceil(box.height + 48) });
  await page.screenshot({
    path: file, omitBackground: true,
    clip: { x: box.x - 24, y: box.y - 24, width: box.width + 48, height: box.height + 48 },
  });
  await page.close();
}

(async () => {
  fs.mkdirSync(OUT, { recursive: true });
  const browser = await chromium.launch({ channel: 'chrome' });
  const page = await browser.newPage({ viewport: { width: 1280, height: 1300 }, deviceScaleFactor: 2 });
  await page.goto('file://' + path.join(ROOT, 'docs', 'index.html'));
  await page.addStyleTag({ content: '.reveal{opacity:1!important;transform:none!important}*{animation:none!important;transition:none!important}' });
  await page.evaluate(() => {
    document.querySelectorAll('[data-width]').forEach((el) => { el.style.width = el.dataset.width + '%'; });
    return document.fonts.ready;
  });
  await page.waitForTimeout(1500);
  const cut = await page.evaluate(() => {
    const hero = document.querySelector('.hero').getBoundingClientRect();
    const term = document.querySelector('.hero .term').getBoundingClientRect();
    return term.bottom > hero.bottom;
  });
  if (cut) throw new Error('hero capture would cut through the terminal; raise the viewport height');
  for (const shot of SHOTS) {
    const png = await page.locator(shot.selector).first().screenshot();
    await frame(browser, png, path.join(OUT, shot.name + '.png'));
    console.log('built', shot.name);
  }
  await browser.close();
})();
