// Renders the About me campsite once and saves the still the card shows while the live 3D scene loads:
//   assets/scene/campsite-still.webp
// Run with the site served on http://localhost:8000 (py -m http.server 8000), after changing js/scene.js:
//   node tools/background/make_scene_still.mjs
import { chromium } from 'playwright';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..', '..');
const OUT = path.join(ROOT, 'assets', 'scene', 'campsite-still.webp');
const URL = process.argv[2] || 'http://localhost:8000/#about';

let browser;
try { browser = await chromium.launch({ channel: 'chrome', args: ['--use-angle=default', '--enable-gpu'] }); } catch { browser = await chromium.launch(); }
const page = await browser.newPage({ viewport: { width: 1440, height: 900 }, deviceScaleFactor: 1 });
await page.goto(URL, { waitUntil: 'load' });
await page.locator('#stage').scrollIntoViewIfNeeded();
await page.waitForFunction(() => document.querySelector('#stage canvas') && !document.getElementById('load'), null, { timeout: 90000 });
await page.evaluate(() => { const h = document.getElementById('hint'); if (h) h.style.visibility = 'hidden'; });
await page.waitForTimeout(2500);   // let the first frames settle (fire, smoke)
const png = await page.locator('#stage canvas').screenshot({ type: 'png' });
const webp = await page.evaluate(async b64 => {
  const img = new Image(); img.src = 'data:image/png;base64,' + b64; await img.decode();
  const c = document.createElement('canvas'); c.width = img.width; c.height = img.height; c.getContext('2d').drawImage(img, 0, 0);
  const blob = await new Promise(r => c.toBlob(r, 'image/webp', .72)); const u = new Uint8Array(await blob.arrayBuffer());
  let s = ''; for (let i = 0; i < u.length; i += 0x8000) s += String.fromCharCode(...u.subarray(i, i + 0x8000)); return btoa(s);
}, png.toString('base64'));
await browser.close();
fs.writeFileSync(OUT, Buffer.from(webp, 'base64'));
console.log(`campsite-still.webp ${(fs.statSync(OUT).size / 1024).toFixed(1)} KB`);
