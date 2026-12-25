// three.js campsite scene on the About me page (an ES module, loaded by js/scene-loader.js when the card comes into view).
import * as THREE from 'three';
import { HDRLoader } from 'three/addons/loaders/HDRLoader.js';
import * as BufferGeometryUtils from 'three/addons/utils/BufferGeometryUtils.js';
import { drawSportsBoard } from './sports-board.js';
import { pickTier, installShading, makeWorld, governor, skyMaterial, makeClouds, makeWoods, LAYER, POND, pondR, STREAM, streamR } from './scene-fx.js';
{
const stage = document.getElementById('stage'), tip = document.getElementById('tip'), cap = document.getElementById('cap'), load = document.getElementById('load');
const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
const INFO = {
  tent: ['The tent', 'A two-person A-frame tent with a rain fly, pitched just behind the chairs, with a lantern on inside.'],
  battery: ['Power station', 'A small battery backup. Every cable in camp runs back to it: record player, monitor, sports board and mini-fridge.'],
  shelf: ['Bookshelf', 'Two shelves of what I am reading right now, set out face-out like a display shelf.'],
  ddia: ['Designing Data-Intensive Applications, Martin Kleppmann', 'O\u2019Reilly, 2017. Standing face-out on the top shelf.'],
  agents: ['Building Applications with AI Agents, Michael Albada', 'O\u2019Reilly, 2025. Leaning on the top shelf.'],
  meridian: ['Blood Meridian, Cormac McCarthy', 'Vintage International paperback. Bottom shelf.'],
  bell: ['For Whom the Bell Tolls, Ernest Hemingway', 'Scribner paperback. Bottom shelf.'],
  eden: ['East of Eden, John Steinbeck', 'Penguin paperback. Bottom shelf, tipped back at the front.'],
  player: ['Record player', 'Sits on top of the bookshelf, running off the power station.'],
  alfredo: ['Alfredo, Freddie Gibbs & The Alchemist', 'One of the favourite records, leaning by the turntable.'],
  bbb: ['beerbongs & bentleys, Post Malone', 'One of the favourite records, leaning by the turntable.'],
  boniver: ['Bon Iver, Bon Iver', 'One of the favourite records, propped against the record crate.'],
  quietheavydreams: ['Quiet, Heavy Dreams, Zach Bryan', 'One of the favourite records, propped against the record crate.'],
  mechanicalbull: ['Mechanical Bull, Kings of Leon', 'One of the favourite records, propped against the record crate.'],
  haveaniceday: ['Have a Nice Day, Treaty Oak Revival', 'One of the favourite records, propped against the record crate.'],
  fire: ['The campfire', 'The middle of camp, with a stack of split wood and four chairs pulled in close.'],
  chair: ['Camp chairs', 'Four folding chairs lined up behind the fire, facing the sunset.'],
  monitor: ['Small monitor', 'Sits behind the poster cards for movie nights.'],
  nocountry: ['No Country for Old Men (2007)', 'Favourite film.'],
  twbb: ['There Will Be Blood (2007)', 'Favourite film.'],
  django: ['Django Unchained (2012)', 'Favourite film.'],
  board: ['Sports analytics screen', 'Left: the 2025 Abu Dhabi GP pole lap. Right: NFL trades, standings and playoff seeds. Click it for a close look.'],
  fridge: ['Mini-fridge', 'Next to the chairs, plugged into the power station.'],
  cooler: ['Cooler', 'By the chairs, with ice and backups.'],
  beer: ['Beers', 'A few bottles left out by the cooler.'],
  antiques: ['Antique shelf', 'Film posters and graded comics on top. Inside: Canada at war, a watch collection and early computing.'],
  fmj: ['Full Metal Jacket (1987)', 'US one-sheet, framed.'],
  starwars: ['Star Wars (1977)', 'One-sheet, Style A, first printing, framed.'],
  superman: ['Superman (1978)', 'US one-sheet by Bob Peak, framed.'],
  ms5: ['Marvel Spotlight #5 (1972)', 'First Ghost Rider, in its CGC 9.6 slab.'],
  asm129: ['The Amazing Spider-Man #129 (1974)', 'First Punisher, in its CGC 9.8 slab.'],
  ddaymap: ['D-Day map, "Canadian Assaults"', 'The Canadian landings of 6 June 1944. Canadian War Museum 19980056-271.'],
  bond: ['Victory Bonds poster, "Help Finish the Job"', 'Second World War poster by Franklin Arbuckle. Canadian War Museum 19750317-099.'],
  note5: ['Bank of Canada $5 note, 1937 series', 'Dated January 2, 1937. Source: Bank of Canada.'],
  osborn: ['Victoria Cross medal set, CSM John Osborn', 'Winnipeg Grenadiers, Hong Kong, 19 December 1941. Canadian War Museum 19950061-001.'],
  royaloak: ['Audemars Piguet Royal Oak, Ref. 5402ST', '39 mm steel case with a black Tapisserie dial.'],
  tank: ['Cartier Tank Louis', '18k yellow gold, 23.5 x 30 mm, with blued hands.'],
  pocketwatch: ['Waltham pocket watch, about 1901', '14k gold, 48.5 mm, white enamel dial and blued spade hands.'],
  byte: ['BYTE, issue #1, September 1975', 'The first issue of the small systems journal.'],
  punchcard: ['IBM 5081 punch card', 'A blank 80-column card.'],
  i4004: ['Intel C4004, 1971', 'The first commercial microprocessor, in white ceramic with gold pins. Shown true to size.']
};
const HOVER = { board: 'Sports news' };   // hover labels that differ from the caption's title
function say(id){ const i = INFO[id]; if(!i) return; cap.innerHTML = ''; const b = document.createElement('b'); b.textContent = i[0]; const s = document.createElement('span'); s.textContent = i[1]; cap.append(b, s); }

document.fonts.ready.then(start);


async function start(){
const T = THREE;
let renderer;
try { renderer = new T.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' }); } catch(e) { load.textContent = 'This browser cannot show the 3D scene.'; return; }
const Q = pickTier(renderer);   // quality tier: which of the heavier effects this machine gets (see scene-fx.js)
renderer.setPixelRatio(Math.min(devicePixelRatio, Q.dpr));
renderer.outputColorSpace = T.SRGBColorSpace;
renderer.toneMapping = T.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.0; renderer.autoClear = false;
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = T.PCFShadowMap;   // soft-filtered in r188 (PCFSoftShadowMap is deprecated)
const ANISO = Math.min(8, renderer.capabilities.getMaxAnisotropy());

// ---------- photographic materials and lighting (Poly Haven, CC0; see assets/scene/CREDITS.md) ----------
// 1k maps for ground, wood, fabric, rock and bark, and a sunset HDR for reflections and fill. The procedural maps below
// stay as the fallback if anything fails to load.
const ASSET = 'assets/scene/';
const meanLinear = img => { const c = document.createElement('canvas'); c.width = c.height = 16; const g = c.getContext('2d'); g.drawImage(img, 0, 0, 16, 16);
  const d = g.getImageData(0, 0, 16, 16).data, lin = v => { v /= 255; return v <= .04045 ? v/12.92 : Math.pow((v + .055)/1.055, 2.4); }; let r = 0, gg = 0, b = 0;
  for (let i = 0; i < d.length; i += 4){ r += lin(d[i]); gg += lin(d[i+1]); b += lin(d[i+2]); } const n = d.length/4; return new T.Color().setRGB(r/n, gg/n, b/n, T.LinearSRGBColorSpace); };
async function pbr(key){
  const L = new T.TextureLoader(), [map, normal, rough] = await Promise.all(['diff', 'nor', 'arm'].map(k => L.loadAsync(`${ASSET}${key}_${k}.webp`)));
  map.colorSpace = T.SRGBColorSpace; [map, normal, rough].forEach(t => { t.wrapS = t.wrapT = T.RepeatWrapping; t.anisotropy = ANISO; });
  return { map, normal, rough, ao: Q.ao, meanC: meanLinear(map.image), photo: true };
}
const timeout = ms => new Promise(r => setTimeout(() => r(null), ms));
const PH = await Promise.race([Promise.all(['ground', 'wood', 'fabric', 'rock', 'bark'].map(pbr)).then(([ground, wood, fabric, rock, bark]) => ({ ground, wood, fabric, rock, bark })), timeout(20000)]).catch(() => null);
const ENV = await Promise.race([new HDRLoader().loadAsync(ASSET + 'evening_field_1k.hdr'), timeout(20000)]).catch(() => null);
// real artwork: album covers, theatrical posters, book covers (assets/scene/covers, sources in CREDITS.md)
const COVER_KEYS = ['album_alfredo', 'album_bbb', 'album_boniver', 'album_quietheavydreams', 'album_mechanicalbull', 'album_haveaniceday', 'poster_nocountry', 'poster_twbb', 'poster_django', 'book_ddia', 'book_agents', 'book_meridian', 'book_bell', 'book_eden', 'watch_barrylyndon', 'watch_mulholland', 'watch_millers', 'watch_fargo'];
const COV = await Promise.race([Promise.all(COVER_KEYS.map(k => new T.TextureLoader().loadAsync(`${ASSET}covers/${k}.webp`).then(t => { t.colorSpace = T.SRGBColorSpace; t.anisotropy = ANISO; return [k, t]; }).catch(() => [k, null]))).then(Object.fromEntries), timeout(20000)]).catch(() => null);
// the antique shelf's real images, the sports screen's data and the panel texts; anything that fails to load is left out
const getTex = (path, srgb = true) => new T.TextureLoader().loadAsync(ASSET + path).then(t => { if (srgb) t.colorSpace = T.SRGBColorSpace; t.anisotropy = ANISO; return t; }).catch(() => null);
const getJSON = path => fetch(ASSET + path).then(r => r.ok ? r.json() : null).catch(() => null);
const ANT_KEYS = ['poster_fmj', 'poster_starwars', 'poster_superman', 'slab_ms5', 'slab_asm129', 'dday_map', 'bond', 'note', 'osborn_vc', 'byte', 'punchcard'];
const [antTex, SNAP, CARTEX, LOGOTEX, DESC] = await Promise.all([Promise.all(ANT_KEYS.map(k => getTex(`antiques/${k}.webp`).then(t => [k, t]))).then(Object.fromEntries), getJSON('sports/snapshot.json'), getTex('sports/rb22.webp'), getTex('sports/nfl-logos.webp'), getJSON('descriptions.json')]);
for (const [id, d] of Object.entries(DESC || {})) if (INFO[id] && d.title) INFO[id][0] = d.title;   // one name everywhere: tooltip, caption, panel
let smudgeT; const smudge = () => smudgeT || (smudgeT = detailSet(128, (u, v) => fbm(u*4, v*4, 4, 5, 77), .9, 1, 1, .5).rough);   // handled card and glass: uneven gloss
// printed artwork is lit like everything else (MeshStandardMaterial), never self-lit
const art = (k, r = .5) => new T.MeshStandardMaterial({ map: COV && COV[k] ? COV[k] : null, color: COV && COV[k] ? 0xffffff : 0x8a7e6c, roughness: k.startsWith('album') ? .42 : r*1.3, roughnessMap: smudge() });
stage.prepend(renderer.domElement);

const scene = new T.Scene();
scene.fog = new T.Fog(0x8a3e1c, 24, 150);
const cam = new T.PerspectiveCamera(42, 2, 0.1, 900);
const SUN = new T.Vector3(0.14, 0.1, -1).normalize();        // where the disc sits in the sky
const SUNL = new T.Vector3(0.14, 0.2, -1).normalize();       // the light itself comes from the bright sky just above the disc: long shadows, but not endless ones
installShading(SUNL);

// ---------- noise and procedural surface detail ----------
const PERM = new Uint8Array(512), VAL = new Float32Array(256);
{ let q = 1234567; const r = () => (q = Math.imul(q, 48271) % 2147483647 >>> 0) / 2147483647; for (let i = 0; i < 256; i++){ PERM[i] = i; VAL[i] = r(); } for (let i = 255; i > 0; i--){ const j = (r() * (i + 1)) | 0, t = PERM[i]; PERM[i] = PERM[j]; PERM[j] = t; } for (let i = 0; i < 256; i++) PERM[i + 256] = PERM[i]; }
function hash(x, y, s){ return VAL[PERM[(PERM[(x + Math.imul(s, 31)) & 255] + y) & 255]]; }
function vnoise(x, y, p, s){ const xi = Math.floor(x), yi = Math.floor(y), xf = x - xi, yf = y - yi, u = xf*xf*(3-2*xf), v = yf*yf*(3-2*yf);
  const pi = Math.max(1, Math.round(p)), x0 = ((xi % pi) + pi) % pi, y0 = ((yi % pi) + pi) % pi, x1 = (x0 + 1) % pi, y1 = (y0 + 1) % pi;
  const a = hash(x0, y0, s), b = hash(x1, y0, s), c = hash(x0, y1, s), d = hash(x1, y1, s); return a + (b-a)*u + (c-a)*v + (a-b-c+d)*u*v; }
function fbm(x, y, p, oct = 4, s = 0){ let t = 0, a = .5, f = 1, n = 0; for (let i = 0; i < oct; i++){ t += a * vnoise(x*f, y*f, p*f, s + i*17); n += a; a *= .5; f *= 2; } return t / n; }
function n1(x, s = 0){ return vnoise(x, 0, 1e6, s); }
let seed = 7; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;

function canvas(w, h){ const c = document.createElement('canvas'); c.width = w; c.height = h; return c; }
function tex(w, h, draw){ const c = canvas(w, h); draw(c.getContext('2d'), w, h); const t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; t.anisotropy = ANISO; return t; }
// Build a tileable height field, then colour-detail, normal and roughness maps from it.
function detailSet(N, heightFn, lo, hi, strength, rlo = .72){
  const H = new Float32Array(N*N);
  for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) H[y*N+x] = Math.max(0, Math.min(1, heightFn(x/N, y/N, x, y)));
  const mk = fill => { const c = canvas(N, N), g = c.getContext('2d'), im = g.createImageData(N, N); for (let i = 0; i < N*N; i++) fill(im.data, i); g.putImageData(im, 0, 0); return c; };
  let mean = 0;
  const cMap = mk((d, i) => { const v = lo + (hi - lo) * H[i]; mean += Math.pow(v, 2.2); const b = Math.round(v*255); d[i*4] = d[i*4+1] = d[i*4+2] = b; d[i*4+3] = 255; });
  mean /= N*N;
  const nMap = mk((d, i) => { const x = i % N, y = (i / N) | 0, at = (xx, yy) => H[((yy + N) % N) * N + ((xx + N) % N)];
    let nx = (at(x-1, y) - at(x+1, y)) * strength, ny = (at(x, y+1) - at(x, y-1)) * strength, nz = 1; const l = Math.hypot(nx, ny, nz); nx /= l; ny /= l; nz /= l;
    d[i*4] = (nx*.5+.5)*255; d[i*4+1] = (ny*.5+.5)*255; d[i*4+2] = (nz*.5+.5)*255; d[i*4+3] = 255; });
  const rMap = mk((d, i) => { const v = Math.round((rlo + (1 - rlo) * (1 - H[i])) * 255); d[i*4] = d[i*4+1] = d[i*4+2] = v; d[i*4+3] = 255; });
  const T3 = (c, srgb) => { const t = new T.CanvasTexture(c); if (srgb) t.colorSpace = T.SRGBColorSpace; t.wrapS = t.wrapT = T.RepeatWrapping; t.anisotropy = ANISO; return t; };
  return { map: T3(cMap, true), normal: T3(nMap), rough: T3(rMap), mean };
}
const D = {
  wood:   detailSet(256, (u, v) => { const w = fbm(u*3, v*3, 3, 3, 1); return .5 + .5*Math.sin((v*18 + w*4.5) * Math.PI*2) * .7 + (fbm(u*24, v*2, 24, 2, 2) - .5) * .6; }, .74, 1, 2.2),
  fabric: detailSet(256, (u, v, x, y) => { const weave = (Math.sin(x*Math.PI) * Math.sin(y*Math.PI)) * .5 + .5; const rip = (x % 32 < 2 || y % 32 < 2) ? 1 : 0; return weave*.45 + rip*.4 + fbm(u*6, v*6, 6, 3, 3) * .25; }, .84, 1, 3.2, .8),
  bark:   detailSet(256, (u, v) => { const r = 1 - Math.abs(fbm(u*7, v*1.6, 7, 4, 4)*2 - 1); return Math.pow(r, 1.6) * .85 + fbm(u*32, v*32, 32, 2, 5) * .15; }, .5, 1, 5),
  stone:  detailSet(128, (u, v) => fbm(u*5, v*5, 5, 5, 6) * .8 + (hash((u*256)|0, (v*256)|0, 9) > .93 ? .2 : 0), .66, 1, 3.5),
  metal:  detailSet(256, (u, v) => fbm(u*1.5, v*90, 1.5, 3, 7) * .8 + fbm(u*8, v*8, 8, 2, 8) * .2, .88, 1, .8, .55),
  plastic:detailSet(128, (u, v) => fbm(u*24, v*24, 24, 3, 10), .93, 1, .7, .85),
  paint:  detailSet(128, (u, v, x, y) => { let s = fbm(u*6, v*6, 6, 4, 11) * .7; const sc = hash((x/3)|0, (y*.05)|0, 12); if (sc > .985) s += .45; return s + fbm(u*40, v*40, 40, 2, 13)*.2; }, .78, 1, 2, .7),
  paper:  detailSet(128, (u, v) => fbm(u*8, v*8, 8, 4, 14), .9, 1, 1.2, .85)
};
if (PH){ D.wood = PH.wood; D.fabric = PH.fabric; D.bark = PH.bark; D.stone = PH.rock; }
const texCache = {};
function rep(t, r){ const k = t.uuid + r.join(','); if (!texCache[k]){ const c = t.clone(); c.needsUpdate = true; c.repeat.set(r[0], r[1]); texCache[k] = c; } return texCache[k]; }
// material with surface detail; the colour is compensated so the overall tone stays the same
function PM(color, set, o = {}){
  const { r = .85, m = 0, rp = [1, 1], ns = 1, grime = .34, thin = 0, ...extra } = o;
  const mat = new T.MeshStandardMaterial(Object.assign({ color, roughness: r, metalness: m }, extra));
  const d = D[set]; if (thin) mat.defines.THIN = thin.toFixed(2);
  if (d){ mat.map = rep(d.map, rp); mat.normalMap = rep(d.normal, rp); mat.normalScale.set(ns, ns); mat.roughnessMap = rep(d.rough, rp);
    if (d.ao) mat.aoMap = mat.roughnessMap;   // the photographed sets pack occlusion in red, roughness in green: one texture does both
    mat.defines.GRIME = grime.toFixed(2); mat.userData.jitter = set === 'wood' || set === 'bark';
    // keep the colour the scene was designed with: divide out the map's own average, per channel for photographs
    if (d.photo) mat.color.multiply(new T.Color().setRGB(1/d.meanC.r, 1/d.meanC.g, 1/d.meanC.b, T.LinearSRGBColorSpace)); else mat.color.multiplyScalar(1 / d.mean); }
  return mat;
}
const M = (c, r = .85, m = 0, extra = {}) => new T.MeshStandardMaterial(Object.assign({ color: c, roughness: r, metalness: m }, extra));
const shade = (c, k) => new T.Color(c).multiplyScalar(k).getHex();

// ---------- sky ----------
const sky = new T.Mesh(new T.SphereGeometry(500, 48, 24), skyMaterial(SUN));   // amber, gold, peach and coral, with the sun as a soft glow (scene-fx.js)
sky.add(makeClouds({ renderer, SUN, Q })); scene.add(sky);
// image-based lighting from a real sunset HDR (reflections and soft fill only; the painted sky stays the backdrop)
if (ENV){ ENV.mapping = T.EquirectangularReflectionMapping; scene.environment = ENV; scene.environmentIntensity = .42; scene.environmentRotation.set(0, Math.PI*.65, 0); }

// ---------- lights ----------
// physically based units (r155+): directional and hemisphere intensities are plain multipliers, point lights are candela
scene.add(new T.HemisphereLight(0xa07058, 0x3a2716, ENV ? .92 : 1.7));
const sunL = new T.DirectionalLight(0xff8a42, 3.6);   // the low sunset sun is the key light
sunL.position.copy(SUNL).multiplyScalar(60); sunL.castShadow = true;
sunL.shadow.mapSize.set(Q.shadow, Q.shadow); sunL.shadow.radius = 3.2*Q.shadow/2048;   // soft-edged sun shadows
Object.assign(sunL.shadow.camera, { left: -11, right: 11, top: 7, bottom: -7, near: 1, far: 140 });
sunL.shadow.bias = -0.00025; sunL.shadow.normalBias = 0.022;
scene.add(sunL, sunL.target);
const fillL = new T.DirectionalLight(0x9a8a90, ENV ? .35 : .9); fillL.position.set(-3, 5, 9); scene.add(fillL);

// ---------- helpers ----------
let jit = 0;
function mesh(g, m, x = 0, y = 0, z = 0, parent){
  if (m.userData && m.userData.jitter && g.attributes.uv){ const uv = g.attributes.uv, a = hash(++jit, 3, 7), b = hash(jit, 9, 7); for (let i = 0; i < uv.count; i++) uv.setXY(i, uv.getX(i) + a, uv.getY(i) + b); }   // no two boards show the same stretch of grain
  const o = new T.Mesh(g, m); o.position.set(x, y, z); o.castShadow = o.receiveShadow = true; (parent || scene).add(o); return o; }
const box = (w,h,d,m,x,y,z,p) => mesh(new T.BoxGeometry(w,h,d), m, x, y, z, p);
const cyl = (rt,rb,h,m,x,y,z,p,s = 16) => mesh(new T.CylinderGeometry(rt,rb,h,s), m, x, y, z, p);
function rboxG(w, h, d, r = .02, sm = 3){ r = Math.min(r, w/2 - 1e-4, h/2 - 1e-4, d/2 - 1e-4); const s = new T.Shape(), e = 1e-5, rr = r - e;
  s.absarc(e, e, e, -Math.PI/2, -Math.PI, true); s.absarc(e, h - rr*2, e, Math.PI, Math.PI/2, true); s.absarc(w - rr*2, h - rr*2, e, Math.PI/2, 0, true); s.absarc(w - rr*2, e, e, 0, -Math.PI/2, true);
  const g = new T.ExtrudeGeometry(s, { depth: d - r*2, bevelEnabled: true, bevelSegments: sm, steps: 1, bevelSize: rr, bevelThickness: r, curveSegments: sm }); g.center(); return g; }
const rbox = (w,h,d,r,m,x,y,z,p) => mesh(rboxG(w,h,d,r), m, x, y, z, p);
const pick = [];
function group(id, x, y, z){ const g = new T.Group(); g.position.set(x, y, z); g.userData.id = id; scene.add(g); pick.push(g); return g; }
function rod(a, b, r, m, p, s = 8){ const d = new T.Vector3().subVectors(b, a); const o = mesh(new T.CylinderGeometry(r, r, d.length(), s), m, 0,0,0, p); o.position.copy(a).add(b).multiplyScalar(.5); o.quaternion.setFromUnitVectors(new T.Vector3(0,1,0), d.normalize()); return o; }
function tube(pts, r, m, p, seg = 40, rs = 6){ return mesh(new T.TubeGeometry(new T.CatmullRomCurve3(pts), seg, r, rs, false), m, 0, 0, 0, p); }
const V = (x,y,z) => new T.Vector3(x,y,z);
function merge(list){ const gs = list.map(g => g.index ? g.toNonIndexed() : g); let n = 0; gs.forEach(g => n += g.attributes.position.count);
  const pos = new Float32Array(n*3), nor = new Float32Array(n*3), uv = new Float32Array(n*2), col = new Float32Array(n*3); let o = 0;
  gs.forEach(g => { const c = g.attributes.position.count; pos.set(g.attributes.position.array, o*3); if (!g.attributes.normal) g.computeVertexNormals(); nor.set(g.attributes.normal.array, o*3); if (g.attributes.uv) uv.set(g.attributes.uv.array, o*2); if (g.attributes.color) col.set(g.attributes.color.array, o*3); else col.fill(1, o*3, (o+c)*3); o += c; });
  const r = new T.BufferGeometry(); r.setAttribute('position', new T.BufferAttribute(pos, 3)); r.setAttribute('normal', new T.BufferAttribute(nor, 3)); r.setAttribute('uv', new T.BufferAttribute(uv, 2)); r.setAttribute('color', new T.BufferAttribute(col, 3)); return r; }
function paint(g, fn){ const p = g.attributes.position, c = new Float32Array(p.count*3); for (let i = 0; i < p.count; i++){ const k = fn(p.getX(i), p.getY(i), p.getZ(i)); c[i*3] = c[i*3+1] = c[i*3+2] = k; } g.setAttribute('color', new T.BufferAttribute(c, 3)); return g; }
// ---------- ground ----------
for (let i = 0; i < 93500; i++) rnd();   // the random sequence the camp was laid out with starts here; everything below keeps its place
const soil = detailSet(256, (u, v) => fbm(u*8, v*8, 8, 4, 23)*.75 + (hash((u*64)|0, (v*64)|0, 24) > .9 ? .25 : 0), .7, 1, 4);
const step01 = (a, b, v) => { v = Math.min(1, Math.max(0, (v - a)/(b - a))); return v*v*(3 - 2*v); };
function groundY(x, z){ let y = (fbm(x*.08 + 50, z*.08 + 50, 1e6, 3, 25) - .5) * .12 * Math.min(1, Math.max(0, (Math.hypot(x, z - .6) - 2.5) / 3)) * Math.min(1, Math.max(0, (Math.hypot(x + 3.45, z - .95) - 3.4) / 2.5));
  if (z < -14) y += (Math.sin(x*.07)*.35 + Math.cos(z*.05 + x*.03)*.4) * Math.min(1, (-z-14)/10);
  const d = streamR(x, z); if (d < 1.9){ y += (STREAM.level + .03 - y)*(1 - step01(1.15, 1.9, d)); y -= STREAM.depth*(1 - step01(.35, 1.12, d)); }   // the stream lies level, in its own bed
  return y; }
const gg = new T.PlaneGeometry(500, 500, 220, 220); gg.rotateX(-Math.PI/2);
const gp = gg.attributes.position;
for (let i = 0; i < gp.count; i++) { const x = gp.getX(i), z = gp.getZ(i); gp.setY(i, groundY(x, z) - .3*(1 - step01(1.3, 2.1, streamR(x, z)))); }   // these triangles are too big for a stream bank: they duck under a finer strip
gg.computeVertexNormals();
const ruffle = (() => { const N = 256, c = canvas(N, N), g = c.getContext('2d'), im = g.createImageData(N, N);   // four independent tileable noises, one per channel
  for (let y = 0; y < N; y++) for (let x = 0; x < N; x++){ const i = (y*N + x)*4; for (let k = 0; k < 4; k++) im.data[i + k] = Math.max(0, Math.min(255, ((fbm(x/N*6, y/N*6, 6, 5, 200 + k*40) - .5)*1.5 + .5)*255)); }
  const t = new T.DataTexture(new Uint8Array(im.data.buffer), N, N); t.wrapS = t.wrapT = T.RepeatWrapping; t.magFilter = T.LinearFilter; t.minFilter = T.LinearMipmapLinearFilter; t.generateMipmaps = true; t.anisotropy = ANISO; t.needsUpdate = true; return t; })();
const W = makeWorld({ renderer, scene, Q, SUN, noise: ruffle, calm });
const groundMat = inPond => { const g = PH ? PH.ground : { ...soil, meanC: new T.Color().setScalar(soil.mean) }, R = [210, 210], k = new T.Color(0x5b4831);   // hex is sRGB; Color stores it linear
  const m = new T.MeshStandardMaterial({ roughness: 1, map: rep(g.map, R), normalMap: rep(g.normal, R), roughnessMap: rep(g.rough, R), normalScale: new T.Vector2(1.15, 1.15) }); if (g.ao) m.aoMap = m.roughnessMap;
  m.color.setRGB(k.r/g.meanC.r, k.g/g.meanC.g, k.b/g.meanC.b, T.LinearSRGBColorSpace); return W.groundMaterial(m, inPond); };
const groundM = groundMat(false);
const ground = mesh(gg, groundM); ground.castShadow = false;
// the height of the ground mesh itself (its triangles, not the function they were sampled from)
function meshY(x, z){ const c = 500/220, u = (x + 250)/c, v = (z + 250)/c, i = Math.floor(u), j = Math.floor(v), fu = u - i, fv = v - j, h = (a, b) => groundY(a*c - 250, b*c - 250), b = h(i, j + 1), d = h(i + 1, j);
  if (fu + fv < 1){ const a = h(i, j); return a + (d - a)*fu + (b - a)*fv; } const e = h(i + 1, j + 1); return e + (b - e)*(1 - fu) + (d - e)*(1 - fv); }
// the pond: a basin let into the ground mesh, and its surface
const ripple = detailSet(128, (u, v) => fbm(u*5, v*5, 5, 3, 44), .9, 1, 5);
const pond = W.water(meshY, ripple.normal), basin = mesh(pond.bankG, groundMat(true)); { const b = basin; b.castShadow = false; b.userData.keep = true; scene.add(pond.top); pond.top.userData.keep = true; }
// the stream between the trees: a finer strip of ground for its bed and banks, and water that shares the pond's level and reflection
const stream = W.stream(groundY), streamBed = mesh(stream.bankG, basin.material); streamBed.castShadow = false; streamBed.userData.keep = stream.top.userData.keep = true; scene.add(stream.top);
const wet = (x, z, k = 1.08) => pondR(x, z) < k || streamR(x, z) < 1.1 || Math.hypot(x - 4.6, z - 2.15) < 1.05 || Math.hypot(x - 3.8, z - 2.5) < .75;   // (and none hides the row of records)
//   // nothing scattered lands in the water

function rgbPaint(g, fn){ const p = g.attributes.position, c = new Float32Array(p.count*3); for (let i = 0; i < p.count; i++){ const k = fn(p.getX(i), p.getY(i), p.getZ(i)); c[i*3] = k[0]; c[i*3+1] = k[1]; c[i*3+2] = k[2]; } g.setAttribute('color', new T.BufferAttribute(c, 3)); return g; }
// grass: three kinds of instanced clumps (short turf, taller seed-head grass, dry straw), each blade folded down its middle
function blade(len, wid, lean, a, ox, oz, col, flat){
  const g = new T.PlaneGeometry(wid, len, flat ? 1 : 2, 2); g.translate(0, len/2, 0); const p = g.attributes.position;
  for (let i = 0; i < p.count; i++){ const y = p.getY(i), t = y / len, x = p.getX(i); p.setX(i, x * (1 - t*.92)); p.setZ(i, t*t*lean*len*.6 + (Math.abs(x) < 1e-6 ? -wid*.35*(1 - t) : 0)); }
  g.rotateY(a); g.translate(ox, 0, oz);
  rgbPaint(g, (x, y) => { const t = Math.min(1, y/len), base = .38 + t*.75, tip = Math.max(0, t - .7)/.3; return [base*col[0] + tip*.25, base*col[1] + tip*.18, base*col[2] + tip*.04]; });
  return g; }
function clump(n, lmin, lmax, wid, dryness, heads, flat = false){
  const parts = [], s0 = seed;
  for (let b = 0; b < n; b++){ const d = rnd() < dryness, col = d ? [1.35, 1.1, .7] : [1 + (rnd()-.5)*.15, 1 + (rnd()-.5)*.1, .9 + rnd()*.2];
    parts.push(blade(lmin + rnd()*(lmax - lmin), wid*(.7 + rnd()*.6), .2 + rnd()*.7, rnd()*6.28, (rnd()-.5)*.08, (rnd()-.5)*.08, col, flat)); }
  for (let h = 0; h < heads; h++){ const L = lmax*1.35, a = rnd()*6.28, ox = (rnd()-.5)*.05, oz = (rnd()-.5)*.05, lean = .15 + rnd()*.2;
    const st = new T.CylinderGeometry(.0012, .0018, L, 3); st.translate(0, L/2, 0); st.rotateX(lean*.5); st.rotateY(a); st.translate(ox, 0, oz); rgbPaint(st, () => [1.3, 1.15, .75]); parts.push(st);
    const hd = new T.ConeGeometry(.006, .05, 4); hd.rotateX(Math.PI); hd.translate(0, L + .02, 0); hd.rotateX(lean*.5); hd.rotateY(a); hd.translate(ox, 0, oz); rgbPaint(hd, () => [1.55, 1.3, .8]); parts.push(hd); }
  const g = merge(parts); g.computeVertexNormals(); if (!flat){ const s1 = seed; seed = s0; g.userData.far = clump(n, lmin, lmax, wid, dryness, heads, true); seed = s1; }   // the same clump again, blades unfolded, for grass too far away to show the fold
  return g; }
const grassM = new T.MeshStandardMaterial({ color: 0x4a4824, roughness: .9, side: T.DoubleSide, vertexColors: true }); Object.assign(grassM.defines, { THIN: '.4', NORIM: '' });
const WIND = { value: 0 };
// bends each blade from its root by height squared; gusts roll across the field as a travelling wave
function addWind(mat, amp){ mat.onBeforeCompile = sh => { sh.uniforms.uWind = WIND;
  sh.vertexShader = 'uniform float uWind;\n' + sh.vertexShader.replace('#include <begin_vertex>', `#include <begin_vertex>
    vec3 ip = vec3(0.); 
    #ifdef USE_INSTANCING
      ip = vec3(instanceMatrix[3]);
    #endif
    float hgt = max(position.y, 0.);
    float gust = .55 + .45*sin(uWind*.45 - ip.x*.11 + ip.z*.07);
    float sway = (sin(uWind*1.9 + ip.x*.8 + ip.z*.6) + .45*sin(uWind*3.7 + ip.x*2.3 - ip.z*1.1)) * gust;
    transformed.x += sway * hgt*hgt * ${amp.toFixed(4)};
    transformed.z += sway * hgt*hgt * ${(amp*.35).toFixed(4)};`); };
  mat.customProgramCacheKey = () => 'wind' + amp; }
addWind(grassM, .9);
const dm = new T.Object3D(), tint = new T.Color();
// no grass growing through furniture: the bookshelf, the record crate and the antiques shelf (their final, relocated spots)
const CLEAR = [[2.85, .1, .85], [3.55, 1.45, .6], [3.95, .55, .75], [1.7, -1.6, .85]];
[[clump(8, .1, .2, .013, .12, 0), 4600, 1], [clump(6, .2, .34, .012, .25, 3), 1250, .9], [clump(7, .12, .26, .011, .7, 1), 1400, .8]].forEach(([cg, N, dz]) => {
  const im = new T.InstancedMesh(cg, grassM, N); let n = 0;
  for (let i = 0; i < N*1.6 && n < N; i++){ const x = (rnd()-.5)*34, z = -13 + rnd()*19; if (Math.hypot(x, z - 1.0) < 3.0 || CLEAR.some(([cx, cz, r]) => Math.hypot(x - cx, z - cz) < r)) continue;
    const dens = fbm(x*.3 + 9, z*.3 + 9, 1e6, 2, 33); if (dens < .36 + (1 - dz)*.1) continue;
    dm.position.set(x, groundY(x, z), z); dm.rotation.set((rnd()-.5)*.15, rnd()*6.28, (rnd()-.5)*.15); const s = .6 + rnd()*.9; dm.scale.set(s, s*(.75 + dens*.7), s); dm.scale.y *= 1 - .62*step01(5, 11, -z); if (wet(x, z, 1.12)) dm.scale.setScalar(0);   // shorter toward the stream, so it shows over them
    dm.updateMatrix(); im.setMatrixAt(n, dm.matrix);
    const k = .78 + rnd()*.45, w = fbm(x*.15 + 3, z*.15, 1e6, 2, 34); tint.setRGB(k*(1 + w*.3), k*(1 + w*.12), k*(.9 + rnd()*.15)); im.setColorAt(n, tint); n++; }
  im.count = n; im.receiveShadow = true; scene.add(im); });

// ---------- farm fields running out toward the horizon ----------
const cropTex = [
  ['#3a2a18', '#6e6a2c', 6, .55],   // late corn: green-gold rows over soil
  ['#5a4220', '#b08a3a', 3, .8],    // ripe wheat
  ['#3a2614', '#4c331c', 2, .5],    // ploughed field
  ['#4e3a1e', '#8a6a3a', 4, .65],   // cut hay stubble
  ['#2e2a16', '#4f5a26', 5, .6]     // soybeans
].map(([soil, crop, w, fill], k) => tex(256, 256, (g, W, H) => { g.fillStyle = soil; g.fillRect(0,0,W,H); const step = 256/16;
  for (let r = 0; r < 16; r++){ const y0 = r*step; for (let x = 0; x < W; x += 2){ const n = vnoise(x*.08, r*3.1, 1e6, 70 + k), hgt = step*fill*(.8 + n*.4); g.fillStyle = crop; g.globalAlpha = .75 + n*.25; g.fillRect(x, y0 + (step - hgt)/2, 2, hgt); } }
  g.globalAlpha = 1; for (let i = 0; i < 1500; i++){ g.fillStyle = rnd() < .5 ? 'rgba(0,0,0,.12)' : 'rgba(255,230,170,.08)'; g.fillRect(rnd()*W, rnd()*H, 2, 2); } }));
cropTex.forEach(t => { t.wrapS = t.wrapT = T.RepeatWrapping; });
const cropMs = cropTex.map(t => new T.MeshLambertMaterial({ map: t }));
for (let gz = 0; gz < 9; gz++){ let x = -230; const z0 = -42 - gz*gz*3.2 - gz*14, dzz = 14 + gz*7.5;
  while (x < 230){ const w = 26 + hash(gz, x|0, 61)*40, k = Math.min(4, Math.floor(hash(gz, (x*3)|0, 62)*5));
    if (Math.abs(x + w/2) < 260){ const g = new T.PlaneGeometry(w - 1.2, dzz - 1.2, 10, 6); g.rotateX(-Math.PI/2); const p = g.attributes.position;
      for (let i = 0; i < p.count; i++){ const X = p.getX(i) + x + w/2, Z = p.getZ(i) + z0 - dzz/2; p.setY(i, groundY(X, Z) + .06); p.setX(i, X); p.setZ(i, Z); }
      g.computeVertexNormals(); const uv = g.attributes.uv, rot = hash(gz, (x*5)|0, 63) < .5; for (let i = 0; i < uv.count; i++){ const u = uv.getX(i), v = uv.getY(i); uv.setXY(i, (rot ? v : u)*(rot ? dzz : w)/2.4, (rot ? u : v)*(rot ? w : dzz)/14); }
      const f = new T.Mesh(g, cropMs[k]); f.receiveShadow = true; scene.add(f); }
    x += w; } }
// standing corn close enough to read as plants
{ const parts = []; const st = new T.CylinderGeometry(.012, .018, 2.1, 4); st.translate(0, 1.05, 0); rgbPaint(st, () => [1, 1, .8]); parts.push(st);
  for (let l = 0; l < 6; l++){ const lf = new T.PlaneGeometry(.06, .7, 1, 3); lf.translate(0, .35, 0); const p = lf.attributes.position; for (let i = 0; i < p.count; i++){ const t = p.getY(i)/.7; p.setX(i, p.getX(i)*(1 - t*.85)); p.setZ(i, t*t*.3); }
    lf.rotateX(-.9); lf.rotateY(l*2.4); lf.translate(0, .4 + l*.26, 0); rgbPaint(lf, (x, y) => { const v = .7 + (y - .4)*.2; return [v*1.15, v, v*.6]; }); parts.push(lf); }
  const tas = new T.ConeGeometry(.04, .3, 4); tas.translate(0, 2.25, 0); rgbPaint(tas, () => [1.6, 1.3, .7]); parts.push(tas);
  const cornG = merge(parts); cornG.computeVertexNormals();
  const cornM = new T.MeshStandardMaterial({ color: 0x6a6a2a, roughness: .9, side: T.DoubleSide, vertexColors: true }); Object.assign(cornM.defines, { THIN: '.5', NORIM: '' }); addWind(cornM, .018);
  const corn = new T.InstancedMesh(cornG, cornM, 3200); let n = 0;
  for (let r = 0; r < 40 && n < 3200; r++) for (let c = 0; c < 80 && n < 3200; c++){ const x = -70 + c*1.1 + (hash(r, c, 64) - .5)*.4, z = -46 - r*.9 + (hash(r, c, 65) - .5)*.2; if (x > -20 && x < 25 && r < 6) continue;
    dm.position.set(x, groundY(x, z) + .04, z); dm.rotation.set((hash(r, c, 66) - .5)*.12, hash(r, c, 67)*6.28, 0); dm.scale.setScalar(.85 + hash(r, c, 68)*.3); dm.updateMatrix(); corn.setMatrixAt(n, dm.matrix); tint.setScalar(.8 + hash(r, c, 69)*.4); corn.setColorAt(n++, tint); }
  corn.count = n; scene.add(corn); }

// rounded normals for the noise-shaped stones: average the facets that share a corner
function smooth(g){ g.computeVertexNormals(); const p = g.attributes.position, n = g.attributes.normal, m = new Map(), key = i => [p.getX(i), p.getY(i), p.getZ(i)].map(v => Math.round(v*1e4)).join();
  for (let i = 0; i < p.count; i++){ const k = key(i), v = m.get(k) || m.set(k, new T.Vector3()).get(k); v.x += n.getX(i); v.y += n.getY(i); v.z += n.getZ(i); } for (const v of m.values()) v.normalize(); for (let i = 0; i < p.count; i++){ const v = m.get(key(i)); n.setXYZ(i, v.x, v.y, v.z); } return g; }
// pebbles, twigs and pine cones around camp
const pebG = new T.IcosahedronGeometry(1, 1); { const p = pebG.attributes.position; for (let i = 0; i < p.count; i++){ const k = .8 + hash(i*7, 3, 41)*.35; p.setXYZ(i, p.getX(i)*k, p.getY(i)*k*.6, p.getZ(i)*k); } smooth(pebG); }
const peb = new T.InstancedMesh(pebG, PM(0x7a7066, 'stone', { r: .9, rp: [.5,.5], ns: .5 }), 260); let pn = 0;
for (let i = 0; i < 260; i++){ const x = (rnd()-.5)*14, z = -3.5 + rnd()*7; if (Math.hypot(x, z - .6) < .9) continue; dm.position.set(x, .004, z); dm.rotation.set(rnd()*.4, rnd()*6.28, rnd()*.4); const s = .012 + rnd()*rnd()*.05; dm.scale.setScalar(wet(x, z) ? 0 : s); dm.updateMatrix(); peb.setMatrixAt(pn, dm.matrix); tint.setScalar(.75 + rnd()*.5); peb.setColorAt(pn++, tint); }
peb.count = pn; peb.castShadow = peb.receiveShadow = true; scene.add(peb);
const twigM = PM(0x4a3320, 'bark', { r: 1, rp: [.3, 1] });
for (let i = 0; i < 46; i++){ const x = (rnd()-.5)*12, z = -3 + rnd()*6.5; if (Math.hypot(x, z - .6) < 1.1) continue; const a = rnd()*6.28, l = .12 + rnd()*.3; const n0 = scene.children.length;
  const t1 = rod(V(x, .008, z), V(x + Math.cos(a)*l, .01, z + Math.sin(a)*l), .004 + rnd()*.005, twigM); if (rnd() < .5){ const m = .4 + rnd()*.3, bx = x + Math.cos(a)*l*m, bz = z + Math.sin(a)*l*m, b2 = a + (rnd() < .5 ? .6 : -.6); rod(V(bx, .009, bz), V(bx + Math.cos(b2)*l*.35, .01, bz + Math.sin(b2)*l*.35), .003, twigM); }
  if (wet(x, z, 1.3)) scene.children.slice(n0).forEach(o => o.removeFromParent()); }
const coneG = (() => { const parts = []; for (let k = 0; k < 6; k++){ const r = .018 * Math.sin((k + .6) / 6.4 * Math.PI) + .004; for (let j = 0; j < 7; j++){ const g = new T.ConeGeometry(.007, r, 3); g.rotateZ(-Math.PI/2 - .5); g.translate(r/2, 0, 0); g.rotateY(j/7*6.28 + k*.45); g.translate(0, k*.009, 0); parts.push(g); } } const m = merge(parts); m.rotateZ(Math.PI/2); return m; })();
const pineCones = new T.InstancedMesh(coneG, PM(0x6a4426, 'wood', { r: .9 }), 24);
for (let i = 0; i < 24; i++){ const x = (rnd()-.5)*20, z = -4 - rnd()*6 + (i < 8 ? 5 : 0); dm.position.set(x, .016, z); dm.rotation.set(0, rnd()*6.28, 0); dm.scale.setScalar((.9 + rnd()*.4)*(wet(x, z) ? 0 : 1)); dm.updateMatrix(); pineCones.setMatrixAt(i, dm.matrix); }
pineCones.castShadow = true; scene.add(pineCones);

// ---------- trees: spruce and pine built from layered branch sprays, plus a few maples and birch at the edges ----------
// one spray of needles lying along +x: a spine with forward-swept teeth, folded like a shallow roof
function frond(len, w, soft){ const N = 5, p = []; const at = t => [t*len, -t*(1 - t)*len*.25 + t*t*t*len*.08];
  for (let k = 0; k < N; k++) for (const sd of [-1, 1]){ const t = k/N, [x0, y0] = at(t), [x1, y1] = at(Math.min(1, t + 1.25/N)), ww = w*(1 - t*.72)*(k ? 1 : .7), tx = Math.min(1.04, t + (soft ? .3 : .24)); const [x2, y2] = at(tx); const a = [x0, y0, 0], b = [x1, y1, 0], c = [x2, y2 - ww*.5, sd*ww]; p.push(...(sd > 0 ? [a, c, b] : [a, b, c]).flat()); }
  const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(p, 3)); g.setAttribute('uv', new T.Float32BufferAttribute(new Float32Array(p.length/3*2), 2)); return g; }
// foliage is lit as a soft mass: normals lean outward from the trunk and a little up, whatever way each leaf faces
function foliage(g, cy, cx = 0, cz = 0, up = .55){ const p = g.attributes.position, n = new Float32Array(p.count*3); for (let i = 0; i < p.count; i++){ const x = p.getX(i) - cx, y = (p.getY(i) - cy)*.8, z = p.getZ(i) - cz, l = Math.hypot(x, y, z) || 1, a = x/l, b = y/l + up, c = z/l, m = Math.hypot(a, b, c); n[i*3] = a/m; n[i*3+1] = b/m; n[i*3+2] = c/m; } g.setAttribute('normal', new T.BufferAttribute(n, 3)); return g; }
function conifer(sd, kind){
  seed = 100 + sd*31; const parts = [];
  const top = 3.55 + rnd()*.3, lean = (rnd() - .5)*.12, sideBias = rnd()*6.28;
  const tiers = kind ? 11 : 16;
  for (let k = 0; k < tiers; k++){
    if (k > 1 && rnd() < .12) continue;                       // gaps where branches died back
    const y = (kind ? 1.0 : .45) + k * ((top - (kind ? 1.25 : .7)) / tiers), f = 1 - (y - .4) / (top - .2);
    const R = (kind ? .8*Math.pow(f, .55) : 1.1*Math.pow(f, 1.05)) + .05, nb = 5 + Math.floor(rnd()*4);
    for (let j = 0; j < nb; j++){
      if (rnd() < .1) continue;
      const ang = j/nb*6.28 + rnd()*.7 + k*2.1, bias = 1 + .22*Math.cos(ang - sideBias);
      const len = R * (.7 + rnd()*.45) * bias, droop = kind ? .05 + rnd()*.25 : .3 + rnd()*.3 + (1 - f)*-.2;
      // each limb is a short fan of 3 needle sprays, the outer tips turning up a touch
      for (let q = 0; q < 3; q++){
        const l2 = len * (q ? .55 + rnd()*.2 : 1), off = q ? (q === 1 ? .5 : -.5) * (.35 + rnd()*.2) : 0, start = q ? len*(.35 + rnd()*.25) : 0;
        const g = frond(l2, (.08*l2 + .045)*(kind ? 2.1 : 2.3), kind); g.rotateZ(-droop);
        g.rotateY(off); g.translate(start, -start*Math.sin(droop)*.8, 0); g.rotateY(ang); g.translate(lean*y*1.5, y + (rnd()-.5)*.1, 0);
        const warm = rnd()*.12, tt = .82 + rnd()*.3;
        rgbPaint(g, (x, yy, z) => { const d = Math.min(1, Math.hypot(x - lean*yy*1.5, z) / (R + .1)), v = (.24 + d*.62) * tt; return [v*(1 + warm*.6), v*(1 + warm*.3), v*(1 - warm*.4)]; });
        foliage(g, y); parts.push(g); } } }
  const core = new T.ConeGeometry(kind ? .14 : .2, top - .6, 7); core.translate(lean*top*.75, (top - .6)/2 + .5, 0); rgbPaint(core, () => [.3, .3, .3]); parts.push(core);
  const tip = new T.ConeGeometry(.035, .5, 5); tip.translate(lean*top*1.5, top + .02, 0); rgbPaint(tip, () => [.95, 1, .85]); parts.push(tip);
  return merge(parts);
}
function broadleaf(sd){
  seed = 900 + sd*17; const parts = [];
  for (let i = 0; i < 26; i++){ const a = rnd()*6.28, r = Math.sqrt(rnd())*1.05, y = 2.0 + rnd()*1.7 - r*.35, s = .38 + rnd()*.32;
    const cx = Math.cos(a)*r, cz = Math.sin(a)*r, tt = .8 + rnd()*.35, tone = g => rgbPaint(g, (x, yy, z) => { const out = Math.min(1, Math.hypot(x, z)/1.4) * .5 + Math.min(1, (yy - 1.6)/2.6) * .5, v = (.4 + out*.75) * tt; return [v*1.15, v*1.02, v*.75]; });
    const core = new T.IcosahedronGeometry(s*.72, 0); core.scale(1, .8, 1); core.translate(cx, y, cz); foliage(core, y, cx, cz, .3); rgbPaint(core, () => [.3*tt, .27*tt, .2*tt]); parts.push(core);   // dark heart of the clump
    const q = [], dn = new T.Vector3(), t1 = new T.Vector3(), t2 = new T.Vector3();   // leaf sprays over its surface
    for (let k = 0; k < 44; k++){ const yy = 1 - (k + .5)/22, rr = Math.sqrt(Math.max(0, 1 - yy*yy)), th = k*2.39996 + i; dn.set(Math.cos(th)*rr, yy, Math.sin(th)*rr); t1.set(rnd() - .5, rnd() - .5, rnd() - .5).cross(dn).normalize(); t2.crossVectors(dn, t1).addScaledVector(dn, (rnd() - .5)*1.6).normalize(); const L = (.13 + rnd()*.11), w2 = L*(.32 + rnd()*.2), R = s*(.72 + rnd()*.42), o = [cx + dn.x*R, y + dn.y*R*.8, cz + dn.z*R];
      const P = (u, v) => [o[0] + t1.x*u + t2.x*v, o[1] + t1.y*u + t2.y*v, o[2] + t1.z*u + t2.z*v], A = P(-L, 0), B = P(0, w2), C = P(L, 0), E = P(0, -w2); q.push(...A, ...E, ...C, ...A, ...C, ...B); }
    const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(q, 3)); g.setAttribute('uv', new T.Float32BufferAttribute(new Float32Array(q.length/3*2), 2)); foliage(g, y, cx, cz, .3); tone(g); parts.push(g); }
  [[.6, 2.2, .3], [-.5, 2.4, -.2], [.1, 2.6, -.6]].forEach(([x, y, z]) => { const a = V(0, 1.4, 0), b = V(x, y, z), d = b.clone().sub(a), g = new T.CylinderGeometry(.03, .06, d.length(), 6); g.translate(0, d.length()/2, 0); g.applyMatrix4(new T.Matrix4().makeRotationFromQuaternion(new T.Quaternion().setFromUnitVectors(V(0,1,0), d.normalize()))); g.translate(0, 1.4, 0); rgbPaint(g, () => [.22, .17, .12]); parts.push(g); });
  return merge(parts);
}
const needleM = new T.MeshStandardMaterial({ color: new T.Color(0x1d2a1c).multiplyScalar(1.25), roughness: 1, vertexColors: true, side: T.DoubleSide }); Object.assign(needleM.defines, { THIN: '.45', NORIM: '' });
const leafM = new T.MeshStandardMaterial({ color: 0x3a3a1c, roughness: .95, vertexColors: true, side: T.DoubleSide }); Object.assign(leafM.defines, { THIN: '.8', NORIM: '' });
const barkM = PM(0x3b2a1c, 'bark', { r: 1, rp: [1, 3], ns: 1.4 });
const trunkG = new T.CylinderGeometry(.045, .13, 3.7, 9, 3); { const p = trunkG.attributes.position; for (let i = 0; i < p.count; i++){ const y = p.getY(i); if (y < -1.7){ p.setX(i, p.getX(i)*1.35); p.setZ(i, p.getZ(i)*1.35); } } trunkG.computeVertexNormals(); } trunkG.translate(0, 1.85, 0);
const trees = [];
seed = 7; for (let i = 0; i < 4000; i++) rnd(); // keep the forest layout stable
for (let i = 0; i < 60; i++){ const x = (rnd()-.5)*90, z = -11 - rnd()*26; const inSun = x > -6 && x < 12; trees.push([x, z, inSun ? .55 + rnd()*.25 : .9 + rnd()*1.1]); }
for (let i = 0; i < 26; i++){ const x = (rnd()-.5)*120, z = -36 - rnd()*8; trees.push([x, z, .9 + rnd()*.9]); }   // a ragged treeline before the fields
[[-9.5,-3,1.1],[-10.5,.5,1.3],[10,-3,1.2],[11,1,1],[-12.5,-6,1.25],[13,-5.5,1.15]].forEach(a => trees.push(a));
trees.forEach((t, i) => { if (streamR(t[0], t[1]) < 1.3){ const x = t[0]; t[1] = STREAM.z(x) - STREAM.half(x)*(1.35 + hash(i, 5, 59)*.25); } });   // none stands in the stream: those move to its far bank
const TK = [[0, 0], [1, 0], [2, 1], [3, 0], [4, 1]], temps = TK.map(([sd, k]) => conifer(sd, k)).concat([broadleaf(0), broadleaf(1)]);
const kindOf = (x, z, i) => (i < 86 && Math.abs(x) > 8 && hash(i, 3, 57) < .28) ? 5 + (i % 2) : i % 5;
const trunkI = new T.InstancedMesh(trunkG, barkM, trees.length); trunkI.receiveShadow = true;   // no tree casts: a low sun behind this many would put the whole camp in shade; the soft pools below ground them instead scene.add(trunkI);
temps.forEach((tg, ti) => { const list = trees.map((t, i) => [...t, i]).filter(([x, z, s, i]) => kindOf(x, z, i) === ti); if (!list.length) return; const im = new T.InstancedMesh(tg, ti > 4 ? leafM : needleM, list.length);
  list.forEach(([x, z, s, idx], i) => { dm.position.set(x, groundY(x, z) - .05, z); dm.rotation.set(0, hash(idx, ti, 51)*6.28, 0); dm.scale.set(s*(.9 + hash(idx, ti, 56)*.2), s*(.9 + hash(idx, ti, 52)*.25), s*(.9 + hash(idx, ti, 58)*.2)); dm.updateMatrix(); im.setMatrixAt(i, dm.matrix);
    const w = hash(idx, ti, 53); tint.setRGB(.88 + w*.22, .9 + hash(idx, ti, 54)*.18, .86 + hash(idx, ti, 55)*.14); im.setColorAt(i, tint); });
  im.castShadow = false; im.receiveShadow = true; scene.add(im); });
