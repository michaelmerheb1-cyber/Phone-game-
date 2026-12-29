shader_type spatial;
render_mode unshaded, cull_back, shadows_disabled;
// The hall itself. Lamp light, open air and moonlight were worked out per corner by tools/sculpt/hall.py (COLOR).
// CUSTOM0.x = kind: 0 stone, 1 keeps its color, 3 swings, 4 flame, 5 glass.   INSTANCE_CUSTOM.x = are this piece's lamps burning
#include "common.gdshaderinc"
uniform sampler2D skin : source_color, filter_linear_mipmap, repeat_disable;
uniform float worn = 0.0;           // 1: worn by a keeper, lit like them
uniform float grime = 0.0;          // what earlier fights left on the floor, more the further in
uniform float gloss = 0.0;          // how shiny the floor is
uniform float wet = 0.0;            // 1: a skin of moving water lies on it
uniform float thin = 1.0;           // how much of the haze reaches it
uniform vec3 ground_tone = vec3(1.0);
uniform vec4 fire : source_color = vec4(1.0, 0.6, 0.2, 0.0);     // a = how much every flame here takes this color
uniform vec4 stone : source_color = vec4(1.0);
uniform float crooked = 0.0;        // how far the walls lean and sag. The same sum stands in hall_view.gd, _crook()
varying vec4 v_light;
varying vec3 v_w;
varying vec3 v_n;
varying float v_kind;
varying float v_on;
varying vec3 v_move;
varying float v_wave;

// Old walls: they lean in, tip forward and back and sag, a little differently every few meters. The floor stays flat.
vec3 lean(vec3 w) {
	float z = w.z - scroll, side = smoothstep(-4.0, 4.0, w.x), y = max(0.0, w.y) * crooked;
	float l = sin(z * 0.53) + 0.7 * sin(z * 1.13 + 1.0), r = sin(z * 0.47 + 2.6) + 0.7 * sin(z * 1.21 + 4.0);
	float tl = sin(z * 0.71 + 0.8), tr = sin(z * 0.63 + 3.9);
	return w + vec3(-w.x * y * (0.018 + 0.014 * mix(l, r, side)), y * 0.035 * mix(tr, tl, side), y * 0.11 * mix(tl, tr, side));
}

void vertex() {
	v_kind = CUSTOM0.x;
	v_on = INSTANCE_CUSTOM.y < 0.5 ? INSTANCE_CUSTOM.x : smoothstep(0.0, 1.0, INSTANCE_CUSTOM.x + 1.4 + (MODEL_MATRIX * vec4(VERTEX, 1.0)).z / 8.0);
	vec3 p = VERTEX;
	if (v_kind > 2.5 && v_kind < 3.5) {          // bells and chains sway from high up
		float a = sin(clock * 0.9 + MODEL_MATRIX[3].z) * 0.045 + dance * 0.05 * sin(beat * PI);
		p.x += (14.0 - p.y) * a;
	}
	if (v_kind > 3.5 && v_kind < 4.5) {
		float up = 1.0 - fract(UV.y * 8.0);
		p.x += sin(clock * 9.0 + p.z * 13.0 + MODEL_MATRIX[3].z) * 0.03 * step(UV.y, 0.2);
		p.y = mix(p.y, p.y + 0.10 * beat_pulse(), step(UV.y, 0.2));
	}
	vec3 w = (MODEL_MATRIX * vec4(p, 1.0)).xyz;
	if (crooked > 0.0) w = lean(w);
	v_w = w;
	v_n = worn > 0.5 ? normalize(mat3(MODEL_MATRIX) * NORMAL) : NORMAL * vec3(sign(MODEL_MATRIX[0].x), 1.0, 1.0);
	v_light = COLOR;
	v_move = moving_light(w, v_n);
	v_wave = bell_wave(w);
	POSITION = PROJECTION_MATRIX * VIEW_MATRIX * vec4(bent(w), 1.0);
}

// how deep inside one tongue of flame this point lies: 0 at its edge, 1 at its heart
float tongue(vec2 q, float x, float h, float w, float seed) {
	float y = q.y / (h * (0.90 + 0.10 * sin(clock * 11.0 + seed * 3.0)));
	if (y > 1.0) return 0.0;
	float bent_ = x * (1.0 - 0.35 * y) + 0.16 * y * y * sin(clock * 7.0 + y * 4.0 + seed) * h;
	float wide = w * pow(1.0 - y, 0.75) * (0.62 + 1.25 * smoothstep(0.0, 0.30, y) * (1.0 - 0.45 * y));
	return clamp((1.0 - abs(q.x - bent_) / max(0.001, wide)) * (1.0 - 0.75 * y), 0.0, 1.0);
}

