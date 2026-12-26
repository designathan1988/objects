// objects/materials.json as three.js materials. A name may carry a colour of its own: "oak#7a5230" is oak in another colour, same textures.
import * as THREE from 'three';

const burning = []; let film = 1;
/** Flames keep their colour when the film is made more sensitive for the night: it would turn orange into pink. */
export function burn(exposure = film) { film = exposure; for (const [m, glow] of burning) m.emissiveIntensity = glow * Math.min(1, 1 / film) }
export const shared = { uStill: { value: 0 }, uGround: { value: new THREE.Color(0, 0, 0) }, uFill: { value: new THREE.Color(0, 0, 0) }, uSeed: { value: 0 } }; // every material reads the same light settings

// Two directional lights at most: the sun, and one ray of the sky at a time. While the picture settles (uStill = 1), many sky rays, each with its own shadow, are
// averaged: that is the true soft light of a sky, with the dark between two cushions. While something moves (uStill = 0) the sky is a blurred picture instead.
const DIRECT = /* glsl */`
float stillOpen = 1.0; vec3 stillSky = vec3( 0.0 );
#if ( NUM_DIR_LIGHTS > 0 ) && defined( RE_Direct )
	DirectionalLight directionalLight;
	#if defined( USE_SHADOWMAP ) && NUM_DIR_LIGHT_SHADOWS > 0
	DirectionalLightShadow directionalLightShadow;
	#endif
	directionalLight = directionalLights[ 0 ]; getDirectionalLightInfo( directionalLight, directLight );
	#if defined( USE_SHADOWMAP ) && NUM_DIR_LIGHT_SHADOWS > 0
	directionalLightShadow = directionalLightShadows[ 0 ];
	directLight.color *= receiveShadow ? getShadow( directionalShadowMap[ 0 ], directionalLightShadow.shadowMapSize, directionalLightShadow.shadowIntensity, directionalLightShadow.shadowBias, directionalLightShadow.shadowRadius, shaken( vDirectionalShadowCoord[ 0 ], 2.0 / directionalLightShadow.shadowMapSize.x ) ) : 1.0;
	#endif
	RE_Direct( directLight, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight );
	#if NUM_DIR_LIGHTS > 1
	if ( uStill > 0.5 ) {
		directionalLight = directionalLights[ 1 ]; getDirectionalLightInfo( directionalLight, directLight ); float skySeen = 1.0;
		#if defined( USE_SHADOWMAP ) && NUM_DIR_LIGHT_SHADOWS > 1
		directionalLightShadow = directionalLightShadows[ 1 ];
		skySeen = receiveShadow ? getShadow( directionalShadowMap[ 1 ], directionalLightShadow.shadowMapSize, directionalLightShadow.shadowIntensity, directionalLightShadow.shadowBias, directionalLightShadow.shadowRadius, shaken( vDirectionalShadowCoord[ 1 ], 4.0 / directionalLightShadow.shadowMapSize.x ) ) : 1.0;
		#endif
		float facing = dot( geometryNormal, directLight.direction ), upward = inverseTransformDirection( geometryNormal, viewMatrix ).y, skyShare = 2.0 * max( facing, 0.0 ) * skySeen;
		float groundShare = ( 0.5 - 0.5 * upward ) * mix( facing > 0.0 ? 2.0 * skySeen : 0.0, 0.4, smoothstep( -0.2, -0.7, upward ) ); // light off the ground reaches only what is open to the outside
		stillOpen = skyShare + groundShare; stillSky = directLight.color * skyShare + uGround * groundShare;
	}
	#endif
#endif
`;
const NOISE = /* glsl */`
float vHash( vec2 p ) { return fract( sin( dot( p, vec2( 127.1, 311.7 ) ) ) * 43758.5453 ); }
float vNoise( vec2 p ) { vec2 i = floor( p ), f = fract( p ); f = f * f * ( 3.0 - 2.0 * f ); return mix( mix( vHash( i ), vHash( i + vec2( 1, 0 ) ), f.x ), mix( vHash( i + vec2( 0, 1 ) ), vHash( i + vec2( 1, 1 ) ), f.x ), f.y ); }
`;
/** The ground opens where a pool or a pit goes down into it: `uPits` holds (x, z, half width, half depth), `uPitTurns` (cos, sin, height of the ground), and a row of `uPitLine` the outline of one that is not a rectangle.
 * Blades of grass also stop at whatever covers the ground, such as a paving: `uBare` and `uBareTurns`. */
