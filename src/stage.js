/* The live 3-D stage behind the TV screens (WebGL2, no libraries).
 *
 * Every location was path-traced once per light: lamps (key), hearth (fire) and moonlight (storm), plus a depth map.
 * The stage adds those lights back together sixty times a second, so the fire flickers, lightning really lights the
 * room and the lamps can dip, while the depth map gives the camera a real drift. Flames, rain, mist, dust, breathing
 * and blinking are drawn live on top, then bloom, film grain and a filmic tone curve finish the frame.
 *
 *   Stage.start(canvas)        -> false if WebGL2 is missing (the page then shows still pictures instead)
 *   Stage.show(name, opts)     cross-fades to a scene. opts: { mood: 'normal'|'dim'|'reveal', dim: 0..1, shift: x }
 *   Stage.lightning(strength)  one flash
 */
(function () {
'use strict';
const VS = `#version 300 es
in vec2 p; out vec2 uv; void main(){ uv = p*.5+.5; uv.y = 1.-uv.y; gl_Position = vec4(p,0,1); }`;
const HASH = `
float h1(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); }
float vn(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h1(i),h1(i+vec2(1,0)),f.x),mix(h1(i+vec2(0,1)),h1(i+vec2(1,1)),f.x),f.y); }
float fbm(vec2 p){ float s=0.,a=.5; for(int i=0;i<4;i++){ s+=a*vn(p); p=p*2.03+17.1; a*=.5; } return s; }`;
const SCENE = `#version 300 es
precision highp float; in vec2 uv; out vec4 o;
uniform sampler2D K,F,S,D,B; uniform vec3 scale, lit; uniform vec2 near_far, off; uniform vec2 res; uniform float t, zoom, d0, alpha, mist, rainD, rainAmt, dust, flash, blink, breathe, shift; uniform vec4 blinkR; uniform vec4 fl[12]; uniform int nfl; uniform vec4 hearth; uniform vec4 chest; uniform vec4 eyes; uniform vec3 mistCol; uniform vec4 smoke;
${HASH}
float disp(vec2 p){ return texture(D,p).r; }
float dist(float d){ return 1./(d*(1./near_far.x-1./near_far.y)+1./near_far.y); }
float dOf(float z){ return clamp((1./z-1./near_far.y)/(1./near_far.x-1./near_far.y),0.,1.); }
vec2 mir(vec2 p){ return abs(mod(p+1.,2.)-1.) ; }
vec3 dec(sampler2D T, vec2 p, float s){ vec3 c=texture(T,p).rgb; return pow(c,vec3(2.2))*s; }
void main(){
  float A = res.x/res.y*(9./16.);                                   // cover-fit a 16:9 plate
  vec2 q = uv-.5; if(A>1.) q.y/=A; else q.x*=A; q = q/zoom + .5; q.x += shift;
  // breathing: the chest swells a little, the head follows
  float nearMask = 0.;
  if(breathe>0.){ vec2 c=(q-chest.xy)*vec2(16./9.,1.); float g=exp(-dot(c,c)/(chest.z*chest.z)); nearMask=smoothstep(chest.w*.82,chest.w,disp(q)); float b=sin(t*1.25)*.5+.5*sin(t*1.25-.6); q.y += breathe*.0032*b*g; q.x += breathe*(q.x-chest.x)*-.010*b*g; }
  // parallax: walk the depth map from near to far until the ray meets it
  vec2 p=q; float hN=1.; float pd=0.; vec2 pp=q;
  for(int i=0;i<=22;i++){ float h=1.-float(i)/22.; vec2 c=q-off*(h-d0); float d=disp(clamp(c,.001,.999)); if(d>=h){ float a=d-h, b=max(hN-pd,1e-4); float w=b/(a+b); p=mix(pp,c,clamp(w,0.,1.)); break; } pp=c; hN=h; pd=d; p=c; }
  p=clamp(p,vec2(.0015),vec2(.9985)); float d=disp(p), z=dist(d);
  float wetZone = rainAmt>0. ? smoothstep(rainD,rainD*1.05,z) : 0.;
  vec2 rp=p;
  if(wetZone>0.){ // water running down the glass bends what is behind it
    vec2 g=p*vec2(46.,9.); float id=floor(g.x); g.y-=t*(.25+.5*h1(vec2(id,3.)))+h1(vec2(id,7.))*9.; vec2 f=fract(g)-.5; f.x+=.22*sin(g.y*3.+id); float drop=smoothstep(.24,.0,length(f*vec2(1.,1.6)))*step(.45,h1(vec2(id,floor(g.y)))); rp+=drop*f*vec2(.010,.02)*wetZone; }
  vec3 k=dec(K,rp,scale.x), f=dec(F,rp,scale.y), s=dec(S,rp,scale.z);
  if(blink>0.){ vec2 b=(rp-blinkR.xy)/(blinkR.zw-blinkR.xy); if(all(greaterThan(b,vec2(0.)))&&all(lessThan(b,vec2(1.)))){ vec2 a=(rp-eyes.xy)*vec2(16./9.,1.), e=(rp-eyes.zw)*vec2(16./9.,1.); float r=chest.z*.105; float m=max(smoothstep(r,r*.72,length(a*vec2(.80,1.25))),smoothstep(r,r*.72,length(e*vec2(.80,1.25))))*blink; vec2 y=vec2(b.x,clamp(b.y,.01,.99)/3.); vec3 g=vec3(2.2);
    k=mix(k,pow(texture(B,y).rgb,g)*scale.x,m); f=mix(f,pow(texture(B,y+vec2(0,1./3.)).rgb,g)*scale.y,m); s=mix(s,pow(texture(B,y+vec2(0,2./3.)).rgb,g)*scale.z,m); } }
  vec3 col=k*lit.x+f*lit.y+s*lit.z;
  // rain beyond the glass
  if(rainAmt>0.){ float zz=mix(1.,wetZone,step(0.,rainD)); float r=0.; for(int i=0;i<3;i++){ float fi=float(i); vec2 g=(uv*vec2(res.x/res.y,1.)+vec2(uv.y*.10,0.))*vec2(34.+fi*22.,2.2+fi*.9); g.y-=t*(6.5-fi*1.1); float id=h1(vec2(floor(g.x),fi)); g.y+=id*17.; vec2 c=vec2(fract(g.x)-.5,fract(g.y)); float on=step(.62,h1(vec2(floor(g.x),floor(g.y)+fi*9.))); r+=on*smoothstep(.10,.0,abs(c.x))*smoothstep(0.,.5,c.y)*smoothstep(1.,.7,c.y)*(.5-.12*fi); } col+=r*rainAmt*zz*vec3(.55,.68,.9)*(.05+.16*lit.z); }
  // mist hugging the distance
  if(mist>0.){ float n=fbm(vec2(p.x*3.2-t*.035,p.y*5.+t*.012)+d); float m=clamp((1.-d)*1.15-.1,0.,1.)*smoothstep(.15,.95,n+.35*p.y)*mist; col=mix(col,mistCol*(.55+.8*lit.z),m*.75); }
  // the hearth
  if(hearth.w>0.){ vec2 c=hearth.xy+off*(dOf(hearth.w)-d0); vec2 g=(q-c)*vec2(16./9.,1.)/hearth.z; g.y=-g.y; if(abs(g.x)<.75&&g.y>-.15&&g.y<1.25){
      float y=max(g.y,0.); float n=fbm(vec2(g.x*3.2,y*2.1-t*1.9)); float n2=fbm(vec2(g.x*7.+9.,y*4.2-t*3.3)); float w=.52-.30*y; float body=smoothstep(w,w*.15,abs(g.x+(n-.5)*.45*y)); float fl_=body*smoothstep(.12,.62,n*1.05+n2*.35+.30-y*1.02)*smoothstep(-.06,.10,g.y);
      vec3 fc=mix(vec3(1.,.16,.015),vec3(1.,.62,.16),smoothstep(.25,.95,fl_)); fc=mix(fc,vec3(1.,.90,.55),smoothstep(.75,1.,fl_)*(1.-y)); float occ=smoothstep(dOf(hearth.w)+.09,dOf(hearth.w)+.03,d); col+=fc*fl_*2.6*lit.y*occ;
      for(int i=0;i<9;i++){ float fi=float(i); float l=fract(t*(.16+.05*h1(vec2(fi,1.)))+h1(vec2(fi,2.))); vec2 e=vec2((h1(vec2(fi,4.))-.5)*.7+.10*sin(t*2.+fi*2.),l*1.15); col+=vec3(1.,.42,.08)*smoothstep(.016,.0,length(g-e))*(1.-l)*3.*lit.y; } } }
  // candle flames
  for(int i=0;i<nfl;i++){ vec2 c=fl[i].xy+off*(dOf(fl[i].w)-d0); vec2 g=(q-c)*vec2(16./9.,1.)/fl[i].z; g.y=-g.y; float r2=dot(g,g); if(r2<40.){ float fi=float(i); float fk=.82+.18*sin(t*11.+fi*5.)*sin(t*7.3+fi*3.); g.x+=(vn(vec2(t*2.2+fi*7.,0.))-.5)*.55*max(g.y+.4,0.); float y=g.y+.5; float w=.30*sqrt(clamp(y,0.,1.))*(1.-smoothstep(.15,1.35,y)); float b=smoothstep(w,w*.3,abs(g.x))*step(0.,y)*smoothstep(1.35,.9,y); float occ=smoothstep(dOf(fl[i].w)+.10,dOf(fl[i].w)+.04,d); vec3 fc=mix(vec3(.25,.35,1.),mix(vec3(1.,.86,.52),vec3(1.,.5,.12),smoothstep(.4,1.2,y)),smoothstep(.0,.25,y)); col+=(fc*b*3.4+vec3(1.,.48,.16)*.20*fk/(1.+r2*1.6))*occ*min(1.,lit.x*1.4); } }
  // cigar smoke
  if(smoke.w>0.){ vec2 g=(q-smoke.xy)*vec2(16./9.,1.)/smoke.z; g.y=-g.y; if(g.y>0.&&g.y<3.&&abs(g.x)<1.5){ float x=g.x+.5*(fbm(vec2(g.y*1.1-t*.22,3.))-.47)*g.y; float n=fbm(vec2(x*5.,g.y*2.-t*.45)); col+=vec3(.75,.78,.85)*.10*smoothstep(.10+.24*g.y,0.,abs(x))*n*smoothstep(3.,.8,g.y)*smoothstep(0.,.2,g.y)*(lit.x+lit.z); } }
  // dust turning in the lamplight
  if(dust>0.){ for(int i=0;i<3;i++){ float fi=float(i); float sc=9.+fi*6.; vec2 g=(uv+off*(.6-fi*.2)*1.4)*vec2(res.x/res.y,1.)*sc+vec2(t*.05*(1.+fi),-t*.035)+fi*31.; vec2 id=floor(g); vec2 r=vec2(h1(id),h1(id+7.)); vec2 c=fract(g)-.5-(r-.5)*.7-.12*vec2(sin(t*.5+r.x*9.),cos(t*.4+r.y*9.)); float a=step(.72,h1(id+3.)); col+=a*smoothstep(.030+.02*r.x,.0,length(c))*dust*(.25+.75*sin(t*.7+r.y*20.)*sin(t*.7+r.y*20.))*(k*.35*lit.x+vec3(.10,.075,.045)*lit.x+s*.2*lit.z); } }
  o=vec4(col,alpha);
}`;
const DOWN = `#version 300 es
precision highp float; in vec2 uv; out vec4 o; uniform sampler2D T; uniform vec2 px; uniform float cut;
void main(){ vec2 u=vec2(uv.x,1.-uv.y); vec3 c=vec3(0.); for(int x=-1;x<=1;x+=2)for(int y=-1;y<=1;y+=2)c+=texture(T,u+vec2(x,y)*px).rgb; c*=.25; if(cut>0.){ float l=max(c.r,max(c.g,c.b)); c*=max(l-cut,0.)/max(l,1e-4); c=min(c,vec3(6.)); } o=vec4(c,1); }`;
const BLUR = `#version 300 es
precision highp float; in vec2 uv; out vec4 o; uniform sampler2D T; uniform vec2 dir;
void main(){ vec2 u=vec2(uv.x,1.-uv.y); vec3 c=texture(T,u).rgb*.227; float w[4]=float[](.1946,.1216,.0541,.0162); for(int i=1;i<5;i++){ c+=(texture(T,u+dir*float(i)).rgb+texture(T,u-dir*float(i)).rgb)*w[i-1]; } o=vec4(c,1); }`;
const POST = `#version 300 es
precision highp float; in vec2 uv; out vec4 o; uniform sampler2D T,B1,B2; uniform float t, expo, dim, sat, blurry; uniform vec2 res; uniform vec3 tint;
${HASH}
vec3 aces(vec3 x){ return clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0.,1.); }
void main(){ vec2 u=vec2(uv.x,1.-uv.y); vec2 c=u-.5; float r=dot(c,c);
  vec3 a; a.r=texture(T,u+c*r*.0045).r; a.g=texture(T,u).g; a.b=texture(T,u-c*r*.0045).b;
  vec3 b1=texture(B1,u).rgb, b2=texture(B2,u).rgb; a=mix(a,texture(B2,u).rgb*0.+a,0.); a+=b1*.55+b2*.75;
  a*=expo*tint; float l=dot(a,vec3(.2126,.7152,.0722)); a=mix(vec3(l),a,sat); a=aces(a);
  a=mix(a,a*a*(3.-2.*a),.35);                                                   // a little more bite in the mid-tones
  a=pow(a,vec3(1./2.2)); a*=1.-smoothstep(.12,.62,r)*.62; a*=1.-dim;
  float g=h1(gl_FragCoord.xy+fract(t)*vec2(311.,173.))-.5; a+=g*.030*(1.-.5*l); o=vec4(a,1); }`;

let gl, cv, prog = {}, fbo = {}, quad, W = 0, H = 0, q = 1, running = false, half = null;
const scenes = {}, loading = {};
const T0 = performance.now();
let cur = null, prev = null, fade = 1, fadeMs = 1800, tShow = 0, flashAt = [], mood = {}, moodTo = {}, blinkAt = 3, slow = 0, frames = 0, last = 0, acc = 0, base = 'assets/';
const MOODS = { normal: { key: 1, fire: 1, storm: 1, expo: 1, sat: 1.06, dim: 0, tint: [1, 1, 1] },
                dim: { key: .55, fire: .75, storm: .8, expo: .72, sat: .9, dim: .18, tint: [.95, .97, 1.06] },
                reveal: { key: .10, fire: 1.0, storm: 1.7, expo: 1.0, sat: .85, dim: 0, tint: [1.05, .93, .95] } };
// how each place behaves: rain threshold (metres), mist, dust, camera travel
const LOOK = {
  exterior:     { rain: 1, rainD: -1, mist: .85, mistCol: [.075, .10, .17], dust: 0, move: 1.1, storm: 1.0 },
  study:        { rain: .8, rainD: 7.6, dust: .8, move: 1 }, library: { dust: 1, move: 1 }, gallery: { rain: 0, dust: .7, move: 1 },
  conservatory: { rain: 1.2, rainD: 11, mist: .35, mistCol: [.05, .075, .12], dust: .15, move: 1 },
  cellar:       { mist: .30, mistCol: [.05, .035, .022], dust: 1, move: 1 }, bedrooms: { dust: .6, move: 1 },
  vivienne: { dust: .6, move: .7 }, marsh: { dust: .6, move: .7 }, clara: { dust: .5, move: .7 }, crane: { dust: .6, move: .7 }, vane: { dust: .5, move: .7, smoke: [.30, .98, .20] }, iris: { dust: .8, move: .7 } };

function sh(type, src) { const s = gl.createShader(type); gl.shaderSource(s, src); gl.compileShader(s); if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(s)); return s; }
function program(fs) {
  const p = gl.createProgram(); gl.attachShader(p, sh(gl.VERTEX_SHADER, VS)); gl.attachShader(p, sh(gl.FRAGMENT_SHADER, fs)); gl.bindAttribLocation(p, 0, 'p'); gl.linkProgram(p);
  if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(p));
  const u = {}; for (let i = 0; i < gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS); i++) { const n = gl.getActiveUniform(p, i).name.replace('[0]', ''); u[n] = gl.getUniformLocation(p, n); }
  return { p, u };
}
function tex(img) {
  const t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); gl.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL, gl.NONE);
  if (img) gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, gl.RGBA, gl.UNSIGNED_BYTE, img); else gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, 1, 1, 0, gl.RGBA, gl.UNSIGNED_BYTE, new Uint8Array(4));
  for (const [k, v] of [[gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, k, v);
  return t;
}
function target(w, h) { const t = tex(null); gl.texImage2D(gl.TEXTURE_2D, 0, half ? gl.RGBA16F : gl.RGBA8, w, h, 0, gl.RGBA, half ? gl.HALF_FLOAT : gl.UNSIGNED_BYTE, null); const f = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, f); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, t, 0); return { t, f, w, h }; }
function resize() {
  const w = Math.max(2, Math.round(Math.min(innerWidth * Math.min(devicePixelRatio || 1, 2), 2560) * q)), h = Math.max(2, Math.round(w * innerHeight / Math.max(1, innerWidth)));
  if (w === W && h === H) return; W = cv.width = w; H = cv.height = h;
  for (const k in fbo) { gl.deleteTexture(fbo[k].t); gl.deleteFramebuffer(fbo[k].f); }
  const a = Math.max(2, w >> 2), b = Math.max(2, h >> 2), c = Math.max(2, w >> 4), d = Math.max(2, h >> 4);
  fbo = { main: target(w, h), a1: target(a, b), a2: target(a, b), b1: target(c, d), b2: target(c, d) };
}
const image = src => new Promise((ok, no) => { const i = new Image(); i.onload = () => ok(i); i.onerror = no; i.src = src; });

