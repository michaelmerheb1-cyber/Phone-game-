// Shared by everything in the hall: how the world bends, how it is lit and how it fades into the haze.
global uniform float beat;
global uniform float crowd_lean;           // how far the crowd leans right now, -1..1, with the move it is doing
global uniform float gun_light;      // 0..1.2: the warm light the gun throws while it fires
global uniform float dance;          // how hard the crowd dances, 0..1
global uniform float clock;
global uniform float scroll;
global uniform float lit;            // how much of the hall your kills have relit, 0..1
global uniform float party;          // 1 while the hall is ablaze
global uniform vec4 wave;            // the bell: x how far the ring of light has run, y how strong, z middle
global uniform vec4 bend;            // x: curve, y: hill, z: aim of the glow at the far end, w: tilt
global uniform vec4 hero_at;         // xyz place, w lantern strength
global uniform vec4 lamp_a;          // moving lights: place and strength
global uniform vec4 lamp_b;
global uniform vec4 lamp_c;
global uniform vec4 hall_light : source_color;
global uniform vec4 hall_night : source_color;
global uniform vec4 hall_far : source_color;      // the second color, at the far end

vec3 bent(vec3 p) {
	float d = max(0.0, 4.0 - p.z);
	float q = d * d;
	p.x += bend.x * q;
	p.y += bend.y * q;
	return p;
}

// The bell runs down the hall as a band of light that lifts whatever it passes.
float bell_wave(vec3 w) { float d = length(vec2(w.x - wave.z, w.z)) - wave.x; return wave.y * exp(-d * d * (d > 0.0 ? 1.6 : 0.16)); }

float beat_pulse() { float f = fract(beat); return exp(-f * 4.5); }

// The air far away. The same colors as the backdrop, so far things melt into it.
vec3 haze_color(vec3 dir) {
	vec3 low = mix(mix(hall_night.rgb, hall_far.rgb * 0.35, 0.5) * 0.80, hall_far.rgb * 0.26, lit);
	vec3 high = mix(hall_night.rgb * 0.20, hall_far.rgb * 0.07 + hall_night.rgb * 0.15, lit);
	float up = dir.y + 0.03;
	vec3 c = mix(high, low, exp(-abs(up) * (up > 0.0 ? 3.6 : 5.5)));
	vec2 g = vec2(dir.x - bend.z, dir.y - 0.02);
	float glow = exp(-(g.x * g.x * 11.0 + g.y * g.y * 26.0));
	return c + mix(hall_night.rgb * 0.5 + hall_far.rgb * 0.25, hall_far.rgb * 0.95, lit) * glow * (0.30 + 0.16 * lit + 0.22 * party * beat_pulse());
}

float haze_amount(float dist) { float d = max(0.0, dist - 13.0); return 1.0 - exp(-d * 0.026 - d * d * 0.00022); }

// Colored light that still lets every material show its own color: part of it counts as plain warm light.
vec3 honest(vec3 l, float how) { return mix(l, dot(l, vec3(0.40, 0.45, 0.15)) * vec3(1.08, 1.0, 0.92), how); }

// One strong color at a time: light parts take the color of the lamps, dark parts the color of the night. how = how much of its own color a thing gives up.
vec3 one_hue(vec3 c, float how, float dist) {
	const vec3 see = vec3(0.35, 0.50, 0.15);
	float l = dot(c, see);
	vec3 bright = mix(hall_night.rgb, hall_light.rgb, 0.35 + 0.65 * lit) + 0.04;
	vec3 dark = mix(hall_night.rgb, hall_light.rgb * vec3(1.0, 0.45, 0.5), 0.55 * lit) + 0.02;
	float away = smoothstep(13.0, 34.0, dist);
	bright = mix(bright, hall_far.rgb + 0.05, away);
	dark = mix(dark, hall_far.rgb * 0.8 + 0.02, away * 0.8);
	bright /= dot(bright, see); dark /= dot(dark, see);
	how = mix(how, 0.85, away);
	return mix(c, l * max(vec3(0.0), mix(vec3(1.0), mix(dark, bright, smoothstep(0.02, 0.26, l)), 1.30)), how);
}

vec3 one_lamp(vec4 l, vec3 w, vec3 n) {
	vec3 d = l.xyz - w;
	float q = dot(d, d);
	return hall_light.rgb * l.w * (0.35 + 0.65 * max(0.0, dot(n, d) / sqrt(q + 0.01))) / (1.0 + q * 0.30);
}

vec3 moving_light(vec3 w, vec3 n) {
	vec3 h = hero_at.xyz + vec3(0.0, 2.0, 0.6) - w;
	float q = dot(h, h);
	vec3 c = mix(hall_light.rgb, vec3(1.0, 0.8, 0.55), 0.4) * hero_at.w * (0.4 + 0.6 * max(0.0, dot(n, h) / sqrt(q + 0.01))) / (1.0 + q * 0.085);
	return c + one_lamp(lamp_a, w, n) + one_lamp(lamp_b, w, n) + one_lamp(lamp_c, w, n);
}
