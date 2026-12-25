// Realism layer for the About me campsite (js/scene.js): quality tiers, additions to three's own light shaders,
// baked contact shadows, the ground, the pond, and selective bloom. Everything static is worked out once at start-up;
// per frame there is only the (small, occasional) pond reflection and the (quarter-size) bloom.
import * as T from 'three';

// ---------- quality tiers ----------
// low: phones and weak or software GPUs. No live reflection, caustics, bloom or AO maps, and a lower pixel ratio.
// mid: integrated laptop graphics. high: discrete GPUs. `?quality=low|mid|high` pins a tier (and stops the governor).
const TIERS = {
  low:  { name: 'low',  dpr: 1,   ao: false, bloom: false, reflect: 0,   every: 0, caustics: false, shadow: 1024, contact: 768 },
  mid:  { name: 'mid',  dpr: 1.2, ao: true,  bloom: true,  reflect: 320, every: 12,caustics: true,  shadow: 2048, contact: 1536 },
  high: { name: 'high', dpr: 2,   ao: true,  bloom: true,  reflect: 640, every: 2, caustics: true,  shadow: 4096, contact: 2048 }
};
export function pickTier(renderer){
  const pin = new URLSearchParams(location.search).get('quality'); if (TIERS[pin]) return { ...TIERS[pin], pinned: true };
  const gl = renderer.getContext(), ext = gl.getExtension('WEBGL_debug_renderer_info'), gpu = String(gl.getParameter(ext ? ext.UNMASKED_RENDERER_WEBGL : gl.RENDERER));
  const phone = matchMedia('(pointer: coarse)').matches && Math.min(screen.width, screen.height) < 900;
  const weak = /swiftshader|llvmpipe|basic render|software|mali|adreno|powervr|videocore|HD Graphics|UHD Graphics 6[01]/i.test(gpu) || (navigator.deviceMemory || 8) <= 2 || (navigator.hardwareConcurrency || 8) <= 2;
  if (phone || weak) return { ...TIERS.low };
  return { ...(/nvidia|geforce|rtx|radeon (rx|pro)|apple m\d/i.test(gpu) ? TIERS.high : TIERS.mid) };
}

// ---------- additions to the built-in light shaders ----------
// Switched per material with `defines`, so no extra uniforms or custom materials are needed:
//   GRIME     how much layered noise breaks up colour and roughness (0..1)
//   THIN      light passes through from behind (canvas, leaves, blades): the share that comes through
//   EMBER     glow gathers in the cracks of coals
//   NORIM     no sunset rim (ground, grass)
const f3 = v => `vec3(${v.x.toFixed(5)},${v.y.toFixed(5)},${v.z.toFixed(5)})`;
export function installShading(SUN){
  const C = T.ShaderChunk, swap = (k, a, b) => { if (!C[k].includes(a)) throw new Error('shader chunk changed: ' + k); C[k] = C[k].split(a).join(b); };
  C.roughnessmap_pars_fragment += `
    #if defined(GRIME) || defined(EMBER)
    float h3(vec3 p){ p = fract(p*vec3(.1031,.1030,.0973)); p += dot(p, p.yxz + 33.33); return fract((p.x + p.y)*p.z); }
    float n3(vec3 p){ vec3 i = floor(p), f = fract(p); f = f*f*(3. - 2.*f);
      return mix(mix(mix(h3(i),h3(i+vec3(1,0,0)),f.x), mix(h3(i+vec3(0,1,0)),h3(i+vec3(1,1,0)),f.x), f.y), mix(mix(h3(i+vec3(0,0,1)),h3(i+vec3(1,0,1)),f.x), mix(h3(i+vec3(0,1,1)),h3(i+vec3(1,1,1)),f.x), f.y), f.z); }
    #endif`;
  C.roughnessmap_fragment += `
    #ifdef GRIME
    { vec3 gp = cameraPosition - vViewPosition*mat3(viewMatrix); float gn = n3(gp*5.3)*.6 + n3(gp*23.)*.4;
      diffuseColor.rgb *= 1. + (gn - .5)*float(GRIME); roughnessFactor = clamp(roughnessFactor*(1. + (gn - .5)*float(GRIME)*1.3), .04, 1.); }
    #endif`;
  C.emissivemap_fragment += `
    #ifdef EMBER
    { vec3 gp = cameraPosition - vViewPosition*mat3(viewMatrix); float e = n3(gp*46.)*.6 + n3(gp*110.)*.4; totalEmissiveRadiance *= .15 + 2.6*smoothstep(.4, .8, e); }
    #endif`;
  // light through thin things: what falls on the far side comes out of this one, tinted by the material
  const L = C.lights_fragment_begin, at = L.indexOf('#if ( NUM_DIR_LIGHTS > 0 )'), call = 'RE_Direct( directLight, geometryPosition', thin = `
    #ifdef THIN
    reflectedLight.directDiffuse += directLight.color * diffuseColor.rgb * (float(THIN) * RECIPROCAL_PI) * saturate(.12 - dot(geometryNormal, directLight.direction));
    #endif
    `, sun = `
    #if UNROLLED_LOOP_INDEX == 0
    sunLit = directLight.color;
    #endif`;
  if (at < 0 || !L.includes(call)) throw new Error('shader chunk changed: lights_fragment_begin');
  C.lights_fragment_begin = 'vec3 sunLit = vec3(0.);\n' + L.slice(0, at).split(call).join(thin + call) + L.slice(at).split(call).join(sun + thin + call);
  // a thin sheet is its own shadow caster: look the shadow up a little toward the sun, not along the normal
  swap('shadowmap_vertex', 'shadowWorldNormal * directionalLightShadows[ i ].shadowNormalBias', `
      #ifdef THIN
      ${f3(SUN)} * .05
      #else
      shadowWorldNormal * directionalLightShadows[ i ].shadowNormalBias
      #endif
      `);
  C.lights_fragment_end += `
    #ifndef NORIM
    { // warm Fresnel rim: only where the sun reaches, only on edges turned toward it, only when looking into the light
      vec3 sv = normalize((viewMatrix*vec4(${f3(SUN)}, 0.)).xyz);
      float edge = pow(1. - saturate(dot(geometryNormal, geometryViewDir)), 4.);
      reflectedLight.directSpecular += sunLit * edge * smoothstep(-.25, .35, dot(geometryNormal, sv)) * saturate(-dot(geometryViewDir, sv)) * .16; }
    #endif
    #ifdef GLASS
    reflectedLight.directSpecular *= 0.; reflectedLight.indirectSpecular *= .35;
    #endif
    #ifndef GROUND
    { // ambient light fades close to the ground, most of all on sides and undersides
      float wy = cameraPosition.y - dot(viewMatrix[1].xyz, vViewPosition), up = dot(viewMatrix[1].xyz, geometryNormal);
      reflectedLight.indirectDiffuse *= 1. - .6*exp(-max(wy, 0.)*7.)*(.55 - .45*up); }
    #endif`;
  C.aomap_fragment += `
    #ifdef USE_AOMAP
    reflectedLight.directDiffuse *= mix(1., ambientOcclusion, .35);
    #endif`;
}

