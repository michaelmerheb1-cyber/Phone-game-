shader_type spatial;
render_mode unshaded, cull_back, shadows_disabled;
// Moves a whole crowd in one draw. Poses were baked by tools/sculpt, one row of the picture per frame, three texels per bone.
// UV2: x = bone + 64 * second bone, y = share of the first.  INSTANCE_CUSTOM: x = frame, y = next frame, z = hit flash + 2 * status, w = blend
#include "common.gdshaderinc"
uniform sampler2D bones : filter_nearest, repeat_disable;
uniform sampler2D skin : source_color, filter_linear_mipmap, repeat_disable;
uniform float tall = 1.2;
uniform float bright = 1.0;
uniform float calm = 0.0;           // 1: keeps its own colors in the orange light
uniform float thin = 0.66;           // how much of the haze reaches it
varying vec3 v_w;
varying vec3 v_n;
varying vec3 v_move;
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
	w.y += v_wave * 0.35 * (1.0 - calm);
	v_w = w;
	v_n = normalize(mat3(MODEL_MATRIX) * n);
	v_move = moving_light(w, v_n);
	v_tint = COLOR;
	POSITION = PROJECTION_MATRIX * VIEW_MATRIX * vec4(bent(w), 1.0);
}

void fragment() {
	vec4 paint = texture(skin, UV);
	float own = 1.0 - paint.a;
	vec3 c = paint.rgb;
	c = mix(c, v_tint.rgb * (0.3 + 1.5 * dot(c, vec3(0.5, 0.4, 0.1))), v_tint.a * (1.0 - own * 0.8));
	vec3 n = normalize(v_n);
	vec3 to = bent(v_w) - CAMERA_POSITION_WORLD;
	float dist = length(to);
	vec3 dir = to / dist;
	vec3 haze = haze_color(dir);
	float rim = pow(1.0 - max(0.0, dot(n, -dir)), 2.4);
	float sky = 0.55 + 0.45 * n.y;
	vec3 l = hall_night.rgb * (0.95 + 1.1 * sky) * mix(1.25, 0.7, lit) + hall_light.rgb * (0.45 + 0.75 * sky) * (0.18 + 0.95 * lit);
	l += v_move * 1.1 + hall_light.rgb * v_wave * 0.9;
	l = mix(l, vec3(dot(l, vec3(0.42, 0.42, 0.16))) * vec3(1.02, 0.98, 1.06), calm);
	vec3 o = c * l * bright;
	o += rim * (haze * 0.85 + hall_light.rgb * 0.16 * lit) * (0.35 + 0.65 * sky);
	vec3 hot = c * vec3(1.55, 1.3, 1.05) * (1.0 + 0.35 * beat_pulse() * dance);
	o = mix(o, hot, own);
	if (v_state > 0.5) o = mix(o, v_state < 1.5 ? vec3(1.0, 0.42, 0.08) : (v_state < 2.5 ? vec3(0.4, 0.95, 0.25) : vec3(0.45, 0.7, 1.0)), 0.38);
	o = mix(o, vec3(1.0, 0.93, 0.8), v_hit * 0.5);
	float f = haze_amount(dist) * thin;
	ALBEDO = mix(o, haze, f * (1.0 - own * 0.7));
}
