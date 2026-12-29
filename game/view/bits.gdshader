shader_type spatial;
render_mode unshaded, cull_back, shadows_disabled;
// Broken pieces. Each one is written once and then flies, lands and slides back with the floor by itself.
// The model matrix holds: [0] start time, size, color number  [1] push x, y, z  [2] spin, walk at start, resting height  [3] start place
#include "common.gdshaderinc"
uniform float stay = 24.0;          // seconds a piece lies there
varying flat vec3 col;
varying float far;
varying vec3 w_;
varying vec3 light_;
varying float hot_;
varying float up_;
void vertex() {
	vec3 a = MODEL_MATRIX[0].xyz;
	vec3 v = MODEL_MATRIX[1].xyz;
	float age = clock - a.x;
	float size = a.y;
	float land = (v.y + sqrt(v.y * v.y + 2.0 * 15.0 * max(0.05, MODEL_MATRIX[3].y))) / 15.0;
	float air = min(age, land);
	vec3 at = MODEL_MATRIX[3].xyz + v * air - vec3(0.0, 7.5 * air * air, 0.0);
	float rest = MODEL_MATRIX[2].z;       // what lies on top of a heap lies higher
	at.y = max(at.y, 0.05 + rest);
	at.z += scroll - MODEL_MATRIX[2].y;
	float pick = fract(a.x * 37.7 + v.x * 5.3 + MODEL_MATRIX[3].x * 3.71);
	int k = int(a.z + 0.5);
	// a chunk, a slab or a length of arm or leg. Petals, shards of ice, coins and rags where that is what they were made of
	vec3 form = pick < 0.35 ? vec3(0.68, 1.15, 0.66) : (pick < 0.70 ? vec3(1.15, 0.55, 0.95) : vec3(0.90));
	float tip = pick < 0.35 ? 0.75 : 0.9;
	bool own_ = pick > 0.30;
	if (k == 9 && own_) { form = vec3(0.95, 1.7, 0.16); tip = 0.10; }
	if (k == 10 && own_) { form = vec3(0.50, 1.9, 0.50); tip = 0.05; }
	if (k == 13 || (k == 3 && own_)) { form = vec3(1.0, 1.0, 0.24); tip = 1.0; }
	if (k == 12 && own_) { form = vec3(1.5, 1.1, 0.13); tip = 0.6; }
	form *= vec3(1.12);
	float r = MODEL_MATRIX[2].x * air, yaw = pick * 43.0;
	bool lies = age > land;
	if (lies) r = 1.5708;                        // it comes to rest on its side
	vec3 p = VERTEX;
	p.xz *= mix(1.0, tip, p.y + 0.5);
	size *= mix(1.0, 0.78, smoothstep(-5.0, 0.5, at.z) * (1.0 - smoothstep(0.0, 0.05, rest)));      // only crumbs close to him
	p *= form * size;
	vec3 n = normalize(NORMAL / form);
	float c1 = cos(r), s1 = sin(r), c2 = cos(yaw), s2 = sin(yaw);
	p = vec3(p.x * c1 - p.y * s1, p.x * s1 + p.y * c1, p.z);
	n = vec3(n.x * c1 - n.y * s1, n.x * s1 + n.y * c1, n.z);
	p = vec3(p.x * c2 + p.z * s2, p.y, p.z * c2 - p.x * s2);
	n = vec3(n.x * c2 + n.z * s2, n.y, n.z * c2 - n.x * s2);
	if (lies) p.y = p.y * 0.62 + size * 0.10;           // sunk a little into the dust, not floating on it
	float gone = smoothstep(stay, stay + 1.0, age + (int(a.z + 0.5) == 13 ? max(0.0, stay - 3.0 - 1.5 * pick) : 0.0));      // coins sink away soon, so the marks on the floor stay clear
	p *= (1.0 - gone) * step(0.0, age);
	if (age > stay + 1.0) p *= 0.0;
	vec3 pal[14] = vec3[](vec3(0.50, 0.30, 0.22), vec3(1.0, 0.32, 0.04), vec3(0.62, 0.5, 0.32), vec3(0.9, 0.55, 0.08), vec3(0.3, 0.33, 0.4), vec3(0.40, 0.22, 0.13), vec3(0.55, 0.75, 0.95), vec3(0.45, 0.9, 0.3), vec3(0.78, 0.36, 0.14),
		vec3(0.52, 0.10, 0.38), vec3(0.34, 0.52, 0.78), vec3(0.08, 0.34, 0.36), vec3(0.20, 0.13, 0.24), vec3(1.0, 0.66, 0.10));
	col = pal[clamp(k, 0, 13)];
	col *= (k == 1 || k == 13 ? 1.0 : 0.72) * (0.70 + 0.6 * fract(pick * 7.3));      // no two pieces quite the same
	if (k == 1) col *= max(0.25, 1.6 - age * 0.9);
	far = -at.z;
	w_ = at + p;
	light_ = moving_light(at, vec3(0.0, 1.0, 0.0)) * (0.45 + 0.65 * n.y) + mix(hall_night.rgb, hall_light.rgb * 0.8, lit) * (0.42 + 0.75 * n.y);
	vec3 gq = (at - vec3(lamp_a.x, 0.0, lamp_a.z - 1.1)) * vec3(0.46, 0.42, 0.34);
	light_ += vec3(1.0, 0.62, 0.24) * exp(-dot(gq, gq)) * gun_light * (0.7 + 0.8 * n.y);      // the gun lights the rubble too
	light_ *= rest < 0.01 ? 1.0 : 0.68 + 0.6 * smoothstep(0.0, 0.8, rest);
	light_ = max(light_, vec3(0.03)) * mix(0.30, 1.0, smoothstep(-0.02, size * 0.45, p.y));      // dark where it meets the floor
	hot_ = k == 1 ? 1.0 : (k == 13 ? 0.6 : 0.0);
	up_ = n.y;
	POSITION = PROJECTION_MATRIX * VIEW_MATRIX * vec4(bent(w_), 1.0);
}
void fragment() {
	vec3 to = bent(w_) - CAMERA_POSITION_WORLD;
	float d = length(to);
	ALBEDO = mix(one_hue(col * mix(light_ * 3.3 * mix(1.0, 0.55, smoothstep(-6.0, 1.0, w_.z)), vec3(0.75 + 0.6 * max(0.0, up_)), hot_), 0.32 * (1.0 - hot_), d), haze_color(to / d), haze_amount(d));
}