trees.forEach(([x, z, s], i) => { dm.position.set(x, groundY(x, z) - .05, z); dm.rotation.set(0, 0, 0); dm.scale.set(s, s, s); dm.updateMatrix(); trunkI.setMatrixAt(i, dm.matrix); });
// everything beyond them, out to the horizon: the same trees and grass as cards (scene-fx.js)
const meadow = [clump(8, .1, .2, .013, .12, 0), clump(6, .2, .34, .012, .25, 3), clump(7, .12, .26, .011, .5, 1)];
const woods = await makeWoods({ renderer, scene, Q, SUN, trees: temps.map((g, i) => ({ g, m: i > 4 ? leafM : needleM })), trunk: trunkG, barkM, grass: meadow, grassM, groundY, noise2: (x, z) => fbm(x + 500, z + 500, 1e6, 3, 35)/2, hash: (x, y, s) => hash(x, y, s)/2 });   // the scene's noise runs 0..2
scene.add(woods);
seed = 4242;
// stones and a few reeds at the pond's edge (their own random sequence, so the camp's stays put)
const wetM = [0x54493c, 0x473d32].map(c => W.wetStone(PM(c, 'stone', { r: .85, rp: [.8, .5], ns: .6, grime: .7 }))), reeds = new T.Group(); scene.add(reeds);
{ const keep = seed; seed = 991;
  for (let i = 0; i < 17; i++){ const a = i/17*6.283 + (rnd() - .5)*.5, far = Math.sin(a) < 0, sz = (far ? .045 : .035) + rnd()*rnd()*.065, k = i % 5 === 0 ? .55 : .94 + rnd()*.14, g = new T.IcosahedronGeometry(1, 3), p = g.attributes.position;
    for (let j = 0; j < p.count; j++){ const x = p.getX(j), y = p.getY(j), z = p.getZ(j), d = .76 + fbm(x*1.3 + i*7, y*1.3 + z, 1e6, 3, 120 + i)*.52; p.setXYZ(j, x*d, y*d*.6, z*d); } smooth(g);
    const u = Math.cos(a), v = Math.sin(a), e = pondR(POND.x + u*POND.rx, POND.z + v*POND.rz), x = POND.x + u*POND.rx/e*k, z = POND.z + v*POND.rz/e*k; g.scale(sz*(.9 + rnd()*.5), sz, sz*(.8 + rnd()*.4)); const o = mesh(g, wetM[i % 2], x, pond.bank(x, z) + sz*.16, z); o.rotation.y = rnd()*6.28; }
  const bl = new T.InstancedMesh(clump(7, .28, .52, .012, .2, 1), grassM, 13); for (let i = 0; i < 13; i++){ const a = (i < 8 ? 2.25 + i*.11 : .02 + (i - 8)*.11) + rnd()*.1, u = Math.cos(a), v = Math.sin(a), e = pondR(POND.x + u*POND.rx, POND.z + v*POND.rz), k = 1.02 + rnd()*.2, x = POND.x + u*POND.rx/e*k, z = POND.z + v*POND.rz/e*k; dm.position.set(x, pond.bank(x, z), z); dm.rotation.set(0, rnd()*6.28, 0); dm.scale.setScalar(.6 + rnd()*.6); dm.updateMatrix(); bl.setMatrixAt(i, dm.matrix); tint.setRGB(.8, .95, .7); bl.setColorAt(i, tint); }
  bl.receiveShadow = true; reeds.add(bl);
  // the stream's banks: stones half in the water and tufts of taller reeds, mostly on the far side
  for (let i = 0; i < 34; i++){ const x = -27 + i*1.7 + (rnd() - .5)*1.6, far = rnd() < .6, sz = .13 + rnd()*rnd()*.3, z = STREAM.z(x) + (far ? -1 : 1)*STREAM.half(x)*(.9 + rnd()*.16), g = new T.IcosahedronGeometry(1, 2), p = g.attributes.position;
    for (let j = 0; j < p.count; j++){ const a = p.getX(j), y = p.getY(j), b = p.getZ(j), d = .76 + fbm(a*1.3 + i*5, y*1.3 + b, 1e6, 3, 160 + i)*.52; p.setXYZ(j, a*d, y*d*.6, b*d); } smooth(g); g.scale(sz*(1 + rnd()*.7), sz, sz); mesh(g, wetM[i % 2], x, groundY(x, z) + sz*.2, z).rotation.y = rnd()*6.28; }
  const sr = new T.InstancedMesh(clump(9, .4, .8, .02, .25, 3), grassM, 130); for (let i = 0; i < 130; i++){ const tuft = Math.floor(rnd()*30), x = -30 + tuft*2 + hash(tuft, 1, 62)*1.4 + (rnd() - .5)*1.3, far = hash(tuft, 2, 62) < 1.45, z = STREAM.z(x) + (far ? -1 : 1)*STREAM.half(x)*(1 + rnd()*.22); dm.position.set(x, groundY(x, z) - .02, z); dm.rotation.set(0, rnd()*6.28, 0); dm.scale.setScalar(.7 + rnd()*.7); dm.updateMatrix(); sr.setMatrixAt(i, dm.matrix); const k = .7 + rnd()*.4; tint.setRGB(k*1.05, k*1.1, k*.75); sr.setColorAt(i, tint); }
  sr.receiveShadow = true; scene.add(sr); seed = keep; }

