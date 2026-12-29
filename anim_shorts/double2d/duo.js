// Новые герои: Макс (взял 100 000 $ сразу) и Лёня (выбрал 50 центов). Риг — CH2 (engine/chars2.js), внешность своя.
(() => {
  const { ell, stroke, fill, dk, lt, solid, glasses } = CH2.G, INK = CH2.INK;
  CH2.C.max = { R: 94, headY: -612, neckY: -518, hipY: -286, tw: 186, bw: 150, sh: [86, -486], L1: 108, L2: 102, aw: 40, legX: 36, L3: 142, L4: 142, lw: 44, hr: 26, egg: 1.06, shoeK: 1.25,
    skin: '#f2bd90', hair: '#33254f', top: '#fff6e2', top2: '#f6b524', bottom: '#2d2a55', shoe: '#f6b524', iris: '#6a3f22', brow: '#2a1d42', sleeve: 'long', cuff: '#f6b524',
    hairF(x, p, R, t, o, fx, hs) {
      const sw = Math.sin(t * 2.6) * .02 * R + (o.hair || 0) * R * .2, mess = o.mess || 0;
      // виски
      for (const sd of [-1, 1]) solid(() => { x.beginPath(); x.moveTo(sd * .99 * R + hs * .3, .02 * R); x.quadraticCurveTo(sd * 1.1 * R + hs * .3, -.5 * R, sd * .7 * R + hs, -.82 * R); x.lineTo(sd * .62 * R + hs, -.5 * R); x.quadraticCurveTo(sd * .84 * R + hs * .5, -.35 * R, sd * .88 * R + hs * .3, .04 * R); x.closePath(); }, '#241a3c', false, 0, .055 * R);
      // кок, зачёсанный вбок
      const q = () => { x.beginPath(); x.moveTo(-.86 * R + hs, -.34 * R); x.bezierCurveTo(-1.14 * R + hs, -.95 * R, -.75 * R + hs, -1.42 * R, -.1 * R + hs + sw, -1.46 * R);
        x.bezierCurveTo(.55 * R + hs + sw, -1.62 * R, 1.2 * R + hs + sw, -1.36 * R, 1.12 * R + hs + sw, -.92 * R); x.bezierCurveTo(1.1 * R + hs, -.7 * R, .98 * R + hs, -.6 * R, .9 * R + hs, -.34 * R);
        x.quadraticCurveTo(.6 * R + hs, -.66 * R, .1 * R + hs, -.62 * R); x.quadraticCurveTo(-.45 * R + hs, -.58 * R, -.86 * R + hs, -.34 * R); x.closePath(); };
      if (mess > 0) for (const [a, b, c] of [[-.4, -1.35, -.5], [.15, -1.5, .1], [.75, -1.36, .6]]) { x.beginPath(); x.moveTo(a * R + hs - 9, b * R + 14); x.quadraticCurveTo((a + c * .2) * R + hs, (b - .3 * mess) * R, (a + c * .5) * R + hs, (b - .34 * mess) * R); x.quadraticCurveTo((a + c * .3) * R + hs, (b - .1) * R, a * R + hs + 12, b * R + 16); x.closePath(); fill(p.hair); stroke(5); }
      solid(q, p.hair, true, [-8, -12]);
      x.save(); q(); x.clip(); x.lineCap = 'round'; x.strokeStyle = 'rgba(160,130,255,.5)'; x.lineWidth = .06 * R;
      for (const k of [0, 1, 2]) { x.beginPath(); x.moveTo((-.6 + k * .12) * R + hs, (-.62 - k * .2) * R); x.quadraticCurveTo((-.1 + k * .1) * R + hs + sw, (-1.02 - k * .17) * R, (.85 - k * .1) * R + hs + sw, (-1.0 - k * .16) * R); x.stroke(); } x.restore();
    },
    torsoF(x, p, path, g) {
      const { tY, bY, tw, bw, zx, t } = g;
      solid(path, '#2b2350'); // чёрная футболка
      // цепь
      x.beginPath(); x.moveTo(zx - 34, tY + 2); x.quadraticCurveTo(zx, tY + 104, zx + 34, tY + 2); stroke(15, INK); stroke(8, '#ffd23f'); x.setLineDash([5, 9]); stroke(8, '#ffeb9c'); x.setLineDash([]);
      ell(zx, tY + 60, 15, 15); fill('#ffd23f'); stroke(5); x.fillStyle = '#b87400'; x.font = "900 20px Rubik"; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillText('$', zx, tY + 61);
      for (const sd of [-1, 1]) { // полы бомбера
        const pan = () => { x.beginPath(); x.moveTo(sd * 36 + zx, tY - 6); x.quadraticCurveTo(sd * (tw + 14), tY - 4, sd * (tw + 10), tY + 46); x.lineTo(sd * (bw + 14), bY - 8); x.quadraticCurveTo(sd * bw * .6, bY + 10, sd * 26 + zx, bY - 2); x.lineTo(sd * 30 + zx, tY + 110); x.closePath(); };
        solid(pan, p.top, true, [-sd * 7 - 4, -10]);
        x.save(); pan(); x.clip(); x.fillStyle = p.top2; x.fillRect(-bw - 40, bY - 30, bw * 2 + 80, 44); x.strokeStyle = INK; x.lineWidth = 6; x.beginPath(); x.moveTo(-bw - 40, bY - 30); x.lineTo(bw + 40, bY - 30); x.stroke();
        x.beginPath(); x.moveTo(sd * 40 + zx, tY - 6); x.lineTo(sd * 38 + zx, bY); x.lineWidth = 10; x.strokeStyle = p.top2; x.stroke(); x.restore(); pan(); stroke();
      }
      x.beginPath(); x.moveTo(zx - 46, tY + 8); x.quadraticCurveTo(zx, tY - 22, zx + 46, tY + 8); stroke(26, INK); stroke(14, p.top2); // воротник
    },
    extraF(x, p, R, t, o, fx, turn) {
      const y = o.shades === 'eyes' ? .02 * R : -.72 * R, k = o.shades === 'eyes' ? 1 : .92; if (o.shades === 'none') return;
      x.save(); x.translate(fx * (o.shades === 'eyes' ? 1 : .6), y);
      for (const sd of [-1, 1]) { const ln = () => { x.beginPath(); x.roundRect(sd * .37 * R * k - .29 * R, -.19 * R, .58 * R, .38 * R, [.08 * R, .08 * R, .19 * R, .19 * R]); }; ln(); fill('#1b1236'); x.save(); ln(); x.clip(); x.strokeStyle = 'rgba(255,190,70,.85)'; x.lineWidth = .08 * R; x.beginPath(); x.moveTo(sd * .37 * R * k - .2 * R, .25 * R); x.lineTo(sd * .37 * R * k + .08 * R, -.25 * R); x.stroke(); x.restore(); ln(); stroke(.055 * R); }
      x.beginPath(); x.moveTo(-.1 * R, -.1 * R); x.lineTo(.1 * R, -.1 * R); stroke(.09 * R); x.restore();
    } };
  CH2.C.lenya = { R: 98, headY: -548, neckY: -452, hipY: -250, tw: 166, bw: 178, sh: [78, -424], L1: 98, L2: 94, aw: 42, legX: 36, L3: 124, L4: 125, lw: 44, hr: 25, shoeK: 1.18,
    skin: '#ffd6b5', hair: '#b8692f', top: '#22b8a6', top2: '#8ff0df', bottom: '#4b62b8', shoe: '#ff7a59', iris: '#2f7d5b', brow: '#7d431b', freckles: true, sleeve: 'long', cuff: '#8ff0df',
    hairF(x, p, R, t, o, fx, hs) {
      const b = Math.sin(t * 2.2) * .012 * R, L = [[-.86, -.36, .27], [-.98, -.05, .2], [-.72, -.72, .32], [-.36, -.95, .34], [.06, -1.04, .35], [.46, -.94, .33], [.78, -.68, .31], [.93, -.3, .25], [1.0, -.02, .18]];
      const F = [[-.55, -.55, .25], [-.2, -.66, .27], [.2, -.62, .26], [.56, -.54, .24]];
      const blob = (a, add) => { for (const [px, py, r] of a) { ell(px * R + hs * (py < -.5 ? 1 : .5), py * R + b, r * R + add, r * R + add); x.fill(); } };
      x.fillStyle = INK; blob(L, .055 * R); x.fillStyle = dk(p.hair, .22); blob(L, 0); x.fillStyle = p.hair; blob(L.map(([a, c, r]) => [a - .05, c - .06, r * .9]), 0);
      x.fillStyle = INK; blob(F, .035 * R); x.fillStyle = p.hair; blob(F, 0); x.fillStyle = p.hair; blob([[0, -.85, .35], [-.4, -.75, .3], [.4, -.75, .3]], 0);
      x.lineCap = 'round'; for (const [px, py, r] of [...L.slice(2, 7), ...F]) { x.beginPath(); x.arc(px * R + hs, py * R + b, r * R * .55, 3.5, 5.2); x.lineWidth = .045 * R; x.strokeStyle = lt(p.hair, .35); x.stroke(); }
    },
    torsoF(x, p, path, g) {
      const { tY, bY, tw, bw, zx, t } = g;
      solid(path, p.top); x.save(); path(); x.clip();
      x.fillStyle = p.top2; x.fillRect(-bw - 20, tY + 92, bw * 2 + 40, 24); x.fillStyle = '#ffffff'; x.fillRect(-bw - 20, tY + 120, bw * 2 + 40, 10);
      x.fillStyle = dk(p.top, .3); x.fillRect(-bw - 10, bY - 24, bw * 2 + 20, 30);
      x.beginPath(); x.moveTo(-54 + zx, bY - 84); x.lineTo(54 + zx, bY - 84); x.lineTo(74 + zx, bY - 34); x.lineTo(-74 + zx, bY - 34); x.closePath(); fill(dk(p.top, .16)); stroke(5); x.restore(); path(); stroke();
      ell(zx * .6, tY + 6, tw * .74, 32); fill(dk(p.top, .34)); stroke(6);
      for (const sd of [-1, 1]) { const w = Math.sin(t * 2.4 + sd) * 3; x.beginPath(); x.moveTo(zx + sd * 17, tY + 26); x.lineTo(zx + sd * 21 + w, tY + 84); stroke(6, '#ffffff'); }
    },
    extraF(x, p, R, t, o, fx, turn) {
      for (const sd of [-1, 1]) { ell(fx + sd * .36 * R * (1 - Math.abs(turn) * .2), .03 * R, .3 * R, .3 * R); x.fillStyle = 'rgba(200,245,255,.16)'; x.fill(); stroke(.1 * R, INK); stroke(.05 * R, '#ffb84d'); }
      x.beginPath(); x.moveTo(fx - .07 * R, .0); x.quadraticCurveTo(fx, -.06 * R, fx + .07 * R, .0); stroke(.09 * R); stroke(.045 * R, '#ffb84d');
    } };
})();
