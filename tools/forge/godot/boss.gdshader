shader_type spatial;
render_mode unshaded, cull_back, shadows_disabled;
// The bosses: the crowd's shader plus real shine on metal, wax and ice. detail = where each spot faces at rest (rgb) and its gloss (a).
// Moves a whole crowd in one draw. Poses were baked by tools/sculpt, one row of the picture per frame, three texels per bone.
// UV2: x = bone + 64 * second bone, y = share of the first.  INSTANCE_CUSTOM: x = frame, y = next frame, z = hit flash + 2 * status, w = blend
#include "common.gdshaderinc"
uniform vec3 crack_ = vec3(1.0, 0.50, 0.10);
uniform sampler2D bones : filter_nearest, repeat_disable;
uniform sampler2D skin : source_color, filter_linear_mipmap, repeat_disable;
uniform sampler2D detail : hint_default_black, filter_linear_mipmap, repeat_disable;
uniform float shine = 1.0;
uniform float tall = 1.2;
uniform float bright = 1.0;
uniform float deep = 0.0;           // darker, richer paint
uniform float hero = 0.0;
uniform float calm = 0.0;           // 1: keeps its own colors in the orange light
uniform float edge = 0.0;           // a cold line of light round it, for the boss
uniform float worn = 0.0;           // cracks that glow, for the boss as it breaks
uniform float thin = 0.66;           // how much of the haze reaches it
varying vec3 v_w;
varying vec3 v_n;
varying vec3 v_move;
varying vec3 v_x;
varying vec3 v_y;
varying vec3 v_z;
varying float v_hit;
varying float v_state;
varying float v_wave;
varying flat vec4 v_tint;          // COLOR: another coat for the same body, a = how much

mat4 bone(int row, int b) {
	vec4 x = texelFetch(bones, ivec2(b * 3, row), 0);
	vec4 y = texelFetch(bones, ivec2(b * 3 + 1, row), 0);
	vec4 z = texelFetch(bones, ivec2(b * 3 + 2, row), 0);
	return mat4(vec4(x.x, y.x, z.x, 0.0), vec4(x.y, y.y, z.y, 0.0), vec4(x.z, y.z, z.z, 0.0), vec4(x.w, y.w, z.w, 1.0));
}

void vertex() {
	int code = int(UV2.x + 0.5);
	int a = code % 64;
	int b = code / 64;
	int r0 = int(INSTANCE_CUSTOM.x + 0.5);
	int r1 = int(INSTANCE_CUSTOM.y + 0.5);
	float t = INSTANCE_CUSTOM.w;
	mat4 m = bone(r0, a) * (1.0 - t) + bone(r1, a) * t;
	if (UV2.y < 0.995) m = m * UV2.y + (bone(r0, b) * (1.0 - t) + bone(r1, b) * t) * (1.0 - UV2.y);
	vec3 p = (m * vec4(VERTEX, 1.0)).xyz;
	vec3 n = mat3(m) * NORMAL;
	v_state = floor(INSTANCE_CUSTOM.z * 0.5 + 0.001);
	v_hit = clamp(INSTANCE_CUSTOM.z - v_state * 2.0, 0.0, 1.0);
	p.y *= 1.0 - v_hit * 0.13;
	p.xz *= 1.0 + v_hit * 0.13;
	vec3 w = (MODEL_MATRIX * vec4(p, 1.0)).xyz;
	v_wave = bell_wave(w);
	w.y += v_wave * 0.35 * (1.0 - hero);
	v_w = w;
	v_n = normalize(mat3(MODEL_MATRIX) * n);
	mat3 turn = mat3(MODEL_MATRIX) * mat3(m);
	v_x = turn[0];
	v_y = turn[1];
	v_z = turn[2];
	v_move = moving_light(w, v_n);
	v_tint = COLOR;
	POSITION = PROJECTION_MATRIX * VIEW_MATRIX * vec4(bent(w), 1.0);
}

float spec(vec3 n, vec3 v, vec3 l, float g) { float p = exp2(2.0 + g * 5.0); return pow(max(0.0, dot(n, normalize(l + v))), p) * (0.25 + g * g * 2.2); }