// ---------- pond ----------
// A small irregular basin at the front of the clearing, between the fire and the camera. pondR is 1 on the rim, 0 in the middle; the shader has the same formula.
export const POND = { x: .05, z: 2.84, rx: 1.12, rz: .4, depth: .3 };
export function pondR(x, z){ const a = (x - POND.x)/POND.rx, b = (z - POND.z)/POND.rz, t = Math.atan2(b, a); return Math.hypot(a, b)/(1 + .11*Math.sin(2*t + .8) + .07*Math.sin(3*t + 2.1) + .035*Math.sin(5*t)); }
// The stream behind the tent, winding from one side of the view to the other. It lies at the pond's water level, so one
// mirrored camera serves both. streamR is 0 along the middle and 1 at the water's edge.
export const STREAM = { level: -.016, depth: .45, z: x => -17.6 + 1.5*Math.sin(x*.075 + .6) + .6*Math.sin(x*.21 + 2), half: x => 4.3 + .6*Math.sin(x*.13 + 1) };
export const streamR = (x, z) => z > -5 || z < -31 ? 9 : Math.abs(z - STREAM.z(x))/STREAM.half(x);
const POND_GLSL = `
  float pondR(vec2 p){ vec2 q = (p - vec2(${POND.x.toFixed(3)},${POND.z.toFixed(3)}))/vec2(${POND.rx.toFixed(3)},${POND.rz.toFixed(3)}); float d = length(q); if (d > 2.4) return d; float t = atan(q.y, q.x); return d/(1. + .11*sin(2.*t + .8) + .07*sin(3.*t + 2.1) + .035*sin(5.*t)); }`;
// light focused by ripples onto whatever lies under the water
const CAUSTIC_GLSL = `
  uniform float uT, uCaus; uniform float uWater;
  float caustic(vec2 p){ p = mod(p*3.4, 6.28318) - 250.; vec2 i = p; float c = 1.;
    for (int n = 0; n < 4; n++){ float t = uT*.55*(1. - 3.5/float(n + 1)); i = p + vec2(cos(t - i.x) + sin(t + i.y), sin(t - i.y) + cos(t + i.x)); c += 1./length(vec2(p.x/(sin(i.x + t)/.005), p.y/(cos(i.y + t)/.005))); }
    c = 1.17 - pow(c/5., 1.4); return min(pow(abs(c), 6.), 1.6); }
  vec3 underwater(vec3 col, vec3 p){ float d = uWater - p.y; if (d <= 0.) return col*mix(.5, 1., smoothstep(0., .06, -d));   // the wet line just above the surface
    if (uCaus > 0.) col += (col*2.2 + vec3(.02,.011,.004))*vec3(1.4,1.05,.65)*caustic(p.xz)*uCaus*smoothstep(0., .03, d)*exp(-d*2.);
    return col*exp(-d*vec3(5.,5.6,7.)); }`;

