shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled;
// A gate: heavy cloth on a brass rod with a painted sign. It burns away when you walk through it.
#include "common.gdshaderinc"
uniform sampler2D skin : source_color, filter_linear_mipmap;
uniform sampler2D sign_ : source_color, filter_linear_mipmap, hint_default_transparent;
uniform vec4 cell = vec4(0.0, 0.0, 1.0, 1.0);
uniform vec4 color : source_color = vec4(0.7, 0.1, 0.1, 1.0);
uniform float gone = 0.0;            // 0..1 burnt
uniform float dim = 1.0;
uniform float gold = 0.0;
uniform float seed = 0.0;
varying vec3 w_;
varying float fold;
float hash(vec2 p) { return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
float noise(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), f.x), f.y); }
void vertex() {
	vec3 p = VERTEX;
	float low = UV.y;
	float a = p.x * 3.1 + clock * 1.7 + seed;
	fold = sin(a) * 0.6 + sin(a * 2.3 + 1.0) * 0.4;
	p.z += fold * 0.13 * (0.25 + low) + 0.12 * low * beat_pulse();
	p.y += -0.18 * sin(UV.x * PI) * (1.0 - low) - 0.10 * sin(UV.x * PI);
	w_ = (MODEL_MATRIX * vec4(p, 1.0)).xyz;
	POSITION = PROJECTION_MATRIX * VIEW_MATRIX * vec4(bent(w_), 1.0);
}
void fragment() {
	float n = noise(UV * vec2(9.0, 11.0) + seed * 7.0) * 0.65 + noise(UV * 31.0) * 0.35;
	float hem = 1.0 - 0.10 * noise(vec2(UV.x * 7.0 + seed * 9.0, 1.0)) - 0.05 * noise(vec2(UV.x * 23.0, seed));
	if (UV.y > hem) discard;
	float b = gone * 1.35 - 0.1 + (UV.y - 1.0) * 0.35 * step(0.001, gone);
	if (gone > 0.0 && n < b) discard;
	vec4 cl = texture(skin, vec2(0.004 + UV.x * 0.242, 0.645 + UV.y * 0.24));
	vec3 c = color.rgb * (0.35 + 0.95 * cl.r) * (0.86 + 0.24 * fold);
	float edge = min(min(UV.x, 1.0 - UV.x) * 2.7, UV.y * 3.4);
	c = mix(c, vec3(1.0, 0.74, 0.34) * (0.5 + 0.7 * cl.r), smoothstep(0.05, 0.075, edge) * smoothstep(0.16, 0.135, edge));
	vec2 q = (UV - vec2(0.5, 0.36)) * vec2(2.7, 3.4) / 1.72;
	float r = length(q);
	if (r < 0.62) {
		vec2 u = q / 1.08 + 0.5;
		vec4 s = texture(sign_, cell.xy + clamp(u, 0.02, 0.98) * cell.zw);
		vec3 coin = mix(vec3(0.10, 0.05, 0.07), s.rgb * 1.15, s.a);
		c = mix(coin, vec3(1.0, 0.76, 0.36) * (0.7 + 0.5 * cl.r), smoothstep(0.52, 0.545, r));
	}
	vec3 to = bent(w_) - CAMERA_POSITION_WORLD;
	float d = length(to);
	float shine = 0.75 + 0.55 * exp(-dot(w_.xy - hero_at.xy, w_.xy - hero_at.xy) * 0.03) + 0.2 * beat_pulse();
	c *= shine * dim;
	c = mix(c, vec3(1.0, 0.78, 0.30) * (0.55 + 0.6 * cl.r) * (0.9 + 0.5 * beat_pulse()), gold * smoothstep(0.62, 0.66, r) * 0.75);
	if (gone > 0.0) c = mix(vec3(1.8, 0.8, 0.2), c, smoothstep(0.0, 0.16, n - b));
	ALBEDO = mix(c, haze_color(to / d), haze_amount(d) * 0.55);
}
