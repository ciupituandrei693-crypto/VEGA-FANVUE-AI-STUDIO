// usage: node shots.js stills t1 t2 ...   |   node shots.js all
const { chromium } = require('playwright');
const path = require('path');
const fs = require('fs');
(async () => {
  const mode = process.argv[2];
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: 1 });
  await page.goto('file://' + path.join(__dirname, 'video.html'));
  await page.evaluate(() => window.ready);
  const FPS = 30, N = 600;
  if (mode === 'stills') {
    fs.mkdirSync(path.join(__dirname, 'stills'), { recursive: true });
    for (const t of process.argv.slice(3).map(Number)) {
      await page.evaluate(t => window.setTime(t), t);
      await page.screenshot({ path: path.join(__dirname, 'stills', `t${t.toFixed(2)}.jpg`), type: 'jpeg', quality: 80 });
    }
  } else {
    fs.mkdirSync(path.join(__dirname, 'frames'), { recursive: true });
    for (let i = 0; i < N; i++) {
      await page.evaluate(t => window.setTime(t), i / FPS);
      await page.screenshot({ path: path.join(__dirname, 'frames', `f${String(i).padStart(4, '0')}.jpg`), type: 'jpeg', quality: 95 });
    }
  }
  await browser.close();
})();
