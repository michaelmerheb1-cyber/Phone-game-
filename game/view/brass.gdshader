shader_type spatial;
render_mode unshaded, shadows_disabled;
// Polished things: gate rods and what monsters drop.
#include "common.gdshaderinc"
uniform vec4 color : source_color = vec4(0.62, 0.36, 0.14, 1.0);
uniform float glow = 0.0;
uniform float cut = 0.0;            // 1: a cut stone, every face its own shade
uniform float painted = 0.0;        // 1: the colors are on the points, alpha is how much they glow
varying vec4 own_;
varying vec3 w_;
varying vec3 n_;
void vertex() { own_ = COLOR; w_ = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; n_ = normalize(mat3(MODEL_MATRIX) * NORMAL); POSITION = PROJECTION_MATRIX * VIEW_MATRIX * vec4(bent(w_), 1.0); }
void fragment() {
	vec3 to = bent(w_) - CAMERA_POSITION_WORLD;
	float d = length(to);
	vec3 dir = to / d;
	vec3 n = normalize(n_);
	if (cut > 0.5) n = normalize(cross(dFdx(w_), dFdy(w_)) * -1.0);
	if (cut > 0.5 && dot(n, dir) > 0.0) n = -n;
	float s = pow(max(0.0, dot(n, normalize(vec3(0.3, 0.75, 0.6)))), 9.0);
	float rim = pow(1.0 - max(0.0, dot(n, -dir)), 2.0);
	vec3 c = color.rgb * (0.40 + 0.75 * max(0.0, n.y * 0.6 + 0.4) + glow * 0.4) + (color.rgb * 0.5 + 0.5) * s * 0.9 + color.rgb * rim * (0.5 + glow);
	if (cut > 0.5) c = color.rgb * color.rgb * (0.25 + 1.5 * smoothstep(-0.4, 1.0, dot(n, normalize(vec3(-0.5, 0.7, 0.5))))) + vec3(1.0) * pow(max(0.0, dot(n, normalize(vec3(0.4, 0.6, 0.7)))), 14.0) * 0.8;
	if (painted > 0.5) {
		vec3 k = own_.rgb * own_.rgb;
		float sun = max(0.0, dot(n, normalize(vec3(-0.35, 0.8, 0.5))));
		c = k * (0.30 + 1.15 * sun + 0.25 * max(0.0, -n.y)) + (k * 0.6 + 0.4) * s * 0.35 + (hall_light.rgb * 0.5 + k) * rim * 0.45;
		c = mix(c, own_.rgb * 1.25, own_.a);
	}
	ALBEDO = mix(c, haze_color(dir), haze_amount(d) * 0.6);
}
