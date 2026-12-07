const { chromium } = require('playwright');
const [,, html, out] = process.argv;
(async () => {
  const b = await chromium.launch();
  const p = await (await b.newContext({ viewport: { width: 1080, height: 1350 }, deviceScaleFactor: 2 })).newPage();
  await p.goto('file://' + html); await p.waitForTimeout(1500);
  const over = await p.evaluate(() => { const r = []; const foot = document.querySelector('.foot').getBoundingClientRect(); const cols = document.querySelector('.cols').getBoundingClientRect(); r.push('cols bottom ' + Math.round(cols.bottom) + ' foot top ' + Math.round(foot.top)); r.push('fonts ' + [...document.fonts].filter(f => f.status === 'loaded').length); return r.join(' | ') });
  console.log(over);
  await p.screenshot({ path: out }); await b.close();
})();
