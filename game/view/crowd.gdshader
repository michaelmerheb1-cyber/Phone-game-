shader_type spatial;
render_mode unshaded, cull_back, shadows_disabled;
// Moves a whole crowd in one draw. See tools/blender/blocks.py for what a model must store.
// INSTANCE_CUSTOM: x = its own number 0..1, y = hit flash, z = pose (0 walk, 1 charge, 2 hide, 3 wind up), w = burning or rotting
global uniform float beat;
global uniform float dance;
global uniform vec4 hall_light : source_color;
global uniform vec4 hall_fog : source_color;
uniform vec4 tint : source_color = vec4(1.0);
uniform float tint_mix = 0.0;
uniform float tall = 0.9;
uniform float stomp = 1.0;
uniform sampler2D skin : source_color, hint_default_white, filter_linear_mipmap;
uniform vec4 flame : source_color = vec4(1.0, 0.65, 0.15, 1.0);
varying float v_hit;
varying float v_burn;
varying float v_far;
uniform float painted = 0.0;           // the painting already has soft light in it, so add less
varying vec3 v_n;
varying float v_up;

vec3 turn_x(vec3 p, float a) { float s = sin(a), c = cos(a); return vec3(p.x, p.y * c - p.z * s, p.y * s + p.z * c); }
vec3 turn_z(vec3 p, float a) { float s = sin(a), c = cos(a); return vec3(p.x * c - p.y * s, p.x * s + p.y * c, p.z); }
vec3 turn_y(vec3 p, float a) { float s = sin(a), c = cos(a); return vec3(p.x * c + p.z * s, p.y, -p.x * s + p.z * c); }

void vertex() {
	float me = INSTANCE_CUSTOM.x;
	int part = int(UV2.x + 0.5);
	float pivot = UV2.y;
	vec3 at = MODEL_MATRIX[3].xyz;
	float side = me > 0.5 ? 1.0 : -1.0;
	float d = dance;
	int pose = int(INSTANCE_CUSTOM.z + 0.5);
	// apart at first, all on the beat once they dance
	float b = (beat + me * (1.0 - smoothstep(0.1, 0.45, d))) * stomp;
	float sw = sin(b * PI);
	float hop = pow(abs(sw), 0.7);
	vec3 p = VERTEX;
	vec3 n = NORMAL;
	float arm = sw * 0.7;
	float lean = 0.0;
	float spin = 0.0;
	float lift = hop * 0.09 * tall;
	float raise = 0.0;
	if (pose == 0 && d > 0.05) {
		float bars = beat / 8.0;
		float move = mod(floor(bars), 4.0);
		float in_move = smoothstep(0.0, 0.08, fract(bars)) * (1.0 - smoothstep(0.94, 1.0, fract(bars))) * d;
		if (move < 0.5) {            // bounce, one arm up at a time
			raise = in_move * (sw * (part == 1 ? 1.0 : -1.0) * 0.5 + 0.5) * 2.4;
			lift += in_move * hop * 0.16 * tall;
		} else if (move < 1.5) {     // sway side to side together
			lean = in_move * sin(beat * PI * 0.5) * 0.42;
			raise = in_move * 0.6;
		} else if (move < 2.5) {     // spin and jump on the fourth beat
			float q = fract(beat / 4.0);
			spin = in_move * smoothstep(0.72, 0.98, q) * TAU * side;
			lift += in_move * sin(clamp((q - 0.72) / 0.26, 0.0, 1.0) * PI) * 0.55 * tall;
			raise = in_move * smoothstep(0.6, 0.8, q) * 2.2;
		} else {                     // a wave that runs down the hall
			float w = max(0.0, sin(beat * PI * 0.5 + at.z * 0.35));
			raise = in_move * w * 2.8;
			lift += in_move * w * 0.35 * tall;
		}
	}
	if (pose == 1) { lean = 0.0; arm = sin(b * PI * 2.0) * 1.1; }
	if (pose == 3) { p.x += sin(beat * 60.0) * 0.04 * tall; }
	float a = 0.0;
	if (part == 1) a = arm ;
	else if (part == 2) a = -arm ;
	else if (part == 3) a = -sw * 0.8;
	else if (part == 4) a = sw * 0.8;
	else if (part == 5) a = sw * 0.06 * (1.0 + 3.0 * d);
	if (part >= 1 && part <= 5) {
		p.y -= pivot;
		p = turn_x(p, a);
		n = turn_x(n, a);
		p.y += pivot;
	}
	if ((part == 1 || part == 2) && raise > 0.0) {     // arms go up and out, so they show from above
		float hand = part == 1 ? -1.0 : 1.0;
		vec3 at_shoulder = vec3(hand * 0.2 * tall, pivot, 0.0);
		p = turn_z(p - at_shoulder, hand * raise) + at_shoulder;
		n = turn_z(n, hand * raise);
	}
	if (part == 6) {
		float up = (p.y - pivot) / (tall * 0.4);
		p.x += sin(beat * 7.0 + me * 40.0) * 0.12 * up * tall;
		p.y += up * (0.1 + 0.12 * d * hop) * tall;
	}
	if (part == 5 || part == 6) p.x += sin(beat * PI + me) * 0.02 * tall;
	p = turn_z(p, lean); n = turn_z(n, lean);
	p = turn_y(p, spin); n = turn_y(n, spin);
	if (pose == 1) { p = turn_x(p, 0.25); }
	if (pose == 2) { p.y *= 0.55; }
	p.y += lift;
	// squash when hit
	float hit = clamp(INSTANCE_CUSTOM.y, 0.0, 1.0);
	p.y *= 1.0 - hit * 0.14; p.xz *= 1.0 + hit * 0.12;
	VERTEX = p;
	v_n = n;
	v_hit = hit;
	v_burn = INSTANCE_CUSTOM.w;
	v_far = -at.z;
	v_up = p.y / tall;
}

