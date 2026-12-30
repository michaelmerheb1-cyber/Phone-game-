shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, depth_test_disabled, blend_mix;
// Every number on screen in one draw. Letters come from textures/digits.png (4 x 4).
// INSTANCE_CUSTOM: x = letters 1 and 2, y = letters 3 and 4, z = letter 5 + 16 * how many, w = color
// Fixed numbers read their place from the model. Flying ones also keep their start time in it.
#include "common.gdshaderinc"
uniform sampler2D digits : source_color, filter_linear_mipmap;
uniform bool flying = false;
uniform vec3 banner = vec3(-99.0, 0.0, 0.0); // depth, half width, height
varying flat vec4 code;
varying float fade;

void vertex() {
	code = INSTANCE_CUSTOM;
	float many = floor(code.z / 16.0 + 0.001);
	vec3 at = MODEL_MATRIX[3].xyz;
	float size = MODEL_MATRIX[0].x;
	fade = 1.0;
	if (flying) {
		float age = clock - MODEL_MATRIX[1].x;
		float life = 0.75;
		float q = age / life;
		at.x += MODEL_MATRIX[1].y * age;
		at.y += 2.6 * age - 1.6 * age * age;
		size = MODEL_MATRIX[1].z * (1.0 + 0.7 * smoothstep(0.12, 0.0, age));
		fade = 1.0 - smoothstep(0.55, 1.0, q);
		if (q > 1.0 || q < 0.0) size = 0.0;
	}
	vec3 world = bent(at);
	vec4 v = VIEW_MATRIX * vec4(world, 1.0);
	// far numbers stay a little bigger than they should, so they can be read
	float keep = 0.55 + 0.45 * clamp(-v.z / 13.0, 0.6, 2.1);
	vec2 extent = vec2(many * 0.54, 1.0) * size * keep;
	// A hit can rise onto an approaching offer after it was spawned.
	// Project its bounds onto the cloth and fade the entire number.
	if (flying && banner.z > 0.0 && banner.x > -56.0) {
		float ratio = (CAMERA_POSITION_WORLD.z - banner.x) / max(0.5, CAMERA_POSITION_WORLD.z - world.z);
		vec2 center = mix(CAMERA_POSITION_WORLD.xy, world.xy, ratio) - bent(vec3(0.0, 0.12 + banner.z*0.5, banner.x)).xy;
		vec2 gap = abs(center) - vec2(banner.y, banner.z*0.5) - extent*0.5*ratio;
		fade *= smoothstep(0.08, 0.5, max(gap.x, gap.y));
	}
	v.xy += VERTEX.xy * extent;
	UV = vec2(UV.x * many, UV.y);
	POSITION = PROJECTION_MATRIX * v;
}

void fragment() {
	float slot = floor(UV.x);
	float g = 0.0;
	if (slot < 0.5) g = mod(code.x + 0.5, 16.0);
	else if (slot < 1.5) g = (code.x + 0.5) / 16.0;
	else if (slot < 2.5) g = mod(code.y + 0.5, 16.0);
	else if (slot < 3.5) g = (code.y + 0.5) / 16.0;
	else g = mod(code.z + 0.5, 16.0);
	g = floor(g);
	vec2 cell = vec2(mod(g, 4.0), floor(g / 4.0));
	vec2 q = vec2(0.23 + 0.54 * fract(UV.x), UV.y);
	vec4 t = textureLod(digits, (cell + q) / 4.0, 0.5);
	vec3 ink[10] = vec3[](vec3(1.0, 0.93, 0.8), vec3(1.0, 0.8, 0.2), vec3(0.45, 0.85, 1.0), vec3(1.0, 0.5, 0.12), vec3(0.5, 0.95, 0.3), vec3(0.8, 0.6, 1.0), vec3(1.0, 0.85, 0.35), vec3(1.0, 0.62, 0.25), vec3(1.0, 0.35, 0.35), vec3(1.0, 0.7, 0.4));
	int k = clamp(int(code.w + 0.5), 0, 9);
	ALBEDO = mix(vec3(0.05, 0.01, 0.01), mix(vec3(1.0, 0.97, 0.90), ink[k], k == 3 ? 0.95 : 0.35), t.r);
	ALPHA = t.a * fade;
}
