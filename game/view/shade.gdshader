shader_type spatial;
render_mode unshaded, blend_mul, shadows_disabled, depth_draw_never, cull_back;
// A soft round shadow under every monster and the hero. One draw for all of them.
#include "common.gdshaderinc"
varying float far_;
void vertex() { vec3 w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; far_ = -w.z; POSITION = PROJECTION_MATRIX * VIEW_MATRIX * vec4(bent(w), 1.0); }
void fragment() {
	float d = length(UV - 0.5) * 2.0;
	float a = smoothstep(1.0, 0.2, d) * 0.66 * (1.0 - smoothstep(16.0, 40.0, far_));
	ALBEDO = vec3(1.0 - a, 1.0 - a, 1.0 - a * 0.85);
}