export function makeWorld({ renderer, scene, Q, SUN, noise, calm }){
  const U = { uT: { value: 0 }, uCaus: { value: Q.caustics ? 1.1 : 0 }, uWater: { value: 0 }, uNoise: { value: noise }, uContact: { value: null } };
  // ---------- contact shadows, baked once ----------
  // An orthographic camera under the ground looks up at the camp: how close each thing is to the ground becomes a tight dark
  // line where it touches (red) and a broad soft shade beneath it (green). Blurred, then read by the ground's material.
  const AREA = { x: .9, z: -.6, w: 14, d: 11 };
  function bakeContact(hidden){
    const w = Q.contact, h = Math.round(w*AREA.d/AREA.w), opt = { depthBuffer: true, generateMipmaps: false }, a = new T.WebGLRenderTarget(w, h, opt), b = new T.WebGLRenderTarget(w, h, { depthBuffer: false, generateMipmaps: true, minFilter: T.LinearMipmapLinearFilter });
    const c = new T.OrthographicCamera(-AREA.w/2, AREA.w/2, AREA.d/2, -AREA.d/2, 0, .75); c.position.set(AREA.x, -.05, AREA.z); c.up.set(0, 0, -1); c.lookAt(AREA.x, 1, AREA.z);
    const near = new T.ShaderMaterial({ side: T.DoubleSide, vertexShader: 'varying float vY; void main(){\n#include <beginnormal_vertex>\n#include <begin_vertex>\n vec4 wp = vec4(transformed,1.);\n#ifdef USE_INSTANCING\n wp = instanceMatrix*wp;\n#endif\n wp = modelMatrix*wp; vY = wp.y; gl_Position = projectionMatrix*viewMatrix*wp; }',
      fragmentShader: 'varying float vY; void main(){ float y = max(vY, 0.); gl_FragColor = vec4(pow(max(0., 1. - y/.09), 1.5), pow(max(0., 1. - y/.7), 1.6), 0., 1.); }' });
    const bg = scene.background, env = scene.environment, vis = hidden.map(o => o.visible); hidden.forEach(o => o.visible = false); scene.overrideMaterial = near;
    renderer.setRenderTarget(a); renderer.clear(); renderer.render(scene, c); scene.overrideMaterial = null; hidden.forEach((o, i) => o.visible = vis[i]);
    const m = quad(`uniform sampler2D t; uniform vec2 d; varying vec2 vUv; void main(){ float r = 0., g = 0., s = 0.; for (int i = -6; i <= 6; i++){ float k = exp(-float(i*i)/14.); r += texture2D(t, vUv + d*float(i)*.45).r*k; g += texture2D(t, vUv + d*float(i)*3.2).g*k; s += k; } gl_FragColor = vec4(r/s, g/s, 0., 1.); }`, { t: { value: null }, d: { value: new T.Vector2() } });
    const px = w/1024; for (let i = 0; i < 2; i++){ m.pass(a, b, { t: a.texture, d: [px/w, 0] }, b); m.pass(b, a, { t: b.texture, d: [0, px/h] }, a); } m.pass(a, b, { t: a.texture, d: [px*.3/w, 0] }, b);
    renderer.setRenderTarget(null); near.dispose(); m.dispose(); a.dispose(); scene.background = bg; scene.environment = env; U.uContact.value = b.texture;
  }
  // full-screen pass helper
  function quad(fs, uniforms, extra = {}){
    const mat = new T.ShaderMaterial({ uniforms, depthTest: false, depthWrite: false, toneMapped: false, vertexShader: 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = vec4(position.xy, 0., 1.); }', fragmentShader: fs, ...extra });
    const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute([-1,-1,0, 3,-1,0, -1,3,0], 3)); g.setAttribute('uv', new T.Float32BufferAttribute([0,0, 2,0, 0,2], 2));
    const o = new T.Mesh(g, mat); o.frustumCulled = false; const s = new T.Scene(); s.add(o); const c = new T.Camera();
    return { mat, scene: s, cam: c, dispose(){ g.dispose(); mat.dispose(); }, draw(target){ renderer.setRenderTarget(target); renderer.render(s, c); },
      pass(_, __, u, target){ mat.uniforms.t.value = u.t; mat.uniforms.d.value.set(...u.d); this.draw(target); } };
  }

  // ---------- ground ----------
  // one material for everything underfoot: photographed forest floor, broken up by three scales of noise so it never tiles,
  // worn to packed dirt round the fire, ashy by the ring, damp in patches and at the water's edge
  function groundMaterial(m, inPond){
    m.defines = { ...m.defines, GROUND: '', NORIM: '', ...(inPond ? { BASIN: '' } : {}) };
    m.onBeforeCompile = sh => { Object.assign(sh.uniforms, U);
      sh.vertexShader = 'varying vec3 vWP;\n' + sh.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\n vWP = position;');
      sh.fragmentShader = 'varying vec3 vWP; uniform sampler2D uNoise, uContact;\n' + POND_GLSL + '\n#ifdef BASIN\n' + CAUSTIC_GLSL + '\n#endif\n' + sh.fragmentShader
        .replace('#include <map_fragment>', `
          float pr = pondR(vWP.xz);
          #ifndef BASIN
          if (pr < .985) discard;
          #endif
          vec2 P = vWP.xz; vec4 nz = texture2D(uNoise, P*.043), nm = texture2D(uNoise, P*.19 + nz.xy*.3), nf = texture2D(uNoise, P*.9 + .37);
          #ifdef USE_MAP
          vec3 ga = texture2D(map, vMapUv).rgb, gb = texture2D(map, mat2(.8,-.6,.6,.8)*vMapUv*.41 + .37).rgb;   // the same photo again, turned and larger
          diffuseColor.rgb *= mix(ga, gb, smoothstep(.38, .62, nm.r)*.7);
          #endif
          diffuseColor.rgb *= (.72 + .56*nz.g)*(.8 + .4*nm.g)*(.88 + .24*nf.g);
          diffuseColor.rgb = mix(diffuseColor.rgb, diffuseColor.rgb*vec3(.86,1.02,.72), smoothstep(.5, .72, nm.b)*.3);   // mossy patches
          float rd = length(P - vec2(0., 1.)), worn = 1. - smoothstep(1.3, 3.3, rd + (nm.r - .5)*1.9 + (nf.r - .5)*.7);
          float lum = dot(diffuseColor.rgb, vec3(.3,.59,.11));
          diffuseColor.rgb = mix(diffuseColor.rgb, vec3(1.2,.86,.52)*(lum*.62 + .02)*(.78 + .44*nf.b), worn*.72);
          float ash = 1. - smoothstep(.34, .95, length(P - vec2(0.,.6)) + (nf.a - .5)*.35 + (nm.a - .5)*.3);
          diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.05,.044,.038)*(.55 + .9*nf.g), ash*.8);
          float damp = max(smoothstep(.53, .68, nm.a)*(1. - smoothstep(1.2, 3.6, length(P - vec2(-.3,.9))))*(1. - ash)*.75, 1. - smoothstep(1., 1.32, pr + (nf.r - .5)*.22));
          diffuseColor.rgb *= 1. - .42*damp;`)
        .replace('#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\n roughnessFactor = clamp(mix(roughnessFactor*(.86 + .28*nf.r), .4 + .2*nf.g, damp), .05, 1.);')
        .replace('#include <normal_fragment_maps>', T.ShaderChunk.normal_fragment_maps.replace('mapN.xy *= normalScale;', 'mapN.xy *= normalScale*(1. - .45*worn)*(1. - .4*damp)*(1. - smoothstep(9., 40., length(vViewPosition))*.8);'))
        .replace('#include <aomap_fragment>', `#include <aomap_fragment>
          { float dst = 1. - .92*smoothstep(8., 32., length(vViewPosition)); reflectedLight.directSpecular *= dst; reflectedLight.indirectSpecular *= dst;
            vec2 cu = vec2(.5 - (P.x - ${AREA.x.toFixed(2)})/${AREA.w.toFixed(1)}, .5 - (P.y - (${AREA.z.toFixed(2)}))/${AREA.d.toFixed(1)});
            if (cu.x > 0. && cu.x < 1. && cu.y > 0. && cu.y < 1.){ vec2 k = texture2D(uContact, cu).rg; float t = 1. - .8*smoothstep(0., .75, k.r), s = 1. - .6*k.g;
              reflectedLight.indirectDiffuse *= t*s; reflectedLight.indirectSpecular *= t*s; reflectedLight.directDiffuse *= mix(1., t*s, .72); reflectedLight.directSpecular *= t; } }`)
        .replace('#include <opaque_fragment>', `
          #ifdef BASIN
          outgoingLight = underwater(outgoingLight, vWP);
          #endif
          #include <opaque_fragment>`); };
    m.customProgramCacheKey = () => 'ground' + (inPond ? 1 : 0);
    return m;
  }
  // stones that stand in the water take the same light and wetness
  function wetStone(m){ m.onBeforeCompile = sh => { Object.assign(sh.uniforms, U); sh.vertexShader = 'varying vec3 vWP;\n' + sh.vertexShader.replace('#include <project_vertex>', '#include <project_vertex>\n vWP = (modelMatrix*vec4(transformed,1.)).xyz;');
      sh.fragmentShader = 'varying vec3 vWP;\n' + CAUSTIC_GLSL + '\n' + sh.fragmentShader.replace('#include <opaque_fragment>', 'outgoingLight = underwater(outgoingLight, vWP);\n#include <opaque_fragment>'); }; m.customProgramCacheKey = () => 'wetstone'; return m; }

  // ---------- water ----------
  let shared = null;
  function water(groundY, rippleTex){
    const RN = 72, RR = 14, disc = f => { const pos = [], dep = [], uv = [], idx = [];
      for (let r = 0; r <= RR; r++) for (let i = 0; i <= RN; i++){ const t = i/RN*Math.PI*2, k = r/RR*1.015, e = 1/(pondR(POND.x + Math.cos(t)*POND.rx, POND.z + Math.sin(t)*POND.rz) || 1), x = POND.x + Math.cos(t)*POND.rx*k*e, z = POND.z + Math.sin(t)*POND.rz*k*e, [y, d] = f(x, z, k); pos.push(x, y, z); dep.push(d); uv.push((x + 250)/500, .5 - z/500); }
      for (let r = 0; r < RR; r++) for (let i = 0; i < RN; i++){ const a = r*(RN + 1) + i, b = a + RN + 1; idx.push(a, a + 1, b, b, a + 1, b + 1); }
      const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(pos, 3)); g.setAttribute('uv', new T.Float32BufferAttribute(uv, 2)); g.setAttribute('depth', new T.Float32BufferAttribute(dep, 1)); g.setIndex(idx); g.computeVertexNormals(); return g; };
    const ss = (a, b, v) => { v = Math.min(1, Math.max(0, (v - a)/(b - a))); return v*v*(3 - 2*v); };
    const bank = (x, z) => groundY(x, z) - POND.depth*Math.pow(1 - ss(.0, 1.0, pondR(x, z)), .85);
    let lvl = 1e9; for (let i = 0; i < 64; i++){ const t = i/64*Math.PI*2; lvl = Math.min(lvl, groundY(POND.x + Math.cos(t)*POND.rx, POND.z + Math.sin(t)*POND.rz)); } lvl -= .016; U.uWater.value = lvl;
    const bankG = disc((x, z) => [bank(x, z), 0]), topG = disc((x, z) => [lvl, lvl - bank(x, z)]);
    // planar reflection: the camera mirrored in the surface draws only what matters (sky, clouds, trees, tent, chairs, fire) small
    const rt = Q.reflect ? new T.WebGLRenderTarget(Q.reflect, Math.round(Q.reflect*.6), { type: T.HalfFloatType }) : null, rc = new T.PerspectiveCamera(), M = new T.Matrix4(); rc.layers.set(LAYER.reflect);
    let far = null; const uni = { ...U, tR: { value: rt && rt.texture }, uM: { value: M }, uRip: { value: rippleTex }, uFire: { value: new T.Vector3(0, .5, .6) }, uFireK: { value: 1 } };
    const mk = extra => new T.ShaderMaterial({ transparent: true, depthWrite: false, defines: { ...(rt ? { LIVE: '' } : {}), ...extra },
      uniforms: uni,
      vertexShader: 'attribute float depth; uniform mat4 uM; varying vec3 vWP; varying float vD; varying vec4 vR; void main(){ vWP = position; vD = depth; vR = uM*vec4(position,1.); gl_Position = projectionMatrix*viewMatrix*vec4(position,1.); }',
      fragmentShader: `uniform sampler2D tR, uRip; uniform float uT, uFireK; uniform vec3 uFire; varying vec3 vWP; varying float vD; varying vec4 vR;
        void main(){ if (vD <= 0.) discard; vec2 p = vWP.xz;
          #ifdef STREAM
          vec2 w = texture2D(uRip, p*vec2(.09, .2) + vec2(-uT*.016, uT*.002)).xy + texture2D(uRip, p*vec2(.24, .5) + vec2(-uT*.03, -uT*.004)).xy - 1.; vec2 push = vec2(.007, .03);   // long ripples drawn out by the current; far off, they shift the picture less
          #else
          vec2 w = texture2D(uRip, p*.55 + vec2(uT*.011, uT*.017)).xy + texture2D(uRip, p*1.35 + vec2(-uT*.02, uT*.013)).xy - 1.; vec2 push = vec2(.022, .05);
          #endif
          vec3 N = normalize(vec3(w.x*.09, 1., w.y*.09)), V = normalize(cameraPosition - vWP); float F = .04 + .96*pow(1. - max(dot(N, V), 0.), 3.1);
          vec3 R = reflect(-V, N);
          #ifdef LIVE
          vec2 at = vR.xy/vR.w + w*push;
          #ifdef STREAM
          at.y -= .075;   // seen this flat, ripples turn mostly toward the viewer and mirror higher sky than still water would
          #endif
          vec3 refl = min(texture2D(tR, at).rgb, vec3(4.));
          #else
          vec3 refl = mix(vec3(.62,.27,.09), vec3(.2,.09,.085), smoothstep(.05,.6,R.y));   // low tier: the sky's own gradient
          #ifdef STREAM
          refl = mix(vec3(.05,.022,.01), vec3(.50,.20,.055), smoothstep(-.3, -.02, w.x + w.y*.6 + .08*sin(p.x*.9)));   // and a hint of the dark trees between the gold
          #endif
          #endif
          float s = max(dot(R, ${f3(SUN)}), 0.); refl += vec3(1.,.5,.16)*pow(s, 260.)*2.2;
          vec3 H = normalize(normalize(uFire - vWP) + V); refl += vec3(1.,.42,.12)*pow(max(dot(N, H), 0.), 420.)*1.6*uFireK;
          float murk = 1. - exp(-vD*9.), a = F + (1. - F)*murk*.82, edge = smoothstep(0., .035, vD);
          gl_FragColor = vec4((refl*F + vec3(.012,.013,.009)*(1. - F)*murk*.82)/max(a, 1e-3), a*edge);
          #include <tonemapping_fragment>
          #include <colorspace_fragment>
        }` });
    const mat = mk({}), top = new T.Mesh(topG, mat); top.renderOrder = 2; let n = 0; const last = new T.Matrix4(), box = new T.Sphere(new T.Vector3(POND.x, lvl, POND.z), 1.5), fr = new T.Frustum(), pv = new T.Matrix4(), q = new T.Quaternion(), dir = new T.Vector3(), upv = new T.Vector3();
    const BIAS = new T.Matrix4().set(.5,0,0,.5, 0,.5,0,.5, 0,0,.5,.5, 0,0,0,1);
    function reflect(cam){
      if (!rt || !Q.reflect) return; cam.updateMatrixWorld(); fr.setFromProjectionMatrix(pv.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse)); if (!fr.intersectsSphere(box) && !(far && fr.intersectsBox(far))) return;
      const moved = !last.equals(cam.matrixWorld); if (!moved && (calm || n++ % Q.every)) return; if (moved && n && n++ % 2) return; if (moved) n = 1; last.copy(cam.matrixWorld);   // still view: only the fire flickers, so a few times a second is enough
      cam.getWorldQuaternion(q); dir.set(0, 0, -1).applyQuaternion(q); upv.set(0, 1, 0).applyQuaternion(q); rc.position.copy(cam.position); rc.position.y = 2*lvl - cam.position.y; dir.y *= -1; upv.y *= -1; rc.up.copy(upv);
      rc.lookAt(dir.add(rc.position)); rc.projectionMatrix.copy(cam.projectionMatrix); rc.projectionMatrixInverse.copy(cam.projectionMatrixInverse); rc.updateMatrixWorld(); M.multiplyMatrices(BIAS, rc.projectionMatrix).multiply(rc.matrixWorldInverse);
      renderer.setRenderTarget(rt); renderer.clear(); renderer.render(scene, rc); renderer.setRenderTarget(null);
    }
    // ---------- the stream: the same water, stretched along its course ----------
    shared = () => { far = new T.Box3(new T.Vector3(-30, lvl - .1, -25), new T.Vector3(30, lvl + .1, -12)); return { mat: mk({ STREAM: '' }), lvl }; };
    return { bankG, top, reflect, rt, rc, level: lvl, bank, fire: mat.uniforms.uFireK };
  }

  function stream(groundY){
    const NX = 260, X = 74, strip = (n, k, f) => { const pos = [], dep = [], uv = [], idx = [];
      for (let i = 0; i <= NX; i++) for (let j = 0; j <= n; j++){ const x = (i/NX*2 - 1)*X, t = (j/n*2 - 1)*k, z = STREAM.z(x) + t*STREAM.half(x), [y, d] = f(x, z, Math.abs(t)); pos.push(x, y, z); dep.push(d); uv.push((x + 250)/500, .5 - z/500); }
      for (let i = 0; i < NX; i++) for (let j = 0; j < n; j++){ const a = i*(n + 1) + j, b = a + n + 1; idx.push(a, a + 1, b, b, a + 1, b + 1); }
      const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(pos, 3)); g.setAttribute('uv', new T.Float32BufferAttribute(uv, 2)); g.setAttribute('depth', new T.Float32BufferAttribute(dep, 1)); g.setIndex(idx); g.computeVertexNormals(); return g; };
    const { mat, lvl } = shared(), top = new T.Mesh(strip(14, 1.08, (x, z) => [lvl, lvl - groundY(x, z)]), mat); top.renderOrder = -3; top.raycast = () => {};   // before the card trees, which stand in front of it and write no depth
    return { top, bankG: strip(26, 2.4, (x, z, t) => [groundY(x, z) - .06*Math.min(1, Math.max(0, (t - 2)/.4)), 0]) };
  }

  // ---------- selective bloom ----------
  // Only things that give off light are drawn (their own layer) into a quarter-size buffer, behind black stand-ins for
  // whatever is in front of them; blurred at two sizes and added over the finished frame.
  function bloom(){
    if (!Q.bloom) return null;
    const mk = (d) => new T.WebGLRenderTarget(4, 4, { type: T.HalfFloatType, depthBuffer: d }), mask = mk(true), a = mk(false), b = mk(false), c = mk(false), e = mk(false), black = new T.MeshBasicMaterial({ color: 0, side: T.DoubleSide, toneMapped: false });
    const blur = quad('uniform sampler2D t; uniform vec2 d; varying vec2 vUv; void main(){ vec3 s = texture2D(t, vUv).rgb*.227; s += (texture2D(t, vUv + d*1.3846).rgb + texture2D(t, vUv - d*1.3846).rgb)*.3162; s += (texture2D(t, vUv + d*3.2308).rgb + texture2D(t, vUv - d*3.2308).rgb)*.0703; gl_FragColor = vec4(s, 1.); }', { t: { value: null }, d: { value: new T.Vector2() } });
    const mix = quad('uniform sampler2D t, t2; varying vec2 vUv; void main(){ vec3 c = texture2D(t, vUv).rgb*.3 + texture2D(t2, vUv).rgb*.34; c = c/(1. + c*.6); gl_FragColor = vec4(pow(c, vec3(1./1.45)), 1.); }', { t: { value: b.texture }, t2: { value: e.texture } }, { transparent: true, blending: T.CustomBlending, blendSrc: T.OneFactor, blendDst: T.OneMinusSrcColorFactor, blendSrcAlpha: T.ZeroFactor, blendDstAlpha: T.OneFactor });
    const bc = new T.PerspectiveCamera(), sz = new T.Vector2(), seen = new T.Matrix4(); let tick = 0, sized = 0;
    return { black, mask, dispose(){ [mask, a, b, c, e].forEach(r => r.dispose()); }, draw(cam){
      renderer.getDrawingBufferSize(sz); const w = Math.max(8, sz.x >> 2), h = Math.max(8, sz.y >> 2); if (mask.width !== w || mask.height !== h){ mask.setSize(w, h); a.setSize(w, h); b.setSize(w, h); c.setSize(w >> 2, h >> 2); e.setSize(w >> 2, h >> 2); }
      cam.updateMatrixWorld(); if (seen.equals(cam.matrixWorld) && sized === sz.x*1e5 + sz.y && tick++ % 3) return; seen.copy(cam.matrixWorld); sized = sz.x*1e5 + sz.y;   // still view: every third frame is plenty for a flicker
      bc.copy(cam, false); renderer.setRenderTarget(mask); renderer.clear(); bc.layers.set(LAYER.solid); renderer.render(scene, bc); bc.layers.set(LAYER.glow); renderer.render(scene, bc);
      blur.pass(0, 0, { t: mask.texture, d: [1/w, 0] }, a); blur.pass(0, 0, { t: a.texture, d: [0, 1/h] }, b); blur.pass(0, 0, { t: b.texture, d: [2/w, 0] }, c); blur.pass(0, 0, { t: c.texture, d: [0, 4/h] }, e); blur.pass(0, 0, { t: e.texture, d: [6/w, 0] }, c); blur.pass(0, 0, { t: c.texture, d: [0, 6/h] }, e);
      renderer.setRenderTarget(null); }, over(){ mix.draw(null); } };
  }
  return { U, bakeContact, groundMaterial, wetStone, water, stream, bloom };
}
// ---------- sky ----------
// Designed in display colours and shared by everything that has to melt into it: the dome, the clouds and the haze on far trees.
const SKY_GLSL = `
  float hh(vec2 p){ return fract(sin(dot(p, vec2(127.1,311.7)))*43758.5453); }
  float nn(vec2 p){ vec2 i = floor(p), f = fract(p); f = f*f*(3.-2.*f); return mix(mix(hh(i),hh(i+vec2(1,0)),f.x), mix(hh(i+vec2(0,1)),hh(i+vec2(1,1)),f.x), f.y); }
  float fb(vec2 p){ float s = 0., a = .5; for (int i = 0; i < 4; i++){ s += a*nn(p); p = mat2(.8,.6,-.6,.8)*p*2.07; a *= .5; } return s; }
  // the exact inverse of three's ACES curve: turns a colour as seen on screen into the light that produces it
  vec3 unACES(vec3 y){ y = inverse(mat3(vec3(1.60475,-.10208,-.00327), vec3(-.53108,1.10813,-.07276), vec3(-.07367,-.00605,1.07602)))*y; y = clamp(y, 0., .97);
    vec3 a = 1. - .983729*y, b = .0245786 - .432951*y, c = -(.000090537 + .238081*y), v = (-b + sqrt(b*b - 4.*a*c))/(2.*a);
    return max(inverse(mat3(vec3(.59719,.076,.0284), vec3(.35458,.90834,.13383), vec3(.04823,.01566,.83777)))*v, 0.)*.6; }
  vec3 toLight(vec3 c){ return unACES(pow(clamp(c, 0., .985), vec3(2.2))); }
  // deep orange on the horizon, then amber and gold, dusty peach, soft coral, and mauve overhead; every step overlaps the next
  vec3 skyBase(vec3 d, vec3 sun){ float az = atan(d.x, -d.z), s = max(dot(d, sun), 0.);
    float drift = fb(vec2(az*2.2 + 3., d.y*7.)) - .47, h = max(0., d.y + drift*.07*smoothstep(0., .12, d.y));
    vec3 c = mix(vec3(.87,.40,.17), vec3(.95,.61,.27), smoothstep(-.01,.075,h));
    c = mix(c, vec3(.93,.67,.42), smoothstep(.04,.15,h)); c = mix(c, vec3(.86,.52,.36), smoothstep(.11,.25,h));
    c = mix(c, vec3(.64,.38,.34), smoothstep(.19,.42,h)); c = mix(c, vec3(.24,.20,.29), smoothstep(.36,.8,h));
    c *= mix(vec3(.70,.56,.55), vec3(1.), smoothstep(.72, 1., s));                                   // cooler and dimmer away from the sun
    c *= 1. + drift*.16;
    float veil = fb(vec2(az*3. + drift*2., d.y*34.)); c = mix(c, c*.72 + vec3(.29,.20,.12), smoothstep(.42,.75,veil)*exp(-d.y*d.y*60.)*.42);   // haze lying in layers
    return c; }`;
