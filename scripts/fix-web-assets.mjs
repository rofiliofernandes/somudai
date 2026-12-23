// Runs after `expo export --platform web`.
//
// Expo puts fonts and images that come from packages under
// dist/assets/node_modules/... Cloudflare Pages' uploader skips every folder
// named node_modules, so on the live site those files 404: text falls back to
// a default font and icons disappear. This moves them to dist/assets/vendor/
// and rewrites every reference in the built files.
import { existsSync, readdirSync, readFileSync, renameSync, statSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';

const DIST = process.argv[2] ?? 'dist';
const FROM = join(DIST, 'assets', 'node_modules');
const TO = join(DIST, 'assets', 'vendor');

if (!existsSync(FROM)) {
  console.log('fix-web-assets: nothing to move');
  process.exit(0);
}
if (existsSync(TO)) throw new Error(`${TO} already exists`);
renameSync(FROM, TO);

const TEXT = /\.(js|html|css|json|map)$/;
let files = 0;
let refs = 0;
const walk = (dir) => {
  for (const name of readdirSync(dir)) {
    const path = join(dir, name);
    if (statSync(path).isDirectory()) walk(path);
    else if (TEXT.test(name)) {
      const before = readFileSync(path, 'utf8');
      const count = before.split('/assets/node_modules/').length - 1;
      if (count > 0) {
        writeFileSync(path, before.replaceAll('/assets/node_modules/', '/assets/vendor/'));
        files += 1;
        refs += count;
      }
    }
  }
};
walk(DIST);

// Fail the build if anything still points at the old folder.
const leftover = [];
const check = (dir) => {
  for (const name of readdirSync(dir)) {
    const path = join(dir, name);
    if (statSync(path).isDirectory()) check(path);
    else if (TEXT.test(name) && readFileSync(path, 'utf8').includes('/assets/node_modules/')) leftover.push(path);
  }
};
check(DIST);
if (leftover.length) throw new Error(`Still referencing assets/node_modules: ${leftover.join(', ')}`);
console.log(`fix-web-assets: moved package assets to assets/vendor (${refs} references in ${files} files)`);
