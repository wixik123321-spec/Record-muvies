// node board_times.js DATA.json → JSON со временем переворотов табло (для щелчков в mix_plane.py)
const fs = require('fs'), D = JSON.parse(fs.readFileSync(process.argv[2])), src = fs.readFileSync(__dirname + '/scene.html', 'utf8');
const S = id => D.items[id].s, Ee = id => D.items[id].e;
const cut = (a, b) => src.slice(src.indexOf(a), src.indexOf(b));
const code = cut('let TM = null;', 'function parts(t)') + cut('const PS = ()', "const ABC =") + 'PS().map(p => +p[0].toFixed(3))';
console.log(JSON.stringify(eval(code)));
