// Light, shadow and the picture. Two ways to draw the same scene: at once while something moves, and settled when nothing does (many sky rays averaged).
import * as THREE from 'three';
import { FIRE, clock } from './fire.js';
import { shared } from './materials.js';

const SPOTS = 3, POINTS = 2; // lamps with a shadow of their own: a shader reads sixteen pictures at most
const SKIES = new URL('../skies/', import.meta.url);
export const MOODS = {
  studio: { sun: [-0.62, 1.05, 0.72], sunColour: [1.0, 0.965, 0.92], sunPower: 2.5, spread: 0.075, sky: 1.0, back: [0.70, 0.71, 0.68], exposure: 0.96, fill: [0.075, 0.073, 0.068], lumen: 0.012 },
  day: { sun: [-0.55, 0.92, 0.62], sunColour: [1.0, 0.925, 0.80], sunPower: 4.1, spread: 0.022, sky: 0.8, back: null, exposure: 0.8, fill: [0, 0, 0], lumen: 0.012 },
  night: { sun: [0.5, 0.9, -0.35], sunColour: [0.74, 0.82, 1.0], sunPower: 0.13, spread: 0.03, sky: 1.0, back: null, exposure: 2.3, fill: [0.006, 0.006, 0.007], lumen: 0.03 },
};

const SKY = { // drawn behind everything, crisp where the light's own picture is coarse
  vertexShader: 'varying vec3 vDir; void main() { vDir = position; vec4 p = projectionMatrix * mat4( mat3( modelViewMatrix ) ) * vec4( position, 1.0 ); gl_Position = p.xyww; }',
  fragmentShader: /* glsl */`varying vec3 vDir; uniform vec3 uSun; uniform float uNight; uniform vec3 uGround;
    float h( vec2 p ) { return fract( sin( dot( p, vec2( 127.1, 311.7 ) ) ) * 43758.5453 ); }
    float n( vec2 p ) { vec2 i = floor( p ), f = fract( p ); f = f * f * f * ( f * ( f * 6.0 - 15.0 ) + 10.0 ); return mix( mix( h( i ), h( i + vec2( 1, 0 ) ), f.x ), mix( h( i + vec2( 0, 1 ) ), h( i + vec2( 1, 1 ) ), f.x ), f.y ); }
    float fbm( vec2 p ) { float s = 0.0, a = 0.5; for ( int k = 0; k < 6; k ++ ) { s += a * n( p ); p = mat2( 1.6, 1.2, -1.2, 1.6 ) * p; a *= 0.5; } return s; }
    void main() { vec3 d = normalize( vDir ); float up = max( d.y, 0.0 ); vec3 day = mix( vec3( 0.60, 0.71, 0.80 ), vec3( 0.105, 0.25, 0.50 ), pow( up, 0.42 ) ); float sun = max( dot( d, uSun ), 0.0 ); day += vec3( 1.0, 0.86, 0.66 ) * ( pow( sun, 6.0 ) * 0.10 + pow( sun, 90.0 ) * 0.3 );
      vec2 q = d.xz / ( up + 0.12 ); float c = smoothstep( 0.50, 0.80, fbm( q * 1.15 + 3.7 ) ), l = smoothstep( 0.45, 0.95, fbm( q * 1.15 + 3.7 + uSun.xz * 0.16 ) ); day = mix( day, mix( vec3( 0.96, 0.96, 0.95 ), vec3( 0.62, 0.68, 0.75 ), l ), c * smoothstep( 0.02, 0.22, up ) * 0.92 );
      vec3 night = mix( vec3( 0.090, 0.075, 0.070 ), vec3( 0.012, 0.020, 0.045 ), pow( up, 0.38 ) ); vec2 s = floor( q * 90.0 ); float star = step( 0.9972, h( s ) ) * smoothstep( 0.12, 0.5, up ) * smoothstep( 0.5, 0.1, length( fract( q * 90.0 ) - 0.5 ) ); night += star * vec3( 0.55, 0.6, 0.7 ) * h( s + 7.0 );
      vec3 c3 = mix( day, night, uNight ); gl_FragColor = vec4( c3, 1.0 ); }`,
};
const OUTPUT = {
  vertexShader: 'varying vec2 vUv; void main() { vUv = uv; gl_Position = vec4( position.xy, 0.0, 1.0 ); }',
  fragmentShader: `varying vec2 vUv; uniform sampler2D tNow, tStill; uniform float uMix; uniform float uClear;\n${THREE.ShaderChunk.tonemapping_pars_fragment}\nvoid main() { vec4 c = mix( texture2D( tNow, vUv ), texture2D( tStill, vUv ), uMix ); float a = uClear > 0.5 ? clamp( c.a, 0.0, 1.0 ) : 1.0; vec3 x = c.rgb / max( a, 1e-4 );
    x = NeutralToneMapping( x ); x = mix( vec3( dot( x, vec3( 0.2126, 0.7152, 0.0722 ) ) ), x, 1.04 ); x = mix( x * 12.92, 1.055 * pow( max( x, vec3( 0.0 ) ), vec3( 1.0 / 2.4 ) ) - 0.055, step( 0.0031308, x ) ); x += ( fract( sin( dot( gl_FragCoord.xy, vec2( 12.9898, 78.233 ) ) ) * 43758.5453 ) - 0.5 ) / 255.0; gl_FragColor = vec4( clamp( x, 0.0, 1.0 ) * a, a ); }`,
};
const BLEND = { vertexShader: OUTPUT.vertexShader, fragmentShader: 'varying vec2 vUv; uniform sampler2D tOld, tNew; uniform float uShare; void main() { gl_FragColor = mix( texture2D( tOld, vUv ), min( texture2D( tNew, vUv ), vec4( 24.0 ) ), uShare ); }' };

