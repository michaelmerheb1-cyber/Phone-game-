shader_type spatial;
render_mode unshaded, shadows_disabled;
// Polished things: gate rods and what monsters drop.
#include "common.gdshaderinc"
uniform vec4 color : source_color = vec4(0.62, 0.36, 0.14, 1.0);
uniform float glow = 0.0;
varying vec3 w_;
varying vec3 n_;
void vertex() { w_ = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; n_ = normalize(mat3(MODEL_MATRIX) * NORMAL); POSITION = PROJECTION_MATRIX * VIEW_MATRIX * vec4(bent(w_), 1.0); }
void fragment() {
	vec3 to = bent(w_) - CAMERA_POSITION_WORLD;
	float d = length(to);
	vec3 dir = to / d;
	vec3 n = normalize(n_);
	float s = pow(max(0.0, dot(n, normalize(vec3(0.3, 0.75, 0.6)))), 9.0);
	float rim = pow(1.0 - max(0.0, dot(n, -dir)), 2.0);
	vec3 c = color.rgb * (0.40 + 0.75 * max(0.0, n.y * 0.6 + 0.4) + glow * 0.4) + (color.rgb * 0.5 + 0.5) * s * 0.9 + color.rgb * rim * (0.5 + glow);
	ALBEDO = mix(c, haze_color(dir), haze_amount(d) * 0.6);
}