export const PITS = 6, LINE = 64, BARE = 16, line = new THREE.DataTexture(new Float32Array(LINE * PITS * 4), LINE, PITS, THREE.RGBAFormat, THREE.FloatType);
export const pits = { uPitLine: { value: line }, uPitPoints: { value: new Array(PITS).fill(0) }, uBare: { value: Array.from({ length: BARE }, () => new THREE.Vector4()) }, uBareTurns: { value: Array.from({ length: BARE }, () => new THREE.Vector2(1, 0)) }, uBareCount: { value: 0 }, uPits: { value: Array.from({ length: PITS }, () => new THREE.Vector4()) }, uPitTurns: { value: Array.from({ length: PITS }, () => new THREE.Vector3()) }, uPitCount: { value: 0 } };
export function dig(material, blades = false) {
  const before = material.onBeforeCompile, key = material.customProgramCacheKey?.bind(material);
  material.onBeforeCompile = (shader, renderer) => {
    before?.call(material, shader, renderer); Object.assign(shader.uniforms, pits);
    shader.vertexShader = shader.vertexShader.replace('void main() {', 'varying vec3 vPitAt;\nvoid main() {').replace('#include <project_vertex>', '#include <project_vertex>\nvec4 pitAt = vec4( transformed, 1.0 );\n#ifdef USE_INSTANCING\npitAt = instanceMatrix * pitAt;\n#endif\nvPitAt = ( modelMatrix * pitAt ).xyz;');
    shader.fragmentShader = shader.fragmentShader.replace('void main() {', `varying vec3 vPitAt; uniform vec4 uPits[ ${PITS} ]; uniform vec3 uPitTurns[ ${PITS} ]; uniform int uPitCount; uniform highp sampler2D uPitLine; uniform int uPitPoints[ ${PITS} ];\n${blades ? `uniform vec4 uBare[ ${BARE} ]; uniform vec2 uBareTurns[ ${BARE} ]; uniform int uBareCount;` : ''}\nbool inPit( int i, vec2 q ) { int n = uPitPoints[ i ]; if ( n == 0 ) return true; bool inside = false; vec2 a = texelFetch( uPitLine, ivec2( n - 1, i ), 0 ).xy; for ( int k = 0; k < ${LINE}; k ++ ) { if ( k >= n ) break; vec2 b = texelFetch( uPitLine, ivec2( k, i ), 0 ).xy; if ( ( b.y > q.y ) != ( a.y > q.y ) && q.x < ( a.x - b.x ) * ( q.y - b.y ) / ( a.y - b.y ) + b.x ) inside = ! inside; a = b; } return inside; }\nvoid main() {\n${blades ? `for ( int i = 0; i < ${BARE}; i ++ ) { if ( i >= uBareCount ) break; vec2 q = vPitAt.xz - uBare[ i ].xy, t = uBareTurns[ i ]; q = vec2( q.x * t.x - q.y * t.y, q.x * t.y + q.y * t.x ); if ( abs( q.x ) < uBare[ i ].z && abs( q.y ) < uBare[ i ].w ) discard; }` : ''}\nfor ( int i = 0; i < ${PITS}; i ++ ) { if ( i >= uPitCount ) break; vec2 q = vPitAt.xz - uPits[ i ].xy; vec3 t = uPitTurns[ i ]; q = vec2( q.x * t.x - q.y * t.y, q.x * t.y + q.y * t.x ); if ( abs( q.x ) < uPits[ i ].z && abs( q.y ) < uPits[ i ].w && vPitAt.y < t.z + 0.05 && inPit( i, q ) ) discard; }`);
  };
  material.customProgramCacheKey = () => `${key ? key() : ''} dug${blades ? ' blades' : ''}`; return material;
}
function patch(material, glass, vary, detail) {
  material.onBeforeCompile = shader => {
    Object.assign(shader.uniforms, shared); let f = shader.fragmentShader, begin = THREE.ShaderChunk.lights_fragment_begin; const from = begin.indexOf('#if ( NUM_DIR_LIGHTS > 0 ) && defined( RE_Direct )'), to = begin.indexOf('#pragma unroll_loop_end', from); begin = begin.slice(0, from) + DIRECT + begin.slice(begin.indexOf('#endif', to) + 6);
    const maps = THREE.ShaderChunk.lights_fragment_maps.replace('iblIrradiance += getIBLIrradiance( geometryNormal );', 'iblIrradiance += mix( getIBLIrradiance( geometryNormal ), PI * stillSky, uStill ) + PI * uFill * mix( 1.0, 0.4 + 0.6 * stillOpen, uStill );').replaceAll('radiance += getIBLRadiance(', 'radiance += mix( 1.0, stillOpen, uStill ) * getIBLRadiance(').replaceAll('clearcoatRadiance += getIBLRadiance(', 'clearcoatRadiance += mix( 1.0, stillOpen, uStill ) * getIBLRadiance(');
    f = f.replace('#include <lights_fragment_begin>', begin).replace('#include <lights_fragment_maps>', maps).replace('void main() {', `uniform float uStill, uSeed; uniform vec3 uGround; uniform vec3 uFill;
vec4 shaken( vec4 at, float wide ) { // shadow edges of single rays melt into one another; the depth follows the face, so that it never shades itself
	if ( uStill < 0.5 ) return at; vec2 p = gl_FragCoord.xy; float a = fract( 52.9829189 * fract( dot( p, vec2( 0.06711056, 0.00583715 ) ) ) + uSeed * 0.61803399 ), b = fract( 52.9829189 * fract( dot( p + 47.0, vec2( 0.00583715, 0.06711056 ) ) ) + uSeed * 0.75487767 );
	vec2 by = vec2( a - 0.5, b - 0.5 ) * wide; vec3 dx = dFdx( at.xyz ), dy = dFdy( at.xyz ); float det = dx.x * dy.y - dx.y * dy.x; vec2 lean = abs( det ) < 1e-14 ? vec2( 0.0 ) : vec2( dy.y * dx.z - dx.y * dy.z, dx.x * dy.z - dy.x * dx.z ) / det;
	return at + vec4( by, clamp( dot( lean, by ), - 0.004, 0.004 ), 0.0 );
}
${vary ? `varying vec3 vWorldAt;${NOISE}` : ''}\nvoid main() {`);
    if (detail < 1) f = f.replace('#include <map_fragment>', `diffuseColor.rgb *= mix( vec3( 0.5 ), texture2D( map, vMapUv ).rgb, ${detail.toFixed(3)} );`); // paint lets little of the grain through
    if (vary) { shader.vertexShader = shader.vertexShader.replace('void main() {', 'varying vec3 vWorldAt;\nvoid main() {').replace('#include <project_vertex>', '#include <project_vertex>\nvec4 wAt = vec4( transformed, 1.0 );\n#ifdef USE_INSTANCING\nwAt = instanceMatrix * wAt;\n#endif\nvWorldAt = ( modelMatrix * wAt ).xyz;'); f = f.replace('#include <map_fragment>', `#include <map_fragment>\n{ vec2 q = vWorldAt.xz + vWorldAt.y; float n = vNoise( q * 0.45 ) * 0.5 + vNoise( q * 1.7 + 9.0 ) * 0.3 + vNoise( q * 6.0 ) * 0.2; diffuseColor.rgb *= 1.0 + ( n - 0.5 ) * ${(vary * 2).toFixed(3)}; }`) }
    if (glass) f = f.replace('#include <opaque_fragment>', /* glsl */`
float glassEdge = pow( 1.0 - saturate( abs( dot( geometryNormal, geometryViewDir ) ) ), 5.0 ), glassSolid = clamp( opacity + ( 1.0 - opacity ) * ( 0.04 + 0.96 * glassEdge ), 0.0, 1.0 );
gl_FragColor = vec4( ( totalDiffuse * opacity + totalSpecular ) / glassSolid, glassSolid );`);
    shader.fragmentShader = f;
  };
  material.customProgramCacheKey = () => `studio ${glass ? 1 : 0} ${vary} ${detail}`; return material;
}

