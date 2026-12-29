shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, blend_mix, depth_draw_never;
// Where burning wax is about to land. Fills from the far end; when it is full, it hits.
#include "common.gdshaderinc"
uniform float fill = 0.0;
uniform float hit = 0.0;
uniform vec2 size = vec2(2.0, 16.0);
varying vec3 w_;
void vertex() { w_ = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; POSITION = PROJECTION_MATRIX * VIEW_MATRIX * vec4(bent(w_), 1.0); }
void fragment() {
	vec2 m = UV * size;
	float side = min(m.x, size.x - m.x);
	float rim = smoothstep(0.16, 0.05, side) + smoothstep(0.03, 0.0, abs(side - 0.26)) * 0.6;
	float chev = step(0.5, fract(m.y * 0.55 - abs(m.x - size.x * 0.5) * 0.5 - clock * 2.2));
	float on = step(UV.y, fill);
	vec3 c = mix(vec3(1.0, 0.16, 0.10), vec3(1.0, 0.62, 0.14), on * 0.7);
	float a = rim * 0.95 + (0.16 + 0.20 * chev) * (0.6 + on) ;
	if (hit > 0.0) { c = vec3(1.0, 0.72, 0.28) * (1.0 + hit); a = hit * (0.7 + 0.3 * sin(m.y * 9.0 + clock * 30.0)); }
	ALBEDO = c;
	ALPHA = clamp(a, 0.0, 0.95) * smoothstep(0.0, 0.06, UV.y) * smoothstep(1.0, 0.95, UV.y);
}
