// node render16.js scene.html data.json OUT.mp4 [START END]   — кадры START..END-1 (24 к/с) в mp4 (кусками для параллели)
// STILLS=1.5,30 node render16.js scene.html data.json OUTDIR   — отдельные кадры; EVENTS=out.json — выгрузить события для звука
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const fs = require('fs'), path = require('path');
const [, , pagePath, dataFile, out, s0, s1] = process.argv;
(async () => {
  const data = JSON.parse(fs.readFileSync(dataFile, 'utf8')), fps = data.fps || 24, N = Math.round(data.dur * fps);
  const a = +s0 || 0, b = Math.min(N, +s1 || N);
  const br = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const p = await br.newPage({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: 1 });
  p.on('pageerror', e => console.error('PAGEERR', e.message));
  p.on('console', m => { if (m.type() === 'error' || m.text().startsWith('DBG')) console.error('[page]', m.text()); });
  await p.goto('file://' + path.resolve(pagePath));
  await p.waitForFunction(() => window.READY === true, null, { timeout: 300000 });
  await p.evaluate(d => window.setData(d), data);
  if (process.env.EVENTS) { fs.writeFileSync(process.env.EVENTS, JSON.stringify(await p.evaluate(() => window.EVENTS_RUN ? window.EVENTS_RUN() : window.EVENTS))); }
  const grab = t => p.evaluate(t => { window.renderFrame(t); return document.getElementById('out').toDataURL('image/jpeg', 0.95); }, t)
    .then(d => Buffer.from(d.slice(d.indexOf(',') + 1), 'base64'));
  if (process.env.STILLS) {
    fs.mkdirSync(out, { recursive: true });
    for (const t of process.env.STILLS.split(',').map(Number)) { const t0 = Date.now(); fs.writeFileSync(path.join(out, `t${t.toFixed(2)}.jpg`), await grab(t)); console.log('still', t, Date.now() - t0, 'ms'); }
  } else if (!process.env.EVENTS_ONLY) {
    const ff = spawn('ffmpeg', ['-y', '-v', 'error', '-f', 'image2pipe', '-framerate', String(fps), '-c:v', 'mjpeg', '-i', '-',
      '-c:v', 'libx264', '-preset', 'medium', '-crf', String(process.env.CRF || 16), '-pix_fmt', 'yuv420p', '-r', String(fps), out], { stdio: ['pipe', 'inherit', 'inherit'] });
    const t0 = Date.now();
    for (let i = a; i < b; i++) {
      const buf = await grab(i / fps);
      if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
      if ((i - a) % 120 === 0) console.log(`frame ${i}/${b} ${((Date.now() - t0) / 1000).toFixed(0)}s`);
    }
    ff.stdin.end(); await new Promise(r => ff.on('close', r));
    console.log('DONE', out, ((Date.now() - t0) / 1000).toFixed(0) + 's');
  }
  await br.close();
})();