/** What a texture is until its picture comes: the middle of its kind, so that nothing is ever black. */
const blanks = new Map(), plain = c => { const key = c.join(); if (!blanks.has(key)) { const x = document.createElement('canvas'); x.width = x.height = 4; const g = x.getContext('2d'); g.fillStyle = `rgb(${key})`; g.fillRect(0, 0, 4, 4); blanks.set(key, x) } return blanks.get(key) };
export class Materials {
  constructor(book, root) { this.root = root; this.entries = new Map(book.materials.map(m => [m.name, m])); this.list = book.materials; this.made = new Map(); this.textures = new Map(); this.loading = []; this.changed = () => {} }
  get(name) { const [base] = name.split('#'); return this.entries.get(base) }
  has(name) { return this.entries.has(name.split('#')[0]) }
  rgb(name) { const [base, own] = name.split('#'); return own ? `#${own}` : this.entries.get(base)?.rgb ?? '#ff00ff' }
  texture(path, colour, repeat) {
    const key = `${path}|${repeat}`; let t = this.textures.get(key); if (t) return t; const other = [...this.textures].find(([k]) => k.startsWith(`${path}|`))?.[1]; if (other) { t = other.clone(); t.repeat.set(1 / repeat, 1 / repeat); this.textures.set(key, t); t.needsUpdate = true; if (!other.userData.here) (other.userData.also ??= []).push(t); return t }
    t = new THREE.Texture(plain(/_normal/.test(path) ? [128, 128, 255] : /_orm/.test(path) ? [255, 128, 128] : [128, 128, 128])); t.needsUpdate = true; t.flipY = false; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(1 / repeat, 1 / repeat); t.anisotropy = 8; if (colour) t.colorSpace = THREE.SRGBColorSpace; this.textures.set(key, t);
    this.loading.push(fetch(new URL(path, this.root)).then(r => { if (!r.ok) throw new Error(r.status); return r.blob() }).then(b => createImageBitmap(b, { imageOrientation: 'flipY', premultiplyAlpha: 'none', colorSpaceConversion: 'none' })).then(im => { t.userData.here = true; for (const x of [t, ...(t.userData.also ?? [])]) { x.dispose(); x.source = new THREE.Source(im); x.needsUpdate = true } this.changed() }, e => console.error(`no picture ${path}: ${e.message}`))); return t; // unpacked beside the page's own work, not in its way
  }
  /** `lit`: the object's lamps are on, so what glows does. */
  three(name, { double = false, lit = false, picture = '', ground = false, blades = false } = {}) {
    const key = `${name}|${double}|${lit}|${picture}|${ground}|${blades}`; let m = this.made.get(key); if (m) return m;
    const e = this.get(name) ?? { rgb: '#ff00ff', rough: 0.8, metal: 0, maps: null, tile_m: 1 }, glass = e.finish === 'glass', k = e.maps ? 2 : 1;
    m = new THREE.MeshPhysicalMaterial({ roughness: (e.rough ?? 0.6) * k, metalness: e.metal ?? 0, side: double ? THREE.DoubleSide : THREE.FrontSide }); m.name = name; m.shadowSide = double ? THREE.DoubleSide : THREE.FrontSide;
    m.color.set(this.rgb(name)).multiplyScalar(k);
    if (e.maps) { m.map = this.texture(e.maps.color, true, e.tile_m); m.normalMap = this.texture(e.maps.normal, false, e.tile_m); m.roughnessMap = m.metalnessMap = m.aoMap = this.texture(e.maps.orm, false, e.tile_m); m.normalScale.setScalar(e.normal ?? 1) }
    if (picture) { m.map = this.texture(`textures/card_${picture}.png`, true, 1); m.color.set(this.rgb(name)).multiplyScalar(2); m.normalMap = m.roughnessMap = m.metalnessMap = m.aoMap = null; m.roughness = e.rough ?? 0.6; m.alphaTest = 0.5 } // a card's own picture, cut by its alpha
    if (e.sheen) { m.sheen = e.sheen; m.sheenRoughness = 0.45; m.sheenColor.set(this.rgb(name)).lerp(new THREE.Color(1, 1, 1), 0.35).multiplyScalar(0.6) }
    if (e.coat) { m.clearcoat = e.coat; m.clearcoatRoughness = 0.28 }
    if (glass) { m.transparent = true; m.opacity = e.alpha ?? 0.3; m.premultipliedAlpha = true; m.depthWrite = false; m.ior = 1.85; m.color.multiplyScalar(e.alpha > 0.5 ? 0.8 : 0.22) } // two faces shine: a pane throws back twice what one surface does
    if (e.glow) { m.emissive.set(this.rgb(name)); m.emissiveIntensity = lit ? e.glow * (e.maps ? 1.5 : 9) : 0; if (e.maps) m.emissiveMap = m.map; if (e.fire && lit) { m.color.setScalar(0); burning.push([m, e.glow * 9]); burn() } } // a flame gives light and takes none: its own lamp would bleach it
    patch(m, glass, e.vary ?? 0, e.maps && !picture ? e.detail ?? 1 : 1); if (ground) dig(m, blades); this.made.set(key, m); return m;
  }
  ready() { return Promise.all(this.loading) }
}
