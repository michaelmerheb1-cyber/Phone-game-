shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, blend_mix, depth_draw_never;
// Where burning wax is about to land. Fills from the far end; when it is full, it hits.
#include "common.gdshaderinc"
uniform float fill = 0.0;
uniform float hit = 0.0;
uniform float iron = 0.0;            // 1: this swing cannot be stopped
uniform float ball = 0.0;            // 1: a round mark
uniform vec4 paint : source_color = vec4(1.0, 0.4, 0.1, 1.0);      // the color of this hall's danger
uniform vec2 size = vec2(2.0, 16.0);
varying vec3 w_;
void vertex() { w_ = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; POSITION = PROJECTION_MATRIX * VIEW_MATRIX * vec4(bent(w_), 1.0); }
float h_(vec2 p) { return fract(sin(dot(p, vec2(41.3, 289.1))) * 4375.5); }
float n_(vec2 p) { vec2 i = floor(p); vec2 f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(h_(i), h_(i + vec2(1.0, 0.0)), f.x), mix(h_(i + vec2(0.0, 1.0)), h_(i + vec2(1.0, 1.0)), f.x), f.y); }
void fragment() {
	vec2 m = UV * size;
	float side = min(m.x, size.x - m.x);
	float rim = smoothstep(0.16, 0.05, side) + smoothstep(0.03, 0.0, abs(side - 0.26)) * 0.6;
	float chev = step(0.5, fract(m.y * 0.55 - abs(m.x - size.x * 0.5) * 0.5 - clock * 2.2));
	float on = step(UV.y, fill);
	vec3 c = mix(vec3(1.0, 0.56, 0.08), vec3(1.0, 0.84, 0.38), on);
	c = mix(c, mix(vec3(0.62, 0.22, 1.0), vec3(0.88, 0.62, 1.0), on), iron);
	float a = rim * 0.95 + mix(0.22 + 0.12 * chev, 0.42 + 0.22 * chev, on);
	c = mix(c, paint.rgb * mix(0.9, 1.5, on), mix(0.16, 0.09, iron));
	if (hit > 0.0) { float lick = n_(m * vec2(2.2, 1.5) + vec2(0.0, clock * 3.0)) * 0.6 + n_(m * vec2(5.0, 3.2) - vec2(clock, clock * 5.0)) * 0.4;
		float edge = smoothstep(0.0, 0.34, side + 0.16 * lick - 0.05);
		c = mix(paint.rgb * 0.55, mix(paint.rgb, vec3(1.0, 0.92, 0.66), 0.75), smoothstep(0.35, 0.72, lick));
		a = hit * edge * (0.55 + 0.45 * smoothstep(0.25, 0.65, lick)); }
	ALBEDO = c;
	ALPHA = clamp(a, 0.0, 0.95) * smoothstep(0.0, 0.06, UV.y) * smoothstep(1.0, 0.95, UV.y);
	if (ball > 0.5) {
		float d = length(UV * 2.0 - 1.0);
		float ring = smoothstep(0.12, 0.0, abs(d - 0.92)) + 0.35 * step(d, fill) + 0.8 * smoothstep(0.08, 0.0, abs(d - fill));
		ALPHA = clamp(max(ring, hit), 0.0, 0.95) * step(d, 1.0);
	}
}