// ---------- tent (behind the power station) ----------
const tent = group('tent', -1.5, 0, -3.7);
const canvasM = PM(0xb9652b, 'fabric', { r: .92, side: T.DoubleSide, rp: [5, 4], ns: .7, thin: .4 });
const flyM = PM(0x8a4a22, 'fabric', { r: .82, side: T.DoubleSide, rp: [5.5, 4.5], ns: .7, thin: .35 });
const flapM = PM(0xc8783a, 'fabric', { r: .92, side: T.DoubleSide, rp: [2.5, 2.5], ns: .7, thin: .4 });
// a two-person A-frame: body 1.4 m wide x 2.0 m long, ridge 1.22 m; the rain fly over it is 1.52 x 2.12 x 1.3 m
const TW = .7, TH = 1.22, TL = 2.0, FW = .76, FH = 1.3, FL = 2.12;
const DW = TW*.457, DH = TH*.79, CW = TW*.476, CH = TH*.813;   // door, and the cut in the front panel around it
function panel(W, H, L, side, y0, sag, mat){ const g = new T.PlaneGeometry(1, 1, 30, 16), p = g.attributes.position, nl = Math.hypot(H, W), nx = side*H/nl, ny = W/nl;
  for (let i = 0; i < p.count; i++){ const u = p.getX(i) + .5, v = p.getY(i) + .5; const s = sag * Math.sin(Math.PI*u) * Math.pow(Math.sin(Math.PI*Math.min(1, v*1.05)), .8) + (fbm(u*5, v*4, 1e6, 3, 61 + side) - .5) * .014 * Math.sin(Math.PI*v);
    p.setXYZ(i, side*W*(1 - v) - nx*s, y0 + H*v - ny*s, -L/2 + L*u); }
  g.computeVertexNormals(); return mesh(g, mat, 0, 0, 0, tent); }
