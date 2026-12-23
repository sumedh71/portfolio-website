// Draws the campsite's sports screen (js/scene.js) onto a 3072 x 2048 canvas: F1 pole-lap telemetry on the left,
// the NFL on the right. All numbers come from assets/scene/sports/snapshot.json (a baked snapshot; sources in CREDITS.md).
const W = 3072, H = 2048, M = 56, HALF = W/2;
const C = { bg: '#14191d', card: '#1c2328', line: '#364048', ink: '#f3e6cc', soft: '#b9b09c', data: '#ebb468' };
const LOGOS = ['BUF','JAX','HOU','LV','NYJ','BAL','IND','TEN','LAC','MIA','DEN','CIN','KC','PIT','NE','CLE','SF','CAR','TB','DAL','ATL','ARI','NO','PHI','CHI','DET','MIN','SEA','NYG','LAR','GB','WSH'];
// one hue, dark to light, for the speed-coloured track map
const RAMP = [[122, 66, 24], [214, 138, 52], [255, 236, 190]];
const ramp = t => { t = Math.max(0, Math.min(1, t))*2; const i = Math.min(1, t|0), f = t - i, a = RAMP[i], b = RAMP[i + 1]; return `rgb(${a.map((v, k) => Math.round(v + (b[k] - v)*f)).join(',')})`; };

