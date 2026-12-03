// node render3d.js <outdir> <scene> <L0> <L1> <fps> [tOffset]  -> RGBA PNG frames of the 3D layer (1080x850)
const { chromium } = require('playwright');
const http = require('http'), fs = require('fs'), path = require('path');
const root = __dirname;
const mime = { '.html': 'text/html', '.js': 'text/javascript', '.mjs': 'text/javascript' };
const srv = http.createServer((q, r) => {
  const f = path.join(root, decodeURIComponent(q.url.split('?')[0]));
  fs.readFile(f, (e, d) => { if (e) { r.writeHead(404); r.end(); } else { r.writeHead(200, { 'content-type': mime[path.extname(f)] || 'application/octet-stream' }); r.end(d); } });
});
(async () => {
  const [out, scene, L0, L1, fps, t0, page] = process.argv.slice(2);
  fs.mkdirSync(out, { recursive: true });
  await new Promise(res => srv.listen(0, res));
  const port = srv.address().port;
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const p = await b.newPage({ viewport: { width: 1080, height: 850 } });
  p.on('console', m => console.log('[page]', m.text()));
  p.on('pageerror', e => { console.log('[pageerror]', e.message); process.exit(1); });
  await p.goto(`http://localhost:${port}/${page || 'scene.html'}`);
  await p.waitForFunction('window.ready === true', null, { timeout: 120000 });
  const n = Math.round((parseFloat(L1) - parseFloat(L0)) * parseFloat(fps));
  for (let i = 0; i < n; i++) {
    const L = parseFloat(L0) + i / parseFloat(fps), t = L + parseFloat(t0 || 0);
    const url = await p.evaluate(([s, L, t]) => window.draw(s, L, t), [scene, L, t]);
    fs.writeFileSync(path.join(out, String(i).padStart(4, '0') + '.png'), Buffer.from(url.split(',')[1], 'base64'));
  }
  await b.close(); srv.close();
  console.log('frames', n);
})();