panel(TW, TH, TL, 1, 0, .055, canvasM); panel(TW, TH, TL, -1, 0, .055, canvasM);
const triS = new T.Shape(); triS.moveTo(-TW, 0); triS.lineTo(0, TH); triS.lineTo(TW, 0); triS.lineTo(-TW, 0);
mesh(new T.ShapeGeometry(triS), canvasM, 0, 0, -TL/2, tent);
const doorS = new T.Shape(); doorS.moveTo(-DW, 0); doorS.lineTo(0, DH); doorS.lineTo(DW, 0);
const frontS = new T.Shape(); frontS.moveTo(-TW, 0); frontS.lineTo(0, TH); frontS.lineTo(TW, 0); frontS.lineTo(CW, 0); frontS.lineTo(0, CH); frontS.lineTo(-CW, 0); frontS.lineTo(-TW, 0);
mesh(new T.ShapeGeometry(frontS), canvasM, 0, 0, TL/2, tent);
mesh(new T.ShapeGeometry(doorS), M(0x1c120a, 1), 0, .001, TL/2 - .02, tent);
// bug-mesh inner door, half unzipped, and the outer flap tied back
mesh(new T.ShapeGeometry(doorS), new T.MeshStandardMaterial({ color: 0x0c0806, transparent: true, opacity: .55, side: T.DoubleSide, roughness: 1 }), 0, .001, TL/2 - .01, tent).scale.set(.98, .62, 1);
const flap = mesh(new T.ShapeGeometry(doorS), flapM, DW*.62, .001, TL/2 + .05, tent); flap.rotation.y = -1.1;
const zipM = M(0x2a1a10, .6);
rod(V(-CW, 0, TL/2 + .015), V(0, CH, TL/2 + .015), .007, zipM, tent); rod(V(CW, 0, TL/2 + .015), V(0, CH, TL/2 + .015), .007, zipM, tent);
box(.02, .035, .01, M(0xb8b0a0, .3, .9), -CW*.48, CH*.475, TL/2 + .022, tent).rotation.z = -.39;
tube([V(TW*.59, .17, TL/2 + .15), V(TW*.69, .45, TL/2 + .09), V(TW*.63, .73, TL/2 + .02)], .009, M(0xd8c7a6, .9), tent, 12);
// rain fly with sagging panels, ridge seam and guy-out tabs
panel(FW, FH, FL, 1, -.04, .04, flyM); panel(FW, FH, FL, -1, -.04, .04, flyM);
tube([V(0, FH - .035, -FL/2), V(0, FH - .045, 0), V(0, FH - .035, FL/2)], .011, M(0x5e3216, .8), tent, 20);
// bathtub floor
box(TW*2 + .04, .05, TL + .04, M(0x3b2a1e, .8), 0, .025, 0, tent);
// lantern hanging inside
const lantern = new T.PointLight(0xffb45a, 3.2, 4.5, 2); lantern.position.set(0, .58, .25); tent.add(lantern);
const lamp = cyl(.045, .045, .1, new T.MeshBasicMaterial({ color: 0xffd38a }), 0, .64, .38, tent, 14); lamp.userData.keep = true;
cyl(.05, .035, .025, M(0x2a2a2a, .4, .7), 0, .7, .38, tent, 14); cyl(.05, .05, .02, M(0x2a2a2a, .4, .7), 0, .58, .38, tent, 14);
rod(V(0, .71, .38), V(0, TH - .08, .25), .003, M(0x222222, .5), tent);
// poles, guy lines and stakes
const poleM = M(0x8d8d8d, .3, .85), rope = M(0xd8c7a6, .9), stakeM = M(0xaaaaaa, .35, .85);
cyl(.015, .015, FH, poleM, 0, FH/2, FL/2 + .01, tent, 10); cyl(.015, .015, FH, poleM, 0, FH/2, -FL/2 - .01, tent, 10);
cyl(.021, .021, .03, M(0x222222, .6), 0, FH, FL/2 + .01, tent, 10);
function stake(sx, sz, top){ rod(top, V(sx, .02, sz), .003, rope, tent, 5); const s = cyl(.007, .004, .22, stakeM, sx, .06, sz, tent, 6); s.rotation.set((sz > 0 ? -.35 : .35), 0, (sx > 0 ? .25 : -.25)); const h = mesh(new T.TorusGeometry(.016, .004, 6, 12, Math.PI*1.2), stakeM, sx, .16, sz, tent); h.rotation.y = 1.2; }
const kx = FW/1.2, kz = FL/2.56;
[[-1,-1,-1.8,-1.9],[1,-1,1.75,-1.95],[-1,1,-1.45,1.72],[1,1,1.3,1.55]].forEach(([x, z, sx, sz]) => stake(sx*kx, sz*kz, V(x*FW*.58, FH*.42, z*FL/2)));
stake(0, 2.1*kz, V(0, FH, FL/2 + .01)); stake(0, -2.15*kz, V(0, FH, -FL/2 - .01));


// ---------- power station ----------
const S0 = scene.children.length;
const bat = group('battery', -2.7, 0, -1.65);
const batM = PM(0x2f3a33, 'plastic', { r: .5, m: .1, rp: [7, 7], ns: .3, grime: .16 }), batD = PM(0x1c221e, 'plastic', { r: .55, rp: [7, 7], ns: .3, grime: .16 });
rbox(.56, .34, .32, .03, batM, 0, .17, 0, bat);
rbox(.58, .03, .34, .012, batD, 0, .015, 0, bat); rbox(.54, .03, .3, .012, batD, 0, .345, 0, bat);
const hb = mesh(new T.TorusGeometry(.13, .018, 10, 28, Math.PI), batD, 0, .36, 0, bat);
rbox(.07, .04, .05, .01, batD, -.13, .375, 0, bat); rbox(.07, .04, .05, .01, batD, .13, .375, 0, bat);
const lcd = tex(256, 128, (g, w, h) => { g.fillStyle = '#0d1a12'; g.fillRect(0,0,w,h); g.fillStyle = '#5cf59a'; g.font = '700 54px sans-serif'; g.fillText('86%', 14, 64); g.font = '600 17px sans-serif'; g.fillText('IN    0 W', 16, 96); g.fillText('OUT 214 W', 120, 96); g.fillText('7.4 H', 150, 40); g.strokeStyle = '#5cf59a'; g.lineWidth = 3; g.strokeRect(150, 50, 76, 22); g.fillRect(226, 56, 6, 10); g.fillRect(154, 54, 58, 14); });
rbox(.2, .1, .012, .006, M(0x101010, .3), -.13, .23, .162, bat);
const lcdScr = mesh(new T.PlaneGeometry(.18, .085), new T.MeshBasicMaterial({ map: lcd, toneMapped: false }), -.13, .23, .169, bat); lcdScr.userData.keep = true;
rbox(.2, .12, .006, .004, M(0x232a26, .6), .12, .11, .161, bat);
[[.07,.13],[.17,.13]].forEach(([x, y]) => { cyl(.03, .03, .008, M(0x101010, .5), x, y - .02, .164, bat, 18).rotation.x = Math.PI/2; box(.006, .016, .004, M(0x000000, 1), x - .009, y - .015, .169, bat); box(.006, .016, .004, M(0x000000, 1), x + .009, y - .015, .169, bat); });
[.04, .08, .12, .16, .2].forEach(x => box(.018, .007, .004, M(0x050505, 1), x - .02, .2, .164, bat));
cyl(.014, .014, .01, M(0x111111, .3, 0, { emissive: 0x9cf0ff, emissiveIntensity: 1.4 }), -.22, .1, .165, bat, 16).rotation.x = Math.PI/2;
for (let i = 0; i < 7; i++) box(.006, .2, .012, batD, .282, .17, -.12 + i*.04, bat);
for (let i = 0; i < 7; i++) box(.006, .2, .012, batD, -.282, .17, -.12 + i*.04, bat);


const S1 = scene.children.length;
// ---------- bookshelf (two shelves) + record player + records ----------
// occlusion map for the back of a shelf unit: each compartment (bottom, top as shares of the height) darkens into its corners
function nook(base, rows){ if (!Q.ao) return base; const m = base.clone(); Object.assign(m.defines, base.defines); m.userData = {}; const t = tex(128, 256, (g, w, h) => { const im = g.createImageData(w, h); for (let y = 0; y < h; y++) for (let x = 0; x < w; x++){ const v = 1 - y/h, u = x/w, r = rows.find(([a, b]) => v >= a && v <= b); let k = .25;
    if (r){ const e = d => 1 - Math.exp(-Math.max(0, d)*9); k = .25 + .75*e(Math.min(u, 1 - u))*e((r[1] - v)*.8)*e((v - r[0])*1.6); } const i = (y*w + x)*4; im.data[i] = im.data[i+1] = im.data[i+2] = k*255; im.data[i+3] = 255; } g.putImageData(im, 0, 0); });
  t.colorSpace = T.NoColorSpace; m.aoMap = t; return m; }
const shelf = group('shelf', -3.5, 0, -1.0);
const wood = PM(0x6f4522, 'wood', { r: .62, rp: [1.6, 1.6] }), woodD = PM(0x4d2f17, 'wood', { r: .75, rp: [1.6, 1.6] });
rbox(.05, 1, .42, .008, wood, -.66, .5, 0, shelf); rbox(.05, 1, .42, .008, wood, .66, .5, 0, shelf);
rbox(1.39, .05, .44, .008, wood, 0, 1.0, 0, shelf); rbox(1.27, .04, .4, .006, wood, 0, .52, 0, shelf); rbox(1.27, .06, .4, .006, wood, 0, .06, 0, shelf);
box(1.32, .95, .015, nook(woodD, [[.06, .5], [.55, 1]]), 0, .52, -.2, shelf);
rbox(1.27, .05, .02, .006, woodD, 0, .012, .19, shelf);
// Five real books, shown face-out like a display shelf (no spine photos exist, so spines and page edges are plain:
// the spine in the cover's main colour, the pages off-white, no invented text). Sizes are the editions' trim sizes;
// thickness comes from page count (pages / paper PPI, plus covers).
const pagesM = new T.MeshStandardMaterial({ color: 0xece5d3, roughness: .92 });
const BOOK = {   // width, height, thickness (m), cover's main colour
  ddia:     [.1778, .2334, .0318, 0xffffff],   // O'Reilly 2017, 7 x 9.19 in, 624 pp
  agents:   [.1778, .2334, .0183, 0xffffff],   // O'Reilly 2025, 7 x 9.19 in, 352 pp
  meridian: [.1321, .2032, .0203, 0x261e20],   // Vintage International, 5.2 x 8 in, 368 pp
  bell:     [.1397, .2134, .0279, 0x0c160b],   // Scribner, 5.5 x 8.4 in, about 480 pp
  eden:     [.1372, .2134, .0330, 0xffffff]    // Penguin, 5.4 x 8.4 in, 601 pp
};
const SH = { x: -3.5, z: -1.0 }, BACK = -.1925;   // shelf origin; front face of its back panel (shelf-local z)
// a book stands on its bottom-back edge (x, y0, zp, shelf-local) and leans back by `lean` degrees; front cover faces +z
function book(id, x, y0, zp, lean, ry = 0){
  const [w, h, d, main] = BOOK[id], g = group(id, SH.x + x, y0, SH.z + zp); g.rotation.y = ry;
  const tilt = new T.Group(); tilt.rotation.x = -lean*Math.PI/180; g.add(tilt);
  const spine = new T.MeshStandardMaterial({ color: main, roughness: .55 });
  // BoxGeometry faces: +x fore-edge, -x spine, +y top, -y bottom, +z front cover, -z back cover
  box(w, h, d, [pagesM, spine, pagesM, pagesM, art('book_' + id, .42), spine], 0, h/2, d/2, tilt);
  return g; }
const leanBack = (h, deg) => h*Math.sin(deg*Math.PI/180);   // how far the top moves back
// top shelf (on the board at y .54): DDIA standing against the back, the AI Agents book leaning at 20 degrees
book('ddia', -.27, .54, BACK + leanBack(.2334, 3), 3);
book('agents', .15, .54, BACK + leanBack(.2334, 20), 20);
// bottom shelf (on the board at y .09): three face-out, overlapping, the front one tipped back against the middle one
book('meridian', -.25, .09, BACK + leanBack(.2032, 3), 3);
const bellZ = BACK + leanBack(.2032, 3) + .0203 + .002;
book('bell', -.13, .09, bellZ, 3);
const bellFrontTop = bellZ - leanBack(.2134, 3) + .0279;
book('eden', -.02, .09, bellFrontTop + leanBack(.2134, 12) + .001, 12, -.06);


const player = group('player', -3.72, 1.025, -1.02);
const plinthM = PM(0x7a4b26, 'wood', { r: .38, rp: [1, 1] });
rbox(.5, .085, .38, .012, plinthM, 0, .043, 0, player);
[[-.22,-.16],[.22,-.16],[-.22,.16],[.22,.16]].forEach(([x, z]) => cyl(.018, .022, .014, M(0x111111, .6), x, -.004, z, player, 12));
cyl(.16, .16, .012, M(0xbdbdbd, .25, .9), -.06, .092, 0, player, 48);
const vinylTex = tex(512, 512, (g, w, h) => { g.fillStyle = '#0b0b0b'; g.fillRect(0,0,w,h); for (let r = 80; r < 252; r += 1.5){ g.strokeStyle = `rgba(255,255,255,${.02 + hash(r*10|0, 1, 81)*.05})`; g.lineWidth = .8; g.beginPath(); g.arc(256, 256, r, 0, 7); g.stroke(); } g.strokeStyle = 'rgba(255,255,255,.12)'; [140, 190].forEach(r => { g.lineWidth = 2; g.beginPath(); g.arc(256, 256, r, 0, 7); g.stroke(); });
  g.fillStyle = '#e08a3c'; g.beginPath(); g.arc(256, 256, 74, 0, 7); g.fill(); g.fillStyle = '#2a1608'; g.font = '600 16px Besley'; g.textAlign = 'center'; g.fillText('SIDE A', 256, 230); g.fillRect(206, 270, 100, 2); });
const vinyl = mesh(new T.CylinderGeometry(.152, .152, .004, 64), [M(0x0d0d0d, .3), new T.MeshStandardMaterial({ map: vinylTex, roughness: .32, metalness: .15 }), M(0x0d0d0d, .3)], -.06, .1, 0, player);
cyl(.004, .004, .03, M(0xcccccc, .2, .95), -.06, .11, 0, player, 10);
const armBase = cyl(.03, .034, .03, M(0x9a9a9a, .28, .85), .17, .1, -.12, player, 20);
cyl(.012, .012, .05, M(0x777777, .3, .85), .17, .13, -.12, player, 12);
tube([V(.17, .145, -.12), V(.14, .145, -.02), V(.08, .14, .06), V(.04, .135, .09)], .0045, M(0xd7d7d7, .2, .95), player, 24);
rod(V(.17, .145, -.12), V(.185, .145, -.18), .005, M(0xd7d7d7, .2, .95), player);
cyl(.016, .016, .03, M(0x2a2a2a, .4, .7), .186, .145, -.19, player, 16).rotation.x = Math.PI/2;
rbox(.024, .01, .04, .003, M(0x111111, .5), .035, .132, .1, player).rotation.y = .5;
cyl(.006, .006, .03, M(0x666666, .4, .7), .2, .105, .0, player, 8); box(.03, .006, .012, M(0x111111, .6), .2, .12, .0, player);
box(.012, .006, .06, M(0x1a1a1a, .5), .2, .087, .12, player); box(.016, .01, .01, M(0xdddddd, .3, .8), .2, .092, .13, player);
box(.04, .012, .04, M(0x111111, .4, 0, { emissive: 0x3fe07a, emissiveIntensity: 1 }), .2, .092, .17, player);
cyl(.012, .012, .01, M(0x888888, .3, .8), -.2, .09, .16, player, 14); cyl(.012, .012, .01, M(0x888888, .3, .8), -.16, .09, .16, player, 14);
// dust cover, propped open
const lid = new T.Group(); lid.position.set(0, .088, -.19); lid.rotation.x = -1.2; player.add(lid);
mesh(rboxG(.5, .012, .38, .004), new T.MeshStandardMaterial({ color: 0xffffff, transparent: true, opacity: .16, roughness: .05, metalness: .1, depthWrite: false }), 0, 0, .19, lid).castShadow = false;
// a 12-inch LP sleeve (0.314 m square, card about 3 mm), real cover art on the front
function sleeve(id, x, y, z, rotY, rotX){ const g = group(id, x, y, z); const edge = PM(0x2a2a2a, 'paper', { r: .8 }); const m = [edge, edge, edge, edge, art('album_' + id, .55), PM(0x1d1d1d, 'paper')]; box(.314, .314, .006, m, 0, .157, 0, g); g.rotation.set(rotX, rotY, 0); return g; }
sleeve('alfredo', -3.28, 1.03, -1.14, -.08, -.16);
sleeve('bbb', -3.0, 1.03, -1.14, .06, -.2);
// two wooden record crates on the ground beside the shelf, with four more records propped against them
const CX = 1.16, CZ = .94;   // shelf-local; after the shelf is moved beside the chairs this is just right of the cooler
// the ground's height under a shelf-local spot, once the shelf stands where it ends up (see relocate below)
const floorAt = (x, z) => { const c = Math.cos(-.38), s = Math.sin(-.38); return Math.max(...[-.16, 0, .16, .3].map(d => meshY(2.85 + (x + d)*c + z*s, .1 - (x + d)*s + z*c))); };
for (const dx of [0, .96]){ const crate = new T.Group(); crate.position.set(SH.x + CX + dx, floorAt(CX + dx, CZ + .17) - .004, SH.z + CZ); scene.add(crate);
  const slat = PM(0x8a5a30, 'wood', { r: .8, rp: [1, .5] });
  [[0, .14, .17, .36, .28, .016], [0, .14, -.17, .36, .28, .016], [-.172, .14, 0, .016, .28, .34], [.172, .14, 0, .016, .28, .34], [0, .008, 0, .36, .016, .34]].forEach(([x, y, z, w, h, d]) => box(w, h, d, slat, x, y, z, crate));
  for (let i = 0; i < 14; i++) box(.006, .3, .3, M(i % 3 ? 0x141414 : 0x2a1d14, .7), -.14 + i*.02, .17, -.005, crate);   // records filed inside
  }
// each leans back until it rests on the crate's top front edge (crate front at z +.678, rim at .288 m)
// and has its disc slid halfway out, so the grooves and half the label show
const disc = (color, ink) => { const face = new T.MeshStandardMaterial({ roughness: .3, metalness: .15, map: tex(512, 512, (g, w, h) => { g.drawImage(vinylTex.image, 0, 0); g.fillStyle = color; g.beginPath(); g.arc(256, 256, 78, 0, 7); g.fill(); g.strokeStyle = ink; g.lineWidth = 2; g.beginPath(); g.arc(256, 256, 68, 0, 7); g.stroke(); g.fillStyle = ink; for (let i = 0; i < 4; i++) g.fillRect(274, 226 + i*17, 40 - (i % 2)*13, 4); g.fillStyle = '#0a0a0a'; g.beginPath(); g.arc(256, 256, 6, 0, 7); g.fill(); }) }); return [M(0x0d0d0d, .3), face, face]; };
[['boniver', -.24, .27, .05, '#6f8a78', '#16211b'], ['quietheavydreams', .24, .28, -.03, '#e6dfcf', '#1d1a16'], ['mechanicalbull', .72, .27, .04, '#b8321f', '#f4d9a0'], ['haveaniceday', 1.2, .28, -.04, '#1f7a4c', '#f3e6cc']].forEach(([id, x, z, ry, color, ink]) => {
  const g = sleeve(id, SH.x + CX + x, floorAt(CX + x, CZ + z) + .002, SH.z + CZ + z, ry, -.3); mesh(new T.CylinderGeometry(.15, .15, .003, 72), disc(color, ink), .15, .157, 0, g).rotation.set(Math.PI/2, 0, 0); });

