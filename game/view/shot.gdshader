shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, blend_premul_alpha, depth_draw_never;
// A shot, always drawn facing you along its path. MODEL_MATRIX: x axis = width, length, sideways speed.
// INSTANCE_CUSTOM: x = giant, y = surge, z = which gun, w = how far it has flown
#include "common.gdshaderinc"
uniform float dim = 1.0;
varying flat vec4 c_;
varying vec2 half_;
void vertex() {
	c_ = INSTANCE_CUSTOM;
	vec3 a = vec3(MODEL_MATRIX[0].x, MODEL_MATRIX[1].x, MODEL_MATRIX[2].x);
	vec3 at = MODEL_MATRIX[3].xyz;
	float wide = a.x * (0.55 + 0.45 * smoothstep(0.0, 5.0, c_.w));
	float grown = min(a.y * (1.0 + 0.6 * step(3.5, mod(c_.z, 8.0))), 0.3 + c_.w);
	vec3 dir = normalize(vec3(a.z, 0.0, -1.0));
	vec3 p = bent(at + dir * VERTEX.y * grown);
	half_ = vec2(wide, grown) * 0.5;
	vec3 side = normalize(cross(dir, p - CAMERA_POSITION_WORLD));
	float keep = 1.0 + 0.034 * length(p - CAMERA_POSITION_WORLD);
	POSITION = PROJECTION_MATRIX * VIEW_MATRIX * vec4(p + side * VERTEX.x * wide * keep, 1.0);
}
void fragment() {
	vec2 q = (UV * 2.0 - 1.0) * half_;
	q.y = -q.y;                       // the front is up
	float thick = half_.x * 0.40;
	float len = max(0.02, half_.y * 2.0 - thick * 6.0);
	vec2 near_ = vec2(q.x, q.y - clamp(q.y, half_.y - thick * 3.0 - len, half_.y - thick * 3.0));
	near_.y *= 0.40;      // seen from above it would look cut off, so its ends are drawn longer
	float d = length(near_) / thick;
	float tail = smoothstep(-1.0, 0.5, q.y / half_.y);
	float core = (1.0 - smoothstep(0.72, 1.0, d / (0.45 + 0.55 * tail))) * (0.25 + 0.75 * tail);      // a solid round bolt
	float glow = exp(-max(0.0, d - 0.6) * 2.6) * (1.0 - smoothstep(0.8, 1.0, abs(UV.x * 2.0 - 1.0))) * smoothstep(-1.0, 0.2, q.y / half_.y);
	float gun = mod(c_.z, 8.0);
	vec3 col = gun < 0.5 ? vec3(1.0, 0.52, 0.12) : (gun < 1.5 ? vec3(1.0, 0.66, 0.16) : (gun < 2.5 ? vec3(1.0, 0.36, 0.20) : (gun < 3.5 ? vec3(1.0, 0.44, 0.08) : vec3(1.0, 0.80, 0.42))));
	int dyed = int(c_.z / 8.0);      // what it carries: fire, rot, lightning, marks, glass, frost
	if (dyed == 1) col = vec3(1.0, 0.22, 0.03);
	else if (dyed == 2) col = vec3(0.35, 1.0, 0.16);
	else if (dyed == 3) col = vec3(0.25, 0.62, 1.0);
	else if (dyed == 4) col = vec3(0.80, 0.34, 1.0);
	else if (dyed == 5) col = vec3(0.20, 1.0, 0.86);
	col = mix(col, vec3(0.55, 0.5, 1.0), c_.y);
	if (c_.x > 0.5) col = vec3(1.0, 0.72, 0.25);
	// Each bolt covers what is behind it, so a hundred of them stay a hundred bolts and never melt into one white blob.
	float heart = 1.0 - smoothstep(0.30, 0.78, d / (0.45 + 0.55 * tail));
	vec3 bolt = mix(col * 1.02, mix(vec3(1.0, 0.95, 0.80), col, c_.z > 7.5 ? 0.30 : 0.0), heart);
	float a = core * (0.62 + 0.38 * dim);
	ALBEDO = bolt * a + col * glow * (1.0 - core) * (0.10 + 0.55 * dim);
	ALPHA = a;
}
