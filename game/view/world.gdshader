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
uniform float painted = 0.0;
uniform float lamps = 1.0;
uniform sampler2D skin : source_color, hint_default_white, filter_linear_mipmap, repeat_enable;
varying vec3 w;
varying vec3 wn;
varying float lamp;
varying float prop;

void vertex() {
	prop = painted * step(0.5, UV2.x);
	w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	wn = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
	float dz = VERTEX.z - bay * 0.5;
	float dz2 = VERTEX.z + bay * 0.5;
	float near = min(dz * dz, dz2 * dz2);
	float dx = abs(VERTEX.x) - 4.1;
	float dy = VERTEX.y - 2.2;
	lamp = lamps / (1.0 + near * 0.7 + dx * dx * 0.42 + dy * dy * 0.12);
}

void fragment() {
	vec4 paint = texture(skin, UV);
	float glow = max(1.0 - COLOR.a, 1.0 - paint.a);
	vec3 c = COLOR.rgb * mix(tint.rgb, vec3(1.0), prop) * paint.rgb;
	float pulse = pow(1.0 - fract(beat), 2.0);
	vec3 n = normalize(wn);
	float key = 0.3 + 0.4 * max(0.0, n.y) + 0.2 * max(0.0, n.z) + 0.1 * abs(n.x);
	vec3 lit = c * key * mix(mix(1.5, 0.95, painted), 2.4, prop);
	lit += c * hall_light.rgb * lamp * (mix(1.7, 2.1, painted) + 0.7 * pulse * dance) * (1.0 - prop * 0.6);
	lit += c * hall_light.rgb * heat * 0.8 * smoothstep(-16.0, 0.0, w.z);
	lit *= 0.55 + 0.45 * smoothstep(11.0, 1.0, w.y);
	vec3 fire = mix(hall_light.rgb * 1.5, paint.rgb * mix(vec3(1.0), hall_light.rgb * 1.5, 0.35) * 1.3, painted) * (1.0 + 0.4 * pulse * dance);
	lit = mix(lit, fire, glow);
	float f = smoothstep(10.0, 54.0, -w.z) * (1.0 - glow * 0.5);
	ALBEDO = mix(lit, hall_fog.rgb, f);
}