const S2 = scene.children.length;
// ---------- antique shelf, right beside the bookshelf ----------
// On top: three framed film posters and two CGC slabs. Inside, one theme per section: Canada at war (top), watches
// (middle), early computing (bottom). Every picture is a photo or scan of the real item (assets/scene/antiques, CREDITS.md).
const AX = -4.72, AZ = -1.0, ant = group('antiques', AX, 0, AZ);
const dark = PM(0x4a2c14, 'wood', { r: .55, rp: [1.4, 1.4] }), brass = PM(0xb08d3c, 'metal', { r: .32, m: .85 });
const TOP = 1.34, FLOORS = [.075, .5, .92];   // top board and the three section floors
rbox(.04, 1.32, .36, .006, dark, -.4, .66, 0, ant); rbox(.04, 1.32, .36, .006, dark, .4, .66, 0, ant); rbox(.88, .04, .38, .006, dark, 0, 1.32, 0, ant);
rbox(.78, .05, .34, .005, dark, 0, .05, 0, ant); rbox(.78, .03, .34, .005, dark, 0, .485, 0, ant); rbox(.78, .03, .34, .005, dark, 0, .905, 0, ant); box(.8, 1.28, .015, nook(PM(0x2d1a0b, 'wood', { r: .8 }), [[.04, .355], [.38, .69], [.71, .98]]), 0, .67, -.17, ant);

const antArt = (k, r = .5, o = {}) => new T.MeshStandardMaterial(Object.assign({ map: antTex[k], roughness: r, roughnessMap: smudge() }, o));
const at = (id, x, y, z, ry = 0) => { const g = group(id, AX + x, y, AZ + z); g.rotation.y = ry; return g; };
const clearM = new T.MeshStandardMaterial({ color: 0xffffff, transparent: true, opacity: .16, roughness: .06, metalness: .1, depthWrite: false });
const frameM = M(0x17120d, .35, .2), goldM = M(0xd9a441, .24, 1), steelM = M(0xc4c8cc, .3, 1), feltM = PM(0x2a1712, 'fabric', { r: 1, rp: [2, 2] }), blackM = M(0x0c0c0c, .5);
// a picture in a slim frame, standing on its bottom edge and leaning back on a strut
function framed(id, k, w, h, x, y, z, o = {}){ if (!antTex[k]) return; const g = at(id, x, y, z, o.ry), t = new T.Group(), b = o.b || .009; t.rotation.x = -(o.lean === undefined ? .1 : o.lean); g.add(t);
  [[0, b/2, w + b*2, b], [0, h + b*1.5, w + b*2, b], [-(w + b)/2, h/2 + b, b, h], [(w + b)/2, h/2 + b, b, h]].forEach(([fx, fy, fw, fh]) => rbox(fw, fh, .014, .0025, o.frame || frameM, fx, fy, .002, t));
  box(w + b, h + b, .004, frameM, 0, h/2 + b, -.005, t); mesh(new T.PlaneGeometry(w, h), antArt(k, .55), 0, h/2 + b, 0, t); if (o.strut !== false) rod(V(0, h*.62, -.007), V(0, .002, -h*.3 - .01), .003, frameM, t, 6); return g; }
framed('fmj', 'poster_fmj', .162, .243, -.335, TOP, .02, { ry: .06 });
framed('starwars', 'poster_starwars', .162, .243, -.147, TOP, .02);
framed('superman', 'poster_superman', .162, .245, .041, TOP, .02);
// the slab photo already shows the case, label and comic: it sits on a clear acrylic block on a small easel foot
function slab(id, k, w, h, x){ if (!antTex[k]) return; const g = at(id, x, TOP, .03, -.05), t = new T.Group(); t.rotation.x = -.1; t.position.y = .008; g.add(t);
  mesh(new T.PlaneGeometry(w, h), antArt(k, .3), 0, h/2, .0045, t); rbox(w, h, .008, .003, M(0x15161a, .3), 0, h/2, 0, t); rbox(w + .004, h + .004, .013, .004, clearM, 0, h/2, 0, t).castShadow = false;
  rbox(w*.7, .008, .07, .003, blackM, 0, .004, -.012, g); rod(V(0, h*.5, -.006), V(0, 0, -h*.26), .003, blackM, t, 6); }
slab('ms5', 'slab_ms5', .148, .243, .216); slab('asm129', 'slab_asm129', .152, .243, .376);

// ---------- section 1: Canada at war ----------
framed('ddaymap', 'dday_map', .27, .2444, -.235, FLOORS[2], -.1, { lean: .08, strut: false, b: .01 });
framed('bond', 'bond', .2, .2675, .022, FLOORS[2], -.1, { lean: .08, strut: false, b: .008 });
rbox(.24, .12, .09, .005, dark, .255, FLOORS[2] + .06, -.095, ant);   // riser
if (antTex.osborn_vc){ const g = at('osborn', .255, FLOORS[2] + .12, -.1), t = new T.Group(); t.rotation.x = -.14; g.add(t);   // court-mounted set, 17 x 11 cm, on a velvet board
  rbox(.215, .15, .012, .004, frameM, 0, .075, 0, t); box(.2, .135, .002, PM(0x3a1a20, 'fabric', { r: 1, rp: [2, 2] }), 0, .075, .0065, t); mesh(new T.PlaneGeometry(.17, .1103), antArt('osborn_vc', .5, { alphaTest: .5 }), 0, .075, .0095, t); }
framed('note5', 'note', .153, .0723, .255, FLOORS[2], -.032, { lean: .16, b: .006, frame: goldM, strut: false });

// ---------- section 2: watches, modelled in millimetres at twice life size ----------
// Case sizes, metals and dials follow Heritage Auctions lots: Royal Oak 5402ST (5540-54153), Tank Louis (5556-54046),
// Waltham 14k (21160-12091). Each watch faces +z with 12 o'clock up.
const MM = .002, ROM = ['XII', 'I', 'II', 'III', 'IIII', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI'];
const dialTex = draw => { const t = tex(1024, 1024, g => { g.translate(512, 512); draw(g); }); t.anisotropy = ANISO; return t; };
const polyShape = pts => { const s = new T.Shape(); pts.forEach(([x, y], i) => i ? s.lineTo(x, y) : s.moveTo(x, y)); s.closePath(); return s; };
const extr = (s, d, bv) => new T.ExtrudeGeometry(s, { depth: d, bevelEnabled: true, bevelThickness: bv, bevelSize: bv, bevelOffset: -bv, bevelSegments: 2, curveSegments: 48 });
const hand = (pts, m, deg, z, p) => { const o = mesh(new T.ExtrudeGeometry(polyShape(pts), { depth: .15, bevelEnabled: false }), m, 0, 0, z, p); o.rotation.z = -deg*Math.PI/180; return o; };
const blueM = M(0x16307a, .22, .7), brushM = PM(0xb9bdc1, 'metal', { r: .38, m: 1 }), HOUR = 305, MIN = 54;   // 10:09
// closed loop behind the watch head, for a bracelet or strap around the display cushion
const loopOf = half => new T.CatmullRomCurve3([...half, ...half.slice(0, -1).reverse().map(([y, z]) => [-y, z])].map(([y, z]) => V(0, y, z)));
const loopRO = loopOf([[21, 2], [25.5, -4], [27.5, -15], [25, -30], [15, -40], [0, -43]]), loopTank = loopOf([[13, 2.6], [17.5, -1.5], [20.4, -11], [19, -22], [11.5, -30.5], [0, -33.5]]);
function around(loop, n, u0, fn){ for (let i = 0; i < n; i++){ const u = u0 + (1 - 2*u0)*(i + .5)/n, c = loop.getPointAt(u), t = loop.getTangentAt(u), g = new T.Group(); g.position.copy(c); g.rotation.x = Math.atan2(t.z, t.y); fn(g, Math.abs(u - .5)*2); } }
function watchStand(id, x, cu = [24.4, 20.5, -20, 36]){ const g = at(id, x, FLOORS[1], -.02); rbox(.15, .016, .13, .005, dark, 0, .008, -.01, g); rbox(.075, .07, .06, .006, dark, 0, .05, -.035, g);
  const w = new T.Group(); w.position.set(0, .085 + ((cu ? cu[0] : 24) + 3)*MM, .012); w.rotation.x = -.2; w.scale.setScalar(MM); g.add(w);
  if (cu){ const c = cyl(1, 1, cu[3], feltM, 0, 0, cu[2], w, 40); c.rotation.z = Math.PI/2; c.scale.set(cu[0], 1, cu[1]); } return [g, w]; }
{ // Audemars Piguet Royal Oak: tonneau case, octagonal bezel with eight hexagonal screws, black Tapisserie dial, integrated bracelet
  const [, w] = watchStand('royaloak', -.23), oct = a => Array.from({ length: 8 }, (_, i) => { const t = (22.5 + 45*i)*Math.PI/180, r = a/Math.cos(Math.PI/8); return [Math.cos(t)*r, Math.sin(t)*r]; });
  mesh(extr(polyShape([[-12.5, 21.5], [12.5, 21.5], [18.2, 13], [19.5, 7], [19.5, -7], [18.2, -13], [12.5, -21.5], [-12.5, -21.5], [-18.2, -13], [-19.5, -7], [-19.5, 7], [-18.2, 13]]), 4.2, .7), brushM, 0, 0, 0, w);
  mesh(extr(polyShape(oct(18.1)), .8, .2), blackM, 0, 0, 4.2, w);
  const bz = polyShape(oct(17.7)); bz.holes.push(new T.Path().absarc(0, 0, 14.4, 0, 7, true)); mesh(extr(bz, 2, .5), brushM, 0, 0, 5, w); mesh(new T.TorusGeometry(14.5, .28, 8, 80), steelM, 0, 0, 7, w);
  for (let i = 0; i < 8; i++){ const a = (22.5 + 45*i)*Math.PI/180, sx = Math.cos(a)*16.55, sy = Math.sin(a)*16.55, sc = cyl(1.35, 1.35, .5, steelM, sx, sy, 7.45, w, 6); sc.rotation.x = Math.PI/2; box(2.1, .3, .1, blackM, sx, sy, 7.72, w).rotation.z = a + Math.PI/2; }
  const dt = dialTex(g => { g.fillStyle = '#15181d'; g.fillRect(-512, -512, 1024, 1024); for (let i = -40; i < 40; i++) for (let j = -40; j < 40; j++){ const x = i*13, y = j*13; g.fillStyle = '#272c34'; g.fillRect(x + 2, y + 2, 9, 9); g.fillStyle = '#39404a'; g.fillRect(x + 2, y + 2, 9, 2); }
    g.fillStyle = '#15181d'; g.beginPath(); g.arc(0, 0, 512, 0, 7); g.arc(0, 0, 452, 0, 7, true); g.fill(); g.fillStyle = '#e9ecee'; for (let i = 0; i < 60; i++){ g.save(); g.rotate(i*Math.PI/30); g.fillRect(-2, -490, i % 5 ? 4 : 7, 20); g.restore(); }
    g.fillStyle = '#15181d'; g.fillRect(-190, -262, 380, 78); g.fillStyle = '#eef0f1'; g.textAlign = 'center'; g.font = '600 40px Besley, serif'; g.fillText('AUDEMARS PIGUET', 0, -210, 360);
    g.fillStyle = '#f2f2ee'; g.fillRect(312, -36, 74, 72); g.fillStyle = '#111'; g.font = '700 54px sans-serif'; g.fillText('23', 349, 20); });
  mesh(new T.CircleGeometry(14.5, 64), new T.MeshStandardMaterial({ map: dt, roughness: .45, metalness: .2 }), 0, 0, 5.2, w);
  for (let i = 0; i < 12; i++) if (i !== 3){ const a = i*Math.PI/6, two = i === 0; (two ? [-.85, .85] : [0]).forEach(dx => { const b = new T.Group(); b.rotation.z = -a; w.add(b); rbox(1.05, i % 6 ? 3.4 : 3.2, .35, .12, steelM, dx, 10.6, 5.4, b); box(.5, 2.6, .05, M(0xeef0e6, .6), dx, 10.6, 5.6, b); }); }
  hand([[-.65, -2], [.65, -2], [.65, 7.6], [0, 8.2], [-.65, 7.6]], steelM, HOUR, 5.75, w); hand([[-.55, -2.4], [.55, -2.4], [.55, 11.6], [0, 12.2], [-.55, 11.6]], steelM, MIN, 6, w); cyl(.9, .9, .4, steelM, 0, 0, 6.2, w, 20).rotation.x = Math.PI/2;
  mesh(new T.CircleGeometry(14.4, 64), clearM, 0, 0, 6.9, w).castShadow = false; const cr = cyl(2.5, 2.5, 3, brushM, 20.6, 0, 2.6, w, 6); cr.rotation.z = Math.PI/2;
  around(loopRO, 25, .012, (l, e) => { w.add(l); const k = 16 + 9*Math.pow(e, 1.4); rbox(k, 4.3, 2.4, .5, brushM, 0, 0, 0, l); [-.2, .2].forEach(q => rbox(k*.17, 1.5, 2, .4, steelM, k*q, 2.7, 0, l)); }); }
{ // Cartier Tank Louis: rounded brancards, Roman chapter ring, railway minutes, blued sword hands, sapphire cabochon
  const [, w] = watchStand('tank', 0, [18.6, 15.6, -16, 28]); rbox(20, 24.6, 4.6, 1, goldM, 0, 0, 2.3, w); [-10.15, 10.15].forEach(x => rbox(3.2, 30, 5.8, 1.5, goldM, x, 0, 2.9, w)); [-11.9, 11.9].forEach(y => rbox(18, 1.6, 5.2, .7, goldM, 0, y, 2.9, w));
  const dt = dialTex(g => { g.save(); g.scale(1, 17.4/22.4); g.fillStyle = '#f6f0e0'; g.fillRect(-512, -512*1.3, 1024, 1332); const K = 22.4/17.4, Y = 512*K; g.strokeStyle = '#16130f'; g.lineWidth = 3;
    const HX = 232, HY = 330; g.strokeRect(-HX, -HY, HX*2, HY*2); g.strokeRect(-HX + 20, -HY + 20, HX*2 - 40, HY*2 - 40);
    const edge = (a, ex, ey) => { const c = Math.sin(a), s = -Math.cos(a), k = Math.min(ex/Math.max(1e-6, Math.abs(c)), ey/Math.max(1e-6, Math.abs(s))); return [c*k, s*k]; };
    for (let i = 0; i < 60; i++){ const a = i*Math.PI/30, [x0, y0] = edge(a, HX, HY), [x1, y1] = edge(a, HX - 20, HY - 20); g.lineWidth = i % 5 ? 3 : 8; g.beginPath(); g.moveTo(x0, y0); g.lineTo(x1, y1); g.stroke(); }
    g.fillStyle = '#16130f'; g.textAlign = 'center'; g.textBaseline = 'middle'; const POS = [[0, -505], [262, -480], [385, -262], [385, 0], [385, 262], [262, 480], [0, 505], [-262, 480], [-385, 262], [-385, 0], [-385, -262], [-262, -480]];
    ROM.forEach((r, i) => { const [x, y] = POS[i]; g.save(); g.translate(x, y); g.rotate([0, .42, 1.05, 1.5708, 2.09, 2.72, Math.PI, -2.72, -2.09, -1.5708, -1.05, -.42][i]); g.scale(.72, 1.3); g.font = '600 150px Besley, serif'; g.fillText(r, 0, 6); g.restore(); });
    g.font = '600 46px Besley, serif'; g.fillText('CARTIER', 0, -200); g.restore(); });
  mesh(new T.PlaneGeometry(17.4, 22.4), new T.MeshStandardMaterial({ map: dt, roughness: .5 }), 0, 0, 5.05, w);
  hand([[-.3, -1.6], [.3, -1.6], [.3, 1.4], [.85, 2], [0, 5.8], [-.85, 2], [-.3, 1.4]], blueM, HOUR, 5.2, w); hand([[-.28, -1.8], [.28, -1.8], [.28, 2.4], [.75, 3], [0, 8.6], [-.75, 3], [-.28, 2.4]], blueM, MIN, 5.4, w); cyl(.55, .55, .5, goldM, 0, 0, 5.6, w, 16).rotation.x = Math.PI/2;
  const cr = cyl(1.5, 1.5, 1.9, goldM, 12.5, 0, 2.9, w, 20); cr.rotation.z = Math.PI/2; mesh(new T.SphereGeometry(1.15, 16, 12), M(0x1b3fb0, .08, .2), 13.6, 0, 2.9, w);
  const strapM = PM(0x4a2413, 'fabric', { r: .55, rp: [.02, .02], ns: .4 }); around(loopTank, 70, .012, (l, e) => { w.add(l); box(13.5 + 3.5*e, 2.2, 2.1, strapM, 0, 0, 0, l); }); }
{ // antique pocket watch: Waltham, open face, hung by its bow
  const [g, w] = watchStand('pocketwatch', .23, null); w.position.set(0, .115, .035); w.rotation.x = -.06; const G2 = M(0xdca648, .22, 1);
  const pr = [[.01, -6.2], [10, -6], [18, -4.8], [22.6, -2.2], [24.25, .4], [23.8, 2.6], [22.3, 3.6], [21.4, 3.5]].map(([r, y]) => new T.Vector2(r, y)); mesh(new T.LatheGeometry(pr, 72), Object.assign(G2.clone(), { side: T.DoubleSide }), 0, 0, 0, w).rotation.x = Math.PI/2;
  mesh(new T.TorusGeometry(22.2, .8, 10, 80), G2, 0, 0, 3.3, w);
  const dt = dialTex(g => { g.fillStyle = '#fbfaf4'; g.fillRect(-512, -512, 1024, 1024); g.strokeStyle = g.fillStyle = '#14120f'; g.lineWidth = 3; [492, 468].forEach(r => { g.beginPath(); g.arc(0, 0, r, 0, 7); g.stroke(); }); for (let i = 0; i < 60; i++){ g.save(); g.rotate(i*Math.PI/30); g.fillRect(i % 5 ? -2 : -5, -492, i % 5 ? 4 : 10, 24); g.restore(); }
    g.textAlign = 'center'; g.textBaseline = 'middle'; ROM.forEach((r, i) => { if (i === 6) return; g.save(); g.rotate(i*Math.PI/6); g.translate(0, -385); g.scale(.72, 1.25); g.font = '600 118px Besley, serif'; g.fillText(r, 0, 0); g.restore(); });
    g.font = '500 38px Besley, serif'; g.fillText('WALTHAM', 0, -190);
    g.save(); g.translate(0, 270); [128, 112].forEach(r => { g.beginPath(); g.arc(0, 0, r, 0, 7); g.stroke(); }); for (let i = 0; i < 60; i++){ g.save(); g.rotate(i*Math.PI/30); g.fillRect(-1.5, -128, i % 5 ? 3 : 6, i % 5 ? 16 : 24); g.restore(); } g.font = '500 32px Besley, serif'; [60, 10, 20, 30, 40, 50].forEach((n, i) => { const a = i*Math.PI/3; g.fillText(n, Math.sin(a)*84, -Math.cos(a)*84); }); g.restore(); });
  mesh(new T.CircleGeometry(21.6, 72), new T.MeshStandardMaterial({ map: dt, roughness: .18 }), 0, 0, 2.4, w);
  const spade = (l, b) => { const p = [[-.35, -3], [.35, -3], [.3, l*.55]]; for (let k = 0; k <= 8; k++){ const a = -Math.PI/2 + k/8*2.5; p.push([Math.cos(a)*b, l*.7 + Math.sin(a)*b*.8]); } p.push([0, l]); for (let k = 8; k >= 0; k--){ const a = -Math.PI/2 + k/8*2.5; p.push([-Math.cos(a)*b, l*.7 + Math.sin(a)*b*.8]); } p.push([-.3, l*.55]); return p; };
  hand(spade(12.6, 1.9), blueM, HOUR, 2.7, w); hand(spade(18.4, 1.35), blueM, MIN, 2.95, w); cyl(.9, .9, .6, blueM, 0, 0, 3.1, w, 16).rotation.x = Math.PI/2; const sec = hand([[-.12, -1.5], [.12, -1.5], [.08, 4.6], [-.08, 4.6]], blueM, 200, 2.6, w); sec.position.y = -11.4;
  mesh(new T.CircleGeometry(21.6, 64), clearM, 0, 0, 3.6, w).castShadow = false;
  cyl(2.2, 2.9, 5, G2, 0, 26.5, 0, w, 20); const kn = cyl(3.3, 3.3, 4.2, G2, 0, 30.8, 0, w, 24); for (let i = 0; i < 24; i++){ const a = i*Math.PI/12; box(.35, 4, .35, G2, Math.cos(a)*3.35, 30.8, Math.sin(a)*3.35, w); }
  const bow = mesh(new T.TorusGeometry(5.6, .75, 10, 40), G2, 0, 32.2, 0, w); bow.scale.set(1, 1.05, 1);
  const hy = .115 + 38*MM; tube([V(0, .01, -.055), V(0, .1, -.058), V(0, hy - .004, -.05), V(0, hy + .02, -.012), V(0, hy + .014, .024), V(0, hy + .001, .036), V(0, hy + .006, .046)], .0024, brass, g, 60, 10); }

// ---------- section 3: early computing ----------
if (antTex.byte){ const g = at('byte', -.24, FLOORS[0], -.115), t = new T.Group(); t.rotation.x = -.1; g.add(t); const paper = M(0xe9e2d0, .9); box(.2134, .2794, .006, [paper, M(0xf1efe8, .6), paper, paper, antArt('byte', .42), paper], 0, .1397, .003, t); }   // 8 3/8 x 11 in, 96 pages
if (antTex.punchcard){ const g = at('punchcard', .24, FLOORS[0], -.06), t = new T.Group(); t.position.set(0, .012, 0); t.rotation.x = -.2; g.add(t);   // 7 3/8 x 3 1/4 in, corner cut, in a slotted oak block
  const cw = .1873, ch = .0826, s = polyShape([[0, 0], [cw, 0], [cw, ch], [.0064, ch], [0, ch - .011]]), cg = new T.ShapeGeometry(s), p = cg.attributes.position, uv = cg.attributes.uv; for (let i = 0; i < p.count; i++) uv.setXY(i, .006 + p.getX(i)/cw*.988, .012 + p.getY(i)/ch*.976); cg.translate(-cw/2, 0, 0);
  mesh(cg, antArt('punchcard', .8, { side: T.DoubleSide }), 0, 0, 0, t); rbox(.12, .012, .035, .004, dark, 0, .006, -.002, g); }
{ // Intel C4004 at true size: a 16-pin DIP, white ceramic 20.3 x 7.4 mm, gold lid, side-brazed gold pins on 2.54 mm centres
  const g = at('i4004', .01, FLOORS[0], .06); rbox(.06, .012, .045, .003, blackM, 0, .006, 0, g); const bl = rbox(.034, .03, .02, .002, clearM, 0, .027, -.004, g); bl.castShadow = false;
  const c = new T.Group(); c.position.set(0, .046, .004); c.rotation.x = -.5; c.scale.setScalar(.001); g.add(c); const cer = M(0xf0ede6, .55), au = M(0xe2b04a, .22, 1);
  rbox(20.3, 7.4, 1.9, .2, cer, 0, 0, 0, c); rbox(11.6, 6.2, .3, .1, au, .3, 0, 1.05, c);
  const lt = tex(512, 272, (q, w, h) => { q.fillStyle = '#d9a744'; q.fillRect(0, 0, w, h); q.fillStyle = '#3b2a10'; q.textAlign = 'center'; q.font = '700 92px sans-serif'; q.fillText('C4004', w/2, h/2 + 32); }); mesh(new T.PlaneGeometry(10.8, 5.7), new T.MeshStandardMaterial({ map: lt, roughness: .3, metalness: .75 }), .3, 0, 1.23, c);
  mesh(new T.CylinderGeometry(.9, .9, .1, 20, 1, false, 0, Math.PI), M(0x6d6a63, .8), -10.05, 0, .93, c).rotation.set(Math.PI/2, 0, 0);
  for (let i = 0; i < 8; i++) [-1, 1].forEach(q => { const x = (i - 3.5)*2.54; box(1.3, .25, 1.9, au, x, q*3.8, -.4, c); box(.48, .25, 4.6, au, x, q*3.8, -3.3, c); }); }


const S3 = scene.children.length;
// ---------- campfire ----------
const fire = group('fire', 0, 0, .6);
const ring = new T.Group(); ring.scale.setScalar(.55); fire.add(ring);   // stones, logs, coals and flames: a ring about 0.9 m across
const stoneBase = new T.Color(0x726a62), ringM = [.88, 1, 1.12].map(k => PM(stoneBase.clone().multiplyScalar(k).getHex(), 'stone', { r: .92, rp: [1.6, .9], ns: 1.2, grime: .6, vertexColors: true }));
for (let i = 0; i < 16; i++){ const a = i/16*Math.PI*2 + (rnd()-.5)*.12, sz = .1 + rnd()*.05; const g = new T.IcosahedronGeometry(1, 4), p = g.attributes.position, sd = i*13;
  for (let k = 0; k < p.count; k++){ const x = p.getX(k), y = p.getY(k), z = p.getZ(k), d = .78 + fbm(x*1.4 + sd, y*1.4 + z*1.1, 1e6, 3, sd)*.5; p.setXYZ(k, x*d, y*d*.65, z*d); }
  smooth(g); const cx = Math.cos(a), cz = Math.sin(a);
  // soot on the side facing the fire
  paint(g, (x, y, z) => { const tw = -(x*cx + z*cz); return Math.max(.32, 1 - Math.max(0, tw)*.55 - Math.max(0, y)*.1); });
  const s = mesh(g, ringM[(rnd()*3)|0], cx*.64, sz*.45, cz*.64, ring);
  s.scale.setScalar(sz); s.rotation.y = -a; }
const crackTex = tex(256, 256, (g, w, h) => { g.fillStyle = '#000'; g.fillRect(0,0,w,h); g.strokeStyle = '#ff6a1a'; g.lineCap = 'round';
  for (let i = 0; i < 70; i++){ let x = rnd()*w, y = rnd()*h; g.lineWidth = .6 + rnd()*1.8; g.globalAlpha = .4 + rnd()*.6; g.beginPath(); g.moveTo(x, y); for (let k = 0; k < 5; k++){ x += (rnd()-.5)*28; y += (rnd()-.5)*10; g.lineTo(x, y); } g.stroke(); }
  g.globalAlpha = 1; for (let y = 0; y < h; y += 2){ g.fillStyle = `rgba(255,${80 + (y/h)*60|0},20,${(1 - y/h)*.0})`; g.fillRect(0, y, w, 2); } });
crackTex.wrapS = crackTex.wrapT = T.RepeatWrapping;
const logM = PM(0x3d2614, 'bark', { r: .95, rp: [1, 2], ns: 1.4 });
const charM = PM(0x1a120c, 'bark', { r: 1, rp: [1, 2], ns: 1.6, emissive: 0xff4a10, emissiveIntensity: .9 }); charM.emissiveMap = crackTex;
for (let i = 0; i < 6; i++){ const a = i/6*Math.PI*2 + .3; const g = new T.CylinderGeometry(.034, .05, .62, 10, 4); const p = g.attributes.position;
  for (let k = 0; k < p.count; k++){ const n = (fbm(p.getX(k)*30 + i, p.getY(k)*6, 1e6, 2, i) - .5) * .012; p.setX(k, p.getX(k) + n); p.setZ(k, p.getZ(k) + n); } g.computeVertexNormals();
  const l = mesh(g, i % 2 ? logM : charM, 0, 0, 0, ring); const A = V(Math.cos(a)*.46, .03, Math.sin(a)*.46), B = V(Math.cos(a)*.05, .52, Math.sin(a)*.05);
  l.position.copy(A).add(B).multiplyScalar(.5); l.quaternion.setFromUnitVectors(V(0, 1, 0), B.clone().sub(A).normalize()); }
// a log fallen across the bed, glowing underneath
const fallen = mesh(new T.CylinderGeometry(.045, .05, .62, 12), charM, .05, .07, .12, ring); fallen.rotation.set(0, .6, Math.PI/2 - .1);
const coalG = new T.DodecahedronGeometry(1, 0);
const coalM = M(0x1a0e08, 1, 0, { emissive: 0xff4a10, emissiveIntensity: .85 }), coalM2 = M(0x2a2a2a, 1, 0, { emissive: 0xff7a2a, emissiveIntensity: .5 }); [coalM, coalM2].forEach(m => { m.defines.EMBER = ''; });
[coalM, coalM2].forEach((cm, ci) => { const c = new T.InstancedMesh(coalG, cm, 40); for (let i = 0; i < 40; i++){ const a = rnd()*6.28, r = Math.sqrt(rnd())*.38; dm.position.set(Math.cos(a)*r, .02 + rnd()*.03, Math.sin(a)*r); dm.rotation.set(rnd()*3, rnd()*3, rnd()*3); dm.scale.setScalar(.018 + rnd()*.025); dm.updateMatrix(); c.setMatrixAt(i, dm.matrix); } ring.add(c); });
const bedTex = tex(256, 256, (g, w, h) => { const r = g.createRadialGradient(128,128,0,128,128,128); r.addColorStop(0,'#ffb04a'); r.addColorStop(.45,'#ff6a1a'); r.addColorStop(.8,'#7a2008'); r.addColorStop(1,'rgba(40,10,0,0)'); g.fillStyle = r; g.fillRect(0,0,w,h); g.globalCompositeOperation = 'multiply'; for (let i = 0; i < 400; i++){ g.fillStyle = `rgba(${40 + rnd()*60|0},${10 + rnd()*20|0},0,.6)`; g.beginPath(); g.arc(rnd()*w, rnd()*h, 2 + rnd()*7, 0, 7); g.fill(); } });
const bed = mesh(new T.CircleGeometry(.44, 32), new T.MeshBasicMaterial({ map: bedTex, transparent: true, toneMapped: false }), 0, .012, 0, ring); bed.rotation.x = -Math.PI/2; bed.castShadow = false;
// flames: crossed planes running an animated noise shader
const flameU = { t: { value: 0 } };
const flames = [];
function flameMat(sd, hot){ return new T.ShaderMaterial({ transparent: true, depthWrite: false, blending: T.AdditiveBlending, side: T.DoubleSide, toneMapped: false,
  uniforms: { t: flameU.t, sd: { value: sd }, hot: { value: hot } },
  vertexShader: 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.); }',
  fragmentShader: `uniform float t, sd, hot; varying vec2 vUv;
    float hh(vec2 p){ return fract(sin(dot(p, vec2(127.1,311.7)))*43758.5453); }
    float nn(vec2 p){ vec2 i = floor(p), f = fract(p); f = f*f*(3.-2.*f); return mix(mix(hh(i),hh(i+vec2(1,0)),f.x), mix(hh(i+vec2(0,1)),hh(i+vec2(1,1)),f.x), f.y); }
    float fb(vec2 p){ float s = 0., a = .5; for (int i = 0; i < 4; i++){ s += a*nn(p); p *= 2.03; a *= .5; } return s; }
    void main(){ vec2 uv = vUv; float y = uv.y;
      float d = fb(vec2(uv.x*3.5 + sd, y*2.6 - t*2.8));
      float x = (uv.x - .5)*2. + (d - .5)*.9*y;
      float w = mix(.9, .04, pow(y, .75));
      float shape = 1. - smoothstep(w*.35, w, abs(x));
      float fade = (1. - smoothstep(.3 + .45*d, 1., y)) * smoothstep(0., .06, y);
      float k = shape * fade * (.55 + .9*fb(vec2(uv.x*6. - sd, y*5. - t*4.6)));
      vec3 col = mix(vec3(.85,.16,.02), vec3(1.,.52,.1), smoothstep(.12,.55,k));
      col = mix(col, vec3(1.,.88,.58), smoothstep(.65 - hot*.2, 1.05, k));
      gl_FragColor = vec4(col * k * 1.3, k); }` }); }
