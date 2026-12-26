// Fire. A flame is a card with a finish of its own: not a picture, but a body of hot gas in a wind of noise that rises. The noise belongs to
// the place, not to the card, so that cards that cross one another cut the same flame. Drawn after the film is developed, straight in the
// colours of the screen: so it is as orange at night, when the film is more sensitive, as by day, and it can move while all else stands still.
// The same sums are in addons/objects/shaders/flame.gdshader: change both together.
import * as THREE from 'three';

export const FIRE = 2, clock = { value: 1.7 }; // the layer flames are on, and their seconds
const FLAME = /* glsl */`
float spark( vec3 p ) { p = fract( p * vec3( 0.1031, 0.1030, 0.0973 ) ); p += dot( p, p.yxz + 33.33 ); return fract( ( p.x + p.y ) * p.z ); }
float smoke( vec3 p ) {
	vec3 i = floor( p ), f = fract( p ); f = f * f * f * ( f * ( f * 6.0 - 15.0 ) + 10.0 );
	return mix( mix( mix( spark( i ), spark( i + vec3( 1, 0, 0 ) ), f.x ), mix( spark( i + vec3( 0, 1, 0 ) ), spark( i + vec3( 1, 1, 0 ) ), f.x ), f.y ),
		mix( mix( spark( i + vec3( 0, 0, 1 ) ), spark( i + vec3( 1, 0, 1 ) ), f.x ), mix( spark( i + vec3( 0, 1, 1 ) ), spark( i + vec3( 1, 1, 1 ) ), f.x ), f.y ), f.z );
}
// uv: across and up the card; at: where it is, in flames' sizes; t: seconds. Gives the light it adds, and how much it hides.
vec4 flame( vec2 uv, vec3 at, float t, vec3 rgb ) {
	float y = uv.y, up = t * 1.9;
	vec3 q = vec3( at.x, at.y * 0.72 - up, at.z );
	float lean = ( smoke( q * vec3( 1.3, 1.1, 1.3 ) + 7.0 ) - 0.5 ) * 1.5 + ( smoke( q * vec3( 3.1, 2.4, 3.1 ) ) - 0.5 ) * 0.7;
	float x = uv.x * 2.0 - 1.0 + lean * smoothstep( 0.05, 0.9, y );
	float wide = 0.74 * pow( max( 1.0 - y, 0.0 ), 0.62 ) * ( 0.55 + 0.45 * smoothstep( 0.0, 0.22, y ) );
	float n = smoke( q * vec3( 3.4, 2.2, 3.4 ) + 3.0 ) * 0.6 + smoke( q * vec3( 7.5, 4.6, 7.5 ) + 11.0 ) * 0.4;
	float body = 1.0 - abs( x ) / max( wide, 0.02 ) + ( n - 0.52 ) * ( 0.7 + 2.3 * y ) - 0.42 * y * y;
	float a = smoothstep( 0.0, 0.5, body ) * smoothstep( 0.0, 0.07, y ) * smoothstep( 1.0, 0.86, y ) * smoothstep( 1.0, 0.8, abs( uv.x * 2.0 - 1.0 ) );
	float heat = clamp( body * 0.95 - y * 0.42 + 0.06, 0.0, 1.0 );
	vec3 hot = rgb + ( 1.0 - rgb ) * vec3( 1.0, 0.86, 0.5 );
	vec3 c = mix( rgb * vec3( 0.72, 0.34, 0.2 ), rgb, smoothstep( 0.0, 0.34, heat ) ); c = mix( c, hot, smoothstep( 0.3, 0.86, heat ) );
	return vec4( c * a, a * ( 0.5 + 0.35 * heat ) );
}`;

export function fire(entry, rgb) {
  const m = new THREE.ShaderMaterial({ uniforms: { uTime: clock, uTint: { value: new THREE.Color().setRGB(...rgb) }, uSize: { value: entry.tile_m } }, side: THREE.DoubleSide, transparent: true, depthWrite: false, premultipliedAlpha: true, toneMapped: false,
    vertexShader: 'varying vec2 vUv; varying vec3 vAt, vSide, vEye; void main() { vUv = uv; vec4 at = modelMatrix * vec4( position, 1.0 ); vAt = at.xyz; vSide = mat3( modelMatrix ) * normal; vEye = cameraPosition - at.xyz; gl_Position = projectionMatrix * viewMatrix * at; }',
    fragmentShader: `varying vec2 vUv; varying vec3 vAt, vSide, vEye; uniform float uTime, uSize; uniform vec3 uTint;\n${FLAME}\nvoid main() { float turned = abs( dot( normalize( vSide ), normalize( vEye ) ) ); gl_FragColor = flame( vUv, vAt / uSize, uTime, uTint ) * smoothstep( 0.06, 0.5, turned ); }` });
  m.userData.fire = true; return m;
}
