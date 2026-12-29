shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, blend_add, depth_draw_never;
// Light that hangs in the air: halos round lamps, embers and dust that drift by.
// MODEL_MATRIX: [0].x size, [0].y kind (0 halo, 1 ember), [0].z strength, [2].x scroll when written, [3] place
#include "common.gdshaderinc"
varying float s_;
varying vec3 c_;
varying float k_;
void vertex() {
	vec3 at = MODEL_MATRIX[3].xyz;
	float size = MODEL_MATRIX[0].x;
	k_ = MODEL_MATRIX[0].y;
	s_ = MODEL_MATRIX[0].z;
	if (k_ < 0.5) {
		at.z += scroll - MODEL_MATRIX[2].x;
		s_ *= 0.85 + 0.35 * beat_pulse() * (0.35 + dance) + 0.08 * sin(clock * 11.0 + at.x * 3.0);
		c_ = hall_light.rgb;
	} else {
		float me = MODEL_MATRIX[2].x;
		at.z = -mod(-(at.z + scroll * 1.0 + clock * 0.4), 38.0) + 5.0;
		at.y = mod(at.y + clock * (0.25 + 0.5 * me), 8.0);
		at.x += sin(clock * (0.4 + me) + me * 40.0) * 0.8;
		s_ *= (0.35 + 0.65 * lit) * (0.5 + 0.5 * sin(clock * (2.0 + me * 5.0) + me * 60.0)) * smoothstep(0.0, 1.0, at.y) * smoothstep(8.0, 6.0, at.y);
		c_ = mix(hall_light.rgb, vec3(1.0, 0.75, 0.4), 0.3);
	}
	vec4 v = VIEW_MATRIX * vec4(bent(at), 1.0);
	float d = -v.z;
	s_ *= (k_ < 0.5 ? smoothstep(1.5, 6.0, d) * (1.0 - 0.45 * haze_amount(d)) : 1.0);
	v.xy += VERTEX.xy * size;
	POSITION = PROJECTION_MATRIX * v;
	if (s_ < 0.01) POSITION = vec4(2.0, 2.0, 2.0, 1.0);
}
void fragment() {
	float r = length(UV * 2.0 - 1.0);
	float g = max(0.0, 1.0 - r);
	ALBEDO = c_ * s_ * (k_ < 0.5 ? g * g * 0.42 + g * g * g * g * g * 0.5 : g * 1.6);
}
