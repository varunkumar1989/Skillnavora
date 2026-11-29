const { chromium } = require('playwright');
const path = require('path');
(async () => {
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const shots = [
    ['site_lockup_light.png', '?mode=lockup&shadow=0&angle=-0.22&mk=0.36&fz=270&gap=0.04', 3000, 800],
    ['site_lockup_dark.png', '?mode=lockup&shadow=0&angle=-0.22&theme=dark&mk=0.36&fz=270&gap=0.04', 3000, 800],
    ['site_mark.png', '?mode=mark&shadow=0&angle=-0.18', 1024, 1024],
  ];
  for (const [n, q, W, H] of shots) {
    const p = await b.newPage({ viewport: { width: W, height: H } });
    await p.goto('http://localhost:8820/logo3d.html' + q, { waitUntil: 'load' }); await p.evaluate(() => window.ready); await p.waitForTimeout(300);
    await p.evaluate(() => window.seek(1));
    await p.screenshot({ path: path.join(__dirname, 'out', n), omitBackground: true });
    await p.close();
  }
  await b.close(); console.log('done');
})();
