// node render_shots.js <folder with three.min.js, GLTFLoader.js, model.glb> <out folder> [view ...]
// Views: hero hero2 front frontc side rear back34 backc nose wheel wsc basec. Writes <out>/<view>.png (1600 x 1000).
const { chromium } = require('playwright'), path = require('path');
const [ASSETS, OUT, ...views] = process.argv.slice(2);
const LOCAL = { 'render.html': path.join(__dirname, 'render.html'), 'letters.json': path.join(__dirname, 'letters.json'),
  'antler.glb': path.join(__dirname, '..', 'stlgen', 'assets', 'antler_gjuroo_right.glb') };
(async () => {
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
  const p = await b.newPage({ viewport: { width: 1600, height: 1000 } });
  p.on('pageerror', e => console.log('ERR', e.stack || e.message));
  await p.route('http://local/**', r => {
    const f = r.request().url().slice(13).split('?')[0];
    r.fulfill({ path: LOCAL[f] || path.join(ASSETS, f) });
  });
  for (const view of views) {
    await p.goto(`http://local/render.html?view=${view}`);
    await p.waitForFunction(() => document.title !== 'render', null, { timeout: 300000 });
    const t = await p.title(); if (t !== 'done') { console.log(view, t); continue; }
    await p.locator('canvas').screenshot({ path: path.join(OUT, `${view}.png`) });
    console.log('ok', view);
  }
  await b.close();
})();