[[1.0, 1.25, 0, 0], [.9, 1.1, 1.05, .2], [.95, 1.2, 2.1, .1], [.55, .75, .5, .6], [.55, .7, 1.6, .6]].forEach(([w, h, ry, hot], i) => { const g = new T.PlaneGeometry(w, h); g.translate(0, h/2 + .02, 0); const f = new T.Mesh(g, flameMat(i*3.7, hot)); f.rotation.y = ry; f.renderOrder = 3; ring.add(f); flames.push(f); });
const glowTex = tex(128, 128, (g) => { const r = g.createRadialGradient(64,64,0,64,64,64); r.addColorStop(0,'rgba(255,170,80,1)'); r.addColorStop(.35,'rgba(255,110,40,.45)'); r.addColorStop(1,'rgba(255,90,20,0)'); g.fillStyle = r; g.fillRect(0,0,128,128); });
const glow = new T.Sprite(new T.SpriteMaterial({ map: glowTex, blending: T.AdditiveBlending, depthWrite: false, transparent: true, opacity: .7 })); glow.scale.set(3.2, 3.2, 1); glow.position.set(0, .6, 0); glow.raycast = () => {}; ring.add(glow);
const FIRE_CD = 9;   // candela, inverse-square: about 2 lux on the chairs 1.9 m away, a warm glow on the tent 4 m away
const fireL = new T.PointLight(0xff8a3a, FIRE_CD, 14, 2); fireL.position.set(0, .7, .6); scene.add(fireL);   // no shadow map: a point light's would redraw every caster six times a frame
const sparkG = new T.BufferGeometry(), SP = 60, sp = new Float32Array(SP*3), sv = [];
for (let i = 0; i < SP; i++){ sp[i*3] = (rnd()-.5)*.3; sp[i*3+1] = rnd()*2.2; sp[i*3+2] = .6 + (rnd()-.5)*.3; sv.push(.4 + rnd()*.8); }
sparkG.setAttribute('position', new T.BufferAttribute(sp, 3));
const sparks = new T.Points(sparkG, new T.PointsMaterial({ map: glowTex, color: 0xffb860, size: .034, transparent: true, opacity: .9, blending: T.AdditiveBlending, depthWrite: false })); scene.add(sparks);
// thin smoke drifting up and off with the breeze
const smokeTex = tex(128, 128, g => { const im = g.createImageData(128, 128); for (let y = 0; y < 128; y++) for (let x = 0; x < 128; x++){ const r = Math.hypot(x - 64, y - 64)/64, n = fbm(x/26, y/26, 5, 5, 91), a = Math.pow(Math.max(0, 1 - r), 1.6) * Math.max(0, n*1.5 - .25); const i = (y*128+x)*4; im.data[i] = 205; im.data[i+1] = 196; im.data[i+2] = 190; im.data[i+3] = Math.min(255, a*230); } g.putImageData(im, 0, 0); });
const SMK = 22, smoke = []; for (let i = 0; i < SMK; i++){ const s = new T.Sprite(new T.SpriteMaterial({ map: smokeTex, transparent: true, depthWrite: false, opacity: 0, color: 0x7d716a, fog: false })); s.userData.p = i/SMK; s.userData.r = hash(i, 5, 92); s.raycast = () => {}; fire.add(s); smoke.push(s); }   // smoke never catches clicks meant for what is behind it
// split firewood stacked by the ring, and a stump with a hatchet
const endTex = tex(128, 128, (g) => { g.fillStyle = '#b08458'; g.fillRect(0,0,128,128); for (let r = 4; r < 70; r += 3 + rnd()*3){ g.strokeStyle = `rgba(90,56,28,${.25 + rnd()*.3})`; g.lineWidth = 1 + rnd(); g.beginPath(); g.arc(60 + rnd()*6, 66 + rnd()*6, r, 0, 7); g.stroke(); } g.strokeStyle = 'rgba(60,36,18,.6)'; g.beginPath(); g.moveTo(64, 64); g.lineTo(120, 40); g.stroke(); });
const endM = new T.MeshStandardMaterial({ map: endTex, roughness: .9 }), splitM = PM(0xa27a4e, 'wood', { r: .9, rp: [.5, 2] });
const wood2 = new T.Group(); wood2.position.set(1.15, 0, -.95); wood2.rotation.y = -.5; fire.add(wood2);
for (let r = 0; r < 3; r++) for (let c = 0; c < 4 - r; c++){ const l = mesh(new T.CylinderGeometry(.055, .055, .48, 5, 1), [logM, endM, endM], (c - (3 - r)/2)*.11 + (rnd()-.5)*.01, .05 + r*.092, (rnd()-.5)*.04, wood2); l.rotation.set(Math.PI/2, 0, rnd()*6); }

const stump = new T.Group(); stump.position.set(-1.25, 0, -1.0); fire.add(stump);
mesh(new T.CylinderGeometry(.2, .24, .34, 18, 2), [logM, endM, endM], 0, .17, 0, stump);
const axe = new T.Group(); axe.position.set(.04, .36, .02); axe.rotation.set(.15, .5, -.55); stump.add(axe);
rbox(.026, .4, .02, .008, PM(0x9a6a3a, 'wood', { r: .55, rp: [.3, 1] }), 0, .2, 0, axe);
const headS = new T.Shape(); headS.moveTo(-.03, 0); headS.lineTo(.03, 0); headS.lineTo(.035, -.05); headS.quadraticCurveTo(0, -.1, -.06, -.11); headS.lineTo(-.03, -.03); headS.lineTo(-.03, 0);
const head = mesh(new T.ExtrudeGeometry(headS, { depth: .012, bevelEnabled: true, bevelThickness: .003, bevelSize: .002, bevelSegments: 2 }), PM(0x6a6a6a, 'metal', { r: .35, m: .9 }), 0, .02, -.006, axe); head.rotation.z = Math.PI;


// ---------- camp chairs, lined up behind the fire, facing the sunset ----------
const steel = PM(0x2a2a2a, 'metal', { r: .4, m: .75 });
const capM = M(0x111111, .7);
function chair(color, x, z){
  const g = group('chair', x, 0, z); g.scale.setScalar(.92);   // a standard folding camp chair, about 0.9 m tall
  const tx = SUN.x/(-SUN.z)*12, tz = .6 - 12; g.rotation.y = Math.atan2(tx - x, tz - z);
  const f = PM(color, 'fabric', { r: .92, side: T.DoubleSide, rp: [3, 3], ns: .8, thin: .2 }), pipe = M(shade(color, .55), .8);
  const W = .27, F = .23, B = -.21, SH = .44;
  // scissor frames on the sides, front and back
  [-W, W].forEach(sx => { rod(V(sx, 0, F), V(sx, SH, B), .011, steel, g); rod(V(sx, 0, B), V(sx, SH, F), .011, steel, g); mesh(new T.SphereGeometry(.014, 8, 8), M(0x111111, .5, .5), sx, SH/2, (F + B)/2, g); });
  rod(V(-W, 0, F), V(W, SH, F), .009, steel, g); rod(V(W, 0, F), V(-W, SH, F), .009, steel, g);
  rod(V(-W, 0, B), V(W, SH, B), .009, steel, g); rod(V(W, 0, B), V(-W, SH, B), .009, steel, g);
  [[-W, F], [W, F], [-W, B], [W, B]].forEach(([fx, fz]) => cyl(.016, .018, .025, capM, fx, .012, fz, g, 10));
  // back uprights, arm posts and arms
  [-W, W].forEach(sx => { rod(V(sx, SH, B), V(sx*.94, .98, B - .13), .011, steel, g); rod(V(sx, SH, F), V(sx, .63, F - .01), .011, steel, g); rod(V(sx, .63, F - .01), V(sx*.97, .66, B - .04), .009, steel, g); });
  // seat: fabric hanging between the side rails
  const sg = new T.PlaneGeometry(1, 1, 14, 12), sp2 = sg.attributes.position;
  for (let i = 0; i < sp2.count; i++){ const u = sp2.getX(i) + .5, v = sp2.getY(i) + .5, xx = -W + 2*W*u, zz = B + (F - B)*v, sag = .065*(1 - Math.pow(2*u - 1, 2)) * (.7 + .3*Math.sin(Math.PI*v)) + (fbm(u*4, v*4, 1e6, 2, x*10|0) - .5)*.006; sp2.setXYZ(i, xx, SH + .005 - sag + (v - .5)*.02, zz); }
  sg.computeVertexNormals(); mesh(sg, f, 0, 0, 0, g);
  // back: fabric between the uprights, bellied out a little
  const bg2 = new T.PlaneGeometry(1, 1, 14, 12), bp = bg2.attributes.position;
  for (let i = 0; i < bp.count; i++){ const u = bp.getX(i) + .5, v = bp.getY(i) + .5, xx = (-W + 2*W*u)*(1 - v*.06), yy = SH + .06 + v*.48, zz = B - .015 - v*.12 - .045*(1 - Math.pow(2*u - 1, 2))*Math.sin(Math.PI*Math.min(1, v*1.1)); bp.setXYZ(i, xx, yy, zz); }
  bg2.computeVertexNormals(); mesh(bg2, f, 0, 0, 0, g);
  tube([V(-W*.94, .98, B - .135), V(0, .975, B - .14), V(W*.94, .98, B - .135)], .009, pipe, g, 12);
  tube([V(-W, SH + .005, F + .004), V(0, SH - .02, F + .006), V(W, SH + .005, F + .004)], .008, pipe, g, 12);
  [-W, W].forEach(sx => rbox(.06, .016, .42, .006, f, sx, .655, -.0, g).rotation.x = .07);
  // mesh cup holder on the right arm
  const cup = mesh(new T.CylinderGeometry(.042, .036, .075, 16, 1, true), new T.MeshStandardMaterial({ color: shade(color, .7), roughness: 1, side: T.DoubleSide, transparent: true, opacity: .9 }), W + .065, .61, F - .05, g);
  const ring = mesh(new T.TorusGeometry(.042, .004, 6, 20), steel, W + .065, .648, F - .05, g); ring.rotation.x = Math.PI/2;
 
}
[[0x2f4a3a, -.62], [0x7a2f22, -1.28], [0x2b3a55, .62], [0x9a7a2a, 1.28]].map(([c, a]) => [c, Math.sin(a)*1.85, .6 + Math.cos(a)*1.85]).forEach(([c, x, z]) => chair(c, x, z));

