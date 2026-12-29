// node ../engine/events.js scene.html build/data.json build/events.json — события сцены для звука (window.EVENTS_RUN)
const { chromium } = require('playwright'), fs = require('fs'), path = require('path');
(async () => { const [pg, df, o] = process.argv.slice(2), br = await chromium.launch(), p = await br.newPage(); p.on('pageerror', e => console.error('PAGEERR', e.message));
  await p.goto('file://' + path.resolve(pg)); await p.waitForFunction(() => window.READY === true, null, { timeout: 60000 }); await p.evaluate(d => window.setData(d), JSON.parse(fs.readFileSync(df)));
  const r = await p.evaluate(() => window.EVENTS_RUN()); fs.writeFileSync(o, JSON.stringify(r)); console.log(r.events.length, 'событий,', (r.cuts || r.sets || []).length, 'склеек/декораций'); await br.close(); })();
