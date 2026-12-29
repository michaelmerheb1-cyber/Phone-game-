shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, blend_mix, depth_draw_never;
// One half of a gate: a flat glowing sheet of color with a bright frame. It stays whole until he walks through it.
#include "common.gdshaderinc"
uniform sampler2D sign_ : source_color, filter_linear_mipmap, hint_default_transparent;
uniform vec4 cell = vec4(0.0, 0.0, 1.0, 1.0);
uniform vec4 color : source_color = vec4(0.7, 0.1, 0.1, 1.0);
uniform vec2 size = vec2(3.6, 2.6);
uniform float icon = 0.0;
uniform float gone = 0.0;
uniform float took = 0.0;
uniform float gold = 0.0;
varying vec3 w_;
void vertex() {
	w_ = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	POSITION = PROJECTION_MATRIX * VIEW_MATRIX * vec4(bent(w_), 1.0);
}
void fragment() {
	vec2 p = UV * size;
	vec2 e2 = min(p, size - p);
	float e = min(e2.x, e2.y);
	float rays = 0.5 + 0.5 * sin(UV.x * 21.0 + clock * 1.3) * sin(UV.x * 8.0 - clock * 0.9);
	vec3 c = color.rgb * (0.72 + 0.20 * (1.0 - UV.y) + 0.10 * rays);
	vec3 rim_ = mix(mix(color.rgb, vec3(1.0), 0.55), vec3(1.0, 0.82, 0.35), gold);
	float frame = 1.0 - smoothstep(0.07, 0.11, e);
	c = mix(c, color.rgb * 0.35, (1.0 - smoothstep(0.11, 0.24, e)) * 0.6);
	c = mix(c, rim_ * (1.0 + 0.25 * beat_pulse()), frame);
	float a = mix(0.90, 1.0, frame);
	if (icon > 0.5) {
		vec2 q = (p - vec2(size.x * 0.5, size.y * 0.36)) / 1.62;
		float r = length(q);
		if (r < 0.54) {
			vec4 s = texture(sign_, cell.xy + clamp(q / 1.04 + 0.5, 0.02, 0.98) * cell.zw);
			vec3 coin = mix(vec3(0.10, 0.05, 0.07), s.rgb * 1.15, s.a);
			c = mix(coin, rim_, smoothstep(0.47, 0.50, r));
			a = 1.0;
		}
	}
	if (gone > 0.0) {
		c = mix(c, mix(color.rgb * 0.2, vec3(1.0, 0.95, 0.75), took), smoothstep(0.0, 0.25, gone) * 0.8);
		a *= 1.0 - smoothstep(0.1, 1.0, gone);
	}
	float d = length(bent(w_) - CAMERA_POSITION_WORLD);
	ALBEDO = mix(c, haze_color(normalize(bent(w_) - CAMERA_POSITION_WORLD)), haze_amount(d) * 0.35);
	ALPHA = a;
}
