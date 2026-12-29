shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, depth_draw_never;
// The far end of the hall: haze, a burning window where the boss waits, shafts of light.
#include "common.gdshaderinc"
uniform float window = 1.0;
varying vec3 v_dir;
void vertex() {
	vec4 v = vec4(VERTEX.xy * vec2(75.0, 130.0), -118.0, 1.0);
	v_dir = mat3(INV_VIEW_MATRIX) * v.xyz;
	POSITION = PROJECTION_MATRIX * v;
}
void fragment() {
	vec3 d = normalize(v_dir);
	vec3 c = haze_color(d);
	vec2 g = vec2(d.x - bend.z, d.y - 0.10);
	float r = length(g);
	float a = atan(g.y, g.x);
	float ray = 0.62 + 0.38 * sin(a * 13.0 + clock * 0.10) * sin(a * 7.0 - clock * 0.07);
	vec3 glow = mix(hall_night.rgb * vec3(1.2, 1.5, 2.0), hall_light.rgb * vec3(1.0, 0.8, 0.55), lit);
	c += glow * ray * exp(-r * 3.6) * 0.17;
	ALBEDO = c;
}
