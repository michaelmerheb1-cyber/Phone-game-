shader_type spatial;
render_mode unshaded, cull_back, shadows_disabled;
// Walls, floor, gates and props. Light comes from the candles on the walls and breathes with the music.
global uniform float beat;
global uniform float dance;
global uniform float heat;
global uniform vec4 hall_light : source_color;
global uniform vec4 hall_fog : source_color;
uniform vec4 tint : source_color = vec4(1.0);
uniform float bay = 6.0;
uniform float lamps = 1.0;
uniform sampler2D skin : source_color, hint_default_white, filter_linear_mipmap, repeat_enable;
varying vec3 w;
varying vec3 wn;
varying float lamp;

void vertex() {
	w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	wn = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
	float dz = VERTEX.z - bay * 0.5;
	float dz2 = VERTEX.z + bay * 0.5;
	float near = min(dz * dz, dz2 * dz2);
	float dx = abs(VERTEX.x) - 4.1;
	float dy = VERTEX.y - 2.2;
	lamp = lamps / (1.0 + near * 0.35 + dx * dx * 0.3 + dy * dy * 0.16);
}

void fragment() {
	vec3 c = COLOR.rgb * tint.rgb * texture(skin, UV).rgb;
	float glow = 1.0 - COLOR.a;
	float pulse = pow(1.0 - fract(beat), 2.0);
	vec3 n = normalize(wn);
	float key = 0.3 + 0.4 * max(0.0, n.y) + 0.2 * max(0.0, n.z) + 0.1 * abs(n.x);
	vec3 lit = c * key * 1.5;
	lit += c * hall_light.rgb * lamp * (1.7 + 0.7 * pulse * dance);
	lit += c * hall_light.rgb * heat * 0.8 * smoothstep(-16.0, 0.0, w.z);
	lit *= 0.55 + 0.45 * smoothstep(11.0, 1.0, w.y);
	lit = mix(lit, hall_light.rgb * (1.5 + 0.6 * pulse * dance), glow);
	float f = smoothstep(10.0, 54.0, -w.z) * (1.0 - glow * 0.5);
	ALBEDO = mix(lit, hall_fog.rgb, f);
}
