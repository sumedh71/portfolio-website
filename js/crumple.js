// 'Crumple the paper' / 'Read today's paper': crushes the visible sheets into one ball thrown onto the road, then unrolls them row by row.
{
const b = document.getElementById('roll'), body = document.body; let busy = false;
const calmM = matchMedia('(prefers-reduced-motion: reduce)');
// where the road is on screen: a spot on Main St a little way out, and its vanishing point on the horizon
function roadPt(x, y){
  const svg = document.getElementById('farm');
  if (svg && svg.getScreenCTM()) { const p = svg.createSVGPoint(); p.x = x; p.y = y; const q = p.matrixTransform(svg.getScreenCTM()); return { x: q.x, y: q.y }; }
  // before the live SVG is in, the poster shows the same picture: viewBox 1600x1000 scaled to cover, anchored bottom centre
  const k = Math.max(innerWidth/1600, innerHeight/1000);
  return { x: (innerWidth - 1600*k)/2 + x*k, y: innerHeight - 1000*k + y*k };
}
function rowsOf(page){ const boxes = [...page.querySelectorAll('.rollbox')]; const key = x => Math.round(x.getBoundingClientRect().top + scrollY); const tops = [...new Set(boxes.map(key))].sort((p, q) => p - q); return tops.map(t => boxes.filter(x => key(x) === t)); }
const wait = ms => new Promise(r => setTimeout(r, ms));
// a crumpled newspaper ball, drawn once: an irregular lumpy outline broken into creased facets, lit from the upper left
let ballImg = null;
function paperBall(){
  if (ballImg) return ballImg;
  const S = 256, c = document.createElement('canvas'); c.width = c.height = S; const g = c.getContext('2d'); let q = 97; const r = () => (q = (q * 16807) % 2147483647) / 2147483647;
  const cx = S/2, cy = S/2 + 6, N = 26, out = [];
  for (let i = 0; i < N; i++){ const a = i/N*Math.PI*2, rad = S*(.34 + r()*.09) * (i % 2 ? 1 : .93); out.push([cx + Math.cos(a)*rad, cy + Math.sin(a)*rad*.9]); }
  g.save(); g.beginPath(); out.forEach(([x, y], i) => i ? g.lineTo(x, y) : g.moveTo(x, y)); g.closePath(); g.clip();
  const base = g.createRadialGradient(cx - 40, cy - 46, 10, cx, cy, S*.48); base.addColorStop(0, '#f6efdc'); base.addColorStop(.55, '#ddd1b3'); base.addColorStop(1, '#9e8f70'); g.fillStyle = base; g.fillRect(0, 0, S, S);
  // creased facets: each a small irregular plane tilted to the light
  const L = [-.55, -.65, .52];
  for (let k = 0; k < 150; k++){ const fx = cx + (r() - .5)*S*.82, fy = cy + (r() - .5)*S*.76, n = 3 + (r()*3|0), sz = 10 + r()*26, a0 = r()*6.28;
    const nx = r()*2 - 1, ny = r()*2 - 1, nz = .4 + r()*.6, l = Math.hypot(nx, ny, nz), lit = Math.max(0, (nx*L[0] + ny*L[1] + nz*L[2]) / l);
    const dist = Math.hypot(fx - cx, fy - cy) / (S*.42), sph = Math.max(0, 1 - dist*dist*.7), v = .35 + lit*.75*sph + (1 - (fx + fy)/(2*S))*.25;
    g.beginPath(); for (let i = 0; i < n; i++){ const a = a0 + i/n*6.28 + (r() - .5)*.6, rr = sz*(.6 + r()*.6); const x = fx + Math.cos(a)*rr, y = fy + Math.sin(a)*rr; i ? g.lineTo(x, y) : g.moveTo(x, y); } g.closePath();
    const cl = Math.min(255, 150 + v*110); g.fillStyle = `rgba(${cl|0},${(cl*.94)|0},${(cl*.8)|0},.55)`; g.fill();
    g.strokeStyle = v < .55 ? 'rgba(70,55,35,.45)' : 'rgba(255,252,240,.55)'; g.lineWidth = .8 + r()*.8; g.stroke(); }
  // sharp crease lines and a few dark folds tucked into the ball
  for (let k = 0; k < 40; k++){ const x = cx + (r() - .5)*S*.7, y = cy + (r() - .5)*S*.66, a = r()*6.28, l = 10 + r()*34; g.beginPath(); g.moveTo(x, y); g.lineTo(x + Math.cos(a)*l, y + Math.sin(a)*l); g.lineTo(x + Math.cos(a + .5)*l*.6, y + Math.sin(a + .5)*l*.6); g.strokeStyle = k % 3 ? 'rgba(90,72,45,.4)' : 'rgba(255,250,235,.7)'; g.lineWidth = 1 + r(); g.stroke(); }
  for (let k = 0; k < 9; k++){ const x = cx + (r() - .5)*S*.6, y = cy + (r() - .5)*S*.55; g.beginPath(); g.moveTo(x, y); g.quadraticCurveTo(x + (r() - .5)*30, y + (r() - .5)*30, x + (r() - .5)*40, y + (r() - .5)*40); g.strokeStyle = 'rgba(45,34,20,.55)'; g.lineWidth = 2 + r()*2; g.stroke(); }
  // bits of newsprint showing on some facets
  g.fillStyle = 'rgba(40,32,22,.28)';
  for (let k = 0; k < 14; k++){ const x = cx + (r() - .5)*S*.6, y = cy + (r() - .5)*S*.55, a = (r() - .5)*1.6; g.save(); g.translate(x, y); g.rotate(a); for (let ln = 0; ln < 4; ln++) g.fillRect(-12, ln*4, 10 + r()*16, 1.4); g.restore(); }
  // soft shading toward the underside
  const sh = g.createRadialGradient(cx - 30, cy - 40, S*.1, cx + 10, cy + 10, S*.46); sh.addColorStop(0, 'rgba(0,0,0,0)'); sh.addColorStop(.7, 'rgba(40,28,10,.08)'); sh.addColorStop(1, 'rgba(40,28,10,.5)'); g.fillStyle = sh; g.fillRect(0, 0, S, S);
  g.restore();
  g.beginPath(); out.forEach(([x, y], i) => i ? g.lineTo(x, y) : g.moveTo(x, y)); g.closePath(); g.strokeStyle = 'rgba(120,104,78,.6)'; g.lineWidth = 1.2; g.stroke();
  return (ballImg = c.toDataURL());
}
(window.requestIdleCallback || (f => setTimeout(f, 800)))(() => paperBall());
// a card's flat rectangle warped onto any four corner points (a projective transform), for CSS
function warp(w, h, p){
  const [[x0, y0], [x1, y1], [x2, y2], [x3, y3]] = p, dx1 = x1 - x2, dx2 = x3 - x2, dx3 = x0 - x1 + x2 - x3, dy1 = y1 - y2, dy2 = y3 - y2, dy3 = y0 - y1 + y2 - y3;
  let a, b, c, d, e, f, G = 0, H = 0;
  if (Math.abs(dx3) < 1e-9 && Math.abs(dy3) < 1e-9){ a = x1 - x0; b = x2 - x1; c = x0; d = y1 - y0; e = y2 - y1; f = y0; }
  else { const det = dx1*dy2 - dx2*dy1; G = (dx3*dy2 - dx2*dy3)/det; H = (dx1*dy3 - dx3*dy1)/det; a = x1 - x0 + G*x1; b = x3 - x0 + H*x3; c = x0; d = y1 - y0 + G*y1; e = y3 - y0 + H*y3; f = y0; }
  return `matrix3d(${a/w},${d/w},0,${G/w},${b/h},${e/h},0,${H/h},0,0,1,0,${c},${f},0,1)`;
}
const homOK = q => { const [[x0, y0], [x1, y1], [x2, y2], [x3, y3]] = q, dx1 = x1 - x2, dx2 = x3 - x2, dx3 = x0 - x1 + x2 - x3, dy1 = y1 - y2, dy2 = y3 - y2, dy3 = y0 - y1 + y2 - y3, det = dx1*dy2 - dx2*dy1; if (Math.abs(det) < 1e-6) return Math.abs(dx3) < 1e-9 && Math.abs(dy3) < 1e-9; const G = (dx3*dy2 - dx2*dy3)/det, H = (dx1*dy3 - dx3*dy1)/det; return Math.min(1, 1 + G, 1 + H, 1 + G + H) > .35 && Math.max(1, 1 + G, 1 + H, 1 + G + H) / Math.min(1, 1 + G, 1 + H, 1 + G + H) < 2.6; };
const convex = q => homOK(q) && convexRaw(q);
const convexRaw = q => { let sg = 0; for (let i = 0; i < 4; i++){ const [ax, ay] = q[i], [bx, by] = q[(i+1)%4], [cx, cy] = q[(i+2)%4], z = (bx - ax)*(cy - by) - (by - ay)*(cx - bx); if (Math.abs(z) < 1e-6) return false; if (!sg) sg = Math.sign(z); else if (Math.sign(z) !== sg) return false; } return true; };
// the cards are one sheet: one outer corner of each card is pulled into the middle, then the whole sheet crushes into a ball and is thrown onto the road
// Only the cards on screen are crumpled (cards scrolled out of view are simply put away), and only transform and
// opacity are animated, so the browser can composite every frame instead of repainting the paper texture: long pages
// (Experience, Projects) then crumple as smoothly as About me.
const onScreen = r => r.right > 0 && r.left < innerWidth && r.bottom > 0 && r.top < innerHeight;
const nextFrames = () => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)));
async function tossAll(all){
  const shown = all.filter(b => onScreen(b.querySelector('.sheetw').getBoundingClientRect()));
  all.forEach(b => { if (!shown.includes(b)) b.classList.add('gone'); });
  const boxes = shown.length ? shown : all;
  const ws = boxes.map(b => b.querySelector('.sheetw')), rs = ws.map(w => w.getBoundingClientRect());
  const vis = rs.filter(onScreen);
  const U = (vis.length ? vis : rs).reduce((a, r) => ({ l: Math.min(a.l, r.left), t: Math.min(a.t, Math.max(r.top, 0)), r: Math.max(a.r, r.right), b: Math.max(a.b, Math.min(r.bottom, innerHeight)) }), { l: 1e9, t: 1e9, r: -1e9, b: -1e9 });
  const C = [(U.l + U.r)/2, (U.t + U.b)/2];
  const cornersOf = r => [[r.left, r.top], [r.right, r.top], [r.right, r.bottom], [r.left, r.bottom]];
  const d2 = (a, b) => (a[0] - b[0])**2 + (a[1] - b[1])**2;
  // which corners get pulled: the card corner nearest each corner of the whole sheet, and for any other card the corner farthest from the middle
  const pulled = rs.map(() => new Set());
  [[U.l, U.t], [U.r, U.t], [U.r, U.b], [U.l, U.b]].forEach(sc => { let best = null; rs.forEach((r, k) => cornersOf(r).forEach((p, j) => { const dd = d2(p, sc); if (!best || dd < best[0]) best = [dd, k, j]; })); pulled[best[1]].add(best[2]); });
  rs.forEach((r, k) => { if (!pulled[k].size){ const cs = cornersOf(r); let j = 0; cs.forEach((p, i) => { if (d2(p, C) > d2(cs[j], C)) j = i; }); pulled[k].add(j); } });
  const jit = p => { const h = Math.sin(p[0]*12.9898 + p[1]*78.233) * 43758.5453; return [((h - Math.floor(h)) - .5), ((h*1.7 - Math.floor(h*1.7)) - .5)]; };
  const sm = (a, b, t) => { const x = Math.min(1, Math.max(0, (t - a)/(b - a))); return x*x*(3 - 2*x); };
  const place = (P, pull, f, t) => { const s1 = sm(0, .42, t); let Q = pull ? [P[0] + (C[0] - P[0])*f*s1, P[1] + (C[1] - P[1])*f*s1] : P;
    const s2 = sm(.32, .9, t), k = 1 - .95*s2, rot = s2*.55, cs = Math.cos(rot), sn = Math.sin(rot), vx = (Q[0] - C[0])*k, vy = (Q[1] - C[1])*k, j = jit(P), wob = Math.sin(s2*Math.PI)*40*k;
    return [C[0] + vx*cs - vy*sn + j[0]*wob, C[1] + vx*sn + vy*cs + j[1]*wob]; };
  const TS = Array.from({ length: 31 }, (_, i) => i/30), D = 1250;
  // the paper darkens as it crumples: a shade laid inside each card (so it follows the torn edge), faded with opacity
  const shades = ws.map(w => { const host = w.firstElementChild || w, sh = document.createElement('span'); sh.className = 'crshade';
    if (getComputedStyle(host).position === 'static') host.classList.add('crhost'); host.append(sh); return sh; });
  const ball = document.createElement('img'); ball.className = 'paperball'; ball.alt = ''; ball.style.opacity = '0'; ball.src = paperBall(); document.body.append(ball);
  ws.forEach(w => { w.style.transformOrigin = '0 0'; w.style.willChange = 'transform,opacity'; });
  try { await ball.decode(); } catch(e){}
  await nextFrames();   // layers are ready before the first frame moves
  const jobs = ws.map((w, k) => { const r = rs[k], cs = cornersOf(r);
    let f = .62, frames;
    for (;;){ frames = TS.map(t => cs.map((P, j) => place(P, pulled[k].has(j), f, t)).map(([x, y]) => [x - r.left, y - r.top])); if (f <= 0 || frames.every(convex)) break; f = Math.max(0, f - .12); }
    const ok = frames.every(convex);
    shades[k].animate(TS.map(t => ({ opacity: .24*sm(.1, .9, t), offset: t })), { duration: D, easing: 'linear', fill: 'forwards' });
    return w.animate(frames.map((q, i) => { const t = TS[i]; return { transform: ok ? warp(r.width, r.height, q) : `translate(${q[0][0]}px,${q[0][1]}px) scale(${Math.max(.05, 1 - .95*sm(.32, .9, t))})`, opacity: 1 - sm(.66, .82, t), offset: t }; }), { duration: D, easing: 'linear', fill: 'forwards' }); });
  ball.style.opacity = '';
  const land = roadPt(800 + (Math.random() - .5)*20, 700), peakY = Math.min(C[1], land.y) - 190;
  const at = (x, y, sc, rot, op, o) => ({ transform: `translate(${x}px,${y}px) rotate(${rot}deg) scale(${sc})`, opacity: op, offset: o });
  const appear = ball.animate([at(C[0], C[1], .55, -20, 0, 0), at(C[0], C[1], .55, -20, 0, .6), at(C[0], C[1], .92, 0, 1, .84), at(C[0], C[1], 1, 6, 1, 1)], { duration: D, easing: 'linear', fill: 'forwards' });
  return appear.finished.then(() => { boxes.forEach(b => b.classList.add('gone')); jobs.forEach(a => a.cancel());
    shades.forEach(sh => { sh.parentElement.classList.remove('crhost'); sh.remove(); }); ws.forEach(w => { w.style.transformOrigin = ''; w.style.willChange = ''; });
    const fly = ball.animate([at(C[0], C[1], 1, 6, 1, 0), at(C[0] + (land.x - C[0])*.25, C[1] - 70, .95, 120, 1, .22), at((C[0] + land.x)/2, peakY, .78, 260, 1, .5), at(land.x, land.y, .4, 520, 1, 1)], { duration: 1100, easing: 'cubic-bezier(.3,.1,.6,1)', fill: 'forwards' });
    return fly.finished.then(() => ball.remove()); });
}
// unroll a card from its scroll, top to bottom
function unroll(box, delay){
  box.classList.remove('gone'); const w = box.querySelector('.sheetw'), rod = document.createElement('div'); rod.className = 'rod'; box.append(rod);
  const h = box.getBoundingClientRect().height, dur = 900, ease = 'cubic-bezier(.55,0,.3,1)';
  w.animate([{ clipPath: 'inset(0 0 100% 0)' }, { clipPath: 'inset(0 0 0% 0)' }], { duration: dur, delay, easing: ease, fill: 'backwards' });
  rod.animate([{ transform: 'translateY(0)', opacity: 0 }, { opacity: 1, offset: .08 }, { transform: `translateY(${h}px)`, opacity: 1, offset: .82 }, { transform: `translateY(${h}px)`, opacity: 0 }], { duration: dur + 260, delay, easing: ease, fill: 'both' }).finished.then(() => rod.remove());
  return wait(delay + dur + 260);
}
b.addEventListener('click', async () => {
  if (busy) return; busy = true;
  if (b.hidden || document.getElementById('article') && !document.getElementById('article').hidden) return;
  const away = !body.classList.contains('rolled'), page = document.querySelector('main:not([hidden])'), rows = rowsOf(page), calm = calmM.matches;
  body.classList.toggle('rolled', away); b.setAttribute('aria-pressed', away);
  if (calm){ rows.flat().forEach(x => x.classList.toggle('gone', away)); }
  else if (away){ await tossAll(rows.flat()); }
  else { for (const row of rows){ await Promise.all(row.map((x, k) => unroll(x, k*120))); } }
  b.textContent = away ? 'Read today\u2019s paper' : 'Crumple the paper'; busy = false;
});
// switching pages while the paper is away keeps the other page's cards away too
addEventListener('hashchange', () => { const on = body.classList.contains('rolled'); document.querySelectorAll('.rollbox').forEach(x => x.classList.toggle('gone', on)); });
}
