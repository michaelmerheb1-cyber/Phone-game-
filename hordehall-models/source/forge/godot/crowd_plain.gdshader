shader_type spatial;
render_mode unshaded, cull_back, shadows_disabled;
// Moves a whole crowd in one draw. Poses were baked by tools/sculpt, one row of the picture per frame, three texels per bone.
// UV2: x = bone + 64 * second bone, y = share of the first.  INSTANCE_CUSTOM: x = frame, y = next frame, z = hit flash + 2 * status, w = blend
#include "common.gdshaderinc"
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
	v_move = moving_light(w, v_n);
	v_tint = COLOR;
	POSITION = PROJECTION_MATRIX * VIEW_MATRIX * vec4(bent(w), 1.0);
}

void fragment() {
	vec4 paint = texture(skin, UV);
	vec3 n = normalize(v_n);
	ALBEDO = mix(paint.rgb * (0.90 + 0.12 * n.y), paint.rgb * 1.08, 1.0 - paint.a);
}
