// F0=кадр F1=кадр node render9.js PAGE.html OUT.mp4 WORDS.json DUR [FPS] — кусок видео (кадры через ffmpeg, без PNG на диске)
// STILLS=0.5,2,4 node render.js PAGE.html OUTDIR WORDS.json DUR — отдельные кадры (jpg) для проверки
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const fs = require('fs'), path = require('path');
const [, , pagePath, out, wordsFile, durS, fpsS] = process.argv;
(async () => {
  const dur = +durS || 5, fps = +fpsS || 30, N = Math.round(dur * fps);
  const words = wordsFile && fs.existsSync(wordsFile) ? JSON.parse(fs.readFileSync(wordsFile, 'utf8')) : { words: [] };
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  p.on('pageerror', e => console.error('PAGEERR', e.message));
  p.on('console', m => { if (m.type() === 'error') console.error('[page]', m.text()); });
  await p.goto('file://' + path.resolve(pagePath));
  await p.waitForFunction(() => window.READY === true, null, { timeout: +(process.env.RT || 180000) });
  await p.evaluate(([w, d]) => window.setWords(w, d), [words.words, dur]);
  if (process.env.DATA) await p.evaluate(d => window.setData(d), JSON.parse(fs.readFileSync(process.env.DATA, 'utf8')));
  const grab = t => p.evaluate(t => { window.renderFrame(t); return document.getElementById('out').toDataURL('image/jpeg', 0.96); }, t)
    .then(d => Buffer.from(d.slice(d.indexOf(',') + 1), 'base64'));
  if (process.env.STILLS) {
    fs.mkdirSync(out, { recursive: true });
    for (const t of process.env.STILLS.split(',').map(Number)) fs.writeFileSync(path.join(out, `t${t.toFixed(2)}.jpg`), await grab(t));
  } else {
    const ff = spawn('ffmpeg', ['-y', '-v', 'error', '-f', 'image2pipe', '-framerate', String(fps), '-c:v', 'mjpeg', '-i', '-',
      '-c:v', 'libx264', '-preset', 'medium', '-crf', String(process.env.CRF || 14), '-pix_fmt', 'yuv420p', '-r', String(fps), out], { stdio: ['pipe', 'inherit', 'inherit'] });
    const t0 = Date.now();
    const F0 = +(process.env.F0 || 0), F1 = Math.min(N, +(process.env.F1 || N));
    for (let i = F0; i < F1; i++) {
      const buf = await grab(i / fps);
      if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
      if (i % 30 === 0) console.log(`frame ${i}/${N} ${((Date.now() - t0) / 1000).toFixed(0)}s`);
    }
    ff.stdin.end(); await new Promise(r => ff.on('close', r));
  }
  await b.close();
})();
