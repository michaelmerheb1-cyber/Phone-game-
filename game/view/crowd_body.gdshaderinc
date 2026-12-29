// The crowd's shader. crowd.gdshader is the plain one, crowd_ghost.gdshader lets you see through whoever covers the keeper.
// Moves a whole crowd in one draw. Poses were baked by tools/sculpt, one row of the picture per frame, three texels per bone.
// UV2: x = bone + 64 * second bone, y = share of the first.  INSTANCE_CUSTOM: x = frame, y = next frame, z = hit flash + 2 * status, w = blend
#include "common.gdshaderinc"
uniform float dye = 0.0;            // 1: the glow takes the coat's color too, for the carriers
uniform sampler2D bones : filter_nearest, repeat_disable;
uniform sampler2D skin : source_color, filter_linear_mipmap, repeat_disable;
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
varying float v_hit;
varying float v_state;
varying float v_wave;
varying float v_high;
#ifdef GHOST
uniform float hero_x = 0.0;
varying flat float v_veil;          // how much of it is let through: whoever stands between you and the keeper
#endif
varying flat vec4 v_tint;          // COLOR: another coat for the same body, a = how much

mat4 bone(int row, int b) {
	vec4 x = texelFetch(bones, ivec2(b * 3, row), 0);
	vec4 y = texelFetch(bones, ivec2(b * 3 + 1, row), 0);
	vec4 z = texelFetch(bones, ivec2(b * 3 + 2, row), 0);
	return mat4(vec4(x.x, y.x, z.x, 0.0), vec4(x.y, y.y, z.y, 0.0), vec4(x.z, y.z, z.z, 0.0), vec4(x.w, y.w, z.w, 1.0));
}

uniform int legs = 0;               // which bones are legs, one bit each. While he dances they go on running under him
uniform float hip = 0.3;
uniform ivec2 walk = ivec2(0, 20);  // first picture of the walk, and how many

void vertex() {
	int code = int(UV2.x + 0.5);
	int a = code % 64;
	int b = code / 64;
	int r0 = int(INSTANCE_CUSTOM.x + 0.5);
	int r1 = int(INSTANCE_CUSTOM.y + 0.5);
	float t = INSTANCE_CUSTOM.w;
	mat4 m = bone(r0, a) * (1.0 - t) + bone(r1, a) * t;
	if (UV2.y < 0.995) m = m * UV2.y + (bone(r0, b) * (1.0 - t) + bone(r1, b) * t) * (1.0 - UV2.y);
	// the arms and the body dance, the legs run: they come from the walk, hung under the hips of the dance
	mat4 place = MODEL_MATRIX;
	float run = place[0].y;
	place[0].y = 0.0;
	float stretch = 0.0;
	vec3 off = vec3(0.0);
	if (run > 0.5 && ((legs >> a) & 1) == 1) {
		float reach = run > 5000.0 ? 1.0 / 0.72 : 1.0;      // running: every step reaches further, so the feet do not slide
		float at_ = mod(run, 10000.0) - 1.0;
		int rl = int(at_);
		int rn = rl + 1 >= walk.x + walk.y ? walk.x : rl + 1;
		float rt = at_ - float(rl);
		stretch = reach - 1.0;
		vec4 top = vec4(0.0, hip, 0.0, 1.0);
		mat4 leg = bone(rl, a) * (1.0 - rt) + bone(rn, a) * rt;
		off = ((bone(r0, 1) * (1.0 - t) + bone(r1, 1) * t) * top - (bone(rl, 1) * (1.0 - rt) + bone(rn, 1) * rt) * top).xyz;
		if (UV2.y < 0.995 && ((legs >> b) & 1) == 1) leg = leg * UV2.y + (bone(rl, b) * (1.0 - rt) + bone(rn, b) * rt) * (1.0 - UV2.y);
		if (UV2.y < 0.995 && ((legs >> b) & 1) == 0) leg = leg * UV2.y + (bone(r0, b) * (1.0 - t) + bone(r1, b) * t) * (1.0 - UV2.y);
		m = leg;
	}
	vec3 p = (m * vec4(VERTEX, 1.0)).xyz;
	p += off * clamp(p.y / hip, 0.0, 1.0);      // the top of a leg goes with the hips, the foot stands
	p.z += stretch * p.z * clamp(1.0 - p.y / hip, 0.0, 1.0);
	vec3 n = mat3(m) * NORMAL;

	float mark = INSTANCE_CUSTOM.z;
#ifdef GHOST
	float fallen = step(7.5, mark);      // it falls over him: let it through a little sooner
	mark -= 8.0 * fallen;
#endif
	v_state = floor(mark * 0.5 + 0.001);
	v_hit = clamp(mark - v_state * 2.0, 0.0, 1.0);
	p.y *= 1.0 - v_hit * 0.13;
	p.xz *= 1.0 + v_hit * 0.13;
	// once the music kicks in the whole hall leans left and right as one. The feet stay in their lane
	float swing = crowd_lean * dance * (1.0 - hero) * (tall < 1.7 ? 0.16 : 0.10);
	p.x += p.y * swing;
	p.y *= 1.0 - 0.07 * dance * (1.0 - hero) * abs(cos(beat * PI));
	v_high = p.y / tall;
	vec3 w = (place * vec4(p, 1.0)).xyz;
	v_wave = bell_wave(w);
	w.y += v_wave * 0.35 * (1.0 - hero);
	v_w = w;
	v_n = normalize(mat3(place) * n);
	v_move = moving_light(w, v_n);
	v_tint = COLOR;
#ifdef GHOST
	vec3 where = MODEL_MATRIX[3].xyz;
	float room = 0.75 + 0.45 * tall * MODEL_MATRIX[1].y;
	v_veil = smoothstep(-0.3 - 1.5 * fallen, 0.3 - 1.0 * fallen, where.z) * smoothstep(room, room * 0.72, abs(where.x - hero_x));
#endif
	POSITION = PROJECTION_MATRIX * VIEW_MATRIX * vec4(bent(w), 1.0);
}

