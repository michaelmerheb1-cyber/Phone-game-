shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, blend_add, depth_draw_never, depth_test_disabled;
// Rings, bursts, arcs, sparks and pools. Written once, then they play by themselves.
// The model matrix holds: [0] start time, life, kind  [1] size, end x, end z  [2] color number, scroll at start, seed  [3] place
// kinds: 0 burst facing you, 1 ring on the floor, 2 arc between two points, 3 glowing pool on the floor, 4 pillar of light, 5 small spark
#include "common.gdshaderinc"
uniform vec3 muzzle;      // where the barrel is now. Kind 6 burns there, wherever he goes
varying float q;
varying flat int kind;
varying flat vec3 col;
varying flat float seed;
void vertex() {
	vec3 a = MODEL_MATRIX[0].xyz;
	vec3 b = MODEL_MATRIX[1].xyz;
	vec3 c = MODEL_MATRIX[2].xyz;
	vec3 at = MODEL_MATRIX[3].xyz;
	kind = int(a.z + 0.5);
	bool held = kind == 6;
	if (held) { at = muzzle; kind = 0; }
	seed = c.z;
	q = (clock - a.x) / a.y;
	float size = b.x;
	at.z += (scroll - c.y) * (kind == 2 || held ? 0.0 : 1.0);
	vec4 v;
	if (kind == 1 || kind == 3) {
		float g = kind == 1 ? sqrt(clamp(q, 0.0, 1.0)) : min(1.0, q * 8.0);
		v = VIEW_MATRIX * vec4(bent(at + vec3(VERTEX.x, 0.0, -VERTEX.y) * size * 2.0 * g), 1.0);
	} else if (kind == 2) {
		vec3 to = vec3(b.y, at.y, b.z);
		vec3 dir = to - at;
		vec3 s = normalize(cross(dir, vec3(0.0, 1.0, 0.3)) + vec3(0.0001));
		v = VIEW_MATRIX * vec4(bent(at + dir * (VERTEX.y + 0.5)) + s * VERTEX.x * size, 1.0);
	} else if (kind == 4) {
		v = VIEW_MATRIX * vec4(bent(at) + vec3(VERTEX.x * size, (VERTEX.y + 0.5) * 9.0, 0.0), 1.0);
	} else {
		float g = kind == 7 ? 0.7 + 0.3 * q : kind == 0 ? 0.35 + 0.65 * sqrt(clamp(q, 0.0, 1.0)) : 1.0;
		v = VIEW_MATRIX * vec4(bent(at), 1.0);
		v.xy += VERTEX.xy * size * 2.0 * g;
	}
	if (q > 1.0 || q < 0.0) v = vec4(0.0, 0.0, 5.0, 1.0);
	vec3 pal[9] = vec3[](vec3(1.0, 0.5, 0.12), vec3(1.0, 0.78, 0.3), vec3(0.35, 0.7, 1.0), vec3(1.0, 0.3, 0.08), vec3(0.4, 0.95, 0.25), vec3(0.7, 0.45, 1.0), vec3(1.0, 0.2, 0.15), vec3(1.0, 0.9, 0.7), vec3(0.5, 0.85, 1.0));
	col = pal[clamp(int(c.x + 0.5), 0, 8)];
	POSITION = PROJECTION_MATRIX * v;
}
void fragment() {
	vec2 p = UV * 2.0 - 1.0;
	float r = length(p);
	float o = 1.0 - q;
	float s = 0.0;
	if (kind == 0) {
		float a = atan(p.y, p.x);
		float spikes = 0.72 + 0.28 * sin(a * 9.0 + seed * 20.0) * sin(a * 5.0 - seed * 9.0);
		s = (1.0 - smoothstep(spikes * 0.55, spikes, r)) * o + (1.0 - smoothstep(0.0, 0.5, r)) * o * o;
	} else if (kind == 7) {      // a hit: a few thin white splinters that shoot outward and are gone
		float a = atan(p.y, p.x) + seed * 6.28;
		float n_ = 5.0 + floor(seed * 2.99);
		float id_ = floor(a / 6.2832 * n_ + 0.5);
		float far_ = 0.55 + 0.45 * fract(sin(id_ * 12.9 + seed * 78.0) * 43.7);
		float side_ = abs(fract(a / 6.2832 * n_ + 0.5) - 0.5) * 6.2832 / n_ * r;      // how far beside its ray
		float from_ = 0.62 * q * far_;
		float ray = (1.0 - smoothstep(0.02, 0.085 * (1.0 - 0.75 * r / far_) + 0.02, side_)) * smoothstep(from_ - 0.08, from_ + 0.05, r) * (1.0 - smoothstep(far_ * 0.9, far_, r));
		s = ray * 1.8 + (1.0 - smoothstep(0.0, 0.30, r)) * (1.0 - smoothstep(0.0, 0.45, q)) * 1.2;
	} else if (kind == 1) {
		s = (smoothstep(0.72, 0.93, r) - smoothstep(0.93, 1.0, r)) * o * 1.3 + (1.0 - smoothstep(0.0, 1.0, r)) * o * 0.25;
	} else if (kind == 2) {
		float z = sin(UV.y * 22.0 + seed * 40.0) * 0.35 + sin(UV.y * 51.0 + seed * 90.0) * 0.2;
		s = (1.0 - smoothstep(0.0, 0.34, abs(p.x - z))) * o * 1.6;
	} else if (kind == 3) {
		s = (1.0 - smoothstep(0.6, 1.0, r + 0.08 * sin(atan(p.y, p.x) * 7.0 + seed * 9.0))) * 0.55 * smoothstep(1.0, 0.8, q);
	} else if (kind == 4) {
		s = (1.0 - smoothstep(0.1, 1.0, abs(p.x))) * o * 1.2;
	} else {
		s = (1.0 - smoothstep(0.0, 1.0, abs(p.x) * abs(p.y) * 9.0 + r * 0.8)) * o * 1.4;
	}
	ALBEDO = (col + vec3(0.5) * s * o) * s;
}