function load(name) {
  if (scenes[name]) return Promise.resolve(scenes[name]);
  if (loading[name]) return loading[name];
  const m = self.MANOR_SCENES[name], u = k => image(`${base}scenes/${name}-${k}.webp`);
  return loading[name] = Promise.all([u('key'), u('fire'), u('storm'), u('depth'), m.blink ? u('blink') : null]).then(im => {
    const s = scenes[name] = { name, m, L: LOOK[name] || {}, K: tex(im[0]), F: tex(im[1]), S: tex(im[2]), D: tex(im[3]), B: tex(im[4]) }, at = m.at;
    s.flames = Object.keys(at).filter(k => /^c\d/.test(k)).slice(0, 12).flatMap(k => [at[k][0], at[k][1], at[k][3] * .030 * 16 / 9, at[k][2]]);
    s.hearth = at.fire ? [at.fire[0], at.fire[1], at.fire[3] * .64 * 16 / 9, at.fire[2]] : [0, 0, 1, 0]; delete loading[name];
    const old = Object.keys(scenes).filter(k => k !== name && scenes[k] !== cur && scenes[k] !== prev); while (old.length > 3) { const o = scenes[old[0]]; ['K', 'F', 'S', 'D', 'B'].forEach(k => gl.deleteTexture(o[k])); delete scenes[old.shift()]; }   // keep video memory modest
    return s;
  }).catch(e => { delete loading[name]; throw e; });
}

