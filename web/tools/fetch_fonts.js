/* Downloads the web fonts once and writes fonts/fonts.css (self-hosted, so the site works offline).
 *   node tools/fetch_fonts.js
 * Needs tools/raw/fonts.css (the stylesheet returned by Google Fonts for the families used). */
'use strict';
const fs = require('fs');
const path = require('path');
const { spawnSync } = require('child_process');

const dir = path.join(__dirname, '..', 'fonts');
fs.mkdirSync(dir, { recursive: true });
const css = fs.readFileSync(path.join(__dirname, 'raw', 'fonts.css'), 'utf8');
let out = '/* Overpass, Overpass Mono, Source Serif 4: SIL Open Font License. Self-hosted copies from Google Fonts. */\n';
let ok = 0, failed = 0;
for (const block of css.split('/* ').slice(1)) {
  const subset = block.slice(0, block.indexOf(' */'));
  if (!['latin', 'latin-ext', 'cyrillic', 'cyrillic-ext'].includes(subset)) continue;
  const fam = /font-family: '([^']+)'/.exec(block)[1], style = /font-style: (\w+)/.exec(block)[1];
  const weight = /font-weight: ([\d ]+)/.exec(block)[1].trim(), url = /url\((https:[^)]+)\)/.exec(block)[1];
  const name = `${fam.replace(/ /g, '')}-${style}-${weight.replace(' ', '_')}-${subset}.woff2`, file = path.join(dir, name);
  if (!fs.existsSync(file) || fs.statSync(file).size < 1000) {
    spawnSync('curl', ['-s', '--retry', '5', '--retry-delay', '3', '--connect-timeout', '20', '--max-time', '180', '-o', file, url]);
  }
  if (fs.existsSync(file) && fs.statSync(file).size > 1000) {
    ok++;
    const body = block.slice(block.indexOf('*/') + 2).replace(/url\(https:[^)]+\)/, `url('${name}')`).replace(/\s+/g, ' ').trim();
    out += body + '\n';
  } else { failed++; console.log('failed:', name); }
}
fs.writeFileSync(path.join(dir, 'fonts.css'), out);
console.log('fonts ok:', ok, 'failed:', failed);
