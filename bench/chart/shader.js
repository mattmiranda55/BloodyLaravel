// The bars of the benchmark chart on blood-lang.org, drawn once. From BenchCharts.tsx in
// https://github.com/anomalyco/blood, Copyright (c) 2026 Anomaly, MIT License.
const VS = `#version 300 es
void main(){ vec2 p = vec2((gl_VertexID << 1) & 2, gl_VertexID & 2); gl_Position = vec4(p * 2.0 - 1.0, 0.0, 1.0); }`
const FS = `#version 300 es
precision highp float;
out vec4 color;
uniform vec2 resolution;
uniform float time, cell, dpr, rowH, halfH, barCy;
uniform int maxSlots;
uniform float fracs[8], lossMix[8], rivalMarks[8];
const vec3 BG = vec3(10.0/255.0), RED = vec3(220.0,31.0,58.0)/255.0, HATCH = vec3(0.19);
float hash(vec2 p){ p=fract(p*vec2(123.34,456.21)); p+=dot(p,p+45.32); return fract(p.x*p.y); }
float noise(vec2 p){ vec2 i=floor(p), f=fract(p), u=f*f*(3.0-2.0*f);
  return mix(mix(hash(i), hash(i+vec2(1,0)), u.x), mix(hash(i+vec2(0,1)), hash(i+vec2(1,1)), u.x), u.y); }
float fbm(vec2 p){ float v=0.0, a=0.5; mat2 r=mat2(0.8,0.6,-0.6,0.8);
  for(int i=0;i<4;i++){ v+=a*noise(p); p=r*p*2.03+11.7; a*=0.5; } return v; }
float ign(vec2 px){ return fract(52.9829189 * fract(0.06711056 * px.x + 0.00583715 * px.y)); }
float causticAt(vec2 css, float seed, float t){
  vec2 p = vec2(css.x/30.0, css.y/14.0) + vec2(seed*3.1, seed*1.7);
  float w1 = sin(p.x*2.1 - t*1.1 + fbm(p + vec2(-t*0.35, 0.0))*3.6);
  float w2 = sin(p.y*2.8 + t*0.85 + fbm(p*1.2 + vec2(0.0, t*0.25))*3.0);
  return pow(clamp(0.5 + 0.5*(w1*w2), 0.0, 1.0), 1.3); }
void main(){
  vec2 px = gl_FragCoord.xy; float totalH = float(maxSlots)*rowH, W = resolution.x/dpr;
  vec2 css = vec2(px.x/resolution.x*W, (resolution.y-px.y)/resolution.y*totalH);
  int idx = int(floor(css.y/rowH)); color = vec4(BG, 1.0);
  if (idx < 0 || idx >= maxSlots) return;
  float ly = css.y - (float(idx)*rowH + barCy), rightEdge = W - 1.0;
  if (abs(ly) > halfH || css.x > rightEdge) return;
  float barEnd = max(3.0, clamp(fracs[idx], 0.006, 1.0)*rightEdge), ux = clamp(css.x/barEnd, 0.0, 1.0), t = time*0.8;
  vec3 winCol = BG;
  if (css.x <= barEnd) {
    float lit = clamp(0.44 + 0.60*causticAt(vec2(css.x, ly), float(idx)+5.0, t) + smoothstep(0.68, 1.0, ux)*0.28, 0.0, 1.0);
    winCol = mix(BG, RED, step(ign(floor(px/cell)), lit));
  } else if (mod(css.x + ly, 6.0) < 1.1) winCol = HATCH;
  vec3 lossCol = mod(css.x + ly, 5.5) < 1.7 ? vec3(0.28) : vec3(0.09);
  if (abs(css.x - rightEdge*rivalMarks[idx]) < 0.9) lossCol = vec3(0.62);
  color = vec4(mix(winCol, lossCol, lossMix[idx]), 1.0);
}`
for (const canvas of document.querySelectorAll('canvas[data-rows]')) {
  const rows = JSON.parse(canvas.dataset.rows), dpr = Math.max(1, Math.min(devicePixelRatio || 1, 2))
  const gl = canvas.getContext('webgl2', { preserveDrawingBuffer: true })
  if (!gl) continue
  const box = canvas.getBoundingClientRect(), rowH = 46
  canvas.width = Math.round(box.width * dpr); canvas.height = Math.round(rows.length * rowH * dpr)
  const prog = gl.createProgram()
  for (const [type, src] of [[gl.VERTEX_SHADER, VS], [gl.FRAGMENT_SHADER, FS]]) {
    const s = gl.createShader(type); gl.shaderSource(s, src); gl.compileShader(s)
    if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) console.error(gl.getShaderInfoLog(s))
    gl.attachShader(prog, s)
  }
  gl.linkProgram(prog); gl.useProgram(prog); gl.viewport(0, 0, canvas.width, canvas.height)
  const u = n => gl.getUniformLocation(prog, n), pad = k => Array.from({ length: 8 }, (_, i) => rows[i]?.[k] ?? 0)
  gl.uniform2f(u('resolution'), canvas.width, canvas.height)
  for (const [n, v] of [['time', 1.5], ['cell', dpr], ['dpr', dpr], ['rowH', rowH], ['halfH', 8], ['barCy', rowH / 2]]) gl.uniform1f(u(n), v)
  gl.uniform1i(u('maxSlots'), rows.length)
  gl.uniform1fv(u('fracs'), pad('frac')); gl.uniform1fv(u('lossMix'), pad('loss')); gl.uniform1fv(u('rivalMarks'), pad('mark'))
  gl.drawArrays(gl.TRIANGLES, 0, 3)
}
document.body.dataset.ready = ''