function start(canvas, assetBase) {
  cv = canvas; if (assetBase) base = assetBase;
  try {
    gl = cv.getContext('webgl2', { antialias: false, alpha: false, powerPreference: 'high-performance' }); if (!gl) return false;
    half = gl.getExtension('EXT_color_buffer_float') || gl.getExtension('EXT_color_buffer_half_float');
    prog = { scene: program(SCENE), down: program(DOWN), blur: program(BLUR), post: program(POST) };
  } catch (e) { console.warn('Stage: ' + e.message); return false; }
  quad = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, quad); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);
  cv.addEventListener('webglcontextlost', e => { e.preventDefault(); running = false; document.body.classList.add('noStage'); });
  mood = Object.assign({ shift: 0, zoom: 1 }, MOODS.normal, { tint: [1, 1, 1] }); moodTo = Object.assign({}, mood); running = true; requestAnimationFrame(loop); return true;
}
let want = null;
function show(name, o) {
  o = o || {}; const M = MOODS[o.mood || 'normal']; moodTo = Object.assign({ shift: o.shift || 0, zoom: o.zoom || 1 }, M); if (o.dim !== undefined) moodTo.dim = o.dim;
  want = name; if (!running || !self.MANOR_SCENES[name]) return Promise.resolve();
  if (cur && cur.name === name) return Promise.resolve();
  return load(name).then(s => { if (want !== name || (cur && cur.name === name)) return; prev = cur; cur = s; fade = prev ? 0 : 1; fadeMs = o.fade || 1600; tShow = now(); if (!prev) mood = Object.assign({}, moodTo, { expo: 0 }); }).catch(() => {});
}
const now = () => (performance.now() - T0) / 1000;
function lightning(st) { const t = now(); st = st || 1; flashAt.push([t, st], [t + .26, st * .7]); }                     // two pulses, never a strobe
function flashNow(t) { let f = 0; flashAt = flashAt.filter(a => t - a[0] < 1.6); for (const [a, s] of flashAt) if (t > a) f += s * Math.exp(-(t - a) * 7.5); return f; }
const noise = x => { const i = Math.floor(x), f = x - i, h = n => { const v = Math.sin(n * 127.1) * 43758.5453; return v - Math.floor(v); }, s = f * f * (3 - 2 * f); return h(i) + (h(i + 1) - h(i)) * s; };