// one flat broken piece to a cell: x how much of it covers this spot, y how high its edge catches the light
vec2 crumbs(vec2 p, float much) {
	vec2 i = floor(p), q = fract(p) - 0.5;
	vec3 h = fract(sin(vec3(dot(i, vec2(127.1, 311.7)), dot(i, vec2(269.5, 183.3)), dot(i, vec2(419.2, 371.9)))) * 43758.5453);
	if (h.z > much) return vec2(0.0);
	float a = h.x * 6.283;
	q = mat2(vec2(cos(a), sin(a)), vec2(-sin(a), cos(a))) * (q - (h.xy - 0.5) * 0.3);
	float d = max(abs(q.x) * (1.2 + h.y), abs(q.y) * (1.7 - 0.5 * h.x)) + 0.35 * length(q);
	d = max(d, 0.9 * (q.x * (h.x - 0.3) + q.y) + 0.12) * mix(0.95, 2.6, fract(h.z * 91.7));      // every one another shape and size
	return vec2(smoothstep(0.40, 0.34, d), smoothstep(0.24, 0.36, d) * step(q.y, 0.0));
}

void fragment() {
	vec4 paint = texture(skin, UV);
	vec3 to = bent(v_w) - CAMERA_POSITION_WORLD;
	float dist = length(to);
	vec3 haze = haze_color(to / dist);
	float f = haze_amount(dist) * thin;
	if (worn > 0.5) {
		if (v_kind > 3.5 && 1.0 - paint.a < 0.35) discard;
		vec3 n = normalize(v_n);
		vec3 l2 = mix(hall_night.rgb * 1.6, vec3(0.62, 0.52, 0.50), lit) * (0.75 + 0.6 * n.y) + v_move * vec3(1.0, 0.95, 0.95);
		float own2 = max(1.0 - paint.a, v_light.a * 0.9);
		ALBEDO = mix(paint.rgb * l2 * 1.25 + pow(1.0 - abs(dot(n, to / dist)), 3.0) * haze * 0.6, paint.rgb * vec3(1.35, 1.15, 0.95), own2);
	} else if (v_kind > 5.5) {
		vec3 n = normalize(v_n);
		float bevel = 0.46 + 0.58 * max(0.0, dot(n, vec3(-0.55,0.7,0.45)));
		float rim = 1.0 - abs(dot(n, to/dist));
		float shine = pow(max(0.0, dot(n, normalize(vec3(0.2,0.55,0.8)-to/dist))), 16.0);
		vec3 relief = v_light.rgb * (0.18 + 0.85 * paint.rgb) * (bevel * (0.22 + v_on * 0.6) + 0.2 * rim * rim);
		relief += (0.05 * rim + 0.35 * shine) * v_on * v_light.rgb;
		relief += v_light.rgb * (v_move * 0.25 + hall_light.rgb * 0.08 * v_on);
		ALBEDO = mix(relief, haze, f);
	} else if (v_kind > 3.5 && v_kind < 4.5) {
		// drawn, not painted: tongues that lick and flicker, yellow at the heart
		if (v_on < 0.02) discard;
		float bowl = step(UV.x, 0.86);      // the fire bowl has three tongues, a candle one
		vec2 q = vec2((UV.x * 1024.0 - mix(912.0, 768.0, bowl)) / 92.0 * 2.0 - 1.0, 1.0 - fract(UV.y * 8.0));
		float seed = floor(v_w.x * 2.0) * 1.7 + floor((v_w.z - scroll) * 1.5) * 2.3;
		float inner = tongue(q, 0.0, 1.0, mix(0.50, 0.46, bowl), seed);
		if (bowl > 0.5) inner = max(inner, max(tongue(q, -0.50, 0.66, 0.36, seed + 2.0), tongue(q, 0.52, 0.54, 0.34, seed + 4.0)));
		if (inner <= 0.0) discard;
		vec3 outer = mix(vec3(1.0, 0.36, 0.05), fire.rgb * 0.75, fire.a);
		vec3 mid = mix(vec3(1.0, 0.72, 0.16), fire.rgb * 1.1 + 0.12, fire.a);
		vec3 fl = mix(mix(outer, mid, smoothstep(0.0, 0.30, inner)), vec3(1.0, 0.98, 0.80), smoothstep(0.34, 0.72, inner));
		ALBEDO = mix(fl * (1.0 + 0.10 * party), haze, f * 0.4);
	} else {
		float ground = mix(smoothstep(0.7, 0.95, v_n.y), 1.0, step(v_w.y, 0.06) * step(abs(v_w.x), 4.1) * step(-0.25, v_w.y)) * smoothstep(0.15, 0.0, v_w.y) * step(v_kind, 0.5);
		vec3 c = paint.rgb * mix(stone.rgb, vec3(1.0), step(0.5, v_kind));
		c = mix(c, min(c, vec3(0.60, 0.52, 0.50) + 0.15 * c), ground);      // the worn, pale edges of the stones stay quiet
		float own = max(1.0 - paint.a, v_light.a * step(v_kind, 1.5));
		own *= 1.0 - ground;
		float air = v_light.g * v_light.g;
		vec3 night = mix(hall_night.rgb, vec3(0.19, 0.12, 0.42), lit);
		vec3 l = night * (0.36 + 0.70 * air + (1.0 - ground) * (0.42 + 0.34 * v_light.g)) + night * vec3(1.1, 1.35, 1.7) * v_light.b * 1.15;
		float glowing = v_on * (1.0 + 0.22 * beat_pulse() * (0.3 + dance) + 0.5 * party * beat_pulse());
		l += hall_light.rgb * (v_light.r * 3.3 * glowing + air * 0.16 * lit);
		l += v_move * (0.3 + 0.5 * v_light.g);
		c = c * c * (1.4 - 0.4 * c) * 1.15;      // deeper paint, so light has something to do
		// the floor is darker and redder than the walls, so the crowd and the lamps stand out on it
		c *= mix(vec3(1.0), ground_tone * 0.95, ground);
		c *= 1.0 - 0.36 * ground * dance;      // under a dancing crowd the floor goes dark, so every one of them stands out
		c *= mix(1.0, 0.62, ground * smoothstep(-5.5, 2.0, v_w.z));      // darker toward us, the fight is further up
		l += hall_light.rgb * vec3(1.0, 0.85, 0.6) * v_wave * 1.2;
		c *= honest(l, mix(0.42, 0.70, ground));
		// deep paint and dark vaults: the light lives round the lamps, and the crowd stands out from the walls
		float wall = 1.0 - ground;
		c = mix(c, min(c, c * c * 1.6), 0.34 * wall);
		c *= 1.0 / (1.0 + wall * 0.75 * max(0.0, max(c.r, max(c.g, c.b)) - 0.35));
		c *= mix(1.0, 0.78, wall * smoothstep(4.0, 10.0, v_w.y));
		if (crooked > 0.0) {      // soot, damp and bare stone in big patches, so no two stretches of wall look the same
			vec2 q = vec2((v_w.z - scroll) * 0.42 + sign(v_w.x) * 7.0, v_w.y * 0.55);
			float patch_ = sin(q.x + sin(q.y * 1.7 + 1.0) * 1.3) * sin(q.y + sin(q.x * 0.83) * 1.4) + 0.5 * sin(q.x * 2.3 + q.y * 1.1);
			c *= 1.0 + wall * step(v_kind, 0.5) * 0.36 * patch_;
		}
		if (crooked > 0.0) {      // his own small pool of light: paler and cooler than the floor round it
			vec2 hq = (v_w.xz - vec2(hero_at.x, -0.25)) * vec2(1.0, 0.85);
			float pool = exp(-dot(hq, hq) * 0.55) * ground;
			c = mix(c, dot(c, vec3(0.4, 0.45, 0.15)) * vec3(1.15, 1.18, 1.25) + 0.015, 0.55 * pool) * (1.0 + 0.9 * pool);
		}
		// dark closes in from the edges, so the eye stays on the lane where he fights
		vec2 sc_ = (SCREEN_UV - vec2(0.5, 0.52)) * vec2(1.25, 0.95);
		c *= 1.0 - 0.46 * smoothstep(0.28, 0.85, length(sc_));
		if (grime > 0.0 && ground > 0.01) {      // trodden in, flat and dark: it hides no warning and no monster
			vec2 fl = vec2(v_w.x, v_w.z - scroll);
			float spread = grime * (0.55 + 0.45 * sin(fl.y * 0.31 + sin(fl.x * 0.7)));
			vec2 c1 = crumbs(fl * 1.35, spread), c2 = crumbs(mat2(vec2(0.8, 0.6), vec2(-0.6, 0.8)) * fl * 2.4 + 17.0, spread * 1.15);
			float on_ = max(c1.x, c2.x);
			float some = fract(sin(dot(floor(fl * 1.35), vec2(12.9, 78.2))) * 437.5);
			c *= 1.0 + ground * on_ * mix(-0.48, 0.45, step(0.62, some) * c1.x);      // most darker, some paler than the floor
			c *= 1.0 + ground * 1.1 * max(c1.y * c1.x, c2.y * c2.x * (1.0 - c1.x));
		}
		if (gloss > 0.0 && ground > 0.01) {
			// the fire bowls and the glow at the far end, seen again in the floor
			vec2 rip = vec2(sin(v_w.x * 3.1 + clock * 1.3 + sin((v_w.z - scroll) * 1.7)), sin((v_w.z - scroll) * 2.7 - clock * 1.1 + sin(v_w.x * 2.3 + clock * 0.7))) * 0.045 * wet;
			vec3 ray = to / dist;
			vec2 grain = (texture(skin, UV).rg - 0.5) * 0.05;
			vec3 nn = normalize(vec3(rip.x + grain.x, 1.0, rip.y + grain.y));
			vec3 rr = reflect(ray, nn);
			float shine = 0.0;
			for (int g = -1; g < 2; g += 2) {
				float t = (4.1 * float(g) - v_w.x) / (abs(rr.x) > 0.001 ? rr.x : 0.001);
				if (t > 0.0) {
					vec3 at = v_w + rr * t;
					float dz = abs(fract((at.z - scroll + 1.0) / 8.0 + 0.5) - 0.5) * 8.0;
					shine += exp(-dz * dz * 1.6 - pow(abs(at.y - 4.2) * 0.42, 2.0)) * (t < 30.0 ? 1.0 : 0.0);
				}
			}
			float far_glow = exp(-abs(rr.x) * 7.0) * smoothstep(-0.1, 0.5, -rr.z);
			float fres = 0.35 + 0.65 * pow(1.0 - max(0.0, -ray.y), 3.0);
			c += gloss * ground * fres * (hall_light.rgb * (shine * 1.1 * v_on + 0.30 * far_glow * (0.35 + lit)) + haze * 0.35);
			if (wet > 0.0) {      // light nets on the ground under the water
				vec2 q = vec2(v_w.x, v_w.z - scroll) * 0.9 + rip * 4.0;
				float net = abs(sin(q.x * 1.9 + sin(q.y * 1.3 + clock * 0.8) * 1.4) + sin(q.y * 2.2 + sin(q.x * 1.6 - clock * 0.6) * 1.5)) * 0.5;
				c += hall_light.rgb * pow(max(0.0, 1.0 - net), 7.0) * 0.30 * wet * ground * (0.4 + 0.8 * lit);
			}
		}
		c = c / (1.0 + 0.32 * c);
		float cool_ = crooked > 0.0 ? exp(-dot((v_w.xz - vec2(hero_at.x, -0.25)) * vec2(1.0, 0.85), (v_w.xz - vec2(hero_at.x, -0.25)) * vec2(1.0, 0.85)) * 0.55) * ground : 0.0;
		if (crooked > 0.0) c = one_hue(c, mix(0.62, 0.55, ground) * (1.0 - 0.8 * cool_), dist);      // the tower keeps its own colors
		if (crooked > 0.0) {      // the gun throws its own warm light ahead of him, brighter with every shot, on floor, rubble and the foot of the walls
			vec3 gq = (v_w - vec3(lamp_a.x, 0.0, lamp_a.z - 1.1)) * vec3(0.46, 0.42, 0.34);
			float gun = exp(-dot(gq, gq)) * gun_light * 0.62;
			c = c * (1.0 + 0.7 * gun) + dot(paint.rgb, vec3(0.35, 0.50, 0.15)) * vec3(1.0, 0.56, 0.17) * gun * mix(0.42, 0.62, ground);
			vec2 near_ = (v_w.xz - vec2(lamp_a.x, lamp_a.z - 0.15)) * vec2(1.05, 0.80);      // white-hot right under the barrel
			float hot_ = exp(-dot(near_, near_)) * gun_light * ground;
			c = c * (1.0 + 0.6 * hot_) + dot(paint.rgb, vec3(0.35, 0.50, 0.15)) * vec3(1.0, 0.74, 0.36) * hot_ * 0.34;
			vec2 feet = (v_w.xz - vec2(hero_at.x + 0.05, -0.24)) * vec2(1.55, 1.9);      // his own weight on the floor: dark right under the boots, soft round them
			c *= 1.0 - ground * (0.62 * exp(-dot(feet, feet) * 1.1) + 0.16 * exp(-dot(feet, feet) * 0.3));
		}
		if (v_kind > 4.5) c = paint.rgb * own * mix(vec3(0.9, 1.0, 1.25), vec3(1.0), lit) * (0.85 + 0.5 * party * beat_pulse());
		else c = mix(c, mix(paint.rgb, fire.rgb * (0.35 + 1.1 * paint.g), fire.a) * vec3(1.5, 1.25, 0.95), own * v_on);
		c *= 1.0 - 0.82 * own * (1.0 - v_on);      // glass with no flame behind it is dark
		// chasms fall away into dark
		c *= smoothstep(-9.0, -0.4, v_w.y);
		haze *= mix(0.55, 1.0, smoothstep(-14.0, 0.0, v_w.y));
		ALBEDO = mix(c, haze, f * (1.0 - own * v_on * 0.55));
	}
}
