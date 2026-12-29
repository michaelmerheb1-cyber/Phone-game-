shader_type spatial;
render_mode unshaded, cull_back, shadows_disabled;
// The hero, the bosses and other big single models.
global uniform float beat;
global uniform vec4 hall_light : source_color;
global uniform vec4 hall_fog : source_color;
uniform float hit = 0.0;
uniform vec4 hit_color : source_color = vec4(1.0, 0.95, 0.85, 1.0);
uniform float fog_from = 16.0;
uniform sampler2D skin : source_color, hint_default_white, filter_linear_mipmap;
varying vec3 wn;
varying vec3 w;
void vertex() {
	wn = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
	w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}
void fragment() {
	vec3 c = COLOR.rgb * texture(skin, UV).rgb;
	float glow = 1.0 - COLOR.a;
	vec3 n = normalize(wn);
	float key = max(0.0, dot(n, normalize(vec3(0.35, 0.8, 0.5))));
	float front = max(0.0, dot(n, normalize(vec3(-0.3, 0.3, -1.0))));
	vec3 lit = c * (0.4 + key * 0.95) + hall_light.rgb * front * 0.35 * (0.4 + c);
	lit = mix(lit, c * 1.7, glow);
	lit = mix(lit, hit_color.rgb, hit * 0.5);
	ALBEDO = mix(lit, hall_fog.rgb, smoothstep(fog_from, 52.0, -w.z));
}
