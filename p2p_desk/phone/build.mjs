// npm run phone: збирає docs/ — сайт, який працює на телефоні без сервера.
import { execFileSync } from "node:child_process";
import { createHash } from "node:crypto";
import { cpSync, mkdirSync, mkdtempSync, readdirSync, readFileSync, rmSync, statSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { dirname, join, relative } from "node:path";
import { fileURLToPath } from "node:url";

const phone = dirname(fileURLToPath(import.meta.url)), desk = dirname(phone), web = join(desk, "web"), docs = join(desk, "..", "docs");
const walk = (d) => readdirSync(d, { withFileTypes: true }).flatMap((x) => (x.isDirectory() ? walk(join(d, x.name)) : [join(d, x.name)])).sort();

// код програми: лише .py, з однаковою датою, щоб той самий код давав той самий файл
const tmp = mkdtempSync(join(tmpdir(), "desk-"));
execFileSync("python3", ["-I", "-c", `
import sys, zipfile, pathlib
desk, phone, out = map(pathlib.Path, sys.argv[1:])
with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
    for root, top in ((desk, desk.parent), (phone / "shims", phone), (phone / "boot.py", phone)):
        for f in sorted(root.rglob("*.py")) if root.is_dir() else [root]:
            if f.name != "__main__.py":
                z.writestr(zipfile.ZipInfo(f.relative_to(top).as_posix()), f.read_bytes(), zipfile.ZIP_DEFLATED)
`, join(desk, "desk"), phone, join(tmp, "desk.zip")]);
const py = JSON.parse(readFileSync(join(web, "node_modules", "pyodide", "package.json"))).version;      // версія в адресі: після оновлення старі файли не підхопляться
const worker = readFileSync(join(phone, "worker.js"), "utf8").replaceAll("%PY%", py);
const rel = createHash("sha256").update(readFileSync(join(tmp, "desk.zip"))).update(worker).digest("hex").slice(0, 12);

execFileSync("npx", ["vite", "build", "--mode", "phone"], { cwd: web, stdio: "inherit", env: { ...process.env, VITE_REL: rel } });
mkdirSync(join(docs, "app", rel), { recursive: true });
mkdirSync(join(docs, "py", py), { recursive: true });
cpSync(join(tmp, "desk.zip"), join(docs, "app", rel, "desk.zip"));
writeFileSync(join(docs, "app", rel, "worker.js"), worker);
rmSync(tmp, { recursive: true });
for (const f of ["pyodide.mjs", "pyodide.asm.mjs", "pyodide.asm.wasm", "python_stdlib.zip", "pyodide-lock.json"]) cpSync(join(web, "node_modules", "pyodide", f), join(docs, "py", py, f));
writeFileSync(join(docs, "py", "LICENSE.txt"), `Pyodide ${py}, MPL-2.0, без змін: https://github.com/pyodide/pyodide\nМістить CPython, ліцензія PSF: https://docs.python.org/3/license.html\n`);
cpSync(join(phone, "static"), docs, { recursive: true });
writeFileSync(join(docs, ".nojekyll"), "");

const files = walk(docs).map((f) => relative(docs, f).replaceAll("\\", "/")).filter((f) => !/^(\.nojekyll|index\.html|sw\.js)$/.test(f) && !/vietnamese|math|symbols/.test(f));
const all = createHash("sha256"); for (const f of [...files, "index.html"]) all.update(f).update(readFileSync(join(docs, f)));
writeFileSync(join(docs, "sw.js"), readFileSync(join(phone, "sw.js"), "utf8").replace("%V%", "p2p-" + all.digest("hex").slice(0, 12)).replace("%FILES%", JSON.stringify(["./", ...files])));
console.log("docs/", (walk(docs).reduce((a, f) => a + statSync(f).size, 0) / 1e6).toFixed(1), "МБ, версія", rel);