function drawScene(s, t, a) {
  const { p, u } = prog.scene, m = s.m, L = s.L, f = flashNow(t); gl.useProgram(p);
  [['K', s.K], ['F', s.F], ['S', s.S], ['D', s.D], ['B', s.B]].forEach(([n, x], i) => { gl.activeTexture(gl.TEXTURE0 + i); gl.bindTexture(gl.TEXTURE_2D, x); gl.uniform1i(u[n], i); });
  const fire = .78 + .34 * noise(t * 7.3) + .16 * (noise(t * 17) - .5), lamp = 1 + .035 * (noise(t * 3.1) - .5) - Math.min(.55, f * .5) * (noise(t * 23) > .35 ? 1 : .2);
  gl.uniform3f(u.scale, ...m.scale); gl.uniform3f(u.lit, m.mix[0] * mood.key * lamp, m.mix[1] * mood.fire * fire, m.mix[2] * mood.storm * (.9 + .2 * noise(t * .23)) * (1 + f * 5.5) + f * .25);
  gl.uniform2f(u.near_far, m.near, m.far); gl.uniform2f(u.res, W, H); gl.uniform1f(u.t, t % 3600); gl.uniform1f(u.alpha, a);
  const mv = (L.move || 1), age = t - (s === cur ? tShow : tShow - 14); gl.uniform2f(u.off, mv * .0125 * Math.sin(t * .17 + .6), mv * .0055 * Math.sin(t * .23)); gl.uniform1f(u.d0, m.at.face ? .55 : .35);
  gl.uniform1f(u.zoom, 1.045 * mood.zoom + mv * .05 * (1 - Math.exp(-Math.max(0, age) / 22))); gl.uniform1f(u.shift, mood.shift);
  gl.uniform1f(u.mist, L.mist || 0); gl.uniform3f(u.mistCol, ...(L.mistCol || [0, 0, 0])); gl.uniform1f(u.rainAmt, L.rain && L.rainD ? L.rain : 0); gl.uniform1f(u.rainD, L.rainD || 0); gl.uniform1f(u.dust, L.dust || 0); gl.uniform1f(u.flash, f);
  gl.uniform4fv(u.fl, new Float32Array(48).map((_, i) => s.flames[i] || 0)); gl.uniform1i(u.nfl, s.flames.length / 4); gl.uniform4f(u.hearth, ...s.hearth); gl.uniform4f(u.smoke, ...(L.smoke || [0, 0, 1]), L.smoke ? 1 : 0);
  const at = m.at, dn = z => (1 / z - 1 / m.far) / (1 / m.near - 1 / m.far);
  if (at.face) {
    if (t > blinkAt + .24) blinkAt = t + 1.8 + Math.random() * 4.2; const b = Math.max(0, Math.min(1, 1.35 - Math.abs(t - blinkAt - .09) / .065));
    gl.uniform1f(u.breathe, 1); gl.uniform4f(u.chest, at.chest[0], at.chest[1], at.chest[3] * .30 * 16 / 9, dn(at.chest[2] + .35)); gl.uniform4f(u.eyes, at.eyeL[0], at.eyeL[1], at.eyeR[0], at.eyeR[1]); gl.uniform1f(u.blink, m.blink ? b : 0); gl.uniform4f(u.blinkR, ...(m.blink || [0, 0, 1, 1]));
  } else { gl.uniform1f(u.breathe, 0); gl.uniform1f(u.blink, 0); }
  gl.drawArrays(gl.TRIANGLES, 0, 3);
}
function pass(pr, to, inputs, set) {
  gl.useProgram(pr.p); gl.bindFramebuffer(gl.FRAMEBUFFER, to ? to.f : null); gl.viewport(0, 0, to ? to.w : W, to ? to.h : H);
  inputs.forEach(([n, x], i) => { gl.activeTexture(gl.TEXTURE0 + i); gl.bindTexture(gl.TEXTURE_2D, x.t); gl.uniform1i(pr.u[n], i); }); set && set(pr.u); gl.drawArrays(gl.TRIANGLES, 0, 3);
}
function frame(t, dt) {
  resize(); const e = 1 - Math.exp(-dt * 1.9);
  for (const k of ['key', 'fire', 'storm', 'expo', 'sat', 'dim', 'shift', 'zoom']) mood[k] += (moodTo[k] - mood[k]) * e; mood.tint = mood.tint.map((v, i) => v + (moodTo.tint[i] - v) * e);
  if (!cur) { gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.clearColor(.012, .010, .014, 1); gl.clear(gl.COLOR_BUFFER_BIT); return; }
  if (fade < 1) fade = Math.min(1, fade + dt * 1000 / fadeMs);
  gl.bindFramebuffer(gl.FRAMEBUFFER, fbo.main.f); gl.viewport(0, 0, W, H); gl.disable(gl.BLEND);
  if (fade < 1 && prev) { drawScene(prev, t, 1); gl.enable(gl.BLEND); gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA); drawScene(cur, t, fade * fade * (3 - 2 * fade)); gl.disable(gl.BLEND); } else { drawScene(cur, t, 1); prev = null; }
  pass(prog.down, fbo.a1, [['T', fbo.main]], u => { gl.uniform2f(u.px, 1 / W, 1 / H); gl.uniform1f(u.cut, .75); });
  pass(prog.blur, fbo.a2, [['T', fbo.a1]], u => gl.uniform2f(u.dir, 1.4 / fbo.a1.w, 0)); pass(prog.blur, fbo.a1, [['T', fbo.a2]], u => gl.uniform2f(u.dir, 0, 1.4 / fbo.a1.h));
  pass(prog.down, fbo.b1, [['T', fbo.a1]], u => { gl.uniform2f(u.px, 1 / fbo.a1.w, 1 / fbo.a1.h); gl.uniform1f(u.cut, 0); });
  for (let i = 0; i < 2; i++) { pass(prog.blur, fbo.b2, [['T', fbo.b1]], u => gl.uniform2f(u.dir, 1.5 / fbo.b1.w, 0)); pass(prog.blur, fbo.b1, [['T', fbo.b2]], u => gl.uniform2f(u.dir, 0, 1.5 / fbo.b1.h)); }
  pass(prog.post, null, [['T', fbo.main], ['B1', fbo.a1], ['B2', fbo.b1]], u => { gl.uniform1f(u.t, t % 97); gl.uniform1f(u.expo, mood.expo); gl.uniform1f(u.dim, mood.dim); gl.uniform1f(u.sat, mood.sat); gl.uniform2f(u.res, W, H); gl.uniform3f(u.tint, ...mood.tint); });
}
function loop() {
  if (!running) return; requestAnimationFrame(loop);
  if (Stage.manual) return;
  const t = now(), dt = Math.min(.1, t - last); if (q <= .45 && t - last < .030) return; last = t; frame(t, dt);
  // Keep it smooth on modest machines: if frames run long for a couple of seconds, draw fewer pixels.
  acc += dt; frames++; if (acc > 2) { const ms = 1000 * acc / frames; if (ms > 27 && q > .4 && !document.hidden) q = Math.max(.4, q * .8); acc = frames = 0; }
}
// Fetches a scene's pictures into the browser cache ahead of time.
function warm(name) { const m = self.MANOR_SCENES[name]; if (running && m && !scenes[name]) ['key', 'fire', 'storm', 'depth'].forEach(k => { new Image().src = `${base}scenes/${name}-${k}.webp`; }); }
const Stage = self.Stage = { start, show, load, warm, lightning, frame, manual: false, info: () => ({ q, W, H, scene: cur && cur.name, fade }) };
})();