const DITHER = 'gl_FragColor.rgb += (hh(gl_FragCoord.xy) + hh(gl_FragCoord.xy + 17.3) - 1.)/255.;';   // hides the steps between 8-bit colours
const OUT = '\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n';
export function skyMaterial(SUN){ return new T.ShaderMaterial({ side: T.BackSide, depthWrite: false, fog: false, uniforms: { sun: { value: SUN } },
  vertexShader: 'varying vec3 vW; void main(){ vW = position; gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.); }',
  fragmentShader: `uniform vec3 sun; varying vec3 vW; ${SKY_GLSL}
    void main(){ vec3 d = normalize(vW); float ang = acos(min(dot(d, sun), 1.)); vec3 c = skyBase(d, sun);
      // the sun: light spreading through haze, brightest at its heart, with no edge anywhere
      c += vec3(.17,.12,.05)*exp(-ang*4.5) + vec3(.16,.17,.13)*exp(-ang*ang*70.);
      float cl = smoothstep(.46, .8, fb(vec2(atan(d.x, -d.z)*3.4 + 7., d.y*21.) + nn(d.xy*vec2(4.,11.))*.8))*smoothstep(.07,.17,d.y)*(1. - smoothstep(.34,.6,d.y)); c = mix(c, c*.8 + vec3(.2,.13,.09), cl*.3);   // thin high cloud
      vec3 l = toLight(c); l += vec3(.9,.62,.3)*exp(-ang*18.) + vec3(1.5,1.2,.75)*exp(-ang*ang*2600.);
      gl_FragColor = vec4(l, 1.); ${OUT} ${DITHER} }` }); }

