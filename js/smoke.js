// Dark WebGL smoke drifting over the background. Started after the first paint (so it never holds up the poster), and faded in.
{
const startSmoke = () => {
const c = document.getElementById('smoke'), gl = c.getContext('webgl', { premultipliedAlpha: true, alpha: true, antialias: false });
if (gl) {
  const vs = 'attribute vec2 p;void main(){gl_Position=vec4(p,0.,1.);}';
  const fs = `precision mediump float;uniform vec2 r;uniform float t;
  float h(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
  float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1.,0.)),f.x),mix(h(i+vec2(0.,1.)),h(i+1.),f.x),f.y);}
  float fbm(vec2 p){float v=0.,a=.5;for(int i=0;i<5;i++){v+=a*n(p);p=p*2.03+vec2(1.7,9.2);a*=.5;}return v;}
  void main(){vec2 uv=gl_FragCoord.xy/r.y*1.7;float T=t*.09;
    vec2 q=vec2(fbm(uv+vec2(0.,-T)),fbm(uv+vec2(5.2,1.3)-vec2(T*.5,T*.8)));
    float d=fbm(uv+2.4*q+vec2(T*.35,-T*1.1));
    d=smoothstep(.38,.86,d);float a=d*.7*(.75+.25*gl_FragCoord.y/r.y);
    gl_FragColor=vec4(vec3(.05,.03,.012)*a,a);}`;
  const sh = (type, src) => { const o = gl.createShader(type); gl.shaderSource(o, src); gl.compileShader(o); return o; };
  const pr = gl.createProgram(); gl.attachShader(pr, sh(gl.VERTEX_SHADER, vs)); gl.attachShader(pr, sh(gl.FRAGMENT_SHADER, fs)); gl.linkProgram(pr); gl.useProgram(pr);
  const b = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, b); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1,-1,3,-1,-1,3]), gl.STATIC_DRAW);
  const loc = gl.getAttribLocation(pr, 'p'); gl.enableVertexAttribArray(loc); gl.vertexAttribPointer(loc, 2, gl.FLOAT, false, 0, 0);
  const ur = gl.getUniformLocation(pr, 'r'), ut = gl.getUniformLocation(pr, 't');
  const still = matchMedia('(prefers-reduced-motion: reduce)');
  function size(){ c.width = Math.ceil(innerWidth / 2); c.height = Math.ceil(innerHeight / 2); gl.viewport(0, 0, c.width, c.height); gl.uniform2f(ur, c.width, c.height); }
  addEventListener('resize', size); size();
  const t0 = performance.now();
  function draw(now){ gl.uniform1f(ut, 20 + (now - t0) / 1000); gl.drawArrays(gl.TRIANGLES, 0, 3); if (!still.matches) requestAnimationFrame(draw); }
  requestAnimationFrame(t => { draw(t); c.classList.add('on'); });
  still.addEventListener('change', () => { if (!still.matches) requestAnimationFrame(draw); });
}
};
requestAnimationFrame(() => requestAnimationFrame(() => setTimeout(startSmoke, 0)));   // after the first frame has painted
}
