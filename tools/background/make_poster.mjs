// Renders assets/farm.svg to the still images the page shows before the live SVG arrives:
//   assets/farm-poster.webp   2000x1250, under 150 KB (the first thing the page paints)
//   a ~40 px blurred copy, inlined as a data URI in css/styles.css (shows on the very first paint)
// Run after generate.py:  node tools/background/make_poster.mjs   (from the project folder or this folder)
// Needs: npm install (in tools/background) for Playwright; uses the installed Chrome, else Playwright's Chromium.
import { chromium } from 'playwright';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..', '..');
const SVG = path.join(ROOT, 'assets', 'farm.svg');
const OUT = path.join(ROOT, 'assets', 'farm-poster.webp');
const CSS = path.join(ROOT, 'css', 'styles.css');
const W = 2000, H = 1250, MAX_BYTES = 150 * 1024, TINY_W = 40;

// The page styles the SVG's animated parts (puffs start hidden, walkers placed, etc.), so render it with those rules.
const css = fs.readFileSync(CSS, 'utf8');
const farmRules = css.split('\n').filter(l => l.startsWith('#farm') && !l.startsWith('#farm{')).join('\n');
const html = `<!doctype html><html><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Smokum&family=Besley:ital,wght@0,400..900;1,400..700&display=swap" rel="stylesheet">
<style>html,body{margin:0;background:transparent;overflow:hidden}#farm{display:block;width:100vw;height:100vh}${farmRules}</style>
</head><body>${fs.readFileSync(SVG, 'utf8')}</body></html>`;

let browser;
try { browser = await chromium.launch({ channel: 'chrome' }); } catch { browser = await chromium.launch(); }
const page = await browser.newPage({ viewport: { width: W / 2, height: H / 2 }, deviceScaleFactor: 2 });
await page.setContent(html, { waitUntil: 'load' });
await page.evaluate(() => document.fonts.ready);
// Freeze everything at time 0: the moment the live SVG starts from when it is inserted.
await page.evaluate(() => {
  const svg = document.getElementById('farm'); svg.pauseAnimations(); svg.setCurrentTime(0);
  document.getAnimations().forEach(a => { a.pause(); a.currentTime = 0; });
});
await page.waitForTimeout(300);
const png = await page.screenshot({ omitBackground: true, type: 'png' });   // transparent where the sky is, like the SVG

// Encode in the browser (canvas supports WebP with alpha): the largest quality that fits the budget, and the tiny blur.
const { poster, tiny } = await page.evaluate(async ({ b64, W, H, MAX, TW }) => {
  const img = new Image(); img.src = 'data:image/png;base64,' + b64; await img.decode();
  const c = document.createElement('canvas'); c.width = W; c.height = H; c.getContext('2d').drawImage(img, 0, 0, W, H);
  const enc = (cv, q) => new Promise(r => cv.toBlob(b => r(b), 'image/webp', q));
  let blob, q = .86;
  for (; q >= .3; q -= .04) { blob = await enc(c, q); if (blob.size <= MAX) break; }
  const toB64 = async b => { const u = new Uint8Array(await b.arrayBuffer()); let s = ''; for (let i = 0; i < u.length; i += 0x8000) s += String.fromCharCode(...u.subarray(i, i + 0x8000)); return btoa(s); };
  const th = Math.round(TW * H / W), t = document.createElement('canvas'); t.width = TW; t.height = th;
  const g = t.getContext('2d'); g.imageSmoothingQuality = 'high'; g.filter = 'blur(.6px)'; g.drawImage(img, 0, 0, TW, th);
  return { poster: { b64: await toB64(blob), q: +q.toFixed(2) }, tiny: t.toDataURL('image/webp', .6) };
}, { b64: png.toString('base64'), W, H, MAX: MAX_BYTES, TW: TINY_W });
await browser.close();

const bytes = Buffer.from(poster.b64, 'base64');
if (bytes.length > MAX_BYTES) throw new Error(`poster is ${bytes.length} bytes even at the lowest quality`);
fs.writeFileSync(OUT, bytes);

// Inline the blurred copy as the poster box's background (between the markers in styles.css).
const START = '/* farm-poster-blur:start */', END = '/* farm-poster-blur:end */';
const rule = `${START}#farm-poster{background-image:url("${tiny}")}${END}`;
const next = css.includes(START) ? css.replace(new RegExp(START.replace(/[*/]/g, '\\$&') + '[\\s\\S]*?' + END.replace(/[*/]/g, '\\$&')), rule) : css.trimEnd() + '\n' + rule + '\n';
fs.writeFileSync(CSS, next);
console.log(`farm-poster.webp ${(bytes.length / 1024).toFixed(1)} KB at quality ${poster.q}; blurred copy ${tiny.length} chars inlined in css/styles.css`);
