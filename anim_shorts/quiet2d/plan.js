// node plan.js → build/plan.json (якоря сцены для звука)
const { chromium } = require('playwright'), fs = require('fs'), path = require('path');
(async () => { const b = await chromium.launch(), p = await b.newPage(); await p.goto('file://' + path.resolve(__dirname, 'scene.html')); await p.waitForTimeout(500);
  const d = JSON.parse(fs.readFileSync(path.resolve(__dirname, 'build/data.json'))); const r = await p.evaluate(d => { if (window.setData) window.setData(d); return window.PLAN(); }, d); fs.writeFileSync(path.resolve(__dirname, 'build/plan.json'), JSON.stringify(r)); console.log(JSON.stringify(r)); await b.close(); })();
