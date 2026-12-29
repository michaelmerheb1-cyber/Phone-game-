shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, blend_add, depth_draw_never;
// INSTANCE_CUSTOM: x = kind (1 = giant), y = heat 0..1
varying flat vec4 c;
void vertex() { c = INSTANCE_CUSTOM; }
void fragment() {
	vec2 p = UV * 2.0 - 1.0;
	float body = 1.0 - smoothstep(0.1, 1.0, abs(p.x) * 1.0 + max(0.0, p.y) * 0.15);
	float tail = smoothstep(-1.0, -0.2, -p.y) ;
	float len = 1.0 - smoothstep(0.7, 1.0, abs(p.y));
	float core = 1.0 - smoothstep(0.0, 0.45, abs(p.x));
	vec3 col = mix(vec3(1.0, 0.55, 0.12), vec3(0.45, 0.75, 1.0), c.y);
	if (c.x > 0.5) col = vec3(1.0, 0.8, 0.35);
	ALBEDO = (col * body + vec3(1.0, 0.95, 0.8) * core) * len * mix(0.35, 1.0, tail);
}