void fragment() {
	vec4 paint = texture(skin, UV);
	float own = 1.0 - paint.a;
	vec3 c = paint.rgb;
	c = mix(c, v_tint.rgb * (0.3 + 1.5 * dot(c, vec3(0.5, 0.4, 0.1))), v_tint.a * (1.0 - own * 0.8));
	c = mix(c, c * c * 1.7, deep);
	c *= mix(vec3(0.92, 0.84, 0.90), vec3(1.0), max(max(own, hero), smoothstep(0.1, 0.4, calm)));      // coal, not clay
	vec3 n = normalize(v_n);
	vec4 d = texture(detail, UV);
	vec3 q0 = d.rgb * 2.0 - 1.0;
	vec3 sn = dot(q0, q0) > 0.1 ? normalize(v_x * q0.x + v_y * q0.y + v_z * q0.z) : n;
	float gloss = d.a * shine;
	n = normalize(mix(n, sn, 0.75));
	vec3 to = bent(v_w) - CAMERA_POSITION_WORLD;
	float dist = length(to);
	vec3 dir = to / dist;
	vec3 haze = haze_color(dir);
	float body = smoothstep(0.004, 0.05, dot(c, vec3(0.4, 0.4, 0.2)));
	float rim = body * pow(1.0 - max(0.0, dot(n, -dir)), 2.4);
	float sky = 0.55 + 0.45 * n.y;
	vec3 l = hall_night.rgb * (0.95 + 1.1 * sky) * mix(1.25, 0.7, lit) + hall_light.rgb * (0.45 + 0.75 * sky) * (0.18 + 0.95 * lit);
	l += v_move * 1.1 + hall_light.rgb * v_wave * mix(0.22, 0.7, hero);
	l = honest(l, max(calm, 0.55 * (1.0 - hero)));
	vec3 o = c * l * bright;
	o += rim * hall_light.rgb * v_wave * 1.3 * (1.0 - hero);
	o += rim * (haze * 0.55 + hall_light.rgb * 0.16 * lit + hall_night.rgb * 0.9 * (1.0 - hero)) * (0.35 + 0.65 * sky);
	o += pow(1.0 - max(0.0, dot(n, -dir)), 2.0) * smoothstep(-0.2, 0.9, n.y) * hall_light.rgb * vec3(1.0, 0.72, 0.6) * (0.16 + 0.34 * lit) * (1.0 - hero) * body;      // firelight along the top edges, as on the sheets
	{      // lamps on both walls, the window behind and the hero's own fire, mirrored in polished metal
		vec3 v = -dir;
		vec3 metal = mix(vec3(1.0), c * 2.8, 0.80);
		vec3 warm = mix(hall_light.rgb, vec3(1.0, 0.88, 0.72), 0.45);
		float amp = 0.35 + 0.65 * lit;
		float lamps = spec(sn, v, normalize(vec3(-0.80, 0.55, 0.45)), gloss) + spec(sn, v, normalize(vec3(0.80, 0.55, 0.45)), gloss);
		o += metal * step(0.02, gloss) * (spec(sn, v, normalize(vec3(-0.25, 1.0, 0.65)), gloss) * vec3(1.0, 0.92, 0.80) * 0.75 + lamps * warm * 0.95 * amp + spec(sn, v, normalize(vec3(0.0, -0.10, 1.0)), gloss * 0.6) * warm * 0.30);
		o += c * (max(0.0, dot(sn, normalize(vec3(-0.80, 0.4, 0.45)))) + max(0.0, dot(sn, normalize(vec3(0.80, 0.4, 0.45)))) - 0.5) * warm * 0.60 * amp * smoothstep(0.02, 0.3, gloss);
	}
	o *= 1.0 / (1.0 + 0.22 * hero * max(o.r, o.g));
	o *= 1.0 / (1.0 + 0.42 * (1.0 - hero) * smoothstep(0.2, 0.6, calm) * max(o.r, o.g));      // big ones keep their paint under strong light
	o += pow(1.0 - max(0.0, dot(n, -dir)), 3.5) * vec3(0.34, 0.38, 0.80) * edge * body;
	float edge_on = pow(1.0 - max(0.0, dot(normalize(v_n), -dir)), 1.3);
	vec3 hot = mix(c * vec3(1.6, 1.35, 1.1) + vec3(0.12, 0.06, 0.0), vec3(1.0, 0.34, 0.05), clamp(edge_on * 0.95 - 0.22, 0.0, 0.70) * (1.0 - hero)) * (1.0 + 0.35 * beat_pulse() * dance);
	o = mix(o, hot, own);
	if (v_state > 0.5) {      // burning, rotting or dazed: a colored edge and only a breath of it on the body
		vec3 st = v_state < 1.5 ? vec3(1.0, 0.42, 0.08) : (v_state < 2.5 ? vec3(0.4, 0.95, 0.25) : vec3(0.45, 0.7, 1.0));
		o = mix(o, st, 0.12) + st * pow(1.0 - max(0.0, dot(n, -dir)), 1.8) * (0.55 + 0.25 * sin(clock * 14.0 + v_w.y * 6.0));
	}
	// a hit lights the edges, the body keeps its own paint
	o += v_hit * (1.0 - hero) * mix(1.0, 0.4, smoothstep(0.2, 0.6, calm)) * (o * 0.35 + pow(1.0 - max(0.0, dot(n, -dir)), 1.6) * vec3(1.0, 0.72, 0.42) * 0.9);
	o = mix(o, mix(vec3(1.0, 0.80, 0.50), vec3(1.0, 0.25, 0.12), hero), v_hit * mix(0.07, 0.40, hero));
	if (worn > 0.01) {
		// thick jagged cracks between plates of wax
		vec2 q = v_w.xy * 0.95 + vec2(UV.x * 3.0, UV.y * 2.0);
		vec2 g0 = floor(q);
		float d1 = 9.0, d2 = 9.0;
		for (int j = 0; j < 9; j++) {
			vec2 g = g0 + vec2(float(j % 3) - 1.0, float(j / 3) - 1.0);
			vec2 h = fract(sin(vec2(dot(g, vec2(127.1, 311.7)), dot(g, vec2(269.5, 183.3)))) * 43758.5453);
			vec2 e = abs(q - g - h);
			float d = e.x + e.y;
			if (d < d1) { d2 = d1; d1 = d; } else if (d < d2) d2 = d;
		}
		float line = d2 - d1;
		o *= 1.0 - 0.75 * smoothstep(0.10 + 0.30 * worn, 0.0, line) * worn;      // burnt lips
		float crack = smoothstep(0.03 + 0.17 * worn, 0.01, line) * smoothstep(0.0, 0.3, worn) * mix(0.0, 1.0, body);
		o = mix(o, crack_ * (1.1 + 0.4 * beat_pulse()), crack);
	}
	float f = haze_amount(dist) * thin;
	ALBEDO = mix(o, haze, f * (1.0 - own * 0.7));
}