// ---------- cumulus ----------
// Each cloud is a real volume (lobes on a flat base, eroded by 3D noise) marched once at start-up, with a second march toward
// the sun for its shading, and kept as a small picture. Per frame it costs one textured card.
// az, h: where it stands in the sky; w: width (all radians)
const CLOUDS = [{ az: -.255, h: .185, w: .30, sd: 1 }, { az: .055, h: .232, w: .17, sd: 2 }, { az: .335, h: .165, w: .24, sd: 3 }, { az: -.60, h: .2, w: .34, sd: 5 }];
export function makeClouds({ renderer, SUN, Q }){
  const group = new T.Group(), hi = Q.name !== 'low', w = hi ? 640 : 320, R = 480;
  const bake = new T.ShaderMaterial({ depthTest: false, depthWrite: false, blending: T.NoBlending, uniforms: { sd: { value: 0 }, L: { value: new T.Vector3() } }, vertexShader: 'varying vec2 v; void main(){ v = uv; gl_Position = vec4(position.xy*2., 0., 1.); }',
    fragmentShader: `uniform float sd; uniform vec3 L; varying vec2 v;
      float h1(float n){ return fract(sin(n*91.7 + sd*13.13)*4375.85); }
      float h3(vec3 p){ p = fract(p*vec3(.1031,.1030,.0973) + sd*.37); p += dot(p, p.yxz + 33.33); return fract((p.x + p.y)*p.z); }
      float n3(vec3 p){ vec3 i = floor(p), f = fract(p); f = f*f*(3. - 2.*f); return mix(mix(mix(h3(i),h3(i+vec3(1,0,0)),f.x), mix(h3(i+vec3(0,1,0)),h3(i+vec3(1,1,0)),f.x), f.y), mix(mix(h3(i+vec3(0,0,1)),h3(i+vec3(1,0,1)),f.x), mix(h3(i+vec3(0,1,1)),h3(i+vec3(1,1,1)),f.x), f.y), f.z); }
      float dens(vec3 p, int oct){ float m = 0.;
        for (int i = 0; i < 9; i++){ float k = float(i), x = (k/8. - .5)*2.05 + (h1(k) - .5)*.2, up = 1. - abs(x)*.72, r = .2 + .27*up*(.55 + .75*h1(k + 20.)); vec3 q = (p - vec3(x, -.3 + r*.55 + .33*up*h1(k + 40.), (h1(k + 60.) - .5)*.4))/r; m = max(m, 1. - dot(q, q)*.62) ; }
        if (m <= 0.) return 0.; float n = 0., a = .5; vec3 q = p*3.9; for (int i = 0; i < oct; i++){ n += a*n3(q); q = q*2.13 + 5.; a *= .5; }
        return clamp((m*.98 + (n - .5)*2.35 - .3)*2.2, 0., 1.)*smoothstep(-.42, -.27, p.y + (n - .5)*.16); }
      void main(){ vec3 p = vec3((v.x - .5)*3., (v.y - .5)*1.5 + .08, 1.); float dz = 2./float(STEPS), Tr = 1., lit = 0., amb = 0.; p.z -= dz*h3(vec3(gl_FragCoord.xy, 3.));
        for (int i = 0; i < STEPS; i++){ float d = dens(p, 5); if (d > .01){ float t = 0.; for (int j = 1; j <= 5; j++) t += dens(p + L*float(j)*float(j)*.03, 3)*float(2*j - 1)*.03;
            float a = 1. - exp(-d*dz*7.5); lit += Tr*a*(exp(-t*7.)*.85 + exp(-t*1.6)*.15); amb += Tr*a*smoothstep(-.45, .5, p.y); Tr *= 1. - a; if (Tr < .02) break; } p.z -= dz; }
        float e = smoothstep(0., .08, v.x)*smoothstep(1., .92, v.x)*smoothstep(0., .08, v.y)*smoothstep(1., .92, v.y); gl_FragColor = vec4(lit, amb, 0., 1. - Tr)*e; }`, defines: { STEPS: hi ? 40 : 22 } });
  const q = new T.Mesh(new T.PlaneGeometry(1, 1), bake); q.frustumCulled = false; const s = new T.Scene(); s.add(q); const cam = new T.Camera();
  for (const c of CLOUDS){ const dir = new T.Vector3(Math.sin(c.az)*Math.cos(c.h), Math.sin(c.h), -Math.cos(c.az)*Math.cos(c.h));
    const rt = new T.WebGLRenderTarget(w, w/2, { depthBuffer: false, generateMipmaps: true, minFilter: T.LinearMipmapLinearFilter });
    const o = new T.Mesh(new T.PlaneGeometry(1, .5), new T.ShaderMaterial({ transparent: true, depthWrite: false, fog: false, blending: T.CustomBlending, blendSrc: T.OneFactor, blendDst: T.OneMinusSrcAlphaFactor, uniforms: { t: { value: rt.texture }, sun: { value: SUN } },
      vertexShader: 'varying vec2 v; varying vec3 vW; void main(){ v = uv; vW = (modelMatrix*vec4(position,1.)).xyz - cameraPosition; gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.); }',
      fragmentShader: `uniform sampler2D t; uniform vec3 sun; varying vec2 v; varying vec3 vW; ${SKY_GLSL}
        void main(){ vec4 k = texture2D(t, v); if (k.a < .004) discard; vec3 d = normalize(vW), sky = skyBase(d, sun); float lit = k.r/k.a, up = k.g/k.a, near = smoothstep(.8, 1., dot(d, sun));
          vec3 c = mix(vec3(.58,.35,.30), vec3(.82,.56,.43), up)*mix(.86, 1.04, near) + vec3(.52,.42,.25)*lit*mix(.75, 1., near);   // rose-grey body, peach shoulders, gold where the sun gets through
          c = mix(c, sky, .2 + .3*(1. - smoothstep(.08, .22, d.y))); gl_FragColor = vec4(toLight(c), 1.); ${OUT} ${DITHER} float a = smoothstep(0., 1., k.a)*.93; gl_FragColor = vec4(gl_FragColor.rgb*a, a); }` }));
    o.position.copy(dir).multiplyScalar(R); o.lookAt(0, 0, 0); o.scale.setScalar(c.w*R*1.18); o.updateMatrixWorld(); o.renderOrder = -3; o.raycast = () => {}; group.add(o);
    bake.uniforms.sd.value = c.sd; bake.uniforms.L.value.copy(SUN).sub(dir).applyQuaternion(o.quaternion.clone().invert()).normalize().add(new T.Vector3(0, .12, -.55)).normalize();
    renderer.setRenderTarget(rt); renderer.render(s, cam); }
  renderer.setRenderTarget(null); bake.dispose(); q.geometry.dispose(); return group;
}

