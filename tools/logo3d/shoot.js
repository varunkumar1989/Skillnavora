// node shoot.js stills | frames <w> <h> <outdir>
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const BASE = 'http://localhost:8820/logo3d.html';
(async () => {
  const [mode, w, h, out] = [process.argv[2], +process.argv[3] || 1920, +process.argv[4] || 1080, process.argv[5] || path.join(__dirname, 'out')];
  fs.mkdirSync(out, { recursive: true });
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const errs = [];
  async function open(q, W, H) {
    const p = await b.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: 1 });
    p.on('pageerror', e => errs.push(e.message)); p.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
    await p.goto(BASE + q, { waitUntil: 'load' }); await p.evaluate(() => window.ready); await p.waitForTimeout(400);
    return p;
  }
  if (mode === 'stills') {
    const shots = [
      ['mark-3d-transparent.png', '?mode=mark', 1200, 1200, true],
      ['lockup-3d-transparent.png', '?mode=lockup', 2400, 800, true],
      ['lockup-3d-light.png', '?mode=lockup&bg=1', 2400, 800, false],
      ['lockup-3d-dark.png', '?mode=lockup&bg=1&theme=dark', 2400, 800, false],
    ];
    for (const [name, q, W, H, transparent] of shots) {
      const p = await open(q, W, H);
      await p.evaluate(() => window.seek(1));
      await p.screenshot({ path: path.join(out, name), omitBackground: transparent });
      await p.close();
    }
    for (const t of [0.6, 1.4, 2.6, 3.6, 5.6, 7.2]) {
      const p = await open('?mode=intro&bg=1', w, h);
      await p.evaluate(t => window.seek(t), t);
      await p.screenshot({ path: path.join(out, `intro_t${t}.png`) }); await p.close();
    }
  } else {
    const p = await open('?mode=intro&bg=1' + (process.argv[6] === 'dark' ? '&theme=dark' : ''), w, h);
    const FPS = 30, dur = await p.evaluate(() => window.DURATION);
    for (let i = 0; i < Math.round(dur * FPS); i++) {
      await p.evaluate(t => window.seek(t), i / FPS);
      await p.screenshot({ path: path.join(out, `f_${String(i).padStart(4, '0')}.png`) });
    }
    console.log('frames', Math.round(dur * FPS));
  }
  console.log(errs.length ? 'ERRORS: ' + errs.slice(0, 3).join(' | ') : 'no errors');
  await b.close();
})();