// ---------- monitor + movie posters ----------
const S4 = scene.children.length;
const tvx = 4.0;
const tbl = new T.Group(); tbl.position.set(tvx, 0, -1.25); scene.add(tbl);
rbox(1.25, .045, .5, .01, wood, 0, .6, 0, tbl); [[-.58,-.2],[.58,-.2],[-.58,.2],[.58,.2]].forEach(([x,z]) => rbox(.045, .58, .045, .008, woodD, x, .29, z, tbl));
rbox(1.15, .05, .02, .005, woodD, 0, .55, -.2, tbl); rbox(1.15, .05, .02, .005, woodD, 0, .55, .2, tbl);

const mon = group('monitor', tvx, .63, -1.3);
const screenTex = tex(1280, 720, (g, w, h) => { const r = g.createLinearGradient(0, 0, w, h); r.addColorStop(0, '#14303d'); r.addColorStop(1, '#1b4453'); g.fillStyle = r; g.fillRect(0, 0, w, h);
  g.fillStyle = '#f3e6cc'; g.font = 'italic 600 64px Besley, serif'; g.textAlign = 'center'; g.fillText('Currently watching', w/2, 104);
  const ph = 500, gap = 34, ims = ['barrylyndon', 'mulholland', 'millers', 'fargo'].map(k => COV && COV['watch_' + k] && COV['watch_' + k].image).filter(Boolean), pw = ims.map(i => ph*i.width/i.height); let x = (w - pw.reduce((p, q) => p + q, 0) - gap*(ims.length - 1))/2;
  const k = Math.min(1, (w - 60)/(w - 2*x)); g.translate(w/2, 140 + (h - 140 - ph*k)*.42); g.scale(k, k); g.translate(-w/2, 0); ims.forEach((im, i) => { g.fillStyle = 'rgba(0,0,0,.45)'; g.fillRect(x - 5, -5, pw[i] + 10, ph + 10); g.drawImage(im, x, 0, pw[i], ph); x += pw[i] + gap; }); });
// a lit panel behind glass: shows its picture unchanged and picks up a faint reflection of the sky
const glass = t => { const m = new T.MeshStandardMaterial({ color: 0x020202, roughness: .16, roughnessMap: smudge(), emissive: t ? 0xffffff : 0x14191d, emissiveMap: t, toneMapped: false, envMapIntensity: .5 }); Object.assign(m.defines, { NORIM: '', GLASS: '' }); return m; };
const monM = PM(0x121212, 'plastic', { r: .4, m: .3, rp: [7, 7], ns: .3, grime: .16 });
rbox(1.06, .62, .035, .012, monM, 0, .42, 0, mon);
rbox(.5, .32, .05, .03, monM, 0, .42, -.03, mon);
mesh(new T.PlaneGeometry(1.0, .565), new T.MeshStandardMaterial({ color: 0x050505, roughness: .15, metalness: .2 }), 0, .425, .0181, mon);
const scr = mesh(new T.PlaneGeometry(.98, .55), glass(screenTex), 0, .425, .0186, mon); scr.userData.keep = true;
box(.008, .004, .004, M(0x111111, .3, 0, { emissive: 0xffffff, emissiveIntensity: .8 }), .48, .118, .019, mon);
rbox(.06, .14, .04, .01, monM, 0, .07, -.04, mon); mesh(new T.CylinderGeometry(.17, .18, .014, 32), monM, 0, .007, -.02, mon).scale.set(1, 1, .6);
const tvL = new T.PointLight(0x6fb3d0, .5, 3, 2); tvL.position.set(tvx, 1.05, -.9); scene.add(tvL);
rbox(1.7, .12, .34, .01, wood, tvx, .06, -.35);
function poster(id, x, rot){ const g = group(id, x, .12, -.38); g.rotation.set(-.12, rot, 0); const e = PM(0xe8dcc0, 'paper');   // a 2:3 one-sheet on board
  box(.46, .69, .012, [e, e, e, e, art('poster_' + id, .5), e], 0, .345, 0, g); box(.48, .71, .006, M(0x1a120a, .6), 0, .345, -.008, g); }
poster('nocountry', tvx - .54, .08);
poster('twbb', tvx, 0);
poster('django', tvx + .54, -.08);

const S5 = scene.children.length;
// ---------- sports analytics board (small) ----------
const board = group('board', 5.6, 0, -1.05);
const boardCv = document.createElement('canvas'); let boardTex = null;
if (SNAP){ try { await Promise.all([400, 600, 700].map(w => document.fonts.load(`${w} 28px Besley`))); drawSportsBoard(boardCv, SNAP, CARTEX && CARTEX.image, LOGOTEX && LOGOTEX.image);
  boardTex = new T.CanvasTexture(boardCv); boardTex.colorSpace = T.SRGBColorSpace; boardTex.anisotropy = renderer.capabilities.getMaxAnisotropy(); } catch(e){ boardTex = null; } }
rbox(1.22, .84, .045, .015, PM(0x0f1214, 'plastic', { r: .45, m: .4, rp: [7, 7], ns: .3, grime: .16 }), 0, 1.08, 0, board);
const boardScr = mesh(new T.PlaneGeometry(1.14, .76), glass(boardTex), 0, 1.08, .0235, board); boardScr.userData.keep = true;
[-.5, .5].forEach(x => { rod(V(x, 0, .18), V(x, .7, 0), .016, steel, board); rod(V(x, 0, -.3), V(x, .7, 0), .016, steel, board); cyl(.022, .024, .02, capM, x, .01, .18, board, 10); cyl(.022, .024, .02, capM, x, .01, -.3, board, 10); rbox(.06, .05, .05, .01, steel, x, .7, -.012, board); });
rod(V(-.5, .3, -.18), V(.5, .3, -.18), .008, steel, board);


const S6 = scene.children.length;
// ---------- mini-fridge, cooler, beers ----------
const fridge = group('fridge', 2.75, 0, -.95);
const fM = PM(0xd9d4ca, 'plastic', { r: .3, m: .12, rp: [7, 7], ns: .3, grime: .16 });
rbox(.55, .8, .52, .03, fM, 0, .42, 0, fridge);
rbox(.535, .76, .025, .02, fM, 0, .43, .262, fridge);
box(.5, .005, .008, M(0x3a3a3a, .7), 0, .052, .27, fridge);
rbox(.026, .32, .035, .01, PM(0xb5b5b5, 'metal', { r: .2, m: .9 }), .22, .44, .29, fridge);
for (let i = 0; i < 6; i++) box(.4, .008, .01, M(0x5a5a5a, .6), 0, .025 + i*.004, .26, fridge);
box(.07, .018, .004, PM(0xb5b5b5, 'metal', { r: .25, m: .9 }), -.17, .74, .276, fridge);
box(.05, .012, .006, M(0x111111, .4, 0, { emissive: 0x63ff9a, emissiveIntensity: 1 }), .17, .76, .276, fridge);
[[-.22,-.2],[.22,-.2],[-.22,.2],[.22,.2]].forEach(([x, z]) => cyl(.022, .022, .022, M(0x222222, .6), x, .011, z, fridge, 10));

const S7 = scene.children.length;
const cooler = group('cooler', 2.55, 0, 1.75); cooler.rotation.y = -.55;
const cBlue = PM(0x2c5d8f, 'plastic', { r: .42, m: .05, rp: [7, 7], ns: .3, grime: .16 }), cWhite = PM(0xefeee8, 'plastic', { r: .38, rp: [7, 7], ns: .3, grime: .16 });
rbox(.72, .34, .42, .035, cBlue, 0, .175, 0, cooler);
rbox(.74, .075, .44, .03, cWhite, 0, .38, 0, cooler);
rbox(.6, .012, .34, .006, cWhite, 0, .422, 0, cooler);
[-.38, .38].forEach(x => { rbox(.03, .05, .18, .01, cWhite, x, .3, 0, cooler); });
[-.2, .2].forEach(x => { rbox(.06, .07, .02, .008, M(0x1a1a1a, .5), x, .33, .218, cooler); });
rbox(.5, .018, .02, .006, M(0x9a9a9a, .35, .8), 0, .36, -.215, cooler);
cyl(.016, .016, .02, M(0x1a1a1a, .6), .3, .04, .215, cooler, 12).rotation.x = Math.PI/2;

const glassM = new T.MeshStandardMaterial({ color: 0x5a2c0c, roughness: .07, metalness: .1, transparent: true, opacity: .9, envMapIntensity: 1.6 });
const labelTex = tex(256, 96, g => { g.fillStyle = '#e8d6a8'; g.fillRect(0,0,256,96); g.fillStyle = '#7a1e1a'; g.fillRect(0, 10, 256, 6); g.fillRect(0, 80, 256, 6); g.fillStyle = '#3a2a1a'; g.font = '700 30px Besley'; g.textAlign = 'center'; g.fillText('LAGER', 128, 60); });
const labelM = new T.MeshStandardMaterial({ map: labelTex, roughness: .7 });
function bottle(x, z, lying){ const g = group('beer', x, 0, z); const pts = [[0,0],[.03,0],[.033,.004],[.034,.125],[.032,.145],[.022,.175],[.0135,.2],[.0125,.235],[.0145,.238],[.0145,.246],[0,.246]].map(p => new T.Vector2(p[0], p[1]));
  const b = mesh(new T.LatheGeometry(pts, 24), glassM, 0, 0, 0, g); mesh(new T.CylinderGeometry(.0347, .0347, .06, 24, 1, true), labelM, 0, .072, 0, b);
  mesh(new T.CylinderGeometry(.0152, .0152, .011, 14), M(0xc8a84a, .3, .85), 0, .246, 0, b);
  if (lying){ b.rotation.z = Math.PI/2; b.position.set(.12, .034, 0); g.rotation.y = .7; } }
bottle(2.05, 2.2); bottle(2.15, 2.3); bottle(3.05, 1.35, true);

// ---------- tighten the camp: everything moved in close around the fire ----------
const Yax = new T.Vector3(0, 1, 0);
function relocate(a, b, fx, fz, tx, tz, ry){ scene.children.slice(a, b).forEach(o => { const p = new T.Vector3(o.position.x - fx, 0, o.position.z - fz).applyAxisAngle(Yax, ry); o.position.x = tx + p.x; o.position.z = tz + p.z; o.rotateOnWorldAxis(Yax, ry); }); }
relocate(S0, S1, -2.7, -1.65, -2.05, -1.95, 0);          // power station, just left of the tent door
relocate(S1, S2, -3.5, -1.0, 2.85, .1, -.38);           // bookshelf + record player, right beside the chairs
relocate(S2, S3, -4.72, -1.0, 3.95, .55, -.55);         // antiques shelf, next to the bookshelf
relocate(S4, S5, 4.0, -1.0, .55, -2.3, 0);         // monitor + movie cards, beside the tent
relocate(S5, S6, 5.6, -1.05, 1.9, -2.4, -.25);         // sports board, right next to the monitor
relocate(S6, S7, 2.75, -.95, 2.6, -.95, -.2);         // mini-fridge, behind the right-hand chairs
scene.updateMatrixWorld(true);

// ---------- cables from the power station to everything that runs on it ----------
const cableM = M(0x111111, .5), plugM = M(0x1a1a1a, .5);
const W2 = (o, x, y, z) => o.localToWorld(new T.Vector3(x, y, z));
function cable(pts){ const c = new T.CatmullRomCurve3(pts); c.curveType = 'centripetal'; mesh(new T.TubeGeometry(c, 220, .011, 8, false), cableM); const e = pts[pts.length - 1]; rbox(.03, .03, .05, .006, plugM, e.x, e.y, e.z); }
const ps = W2(bat, .28, .1, 0), psL = W2(bat, -.28, .1, 0), psB = W2(bat, .2, .08, -.16), psB2 = W2(bat, -.1, .08, -.16);
const G = (x, z) => new T.Vector3(x, .015, z);
// monitor
{ const back = W2(mon, -.1, .3, -.06), leg = W2(tbl, -.55, .02, -.15), legTop = W2(tbl, -.55, .58, -.18); cable([ps, W2(bat, .4, .02, .02), G(-1.0, -2.15), leg, legTop, back]); }
// sports board
{ const back = W2(board, -.2, .7, -.08), foot = W2(board, -.45, .02, -.25); cable([psB2, W2(bat, -.05, .02, -.3), G(-1.0, -2.3), G(.6, -2.95), foot, W2(board, -.48, .45, -.12), back]); }
// record player, across the front of the tent and up the side of the bookshelf
{ const sb = W2(shelf, .7, .02, -.24), st = W2(shelf, .7, 1.0, -.24), pl = W2(player, .22, .04, -.17); cable([ps, W2(bat, .4, .02, 0), G(-1.2, -2.25), G(.4, -2.1), G(1.9, -1.55), G(sb.x + .15, sb.z - .25), sb, st, pl]); }
// mini-fridge
{ const fb = W2(fridge, 0, .02, -.3), ft = W2(fridge, 0, .18, -.28); cable([psB, W2(bat, .3, .02, -.3), G(-1.1, -2.4), G(.5, -2.25), G(fb.x - .4, fb.z - .3), fb, ft]); }

// small parts don't need to cast shadows; keeps the fire's shadow passes light
scene.traverse(o => { if (o.isMesh && !o.isInstancedMesh){ if (!o.geometry.boundingSphere) o.geometry.computeBoundingSphere(); const sc = o.getWorldScale(new T.Vector3()); if (o.geometry.boundingSphere.radius * Math.max(sc.x, sc.y, sc.z) < .05) o.castShadow = false; } });

// ---------- fewer draw calls: merge static meshes that share a material ----------
// Hundreds of small parts (chair tubes, books, cables, stakes) each cost a draw call. Inside every clickable object, and
// across the loose parts of the camp, meshes with the same material and shadow flags become one mesh. Anything that
// moves (sky, flames), uses several materials, or is mirrored stays as it is. Picking still works: merged meshes stay
// inside their object's group.
function mergeStatic(root, skipGroups){
  root.updateMatrixWorld(true);
  const inv = new T.Matrix4().copy(root.matrixWorld).invert(), buckets = new Map(), m4 = new T.Matrix4();
  // a part is { o: mesh, mat, geo }; a multi-material mesh (a book: covers, pages, spine) becomes one part per material
  const add = (o, mat, geo) => { const k = [mat.uuid, o.castShadow, o.receiveShadow, o.renderOrder].join('|'); if (!buckets.has(k)) buckets.set(k, []); buckets.get(k).push({ o, mat, geo }); };
  const walk = o => { for (const c of o.children){ if (skipGroups && skipGroups.has(c)) continue; if (c.isMesh && !c.isInstancedMesh && !c.userData.keep && c.matrixWorld.determinant() > 0){
      if (!Array.isArray(c.material)) add(c, c.material, null);
      else if (c.geometry.groups.length){ const g = c.geometry.index ? c.geometry.toNonIndexed() : c.geometry;
        for (const gr of g.groups){ const sub = new T.BufferGeometry(); for (const [n, a] of Object.entries(g.attributes)) sub.setAttribute(n, new T.BufferAttribute(a.array.slice(gr.start*a.itemSize, (gr.start + gr.count)*a.itemSize), a.itemSize, a.normalized)); add(c, c.material[gr.materialIndex], sub); } } }
    walk(c); } };
  walk(root);
  const consumed = new Set(), kept = new Set();
  for (const list of buckets.values()){
    if (list.length < 2 && !Array.isArray(list[0].o.material)){ kept.add(list[0].o); continue; }
    const mat = list[0].mat, wantColor = !!mat.vertexColors;
    const geos = list.map(({ o, geo }) => { let g = geo ? geo : (o.geometry.index ? o.geometry.toNonIndexed() : o.geometry.clone()); g.applyMatrix4(m4.multiplyMatrices(inv, o.matrixWorld));
      const n = g.attributes.position.count;
      if (!g.attributes.normal) g.computeVertexNormals();
      if (!g.attributes.uv) g.setAttribute('uv', new T.BufferAttribute(new Float32Array(n*2), 2));
      if (wantColor && !g.attributes.color) g.setAttribute('color', new T.BufferAttribute(new Float32Array(n*3).fill(1), 3));
      for (const a of Object.keys(g.attributes)) if (!['position', 'normal', 'uv', ...(wantColor ? ['color'] : [])].includes(a)) g.deleteAttribute(a);
      g.clearGroups(); return g; });
    const merged = BufferGeometryUtils.mergeGeometries(geos, false); if (!merged){ list.forEach(({ o }) => kept.add(o)); continue; }
    const f = list[0].o, m = new T.Mesh(merged, mat); m.castShadow = f.castShadow; m.receiveShadow = f.receiveShadow; m.renderOrder = f.renderOrder;
    root.add(m); list.forEach(({ o }) => consumed.add(o)); geos.forEach(g => g.dispose()); }
  consumed.forEach(o => { if (!kept.has(o)) o.removeFromParent(); });   // a multi-material mesh goes only once every piece is merged
}
sky.userData.keep = true; flames.forEach(f => f.userData.keep = true); bed.userData.keep = true; ground.userData.keep = true;
pick.forEach(g => mergeStatic(g));
mergeStatic(scene, new Set(pick));