// ---------- woods and grass running out to the horizon ----------
// The scene's own trees and grass, photographed once into a sheet of pictures (same models, same light) and set out as cards,
// thousands in one draw call, sorted from the back. Rows get closer together to the eye, smaller, softer and hazier with
// distance, and part along the line of sight to the sun, so everything runs to one vanishing point.
export async function makeWoods({ renderer, scene, Q, SUN, trees, trunk, barkM, grass, grassM, groundY, noise2, hash }){
  const CELL = 4.5, COLS = 8, ROWS = 3, px = { low: 160, mid: 256, high: 384 }[Q.name], studio = new T.Scene(), gone = [];
  studio.environment = scene.environment; studio.environmentIntensity = scene.environmentIntensity; studio.environmentRotation.copy(scene.environmentRotation);
  scene.children.filter(o => o.isHemisphereLight || o.isDirectionalLight).forEach(l => { const c = l.clone(); c.castShadow = false; studio.add(c); });
  for (let i = 0; i < 16; i++){ const { g, m } = trees[i % trees.length], o = new T.Group(), k = .87 + hash(i, 2, 301)*.05; o.position.set((i % COLS + .5)*CELL, (1 + (i >> 3))*CELL + .36, 0); const leafy = i % trees.length > 4; o.rotation.y = leafy ? i*2.4 : (i & 1 ? 1 : -1)*(1.37 + hash(i, 4, 301)*.4); o.scale.set(1, k, 1); o.add(new T.Mesh(g, m)); if (leafy) o.add(new T.Mesh(trunk, barkM)); studio.add(o); }
  const d = new T.Object3D(), col = new T.Color();   // eight strips of meadow, thinning out toward both ends
  grass.forEach((g, gi) => { const n = [340, 150, 210][gi], im = new T.InstancedMesh(g, grassM, n*8); for (let i = 0; i < n*8; i++){ const c = i, cell = i % 8, x = (hash(c, gi, 302) + hash(i >> 8, c, 303)*.13) % 1 - .5, edge = Math.pow(Math.max(0, 1 - Math.abs(x)*2), .4), s = (.75 + hash(c, gi, 304)*.7)*(.45 + .55*edge)*1.35;
      d.position.set((cell + .5 + x*.93)*CELL, .02, (hash(c, gi, 305) - .5)*.8); d.rotation.set(0, hash(i, gi, 306)*6.28, 0); d.scale.set(s*1.25, s, s*1.25); d.updateMatrix(); im.setMatrixAt(i, d.matrix); const k = .75 + hash(i, gi, 307)*.6, w = hash(i, gi, 308); col.setRGB(k*(.86 + w*.4), k*(1.12 + w*.1), k*(.62 + w*.2)); im.setColorAt(i, col); } studio.add(im); gone.push(im); });
  const rt = new T.WebGLRenderTarget(px*COLS, px*ROWS, { type: T.HalfFloatType, samples: 4, generateMipmaps: true, minFilter: T.LinearMipmapLinearFilter }); rt.texture.anisotropy = 4;
  const oc = new T.OrthographicCamera(0, COLS*CELL, ROWS*CELL, 0, .1, 40); oc.position.z = 20; const cc = renderer.getClearColor(new T.Color()), ca = renderer.getClearAlpha();
  renderer.setRenderTarget(rt); await renderer.compileAsync(studio, oc); renderer.setClearColor(0, 0); renderer.setRenderTarget(rt); renderer.clear(); renderer.render(studio, oc); renderer.setRenderTarget(null); renderer.setClearColor(cc, ca); gone.forEach(g => g.dispose());

  const list = [], few = Q.name === 'low' ? 1.5 : 1; let id = 0; const r = s => hash(id & 255, id >> 8, s);
  const tree = (x, z, h, broad) => { let c = Math.floor(r(320)*16); if (broad && c % 7 < 5) c = 5 + (c & 1) + (c > 8 ? 7 : 0); const wide = c % 7 > 4, k = h/4.2*CELL, g = .62 + r(321)*.62, w = r(322);
    list.push({ z, x, y: groundY(x, z) - k*(wide ? .24 : .09), w: k*(wide ? .95 + r(323)*.5 : .8 + r(323)*.45)*(r(324) < .5 ? -1 : 1), h: k, u: [c % 8/COLS, (1 + (c >> 3))/ROWS, 1/COLS, .985/ROWS], c: wide ? [g*(.36 + w*w*.4), g*(1. + w*.14), g*.9] : [g*(.8 + w*.2), g*(1.25 + w*.2), g*1.02] }); };
  const turf = (x, z, w, h) => { const c = Math.floor(r(330)*8), g = (.8 + r(331)*.5)*(.78 + noise2(x*.16, z*.3 + 60)*.55), q = noise2(x*.07 + 7, z*.07), v = .3, far = Math.min(1, Math.max(0, (-z - 9)/26)); list.push({ z, x, y: groundY(x, z) - .03, w: w*(r(332) < .5 ? -1 : 1), h, u: [c/COLS, 0, 1/COLS, v/ROWS], c: [g*(1.02 - far*.42 + q*.3), g*(.9 + far*.14 + q*.16), g*(.74 + far*.12)] }); };
  const reach = z => -z*.86 + 13, vista = z => ({ x: SUN.x/SUN.z*z, half: 13*Math.pow(Math.max(0, 1 - (-z - 60)/235), 1.25) });
  // grass: from where the real clumps end, right through the trees
  for (let z = -8; z > -235;){ const step = (.55 + Math.max(0, -z - 11.5)*.021)*few, w = 3.1 + -z*.034; for (let x = -reach(z); x < reach(z); x += w*.62){ id++; const X = x + (r(340) - .5)*w*.7, Z = z - r(341)*step; if (r(344) > (-Z - 7)/17 || noise2(X*.11 + 31, Z*.11) < .3 && -z < 60) continue; if (Z < -45 && Z > -83 && X > -71 && X < 18.5) continue; const sd = streamR(X, Z), near = Z > STREAM.z(X); if (sd < 1.12 || near && sd < 2.3 && r(345) < .55) continue; turf(X, Z, w*(.85 + r(342)*.4), (near && sd < 3 ? .5 : 1)*w*.3*(.62 + noise2(X*.21, Z*.21 + 9)*.75 + r(343)*.2)*(-z > 60 ? 1.25 : 1)); } z -= step; }
  // woods: groves and gaps, tall and low, thickening into a continuous forest
  for (let z = -47; z > -330;){ const step = (2.6 + (-z - 47)*.034)*few, gap = 1.75 + -z*.0145; for (let x = -reach(z); x < reach(z); x += gap*few){ id++; const X = x + (r(350) - .5)*gap*1.5, Z = z - r(351)*step, v = vista(Z), grove = noise2(X*.045 + 80, Z*.045 + 5), off = Math.abs(X - v.x) - v.half*(.7 + grove*.7);
      if (off < 0 || (Z > -84 && (X > -73 && X < 21 || grove < .5))) continue; if (grove < .36 && r(352) < .75) continue; const rise = Math.min(1, .5 + off/26)*(Z > -84 ? .66 : 1);   // lower by the open strip, taller to the sides
      tree(X, Z, (4.2 + grove*8.6 + r(353)*r(354)*5.5)*rise, r(355) < .2 + (noise2(X*.05 + 11, Z*.05) - .42)*1.7); } z -= step; }
  list.sort((a, b) => a.z - b.z); const n = list.length, g = new T.InstancedBufferGeometry(), at = (k, s, f) => { const a = new Float32Array(n*s); list.forEach((o, i) => a.set(f(o), i*s)); g.setAttribute(k, new T.InstancedBufferAttribute(a, s)); };
  g.setAttribute('position', new T.Float32BufferAttribute([-.5,0,0, .5,0,0, .5,1,0, -.5,1,0], 3)); g.setIndex([0, 1, 2, 0, 2, 3]); g.instanceCount = n; at('aP', 3, o => [o.x, o.y, o.z]); at('aS', 2, o => [o.w, o.h]); at('aU', 4, o => o.u); at('aC', 3, o => o.c);
  const m = new T.ShaderMaterial({ transparent: true, depthWrite: false, side: T.DoubleSide, fog: false, blending: T.CustomBlending, blendSrc: T.OneFactor, blendDst: T.OneMinusSrcAlphaFactor, uniforms: { t: { value: rt.texture }, sun: { value: SUN } },
    vertexShader: `attribute vec3 aP, aC; attribute vec2 aS; attribute vec4 aU; uniform vec3 sun; varying vec2 v; varying vec3 vC, vH; varying float vF, vB; ${SKY_GLSL}
      void main(){ vB = aU.w < .2 ? 0. : 1.; vec3 p = aP + vec3(position.x*aS.x, position.y*aS.y, 0.); v = aU.xy + vec2(position.x + .5, position.y)*aU.zw; vC = aC; vec3 e = aP - cameraPosition; float d = length(e);
        // air between here and there: colour drains toward the sky behind, most of all low down
        vF = (1. - exp(-max(d - 48., 0.)/135.))*.84; vF = min(.9, vF + .1*(1. - position.y)*smoothstep(60., 170., d)); vec3 dir = normalize(vec3(e.x, 0., e.z)); dir.y = .035; vH = toLight(skyBase(normalize(dir), sun)*vec3(.76,.74,.70));
        gl_Position = projectionMatrix*viewMatrix*vec4(p, 1.); }`,
    fragmentShader: `uniform sampler2D t; varying vec2 v; varying vec3 vC, vH; varying float vF, vB; ${SKY_GLSL}
      void main(){ vec4 k = texture2D(t, v, vF*1.3); if (k.a < .01) discard; gl_FragColor = vec4(mix(k.rgb/k.a*vC*mix(smoothstep(-.05, .16, v.y)*.45 + .55, 1., vB), vH, vF), 1.); ${OUT} ${DITHER} float a = min(1., k.a*1.2)*max(vB, smoothstep(0., .055, v.y)); gl_FragColor = vec4(gl_FragColor.rgb*a, a); }` });
  const o = new T.Mesh(g, m); o.frustumCulled = false; o.renderOrder = -2; o.raycast = () => {}; o.userData.keep = true; o.userData.count = n; return o;
}
export const LAYER = { glow: 1, solid: 2, reflect: 3 };

// Watches the real frame time and steps down once if the machine cannot keep up: pixel ratio first, then the extra passes.
export function governor(Q, apply){
  let n = 0, sum = 0, step = 0; if (Q.pinned) return () => {};
  return dt => { if (step > 1 || dt <= 0 || dt > .5) return; if (++n < 20) return; sum += dt; if (n < 60) return; const ms = sum/41*1000; n = sum = 0; if (ms > 55){ step++; apply(step); } };
}