#ifdef DEPTH_ONLY
void fragment() { ALBEDO = vec3(0.0); ALPHA = 0.0; }
#else
void fragment() {
	vec4 paint = texture(skin, UV);
	float own = 1.0 - paint.a;
	vec3 c = paint.rgb;
	c = mix(c, v_tint.rgb * (0.14 + 2.1 * dot(c, vec3(0.5, 0.4, 0.1))), v_tint.a * (1.0 - own * 0.8 * (1.0 - dye)));
	c = mix(c, c * c * 1.7, deep);
	c *= mix(vec3(0.92, 0.84, 0.90), vec3(1.0), max(max(own, hero), smoothstep(0.1, 0.4, calm)));      // coal, not clay
	vec3 n = normalize(v_n);
	vec3 to = bent(v_w) - CAMERA_POSITION_WORLD;
	float dist = length(to);
	vec3 dir = to / dist;
	vec3 haze = haze_color(dir);
	float rim = pow(1.0 - max(0.0, dot(n, -dir)), 2.4);
	float sky = 0.55 + 0.45 * n.y;
	vec3 l = hall_night.rgb * (0.95 + 1.1 * sky) * mix(1.25, 0.7, lit) + hall_light.rgb * (0.45 + 0.75 * sky) * (0.18 + 0.95 * lit);
	l += v_move * 1.1 + hall_light.rgb * v_wave * mix(0.22, 0.7, hero);
	l = honest(l, max(calm, 0.55 * (1.0 - hero)));
	vec3 o = c * l * bright * (1.0 + 0.9 * dance * (1.0 - hero) * smoothstep(0.35, 1.0, v_high));      // raised hands catch the light
	o += rim * hall_light.rgb * v_wave * 1.3 * (1.0 - hero);
	o += rim * (haze * 0.55 + hall_light.rgb * 0.16 * lit + hall_night.rgb * 0.9 * (1.0 - hero)) * (0.35 + 0.65 * sky);
	o *= 1.0 / (1.0 + 0.22 * hero * max(o.r, o.g));
	o *= 1.0 / (1.0 + 0.42 * (1.0 - hero) * smoothstep(0.2, 0.6, calm) * max(o.r, o.g));      // big ones keep their paint under strong light
	o += pow(1.0 - max(0.0, dot(n, -dir)), 3.0) * vec3(0.42, 0.46, 1.0) * edge;
	o += pow(1.0 - max(0.0, dot(n, -dir)), 2.0) * smoothstep(-0.2, 0.9, n.y) * hall_light.rgb * vec3(1.0, 0.72, 0.6) * (0.16 + 0.34 * lit) * (1.0 - hero);      // firelight along the top edges, as on the sheets
	float edge_on = pow(1.0 - max(0.0, dot(n, -dir)), 1.3);
	vec3 hot = mix(c * vec3(1.9, 1.75, 1.35) + vec3(0.20, 0.11, 0.0), mix(vec3(1.0, 0.34, 0.05), v_tint.rgb * 0.7, dye), clamp(edge_on * 0.95 - 0.22, 0.0, 0.70) * (1.0 - hero)) * (1.0 + 0.35 * beat_pulse() * dance);
	o = mix(o, hot, own);
	if (v_state > 0.5) {      // burning, rotting or dazed: a colored edge and only a breath of it on the body
		vec3 st = v_state < 1.5 ? vec3(1.0, 0.42, 0.08) : (v_state < 2.5 ? vec3(0.4, 0.95, 0.25) : vec3(0.45, 0.7, 1.0));
		o = mix(o, st, 0.12) + st * pow(1.0 - max(0.0, dot(n, -dir)), 1.8) * (0.55 + 0.25 * sin(clock * 14.0 + v_w.y * 6.0));
	}
	// a hit lights the edges, the body keeps its own paint
	o += v_hit * (1.0 - hero) * mix(1.0, 0.4, smoothstep(0.2, 0.6, calm)) * (o * 0.35 + pow(1.0 - max(0.0, dot(n, -dir)), 1.6) * vec3(1.0, 0.72, 0.42) * 0.9);
	o = mix(o, mix(vec3(1.0, 0.80, 0.50), vec3(1.0, 0.25, 0.12), hero), v_hit * v_hit * mix(0.50, 0.40, hero));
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
		float crack = smoothstep(0.03 + 0.17 * worn, 0.01, line) * smoothstep(0.0, 0.3, worn);
		o = mix(o, vec3(1.0, 0.50, 0.10) * (1.1 + 0.4 * beat_pulse()), crack);
	}
	// pale coats keep their paint in bright halls instead of turning white
	float top = max(o.r, max(o.g, o.b));
	if (hero < 0.5 && top > 0.62) o *= mix((0.62 + (top - 0.62) / (1.0 + 2.2 * (top - 0.62))) / top, 1.0, own);
	float f = haze_amount(dist) * thin;
	// they come out of the dark: far away only eyes and flames, then a shape, then a face
	float deep_in = smoothstep(21.0, 46.0, dist) * (1.0 - hero) * mix(0.94, 0.68, lit * (1.0 - 0.5 * dance) );      // in a lit hall you see who is coming
	float line_ = pow(1.0 - max(0.0, dot(n, -dir)), 2.2) * smoothstep(-0.3, 0.8, n.y);
	o *= 1.0 - 0.88 * deep_in * (1.0 - own);
	o += own * o * 1.4 * deep_in;
	o += line_ * mix(hall_night.rgb * 2.2 + hall_light.rgb * 0.25, hall_light.rgb * 0.5, lit) * smoothstep(12.0, 26.0, dist) * (1.0 - hero);      // a thin edge of light, so nobody is a black hole
	ALBEDO = mix(o, haze * (1.0 - 0.75 * deep_in * (1.0 - own)), f * (1.0 - own * 0.8));
#ifdef GHOST
	ALPHA = mix(1.0, 0.13 + 0.50 * pow(1.0 - max(0.0, dot(n, -dir)), 1.5), v_veil);      // a clear outline with a light fill
#endif
}
#endif