void fragment() {
	vec4 paint = texture(skin, UV);          // alpha is how solid the paint is: 0 glows
	vec3 c = COLOR.rgb * paint.rgb;
	float glow = max(1.0 - COLOR.a, 1.0 - paint.a);
	c = mix(c, tint.rgb * (0.35 + 0.65 * dot(c, vec3(0.6))) * 1.3, tint_mix * (1.0 - glow));
	vec3 n = normalize(v_n);
	float key = max(0.0, dot(n, normalize(vec3(0.25, 0.75, 0.65))));
	float edge = max(0.0, dot(n, normalize(vec3(-0.7, 0.35, -0.55))));
	vec3 lit = c * mix(0.72 + key * 1.1, 0.72 + key * 0.5, painted) * mix(vec3(1.0), hall_light.rgb, 0.35) + hall_light.rgb * edge * mix(0.55, 0.3, painted) + hall_light.rgb * pow(1.0 - clamp(n.y * 0.6 + n.z * 0.7, 0.0, 1.0), 3.0) * mix(0.12, 0.1, painted);
	lit *= 0.7 + 0.45 * clamp(v_up, 0.0, 1.0);
	vec3 hot = mix(mix(flame.rgb, c, 0.35) * 1.5, mix(c, flame.rgb * max(c.r, c.g), 0.45) * 1.35, painted);
	lit = mix(lit, hot, glow);
	lit = mix(lit, vec3(1.0, 0.42, 0.08), clamp(v_burn, 0.0, 1.0) * 0.45);
	lit = mix(lit, vec3(0.4, 0.95, 0.25), clamp(v_burn - 1.0, 0.0, 1.0) * 0.45);
	lit = mix(lit, vec3(1.0, 0.95, 0.85), v_hit * 0.75);
	float f = smoothstep(22.0, 62.0, v_far) * (1.0 - glow * 0.55);
	ALBEDO = mix(lit, hall_fog.rgb, f);
}
