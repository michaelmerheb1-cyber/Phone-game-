shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, depth_test_disabled, blend_mix;
// A small bar over the tough ones. MODEL_MATRIX: place. INSTANCE_CUSTOM: x = how full, y = 1 for a shield
#include "common.gdshaderinc"
varying flat vec4 c_;
void vertex() {
	c_ = INSTANCE_CUSTOM;
	vec4 v = VIEW_MATRIX * vec4(bent(MODEL_MATRIX[3].xyz), 1.0);
	v.xy += VERTEX.xy * vec2(1.15, 0.17) * (0.7 + 0.045 * -v.z);
	POSITION = PROJECTION_MATRIX * v;
}
void fragment() {
	vec2 p = abs(UV - 0.5) * vec2(1.15, 0.17);
	float e = max(p.x - 0.575, p.y - 0.085);
	vec3 full = c_.y > 0.5 ? vec3(0.45, 0.72, 1.0) : mix(vec3(1.0, 0.22, 0.10), vec3(1.0, 0.72, 0.2), c_.x);
	vec3 c = UV.x < c_.x ? full * (1.1 - 0.5 * UV.y) : vec3(0.10, 0.03, 0.06);
	ALBEDO = e > -0.028 ? vec3(0.05, 0.015, 0.03) : c;
	ALPHA = 0.92;
}
