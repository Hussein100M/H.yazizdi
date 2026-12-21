const { chromium } = require('playwright');
const [w, n] = process.argv.slice(2).map(Number); const FPS = 30;
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1920, height: 1080 } });
  await p.goto('file:///tmp/claude-0/s/841840593183/scratchpad/vid/web/index.html'); await p.evaluate(() => document.fonts.ready);
  await p.waitForTimeout(300);
  const DUR = await p.evaluate(() => window.DUR); const N = Math.ceil(DUR * FPS);
  for (let i = w; i < N; i += n) {
    await p.evaluate(t => render(t), i / FPS);
    await p.screenshot({ path: `/tmp/claude-0/s/841840593183/scratchpad/vid/frames/f${String(i).padStart(5, '0')}.jpg`, type: 'jpeg', quality: 93 });
  }
  await b.close(); console.log('worker', w, 'done', N);
})();