export class Stage {
  constructor(canvas, { headless = false } = {}) {
    this.headless = headless; this.small = !headless && (matchMedia('(pointer: coarse)').matches || /Android|iPhone|iPad/i.test(navigator.userAgent)); // a tablet or a telephone: less memory, a slower card
    const r = this.renderer = new THREE.WebGLRenderer({ canvas, alpha: true, antialias: true, powerPreference: 'high-performance', preserveDrawingBuffer: headless }); r.shadowMap.enabled = true; r.shadowMap.type = headless ? THREE.BasicShadowMap : THREE.PCFSoftShadowMap; r.shadowMap.autoUpdate = false; r.toneMapping = THREE.NoToneMapping; r.outputColorSpace = THREE.LinearSRGBColorSpace; r.autoClear = true; r.info.autoReset = false;
    this.scene = new THREE.Scene(); this.overlay = new THREE.Scene(); this.camera = new THREE.PerspectiveCamera(28, 1, 0.05, 400);
    this.deep = r.extensions.has('EXT_color_buffer_float') ? THREE.FloatType : THREE.HalfFloatType; const size = headless ? 1536 : this.small ? 1024 : 2048; this.sun = new THREE.DirectionalLight(0xffffff, 1); this.dome = new THREE.DirectionalLight(0xffffff, 1); for (const l of [this.sun, this.dome]) { l.castShadow = true; l.shadow.mapSize.set(size, size); this.scene.add(l, l.target) }
    this.quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), new THREE.ShaderMaterial({ ...OUTPUT, uniforms: { tNow: { value: null }, tStill: { value: null }, uMix: { value: 0 }, uClear: { value: 0 }, toneMappingExposure: { value: 1 } }, depthTest: false, depthWrite: false, toneMapped: false, blending: THREE.NoBlending })); this.quad.frustumCulled = false; this.blend = new THREE.ShaderMaterial({ ...BLEND, uniforms: { tOld: { value: null }, tNew: { value: null }, uShare: { value: 1 } }, depthTest: false, depthWrite: false, blending: THREE.NoBlending }); this.output = this.quad.material; this.flat = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);
    this.skyMesh = new THREE.Mesh(new THREE.SphereGeometry(100, 48, 24), new THREE.ShaderMaterial({ ...SKY, uniforms: { uSun: { value: new THREE.Vector3(0, 1, 0) }, uNight: { value: 0 }, uGround: { value: new THREE.Color(0.3, 0.3, 0.28) } }, side: THREE.BackSide, depthWrite: false })); this.skyMesh.frustumCulled = false; this.skyMesh.renderOrder = -10;
    this.focus = new THREE.Sphere(new THREE.Vector3(0, 0.5, 0), 2); this.skies = {}; this.dirty = true; this.count = 0; this.goal = 96; this.quiet = 0; this.lastFrame = 0; this.extraFill = [0, 0, 0]; this.clear = false; this.stats = { ms: 0 };
  }
  async load() { this.skies.studio = studioSky(); for (const name of ['day', 'night']) this.skies[name] = await pictureSky(name, name === 'day' ? 6 : 0.3, name === 'day' ? [0.34, 0.33, 0.30] : [0.018, 0.018, 0.02]); const pm = new THREE.PMREMGenerator(this.renderer); for (const s of Object.values(this.skies)) { const t = new THREE.DataTexture(Uint16Array.from(s.data, v => THREE.DataUtils.toHalfFloat(Math.min(v, 65000))), s.wide, s.high, THREE.RGBAFormat, THREE.HalfFloatType); /* half: many tablets cannot smooth whole floats, and give black instead */ t.mapping = THREE.EquirectangularReflectionMapping; t.minFilter = t.magFilter = THREE.LinearFilter; t.wrapS = THREE.RepeatWrapping; t.needsUpdate = true; s.env = pm.fromEquirectangular(t).texture; t.dispose() } pm.dispose(); this.mood('studio') }
  mood(name, change = {}) {
    const m = this.now = { ...MOODS[name], ...change, name }, sky = this.skies[name]; if (this.plain && name !== 'studio') m.back = name === 'night' ? [0.010, 0.012, 0.018] : [0.80, 0.80, 0.77]; this.scene.environment = sky.env; this.scene.environmentIntensity = m.sky; this.toSun = new THREE.Vector3(...m.sun).normalize(); this.sun.color.setRGB(...m.sunColour); this.sun.intensity = m.sunPower; this.output.uniforms.toneMappingExposure.value = m.exposure;
    shared.uGround.value.setRGB(...sky.ground.map(v => v * m.sky)); shared.uFill.value.setRGB(...m.fill.map((v, k) => v + this.extraFill[k])); this.skyMesh.removeFromParent(); this.scene.background = null; if (m.back) this.scene.background = new THREE.Color().setRGB(...m.back); else { this.scene.add(this.skyMesh); this.skyMesh.material.uniforms.uSun.value.copy(this.toSun); this.skyMesh.material.uniforms.uNight.value = name === 'night' ? 1 : 0; this.skyMesh.material.uniforms.uGround.value.setRGB(...sky.ground) } this.touch();
  }
  fill(colour) { this.extraFill = colour; shared.uFill.value.setRGB(...this.now.fill.map((v, k) => v + colour[k])); this.touch() }
  size(w, h, ratio = 1) {
    this.renderer.setPixelRatio(ratio); this.renderer.setSize(w, h, false); this.camera.aspect = w / h; this.camera.updateProjectionMatrix(); const W = Math.max(2, Math.floor(w * ratio)), H = Math.max(2, Math.floor(h * ratio)); if (this.wide === W && this.high === H) return; this.wide = W; this.high = H; for (const t of ['nowA', 'nowB', 'one', 'sumA', 'sumB']) this[t]?.dispose();
    const make = (type, samples = 0, depth = true, filter = THREE.LinearFilter) => new THREE.WebGLRenderTarget(W, H, { type, samples, depthBuffer: depth, minFilter: filter, magFilter: filter }); this.nowA = make(THREE.HalfFloatType, this.headless ? 0 : this.small ? 2 : 4); this.nowB = make(THREE.HalfFloatType, 0, false); this.one = make(THREE.HalfFloatType); this.sumA = make(this.deep, 0, false, THREE.NearestFilter); this.sumB = make(this.deep, 0, false, THREE.NearestFilter); /* read point for point: see load() */ this.touch();
  }
  /** Whether the browser draws with the processor alone, for want of a graphics card or of leave to use it. */
  byHand() { const gl = this.renderer.getContext(), told = gl.getExtension('WEBGL_debug_renderer_info'); return /swiftshader|llvmpipe|software|basic render/i.test(gl.getParameter(told ? told.UNMASKED_RENDERER_WEBGL : gl.RENDERER)) }
  /** Something changed: draw at once again, and settle later. */
  touch() { this.stale = true; this.look() }
  /** Only the eye moved. */
  look() { this.dirty = true; this.count = 0; this.quiet = 0 }
  /** `under`: a ceiling alone is seen from below, and from there comes the light, as in a room. */
  aim(light, way, spin = 0) { this.scene.environmentRotation.x = this.under ? Math.PI : 0; if (this.under) way = new THREE.Vector3(way.x, -way.y, way.z); const { center: c, radius: r } = this.focus, s = light.shadow.camera; light.target.position.copy(c); light.position.copy(c).addScaledVector(way, r * 2 + 1); light.up.set(Math.sin(spin), 0, Math.cos(spin)); light.updateMatrixWorld(); light.target.updateMatrixWorld(); s.left = s.bottom = -r; s.right = s.top = r; s.near = 0.05; s.far = r * 4 + 2; s.up.copy(light.up); s.updateProjectionMatrix(); const texel = 2 * r / light.shadow.mapSize.x; light.shadow.normalBias = texel * 1.1 + 0.0006; const lean = Math.min(4, Math.hypot(way.x, way.z) / Math.max(0.12, Math.abs(way.y)) + 1); light.shadow.bias = -Math.min(0.0012, texel / (s.far - s.near) * 0.7 * lean); light.shadow.radius = 2.2 }
  draw(target) { this.renderer.setRenderTarget(target); this.renderer.setClearColor(0x000000, 0); this.renderer.clear(); this.renderer.render(this.scene, this.camera) }
  /** While something moves: one pass. The shadows are drawn again only when the scene has changed, not when one only looks from elsewhere. */
  atOnce() {
    shared.uStill.value = 0; this.dome.intensity = 0; this.dome.shadow.autoUpdate = this.sun.shadow.autoUpdate = false; if (this.stale) { this.lamps(); this.aim(this.sun, this.toSun); this.sun.shadow.needsUpdate = true; this.renderer.shadowMap.needsUpdate = true; this.stale = false } this.renderer.info.reset(); this.draw(this.nowA); this.drawn = { calls: this.renderer.info.render.calls, triangles: this.renderer.info.render.triangles }; this.output.uniforms.tNow.value = this.nowA.texture;
  }
  /** Lamps are many and a shader has room for few shadows: the strongest get them. Their number goes up in steps, with dark lamps to fill, so that a lamp more does not make every shader anew. */
  lamps() {
    const lit = { isSpotLight: [], isPointLight: [] }; this.scene.traverseVisible(o => { if (o.userData.at) for (const kind in lit) if (o[kind]) lit[kind].push(o) }); const any = lit.isSpotLight.length + lit.isPointLight.length; this.spare ??= { isSpotLight: [], isPointLight: [] };
    for (const [kind, shadows, make] of [['isSpotLight', this.small ? 1 : SPOTS, () => new THREE.SpotLight(0, 0)], ['isPointLight', this.small ? 1 : POINTS, () => new THREE.PointLight(0, 0)]]) {
      const own = lit[kind].sort((p, q) => q.intensity - p.intensity), spare = this.spare[kind], want = any ? shadows + 4 * Math.ceil(Math.max(0, own.length - shadows) / 4) : 0; own.forEach((l, k) => { l.castShadow = k < shadows });
      while (spare.length < want - own.length) { const l = make(); l.shadow.autoUpdate = false; spare.push(l); this.scene.add(l) } spare.forEach((l, k) => { l.visible = k < want - own.length; l.castShadow = own.length + k < shadows }) }
  }
  /** Makes the shaders the scene needs without holding up the page. */
  async prepare() { this.lamps(); await this.renderer.compileAsync(this.scene, this.camera); this.touch() }
  /** One more ray of sky, one more point of the sun's disc, a hair's shift of the camera; averaged into the rest. */
  settle() {
    this.stale = true;
    const k = this.count, g = 0.7548776662466927, q = 0.5698402909980532, u = (0.5 + k * g) % 1, v = (0.5 + k * q) % 1, a = 2 * Math.PI * u, y = 0.03 + 0.97 * v, s = Math.sqrt(1 - y * y), way = new THREE.Vector3(Math.cos(a) * s, y, Math.sin(a) * s), sky = this.skies[this.now.name], L = look(sky, way);
    shared.uStill.value = 1; shared.uSeed.value = k; this.dome.intensity = 1; this.dome.color.setRGB(...L.map(x => x * this.now.sky)); this.aim(this.dome, way, k * 2.4); const u2 = (0.25 + k * q) % 1, r = Math.sqrt((0.1 + k * 0.618034) % 1) * this.now.spread, side = new THREE.Vector3(this.toSun.z, 0, -this.toSun.x).normalize(), up = new THREE.Vector3().crossVectors(this.toSun, side); this.aim(this.sun, this.toSun.clone().addScaledVector(side, Math.cos(u2 * 6.28318) * r).addScaledVector(up, Math.sin(u2 * 6.28318) * r).normalize(), k * 1.7);
    for (const l of [this.sun, this.dome]) { l.shadow.autoUpdate = true; l.shadow.needsUpdate = true; l.shadow.radius = 1 } this.scene.traverseVisible(o => { if (o.isPointLight && o.userData.at) { const [x, yy, z] = o.userData.at, f = i => ((0.5 + k * [0.8191725, 0.6710436, 0.5497005][i]) % 1 - 0.5) * 0.09; o.position.set(x + f(0), yy + f(1), z + f(2)) } }); this.renderer.shadowMap.needsUpdate = true;
    const jx = ((0.5 + k * g) % 1 + (0.3 + k * 0.618034) % 1 - 1) * 0.85, jy = ((0.5 + k * q) % 1 + (0.7 + k * 0.4142136) % 1 - 1) * 0.85; this.camera.setViewOffset(this.wide, this.high, jx, jy, this.wide, this.high); this.draw(this.one); this.camera.clearViewOffset();
    this.blend.uniforms.tOld.value = this.sumA.texture; this.blend.uniforms.tNew.value = this.one.texture; this.blend.uniforms.uShare.value = 1 / (k + 1); this.quad.material = this.blend; this.renderer.setRenderTarget(this.sumB); this.renderer.render(this.quad, this.flat); [this.sumA, this.sumB] = [this.sumB, this.sumA]; this.count++;
  }
  show(mix) { this.quad.material = this.output; this.output.uniforms.tStill.value = this.sumA.texture; this.output.uniforms.uMix.value = mix; this.output.uniforms.uClear.value = this.clear ? 1 : 0; this.renderer.setRenderTarget(null); this.renderer.setClearColor(0, 0); this.renderer.clear(); this.renderer.render(this.quad, this.flat); this.burn(); if (this.overlay.visible && this.overlay.children.length) { this.renderer.autoClear = false; this.renderer.render(this.overlay, this.camera); this.renderer.autoClear = true } }
  /** Fire goes over the developed film: first how far away all solid things are, without a colour, then the flames before them. */
  burn() {
    const fires = [], out = []; this.scene.traverseVisible(o => { if (!o.isMesh) return; if (o.material.userData.fire) fires.push(o); else if (o.material.transparent || o.material.alphaTest > 0 || o.material.userData.pits || o === this.skyMesh) out.push(o) }); this.burning = fires.length > 0; if (!this.burning) return;
    const { scene, camera, renderer } = this, back = scene.background, hide = (list, way) => { for (const o of list) o.visible = way }; this.solid ??= new THREE.MeshBasicMaterial({ colorWrite: false, side: THREE.DoubleSide }); renderer.autoClear = false; scene.background = null;
    hide(out, false); scene.overrideMaterial = this.solid; hide(fires, false); renderer.render(scene, camera); scene.overrideMaterial = null; hide(out, true); hide(fires, true); camera.layers.set(FIRE); renderer.render(scene, camera); camera.layers.set(0); scene.background = back; renderer.autoClear = true;
  }
  /** Called for every frame of the screen. */
  frame(time) {
    clock.value = time / 1000 % 600;
    if (this.dirty) { const t = performance.now(); this.atOnce(); this.show(0); this.dirty = false; this.quiet = time; this.stats.ms = performance.now() - t; return true }
    if (this.count >= this.goal || time - this.quiet < 350) { if (this.overlayDirty) { this.overlayDirty = false; this.show(Math.min(1, this.count / 24)); return true } if (this.burning && time - (this.flicker ?? 0) > (this.slow ??= this.byHand() ? 160 : 30)) { this.flicker = time; this.show(Math.min(1, Math.max(0, this.count - 4) / 24)); return true } return false }
    this.settle(); this.show(Math.min(1, Math.max(0, this.count - 4) / 24)); this.overlayDirty = false; return true;
  }
  /** A settled picture, all at once, for the photographs. */
  still(samples = 96) { this.lamps(); this.count = 0; for (let k = 0; k < samples; k++) this.settle(); this.show(1); this.dirty = false }
}