export function drawSportsBoard(canvas, data, car, logos){
  canvas.width = W; canvas.height = H; const g = canvas.getContext('2d');
  const text = (s, x, y, size, o = {}) => { g.font = `${o.w || 400} ${size}px Besley, serif`; g.fillStyle = o.c || C.ink; g.textAlign = o.a || 'left'; g.textBaseline = 'alphabetic'; g.fillText(s, x, y, o.max); };
  const rule = (x0, y0, x1, y1, c = C.line, w = 2) => { g.strokeStyle = c; g.lineWidth = w; g.beginPath(); g.moveTo(x0, y0); g.lineTo(x1, y1); g.stroke(); };
  const wrap = (s, size, w, weight = 400) => { g.font = `${weight} ${size}px Besley, serif`; const out = ['']; for (const word of s.split(' ')){ const t = (out.at(-1) + ' ' + word).trim(); if (g.measureText(t).width > w) out.push(word); else out[out.length - 1] = t; } return out; };
  const logo = (abbr, x, y, s) => { const i = LOGOS.indexOf(abbr); if (logos && i >= 0){ g.fillStyle = C.ink; g.beginPath(); g.roundRect(x, y, s, s, s*.18); g.fill(); } if (logos && i >= 0) g.drawImage(logos, i % 8*96, (i >> 3)*96, 96, 96, x + s*.05, y + s*.05, s*.9, s*.9); };
  const card = (x, y, w, h) => { g.fillStyle = C.card; g.beginPath(); g.roundRect(x, y, w, h, 10); g.fill(); };
  const day = iso => new Date(iso + 'T12:00').toLocaleDateString('en-CA', { month: 'long', day: 'numeric', year: 'numeric' });
  g.fillStyle = C.bg; g.fillRect(0, 0, W, H); rule(HALF, M, HALF, H - M, C.line, 3);

  // ---------- F1 ----------
  const f = data.f1, L = M, R = HALF - M, FW = R - L;
  text(f.event, L, 112, 62, { w: 700 });
  text(`Pole lap: ${f.driver}, ${f.team} ${f.car}. Lap ${f.lap}, ${f.session}, ${day(f.date)}`, L, 164, 31, { c: C.soft });
  if (car){ const h = 480, sy = car.height*.12, sh = car.width*h/FW; g.save(); g.beginPath(); g.roundRect(L, 196, FW, h, 10); g.clip(); g.drawImage(car, 0, Math.min(sy, car.height - sh), car.width, sh, L, 196, FW, h); g.restore(); }
  text('This year\u2019s car: Red Bull RB22, Verstappen, Spa-Francorchamps 2026. Photo: Der Alf, CC BY 4.0', L, 712, 25, { c: C.soft });

  const px = L + 86, pw = FW - 86, end = f.d.at(-1), X = d => px + d/end*pw;
  const strip = (title, y, h, lo, hi, ticks, unit) => { const Y = v => y + h - (v - lo)/(hi - lo)*h; text(title, L, y - 24, 28, { w: 600 }); if (unit) { g.font = '600 28px Besley, serif'; const tw = g.measureText(title).width; text(unit, L + tw + 12, y - 24, 25, { c: C.soft }); }
    ticks.forEach(([v, s]) => { rule(px, Y(v), px + pw, Y(v)); text(s, px - 14, Y(v) + 9, 25, { a: 'right', c: C.soft }); }); return Y; };
  const trace = (vals, Y, step) => { g.strokeStyle = C.data; g.lineWidth = 4; g.lineJoin = g.lineCap = 'round'; g.beginPath(); vals.forEach((v, i) => { if (step && i) g.lineTo(X(f.d[i]), Y(vals[i - 1])); g.lineTo(X(f.d[i]), Y(v)); }); g.stroke(); };
  const Ys = strip('Speed', 782, 220, 50, 350, [[100, '100'], [200, '200'], [300, '300']], 'km/h'); trace(f.speed, Ys);
  const top = Math.max(...f.speed), low = Math.min(...f.speed);
  [[f.speed.indexOf(top), `${top}`, -16], [f.speed.indexOf(low), `${low}`, 34]].forEach(([i, s, dy]) => { g.fillStyle = C.bg; g.beginPath(); g.arc(X(f.d[i]), Ys(f.speed[i]), 11, 0, 7); g.fill(); g.fillStyle = C.data; g.beginPath(); g.arc(X(f.d[i]), Ys(f.speed[i]), 8, 0, 7); g.fill(); text(s, X(f.d[i]) + 14, Ys(f.speed[i]) + dy, 27, { w: 600 }); });
  const Yt = strip('Throttle', 1070, 88, 0, 100, [[0, '0'], [100, '100']], '%'); trace(f.throttle, Yt);
  const Yb = strip('Brake', 1220, 44, 0, 1, [[0, 'Off'], [1, 'On']]); trace(f.brake, Yb, true);
  const Yg = strip('Gear', 1326, 110, 1, 8, [[2, '2'], [5, '5'], [8, '8']]); trace(f.gear, Yg, true);
  for (let k = 0; k <= 5; k++) text(k ? `${k} km` : '0', X(k*1000), 1480, 25, { a: k ? 'center' : 'left', c: C.soft });
  text('Distance around the lap', px + pw, 1514, 25, { a: 'right', c: C.soft });

  // track map, turned so its long side runs across
  { const p = f.map, n = p.length, mx = p.reduce((s, q) => s + q[0], 0)/n, my = p.reduce((s, q) => s + q[1], 0)/n; let a = 0, b = 0, c = 0; p.forEach(([x, y]) => { x -= mx; y -= my; a += x*x; b += x*y; c += y*y; });
    const th = -.5*Math.atan2(2*b, a - c), cs = Math.cos(th), sn = Math.sin(th), q = p.map(([x, y]) => [(x - mx)*cs - (y - my)*sn, -((x - mx)*sn + (y - my)*cs)]);
    const xs = q.map(v => v[0]), ys = q.map(v => v[1]), x0 = Math.min(...xs), x1 = Math.max(...xs), y0 = Math.min(...ys), y1 = Math.max(...ys), bw = 900, bh = 400, s = Math.min(bw/(x1 - x0), bh/(y1 - y0)), ox = L + 20 + (bw - (x1 - x0)*s)/2, oy = 1572 + (bh - (y1 - y0)*s)/2;
    const P = i => [ox + (q[i][0] - x0)*s, oy + (q[i][1] - y0)*s];
    text(`${f.circuit}, coloured by speed`, L, 1552, 28, { w: 600 });
    g.lineCap = 'round'; g.lineWidth = 15; for (let i = 0; i < n - 1; i++){ g.strokeStyle = ramp((p[i][2] - low)/(top - low)); g.beginPath(); g.moveTo(...P(i)); g.lineTo(...P(i + 1)); g.stroke(); }
    const [ax, ay] = P(0), [bx, by] = P(3), l = Math.hypot(bx - ax, by - ay), nx = -(by - ay)/l, ny = (bx - ax)/l; rule(ax - nx*24, ay - ny*24, ax + nx*24, ay + ny*24, C.ink, 5); text('Start / finish', ax - 40, ay + 9, 25, { a: 'right' }); }
  { const x = L + 1000, w = R - x; text(f.lapTime, x, 1640, 100, { w: 700, max: w }); text('Lap time', x, 1684, 28, { c: C.soft });
    f.sectors.forEach((v, i) => { const sx = x + i*w/3; text(v.toFixed(3), sx, 1764, 38, { w: 600 }); text(`Sector ${i + 1}`, sx, 1800, 25, { c: C.soft }); });
    const gr = g.createLinearGradient(x, 0, x + w, 0); for (let i = 0; i <= 8; i++) gr.addColorStop(i/8, ramp(i/8)); g.fillStyle = gr; g.beginPath(); g.roundRect(x, 1856, w, 18, 9); g.fill();
    text(`${low} km/h`, x, 1908, 25, { c: C.soft }); text(`${top} km/h`, x + w, 1908, 25, { a: 'right', c: C.soft }); }
  text('Lap time matches the FIA timing sheet. Telemetry: Formula 1 live timing via OpenF1', L, H - 34, 24, { c: C.soft });

  // ---------- NFL ----------
  const n = data.nfl, x0 = HALF + M, x1 = W - M, NW = x1 - x0;
  text(`NFL ${n.season}`, x0, 112, 62, { w: 700 }); text(`As of ${day(data.asOf)}, through ${n.through}`, x0, 164, 31, { c: C.soft });
  text('Trades', x0, 232, 34, { w: 700 });
  n.trades.forEach((t, i) => { const w = (NW - 24)/2, x = x0 + (i % 2)*(w + 24), y = 252 + (i >> 1)*182; card(x, y, w, 168); logo(t.abbr, x + 16, y + 20, 84);
    let ty = y + 40; wrap(t.head, 28, w - 136, 600).slice(0, 2).forEach(s => { text(s, x + 118, ty, 28, { w: 600 }); ty += 33; }); wrap(t.terms, 24, w - 136).forEach(s => { text(s, x + 118, ty, 24, { c: C.soft }); ty += 29; }); text(t.date.replace(', 2026', ''), x + 58, y + 142, 24, { a: 'center', c: C.soft }); });

  ['AFC', 'NFC'].forEach((k, j) => { const w = (NW - 40)/2, x = x0 + j*(w + 40), y = 846, col = [w - 262, w - 176, w - 88, w - 6];
    text(`${k} standings`, x, y, 34, { w: 700 }); ['W-L-T', 'PF', 'PA', 'Strk'].forEach((s, i) => text(s, x + col[i], y, 24, { a: 'right', c: C.soft }));
    n.standings[k].forEach((r, i) => { const by = y + 46 + i*37.5 + (i > 6 ? 10 : 0), out = r.clinch === 'e'; if (i === 7) rule(x, by - 32, x + w, by - 32, C.soft, 2);
      const c = out ? C.soft : C.ink; text(`${r.seed}`, x + 30, by, 26, { a: 'right', c: C.soft }); logo(r.abbr, x + 42, by - 28, 36);
      text((r.clinch === 'z' ? 'z ' : r.clinch === 'x' ? 'x ' : '') + r.team, x + 88, by, 26, { c, w: i < 7 ? 600 : 400, max: w - 262 - 88 - 84 });
      [r.rec, r.pf, r.pa, r.strk === '-' ? 'T1' : r.strk].forEach((s, m) => text(s, x + col[m], by, 26, { a: 'right', c })); }); });
  text('z  division won     x  playoff berth clinched     Dimmed: eliminated     Line: playoff cut-off', x0, 1512, 24, { c: C.soft });

  // bracket: the NFL re-seeds after the wild-card round, so later rounds name the rule, not a guess
  text('Road to the Super Bowl', x0, 1574, 34, { w: 700 }); text('If the season ended today', x1, 1574, 26, { a: 'right', c: C.soft });
  const bw = 274, dw = 250, bh = 104, gap = 20, by0 = 1628, cx = (x0 + x1)/2;
  ['AFC', 'NFC'].forEach((k, j) => { const S = s => n.standings[k][s - 1], dir = j ? -1 : 1, left = (a, w) => j ? x1 - a - w : x0 + a;
    text(`${k} wild card`, j ? x1 : x0, by0 - 14, 25, { a: j ? 'right' : 'left', c: C.soft }); text('Divisional', left(bw + 44, dw) + dw/2, by0 - 14, 25, { a: 'center', c: C.soft });
    const team = (r, x, y) => { text(`${r.seed}`, x + 34, y, 27, { a: 'right', c: C.soft }); logo(r.abbr, x + 46, y - 31, 42); text(r.team.split(' ').at(-1), x + 98, y, 28, { w: 600 }); };
    const wx = left(0, bw), dx = left(bw + 44, dw), inner = j ? wx : wx + bw, dOuter = j ? dx + dw : dx, dInner = j ? dx : dx + dw, sbEdge = cx - dir*166;
    [[2, 7], [3, 6], [4, 5]].forEach(([a, b], i) => { const y = by0 + i*(bh + gap); card(wx, y, bw, bh); team(S(a), wx, y + 42); team(S(b), wx, y + 90); });
    const d1 = by0 + 20, d2 = by0 + 20 + bh + 68; card(dx, d1, dw, bh); team(S(1), dx, d1 + 42); text('Bye, then lowest seed left', dx + 16, d1 + 88, 24, { c: C.soft, max: dw - 32 });
    card(dx, d2, dw, bh); text('The other two winners', dx + dw/2, d2 + 46, 25, { a: 'center', max: dw - 24 }); text('Higher seed at home', dx + dw/2, d2 + 82, 24, { a: 'center', c: C.soft, max: dw - 24 });
    const mid = inner + dir*22; [0, 1, 2].forEach(i => { const y = by0 + i*(bh + gap) + bh/2; rule(inner, y, mid, y, C.soft); }); rule(mid, by0 + bh/2, mid, by0 + 2*(bh + gap) + bh/2, C.soft); [d1, d2].forEach(y => rule(mid, y + bh/2, dOuter, y + bh/2, C.soft));
    const m2 = dInner + dir*16, my = by0 + 170; [d1, d2].forEach(y => rule(dInner, y + bh/2, m2, y + bh/2, C.soft)); rule(m2, d1 + bh/2, m2, d2 + bh/2, C.soft); rule(m2, my, sbEdge + dir*62, my, C.soft); });
  g.fillStyle = C.bg; g.fillRect(cx - 104, by0 + 82, 208, 176); g.strokeStyle = C.data; g.lineWidth = 4; g.beginPath(); g.roundRect(cx - 104, by0 + 82, 208, 176, 12); g.stroke();
  text('AFC champion', cx, by0 + 118, 23, { a: 'center', c: C.soft }); text('Super Bowl', cx, by0 + 164, 29, { a: 'center', w: 700 }); text('LXI', cx, by0 + 204, 38, { a: 'center', w: 700 }); text('NFC champion', cx, by0 + 242, 23, { a: 'center', c: C.soft });
  text('Trades: NFL.com trade tracker. Standings and seeds: ESPN, checked against Fox Sports', x0, H - 34, 24, { c: C.soft });
}
