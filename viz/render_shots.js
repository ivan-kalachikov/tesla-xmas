// node render_shots.js <папка с three.min.js, GLTFLoader.js, model.glb> <выход> [view:style:color:size ...]
const { chromium } = require('playwright'), path = require('path');
const [ASSETS, OUT, ...jobs] = process.argv.slice(2);
(async () => {
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
  const p = await b.newPage({ viewport: { width: 1600, height: 1000 } });
  p.on('pageerror', e => console.log('ERR', e.stack || e.message));
  await p.route('http://local/**', r => {
    const f = r.request().url().slice(13).split('?')[0];
    r.fulfill({ path: f === 'render.html' ? path.join(__dirname, f) : path.join(ASSETS, f) });
  });
  for (const j of jobs) {
    const [view, style = 'cyber', color = 'white', size = '26', mount = 'glass', letters = ''] = j.split(':');
    await p.goto(`http://local/render.html?view=${view}&style=${style}&color=${color}&size=${size}&mount=${mount}&letters=${letters}${process.env.EXTRA || ''}`);
    await p.waitForFunction(() => document.title !== 'render', null, { timeout: 300000 });
    const t = await p.title(); if (t !== 'done') { console.log(j, t); continue; }
    await p.locator('canvas').screenshot({ path: path.join(OUT, `${view}_${style}_${color}_${size}${mount === 'mirror' ? '_mirror' : ''}${letters ? '_' + letters : ''}.png`) });
    console.log('ok', j);
  }
  await b.close();
})();
