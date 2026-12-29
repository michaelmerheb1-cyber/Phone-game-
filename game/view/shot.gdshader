shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, blend_add, depth_draw_never;
// A shot, always drawn facing you along its path. MODEL_MATRIX: x axis = width, length, sideways speed.
// INSTANCE_CUSTOM: x = giant, y = surge, z = which gun, w = how far it has flown
#include "common.gdshaderinc"
uniform float dim = 1.0;
varying flat vec4 c_;
void vertex() {
	c_ = INSTANCE_CUSTOM;
	vec3 a = vec3(MODEL_MATRIX[0].x, MODEL_MATRIX[1].x, MODEL_MATRIX[2].x);
	vec3 at = MODEL_MATRIX[3].xyz;
	float wide = a.x * (0.55 + 0.45 * smoothstep(0.0, 5.0, c_.w));
	float grown = min(a.y * (1.0 + 0.6 * step(3.5, c_.z)), 0.3 + c_.w);
	vec3 dir = normalize(vec3(a.z, 0.0, -1.0));
	vec3 p = bent(at + dir * VERTEX.y * grown);
	vec3 side = normalize(cross(dir, p - CAMERA_POSITION_WORLD));
	float keep = 1.0 + 0.034 * length(p - CAMERA_POSITION_WORLD);
	POSITION = PROJECTION_MATRIX * VIEW_MATRIX * vec4(p + side * VERTEX.x * wide * keep, 1.0);
}
void fragment() {
	vec2 p = UV * 2.0 - 1.0;
	float y = -p.y;                       // 1 at the front
	float nose = 1.0 - smoothstep(0.55, 1.0, y);
	float body = max(0.0, 1.0 - abs(p.x) / (0.25 + 0.75 * smoothstep(-1.0, 0.5, y)));
	float core = max(0.0, 1.0 - abs(p.x) / (0.10 + 0.30 * smoothstep(-0.4, 0.6, y)));
	float tail = smoothstep(-1.0, 0.4, y);
	vec3 col = c_.z < 0.5 ? vec3(1.0, 0.52, 0.12) : (c_.z < 1.5 ? vec3(1.0, 0.66, 0.16) : (c_.z < 2.5 ? vec3(1.0, 0.36, 0.20) : (c_.z < 3.5 ? vec3(1.0, 0.44, 0.08) : vec3(1.0, 0.80, 0.42))));
	col = mix(col, vec3(0.55, 0.5, 1.0), c_.y);
	if (c_.x > 0.5) col = vec3(1.0, 0.72, 0.25);
	ALBEDO = (col * body * body * (0.35 + 0.75 * dim) + vec3(1.0, 0.93, 0.75) * core * core * dim) * nose * tail * (0.35 + 0.65 * dim);
}
