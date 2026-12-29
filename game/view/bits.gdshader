shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled;
// Broken pieces. Each one is written once and then flies, lands and slides back with the floor by itself.
// The model matrix holds: [0] start time, size, color number  [1] push x, y, z  [2] spin, walk at start, 0  [3] start place
#include "common.gdshaderinc"
uniform float stay = 15.0;          // seconds a piece lies there
varying flat vec3 col;
varying float far;
varying float shade;
varying vec3 w_;
varying vec3 light_;
varying float hot_;
void vertex() {
	vec3 a = MODEL_MATRIX[0].xyz;
	vec3 v = MODEL_MATRIX[1].xyz;
	float age = clock - a.x;
	float size = a.y;
	float land = (v.y + sqrt(v.y * v.y + 2.0 * 15.0 * max(0.05, MODEL_MATRIX[3].y))) / 15.0;
	float air = min(age, land);
	vec3 at = MODEL_MATRIX[3].xyz + v * air - vec3(0.0, 7.5 * air * air, 0.0);
	at.y = max(at.y, 0.05);
	at.z += scroll - MODEL_MATRIX[2].y;
	float r = MODEL_MATRIX[2].x * air;
	vec3 p = VERTEX * size;
	p = vec3(p.x * cos(r) - p.y * sin(r), p.x * sin(r) + p.y * cos(r), p.z);
	p = vec3(p.x, p.y * cos(r * 0.7) - p.z * sin(r * 0.7), p.y * sin(r * 0.7) + p.z * cos(r * 0.7));
	if (age > land) p.y = abs(p.y) * 0.62;      // lumps, not leaves
	float gone = smoothstep(stay, stay + 1.0, age);
	p *= (1.0 - gone) * step(0.0, age);
	if (age > stay + 1.0) p *= 0.0;
	int k = int(a.z + 0.5);
	vec3 pal[9] = vec3[](vec3(0.30, 0.17, 0.13), vec3(1.0, 0.32, 0.04), vec3(0.62, 0.5, 0.32), vec3(0.9, 0.55, 0.08), vec3(0.3, 0.33, 0.4), vec3(0.2, 0.09, 0.04), vec3(0.55, 0.75, 0.95), vec3(0.45, 0.9, 0.3), vec3(0.78, 0.36, 0.14));
	col = pal[clamp(k, 0, 8)];
	col *= 0.75 + 0.5 * fract(a.x * 37.7 + v.x * 5.3);      // no two pieces quite the same
	if (k == 1) col *= max(0.25, 1.6 - age * 0.9);
	shade = 0.7 + 0.5 * NORMAL.y;
	far = -at.z;
	w_ = at + p;
	vec3 nn = normalize(NORMAL);
	light_ = moving_light(at, vec3(0.0, 1.0, 0.0)) * (0.5 + 0.5 * nn.y) + mix(hall_night.rgb, hall_light.rgb * 0.8, lit) * (0.55 + 0.6 * nn.y);
	hot_ = k == 1 ? 1.0 : 0.0;
	POSITION = PROJECTION_MATRIX * VIEW_MATRIX * vec4(bent(w_), 1.0);
}
void fragment() {
	vec3 to = bent(w_) - CAMERA_POSITION_WORLD;
	float d = length(to);
	ALBEDO = mix(col * mix(light_ * 2.2, vec3(1.2), hot_), haze_color(to / d), haze_amount(d));
}