shader_type spatial;
render_mode unshaded, blend_mul, shadows_disabled, depth_draw_never, cull_back;
// A soft round shadow under every monster and the hero. One draw for all of them.
varying float far;
void vertex() { far = -MODEL_MATRIX[3].z; }
void fragment() {
	float d = length(UV - 0.5) * 2.0;
	float a = smoothstep(1.0, 0.25, d) * 0.62 * (1.0 - smoothstep(24.0, 48.0, far));
	ALBEDO = vec3(1.0 - a);
}
