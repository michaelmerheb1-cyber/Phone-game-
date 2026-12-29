shader_type spatial;
render_mode unshaded, shadows_disabled;
// The square in front of the tower: old paving that fades into the night.
#include "common.gdshaderinc"
varying vec3 w_;
float hash(vec2 p) { return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
void vertex() { w_ = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment() {
	vec2 p = w_.xz * vec2(0.85, 1.35);
	float row = floor(p.y);
	p.x += 0.5 * mod(row, 2.0) + 0.2 * hash(vec2(row, 3.0));
	vec2 f = fract(p);
	float joint = smoothstep(0.0, 0.07, min(min(f.x, 1.0 - f.x) * 1.2, min(f.y, 1.0 - f.y)));
	vec3 c = vec3(0.30, 0.22, 0.31) * (0.65 + 0.5 * hash(vec2(floor(p.x), row))) * mix(0.35, 1.0, joint);
	vec2 h = w_.xz - vec2(0.1, hero_at.z - 1.6);
	float near = exp(-dot(h, h) * 0.05);
	float foot = exp(-max(0.0, length(w_.xz) - 5.5) * 0.45);
	vec3 l = hall_night.rgb * 0.9 + vec3(1.0, 0.62, 0.34) * (near * 0.95 + foot * 0.8 * (0.9 + 0.2 * beat_pulse()));
	l *= mix(0.25, 1.0, smoothstep(0.35, 1.5, length(h * vec2(1.0, 1.3))));       // the keeper's shadow
	vec3 to = w_ - CAMERA_POSITION_WORLD;
	float d = length(to);
	ALBEDO = mix(c * l * 1.6, haze_color(to / d), smoothstep(14.0, 60.0, d + abs(w_.x) * 0.8) * 0.96);
}