// ---------------------------------------------------------------- skies: value = (picture / 255) squared x most
async function pictureSky(name, most, ground, plainer = 0.5) { // half the sky's blue: the eye takes the other half out by itself
  const im = new Image(); im.src = new URL(`${name}.jpg`, SKIES).href; await im.decode(); const c = document.createElement('canvas'); c.width = 512; c.height = 256; const g = c.getContext('2d', { willReadFrequently: true }); g.drawImage(im, 0, 0, 512, 256); const p = g.getImageData(0, 0, 512, 256).data, data = new Float32Array(512 * 256 * 4);
  for (let y = 0; y < 256; y++) for (let x = 0; x < 512; x++) { const from = (y * 512 + x) * 4, to = ((255 - y) * 512 + x) * 4, v = [0, 1, 2].map(k => (p[from + k] / 255) ** 2 * most), grey = v[0] * 0.3 + v[1] * 0.59 + v[2] * 0.11; for (let k = 0; k < 3; k++) data[to + k] = y < 128 ? v[k] + (grey - v[k]) * plainer : ground[k] * (1 - 0.25 * (y - 128) / 128); data[to + 3] = 1 } return coarse({ data, wide: 512, high: 256 });
}
function studioSky() { // a white room with soft boxes: what a product is photographed in
  const wide = 256, high = 128, data = new Float32Array(wide * high * 4), box = (d, c, size, soft) => { const dot = d[0] * c[0] + d[1] * c[1] + d[2] * c[2]; return Math.max(0, Math.min(1, (Math.acos(Math.max(-1, Math.min(1, dot))) - size) / -soft)) }, unit = v => { const l = Math.hypot(...v); return v.map(x => x / l) }, key = unit([-0.75, 0.75, 0.6]), rim = unit([0.9, 0.45, -0.6]), front = unit([0.35, 0.25, 1]);
  for (let y = 0; y < high; y++) for (let x = 0; x < wide; x++) { const v = (y + 0.5) / high * Math.PI, a = ((x + 0.5) / wide - 0.5) * 2 * Math.PI, d = [Math.cos(a) * Math.sin(v), -Math.cos(v), Math.sin(a) * Math.sin(v)], up = d[1], base = up > 0 ? 0.52 + 0.28 * up : 0.40 + 0.10 * up, k = box(d, key, 0.55, 0.25) * 2.0, r = box(d, rim, 0.38, 0.2) * 1.5, f = box(d, front, 0.75, 0.6) * 0.5, i = (y * wide + x) * 4; data[i] = base * 0.985 + k + r * 0.95 + f; data[i + 1] = base + k * 0.99 + r + f; data[i + 2] = base * 1.01 + k * 0.96 + r * 1.05 + f; data[i + 3] = 1 }
  return coarse({ data, wide, high });
}
/** Means over blocks, for the sky's rays; the ground's mean apart. */
function coarse(s) { const w = 32, h = 16, bx = s.wide / w, by = s.high / h, low = new Float32Array(w * h * 3), ground = [0, 0, 0]; let weight = 0; for (let y = 0; y < s.high; y++) for (let x = 0; x < s.wide; x++) { const i = (y * s.wide + x) * 4, o = (Math.floor(y / by) * w + Math.floor(x / bx)) * 3, cos = Math.sin((y + 0.5) / s.high * Math.PI); for (let k = 0; k < 3; k++) { low[o + k] += s.data[i + k] / (bx * by); if (y < s.high / 2) ground[k] += s.data[i + k] * cos } if (y < s.high / 2) weight += cos } return Object.assign(s, { low, lowWide: w, lowHigh: h, ground: ground.map(v => v / weight) }) }
function look(s, d) { const u = Math.atan2(d.z, d.x) / (2 * Math.PI) + 0.5, v = Math.asin(Math.max(-1, Math.min(1, d.y))) / Math.PI + 0.5, x = Math.min(s.lowWide - 1, Math.floor(u * s.lowWide)), y = Math.min(s.lowHigh - 1, Math.floor(v * s.lowHigh)), i = (y * s.lowWide + x) * 3; return [s.low[i], s.low[i + 1], s.low[i + 2]] }