// ---------- camera, panning, picking ----------
let camX = 0, goal = 0, range = 8;
function resize(){ const w = stage.clientWidth, h = stage.clientHeight; if (!w || !h) return; renderer.setSize(w, h, false); cam.aspect = w / h; cam.updateProjectionMatrix(); const half = Math.tan(cam.fov*Math.PI/360) * cam.aspect * 6.6; range = Math.max(.4, 6.2 - half*.8); goal = Math.max(-range, Math.min(range, goal)); }
const ro = new ResizeObserver(resize); ro.observe(stage); resize();
const clamp = v => Math.max(-range, Math.min(range, v));
let drag = null, moved = false;
stage.addEventListener('pointerdown', e => { if (e.target.closest('.panel')) return; drag = { x: e.clientX, g: goal }; moved = false; stage.setPointerCapture(e.pointerId); });
stage.addEventListener('pointermove', e => {
  if (drag){ const dx = e.clientX - drag.x; if (Math.abs(dx) > 5){ moved = true; stage.classList.add('drag'); hide(); } if (moved && !focus.id) goal = clamp(drag.g - dx * (2 * range + 14) / stage.clientWidth * .9); return; }
  if (e.target.closest('.panel')) return hide();
  const hit = hitAt(e); if (hit){ const r = stage.getBoundingClientRect(); tip.textContent = HOVER[hit] || INFO[hit][0]; tip.style.left = (e.clientX - r.left) + 'px'; tip.style.top = (e.clientY - r.top) + 'px'; tip.style.opacity = 1; stage.classList.add('hot'); } else hide();
});
stage.addEventListener('pointerup', e => { if (drag && !moved){ const hit = hitAt(e); if (hit && openPanel(hit)) say(hit); else if (hit && !focus.id){ say(hit); const g = pick.find(p => p.userData.id === hit); if (g) goal = clamp(new T.Vector3().setFromMatrixPosition(g.matrixWorld).x); } } drag = null; stage.classList.remove('drag'); });
stage.addEventListener('pointerleave', hide);
stage.addEventListener('wheel', e => { if (!focus.id && Math.abs(e.deltaX) > Math.abs(e.deltaY)){ e.preventDefault(); goal = clamp(goal + e.deltaX * .01); } }, { passive: false });
stage.addEventListener('keydown', e => { if (focus.id) return; if (e.key === 'ArrowLeft'){ goal = clamp(goal - 2.5); e.preventDefault(); } if (e.key === 'ArrowRight'){ goal = clamp(goal + 2.5); e.preventDefault(); } });
document.getElementById('prev').onclick = () => { closePanel(); goal = clamp(goal - 3.5); };
document.getElementById('next').onclick = () => { closePanel(); goal = clamp(goal + 3.5); };
const sceneEl = stage.closest('.scene'), fullBtn = document.getElementById('full');
const isFull = () => document.fullscreenElement === sceneEl || sceneEl.classList.contains('full');
const markFull = () => { const f = isFull(); fullBtn.textContent = f ? 'Exit full screen' : 'Full screen'; fullBtn.setAttribute('aria-pressed', f); resize(); };
fullBtn.onclick = async () => {
  if (isFull()){ if (document.fullscreenElement) { try { await document.exitFullscreen(); } catch(e){} } sceneEl.classList.remove('full'); document.body.style.overflow = ''; markFull(); return; }
  try { await sceneEl.requestFullscreen(); } catch(e){ sceneEl.classList.add('full'); document.body.style.overflow = 'hidden'; }
  markFull(); stage.focus();
};
document.addEventListener('fullscreenchange', markFull);
document.addEventListener('keydown', e => { if (e.key === 'Escape' && sceneEl.classList.contains('full')){ sceneEl.classList.remove('full'); document.body.style.overflow = ''; markFull(); } });
function hide(){ tip.style.opacity = 0; stage.classList.remove('hot'); }
// ---------- click to expand: the camera moves in on an object and a panel opens over the card ----------
// Titles and texts live in assets/scene/descriptions.json. The page's own camera position (camX, goal) is never touched,
// so closing the panel returns to exactly the same view.
const panelEl = document.getElementById('panel'), pTitle = document.getElementById('panel-title'), pText = document.getElementById('panel-text'), pBack = document.getElementById('panel-back');
const PANEL_IDS = ['monitor', 'nocountry', 'twbb', 'django', 'fmj', 'starwars', 'superman', 'ms5', 'asm129', 'shelf', 'antiques', 'player', 'alfredo', 'bbb', 'boniver', 'quietheavydreams', 'mechanicalbull', 'haveaniceday'];
const BOOKS = ['ddia', 'agents', 'meridian', 'bell', 'eden'], INSIDE = ['ddaymap', 'bond', 'note5', 'osborn', 'royaloak', 'tank', 'pocketwatch', 'byte', 'punchcard', 'i4004'], ONTOP = ['fmj', 'starwars', 'superman', 'ms5', 'asm129'];
const panelFor = id => BOOKS.includes(id) ? 'shelf' : INSIDE.includes(id) ? 'antiques' : PANEL_IDS.includes(id) || id === 'board' ? id : null;
const focus = { id: null, target: null, k: 0, pos: new T.Vector3(), quat: new T.Quaternion(), fromPos: new T.Vector3(), fromQuat: new T.Quaternion(), move: 1 };
// where the camera stands to see `target` head-on, filling the part of the card the panel leaves free
function aim(target){
  const ids = target === 'antiques' ? ['antiques', ...INSIDE, ...ONTOP] : target === 'shelf' ? ['shelf', ...BOOKS] : [target], gs = pick.filter(p => ids.includes(p.userData.id)), main = gs.find(g => g.userData.id === target);
  const q = main.getWorldQuaternion(new T.Quaternion()), inv = q.clone().invert(), b = new T.Box3(), v = new T.Vector3();
  gs.forEach(g => g.traverse(o => { if (o.isMesh && (target !== 'board' || o === boardScr)){ const p = o.geometry.attributes.position; for (let i = 0; i < p.count; i++) b.expandByPoint(v.fromBufferAttribute(p, i).applyMatrix4(o.matrixWorld).applyQuaternion(inv)); } }));
  const size = b.getSize(new T.Vector3()), c = b.getCenter(new T.Vector3()); c.z = b.max.z; c.applyQuaternion(q);
  const w = stage.clientWidth, h = stage.clientHeight, narrow = w < 760, bare = target === 'board', tan = Math.tan(cam.fov*Math.PI/360), asp = w/h;
  const books = target === 'shelf', fw = bare || narrow || books ? 1 : .62, fh = books ? (narrow ? (h < 460 ? .3 : .42) : .54) : bare || !narrow ? 1 : target === 'monitor' ? .48 : .58, pad = bare ? 1.01 : 1.14;
  const dist = Math.max(.125, size.y*pad/(2*tan*fh), size.x*pad/(2*tan*asp*fw));
  const f = new T.Vector3(0, 0, 1).applyQuaternion(q); if (!bare && !ONTOP.includes(target)) f.y += target === 'player' ? .55 : target === 'shelf' ? .5 : .1; f.normalize();
  const m = new T.Matrix4().lookAt(f, new T.Vector3(), new T.Vector3(0, 1, 0)); focus.quat.setFromRotationMatrix(m);
  focus.pos.copy(c).addScaledVector(f, dist).add(new T.Vector3((1 - fw)*tan*asp*dist, -(1 - fh)*tan*dist, 0).applyQuaternion(focus.quat)); focus.pos.y = Math.max(.12, focus.pos.y);
}
// Two panels hold a gallery: the monitor's posters (one row that scrolls) and the bookshelf's covers (two sections).
// Clicking a cover shows it alone with its title; Back and Esc return to the covers, and from there close the panel.
const pGal = document.getElementById('panel-gal'); let single = false, backTo = null;
const el = (tag, cls, props = {}) => Object.assign(document.createElement(tag), { className: cls }, props);
function fill(id, d){ const g = d.posters ? 'reel' : d.sections ? 'books' : ''; single = false;
  panelEl.classList.toggle('reel', g === 'reel'); panelEl.classList.toggle('books', g === 'books'); panelEl.classList.toggle('list', !!g); panelEl.classList.remove('one'); pGal.replaceChildren(); pGal.hidden = !g; panelEl.scrollTop = 0;
  pTitle.textContent = d.panel || d.title || INFO[id][0]; pText.textContent = g ? '' : d.description || 'Placeholder description';
  const cover = it => { const b = el('button', 'cover', { type: 'button', title: it.title }); b.append(el('img', '', { src: ASSET + it.image, alt: it.title, draggable: false })); b.onclick = () => showOne(id, d, it, b); return b; };
  if (g === 'books') d.sections.forEach(s => { const sec = el('section', 'sec'), row = el('div', 'row'); sec.append(el('h4', '', { textContent: s.title }), row); row.append(...s.books.map(cover)); pGal.append(sec); });
  if (g === 'reel'){ const row = el('div', 'row'), prev = el('button', 'step', { type: 'button', textContent: '\u2039' }), next = el('button', 'step', { type: 'button', textContent: '\u203a' }); prev.setAttribute('aria-label', 'Scroll left'); next.setAttribute('aria-label', 'Scroll right'); row.append(...d.posters.map(cover)); pGal.append(prev, row, next); reel(row, prev, next); } }
function reel(row, prev, next){
  const ends = () => { prev.disabled = row.scrollLeft < 2; next.disabled = row.scrollLeft > row.scrollWidth - row.clientWidth - 2; }, by = d => row.scrollBy({ left: d, behavior: calm ? 'auto' : 'smooth' });
  prev.onclick = () => by(-row.clientWidth*.7); next.onclick = () => by(row.clientWidth*.7); row.addEventListener('scroll', ends); new ResizeObserver(ends).observe(row); row.querySelectorAll('img').forEach(i => i.addEventListener('load', ends));
  row.addEventListener('wheel', e => { e.preventDefault(); row.scrollLeft += (Math.abs(e.deltaX) > Math.abs(e.deltaY) ? e.deltaX : e.deltaY)*(e.deltaMode ? 30 : 1); }, { passive: false });
  let from = null, pulled = false;   // drag with the mouse; touch scrolls the row natively
  row.addEventListener('pointerdown', e => { pulled = false; if (e.pointerType === 'mouse' && !e.button) from = { x: e.clientX, s: row.scrollLeft }; });
  row.addEventListener('pointermove', e => { if (!from) return; const dx = e.clientX - from.x; if (!pulled && Math.abs(dx) > 5){ pulled = true; row.setPointerCapture(e.pointerId); row.classList.add('drag'); } if (pulled) row.scrollLeft = from.s - dx; });
  const drop = () => { from = null; row.classList.remove('drag'); }; row.addEventListener('pointerup', drop); row.addEventListener('pointercancel', drop); row.addEventListener('pointerleave', () => { if (!pulled) drop(); });
  row.addEventListener('click', e => { if (pulled){ pulled = false; e.preventDefault(); e.stopPropagation(); } }, true); }
function showOne(id, d, it, from){ const row = from.parentElement; backTo = { kids: [...pGal.childNodes], from, row, at: row.scrollLeft, title: pTitle.textContent }; single = true;
  panelEl.classList.replace('list', 'one'); pTitle.textContent = it.title; pText.textContent = it.text; pGal.replaceChildren(el('img', 'shown', { src: ASSET + it.image, alt: '' })); pBack.focus({ preventScroll: true }); }
function goBack(){ if (!single) return closePanel(); single = false; panelEl.classList.replace('one', 'list'); pTitle.textContent = backTo.title; pText.textContent = ''; pGal.replaceChildren(...backTo.kids); backTo.row.scrollLeft = backTo.at; backTo.from.focus({ preventScroll: true }); }
function openPanel(hit){
  const id = panelFor(hit); if (!id) return false;
  const first = !focus.id; focus.fromPos.copy(cam.position); focus.fromQuat.copy(cam.quaternion); focus.move = calm ? 1 : 0; focus.id = id; focus.target = INSIDE.includes(hit) ? hit : id;
  stage.classList.toggle('narrow', stage.clientWidth < 760); aim(focus.target);
  const d = (DESC && DESC[id]) || {}; fill(id, d);
  panelEl.classList.toggle('bare', id === 'board'); panelEl.hidden = false; stage.classList.add('open'); hide();
  if (first){ pBack.focus({ preventScroll: true }); if (document.fullscreenElement && navigator.keyboard && navigator.keyboard.lock) navigator.keyboard.lock(['Escape']).catch(() => {}); }
  return true;
}
function closePanel(){
  if (!focus.id) return; focus.id = focus.target = null; focus.fromPos.copy(cam.position); focus.fromQuat.copy(cam.quaternion); focus.move = calm ? 1 : 0;
  panelEl.hidden = true; stage.classList.remove('open'); if (navigator.keyboard && navigator.keyboard.unlock) navigator.keyboard.unlock(); stage.focus({ preventScroll: true });
}
pBack.onclick = goBack;
// Esc goes back a step, then closes the panel; only the next Esc leaves full screen
document.addEventListener('keydown', e => { if (e.key === 'Escape' && focus.id){ e.preventDefault(); e.stopImmediatePropagation(); goBack(); } }, true);
document.addEventListener('fullscreenchange', () => { if (!document.fullscreenElement) closePanel(); });
addEventListener('hashchange', closePanel); document.getElementById('roll').addEventListener('click', closePanel, true);
new ResizeObserver(() => { if (focus.id){ stage.classList.toggle('narrow', stage.clientWidth < 760); aim(focus.target); } }).observe(stage);
const homeP = new T.Vector3(), homeQ = new T.Quaternion();
function applyFocus(dt){   // called once a frame, after the normal camera has been placed
  if (focus.move < 1) focus.move = Math.min(1, focus.move + Math.min(dt, .3)/.9);
  if (!focus.id && focus.move >= 1) return;
  const t = focus.move, e = t*t*(3 - 2*t); homeP.copy(focus.id ? focus.pos : cam.position); homeQ.copy(focus.id ? focus.quat : cam.quaternion);
  cam.position.lerpVectors(focus.fromPos, homeP, e); cam.quaternion.slerpQuaternions(focus.fromQuat, homeQ, e);
}
const ray = new T.Raycaster(), ndc = new T.Vector2();
function hitAt(e){ const r = stage.getBoundingClientRect(); ndc.set((e.clientX - r.left)/r.width*2 - 1, -(e.clientY - r.top)/r.height*2 + 1); ray.setFromCamera(ndc, cam); const h = ray.intersectObjects(pick, true)[0]; if (!h) return null; let o = h.object; while (o && !o.userData.id) o = o.parent; return o ? o.userData.id : null; }

// ---------- wide plantings, cut into columns ----------
// Grass, corn and trees stretch far past both edges of the view. As one instanced mesh each, every plant was drawn every
// frame; in columns, the ones outside the view are skipped (in the pond's reflection too).
function columns(im, width){
  const by = new Map(), m = new T.Matrix4(), c = new T.Color();
  for (let i = 0; i < im.count; i++){ im.getMatrixAt(i, m); if (!m.elements[5]) continue; const far = im.geometry.userData.far && m.elements[14] < -1.5, k = Math.floor(m.elements[12]/width) + (far ? '+' : ''); (by.get(k) || by.set(k, []).get(k)).push(i); }
  for (const [k, list] of by){ const o = new T.InstancedMesh(String(k).endsWith('+') ? im.geometry.userData.far : im.geometry, im.material, list.length); o.castShadow = im.castShadow; o.receiveShadow = im.receiveShadow;
    list.forEach((i, j) => { im.getMatrixAt(i, m); o.setMatrixAt(j, m); if (im.instanceColor){ im.getColorAt(i, c); o.setColorAt(j, c); } }); scene.add(o); }
  im.removeFromParent(); im.dispose(); }
scene.children.filter(o => o.isInstancedMesh && [grassM, needleM, leafM, barkM].includes(o.material)).forEach(o => columns(o, o.material === grassM ? 3.5 : 14));
scene.children.filter(o => o.isInstancedMesh && o.count > 2000).forEach(o => columns(o, 9));   // corn

// ---------- which passes see what ----------
scene.traverse(o => { if (o.isLight) o.layers.enableAll(); });   // same lights in every pass, so no material is ever rebuilt
[sky, woods, tent, fire, ...pick.filter(g => g.userData.id === 'chair'), glow, ...flames, reeds, ...scene.children.filter(o => wetM.includes(o.material))].forEach(o => o.traverse(c => c.layers.enable(LAYER.reflect)));
scene.children.filter(o => o.isInstancedMesh && (o.material === needleM || o.material === leafM || o.material === barkM)).forEach(o => o.layers.enable(LAYER.reflect));
const hidden = [], bloom = W.bloom(); let bloomOn = !!bloom;
if (bloom){
  const solid = o => o.isMesh && !o.isInstancedMesh && !flames.includes(o) && o !== sky && o !== ground && o !== pond.top && ![].concat(o.material).some(m => m.transparent || cropMs.includes(m));
  // everything that can stand in front of a light, as one plain black shape
  const gs = []; scene.updateMatrixWorld(true); scene.traverse(o => { if (!solid(o)) return; const g = new T.BufferGeometry(), src = o.geometry.index ? o.geometry.toNonIndexed() : o.geometry; g.setAttribute('position', src.attributes.position.clone()); g.applyMatrix4(o.matrixWorld); gs.push(g); });
  const block = new T.Mesh(BufferGeometryUtils.mergeGeometries(gs), bloom.black); gs.forEach(g => g.dispose()); block.layers.set(LAYER.solid); block.raycast = () => {}; scene.add(block); hidden.push(block);
  // stand-ins that share the real objects' shapes, seen only by the bloom pass
  const lit = (o, color, map = null) => { const g = new T.Mesh(o.geometry, new T.MeshBasicMaterial({ color, map, toneMapped: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 })); g.raycast = () => {}; g.layers.set(LAYER.glow); o.add(g); };
  flames.forEach(f => f.layers.enable(LAYER.glow)); bed.layers.enable(LAYER.glow);
  lit(scr, 0x3a3a3a, screenTex); if (boardTex) lit(boardScr, 0x303030, boardTex); lit(lcdScr, 0x909090, lcd); lit(lamp, 0xffb45a);
  glow.material.userData.k = .45;   // the painted halo steps back where real bloom takes over
}
W.bakeContact([...hidden, ground, basin, sky, pond.top, stream.top, streamBed, sparks, glow, ...flames, ...smoke, woods, ...scene.children.filter(o => o.isInstancedMesh && o !== peb), ...scene.children.filter(o => cropMs.includes(o.material))]);
// build every shader up front without freezing the page (the drivers compile in parallel; the still stays up meanwhile)
cam.position.set(0, 1.55, 6.6); cam.lookAt(0, 1.05, 0); resize();
if (pond.rt){ renderer.setRenderTarget(pond.rt); await renderer.compileAsync(scene, pond.rc); renderer.setRenderTarget(null); }
await renderer.compileAsync(scene, cam);

// nothing that casts a shadow moves (the sun is fixed, grass and flames don't cast), so the sun's shadow map is drawn once
renderer.shadowMap.autoUpdate = false; renderer.shadowMap.needsUpdate = true;
const timer = new T.Timer(); timer.connect(document);
function frame(){
  timer.update(); const t = timer.getElapsed();
  if (!calm) WIND.value = t;   // reduced motion: the grass stands still
  if (!isFinite(goal) || !isFinite(camX)) { goal = 0; camX = 0; }
  camX += (goal - camX) * (calm ? 1 : .08);
  cam.position.set(camX, 1.55, 6.6); cam.lookAt(camX, 1.05, 0); applyFocus(timer.getDelta());
  sky.position.copy(cam.position);
  if (!calm){
    flameU.t.value = t;
    flames.forEach((f, i) => { const k = 1 + Math.sin(t*7 + i*1.7)*.06 + Math.sin(t*17 + i)*.03; f.scale.set(1, k, 1); });
    fireL.intensity = FIRE_CD * (1 + Math.sin(t*11)*.1 + Math.sin(t*23.7)*.06 + Math.sin(t*5.3)*.05);
    charM.emissiveIntensity = .75 + Math.sin(t*2.3)*.15 + Math.sin(t*7.1)*.08;
    glow.material.opacity = (.62 + Math.sin(t*9)*.07)*(bloomOn ? glow.material.userData.k : 1); pond.fire.value = fireL.intensity/FIRE_CD; W.U.uT.value = t;
    const a = sparkG.attributes.position;
    for (let i = 0; i < SP; i++){ let y = a.getY(i) + sv[i]*.012; if (y > 2.4){ y = .4; a.setX(i, (Math.random()-.5)*.3); a.setZ(i, .6 + (Math.random()-.5)*.3); } a.setY(i, y); a.setX(i, a.getX(i) + Math.sin(t*3 + i)*.002); }
    a.needsUpdate = true;
    smoke.forEach(s => { const r = s.userData.r, p = (s.userData.p + t*.05) % 1, wind = .55 + .45*Math.sin(t*.45);   // same gusts as the grass
      s.position.set(Math.sin(p*5 + r*9)*.08*(1 - p) + p*p*.4*wind, .5 + p*1.15, -p*.2 + (r - .5)*.08); const sc = .18 + p*.5 + r*.12; s.scale.set(sc, sc, 1);
      s.material.opacity = Math.pow(Math.sin(p*Math.PI), 1.3) * (.3 - p*.2); s.material.rotation = p*(1.5 + r) + r*6; });
  }
  draw(); pace(timer.getDelta());
}
function draw(){
  pond.reflect(cam); if (bloomOn) bloom.draw(cam);
  renderer.setRenderTarget(null); renderer.clear(); renderer.render(scene, cam); if (bloomOn) bloom.over();
}
const pace = governor(Q, step => { if (step === 1 && renderer.getPixelRatio() > 1){ renderer.setPixelRatio(1); resize(); } else { bloomOn = false; Q.every = 30; W.U.uCaus.value = 0; } });
// render only while the card is on screen (and its page is showing)
let running = false;
const run = on => { if (on === running) return; running = on; renderer.setAnimationLoop(on ? frame : null); };
new IntersectionObserver(([en]) => run(en.isIntersecting)).observe(stage);
renderer.setRenderTarget(null); renderer.clear(); renderer.render(scene, cam);   // the full view first: the one-off sun shadow map only draws what this camera can see
draw();
load.classList.add('out'); setTimeout(() => load.remove(), 600);   // the still fades into the live scene
}
}
