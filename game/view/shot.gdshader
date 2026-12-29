shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, blend_premul_alpha, depth_draw_never;
// A shot, always drawn facing you along its path. MODEL_MATRIX: x axis = width, length, sideways speed.
// INSTANCE_CUSTOM: x = giant, y = surge, z = which gun, w = how far it has flown
#include "common.gdshaderinc"
uniform float dim = 1.0;
uniform float few = 1.0;            // 1: a handful of shots, each a glowing pellet. 0: a storm, each small and clear-edged
varying flat vec4 c_;
varying vec2 half_;
varying flat float seed_;
varying flat float ball_;          // how much of its length a round ball takes, so it looks round from up here
void vertex() {
	c_ = INSTANCE_CUSTOM;
	vec3 a = vec3(MODEL_MATRIX[0].x, MODEL_MATRIX[1].x, MODEL_MATRIX[2].x);
	vec3 at = MODEL_MATRIX[3].xyz;
	seed_ = fract(at.x * 7.31 + float(INSTANCE_ID % 13) * 0.37);
	float wide = a.x * mix(0.90 + 0.10 * smoothstep(0.0, 3.0, c_.w), 0.55 + 0.45 * smoothstep(0.0, 5.0, c_.w), few);
	float grown = min(a.y * (1.0 + 0.6 * step(3.5, mod(c_.z, 8.0))), 0.3 + c_.w);
	vec3 dir = normalize(vec3(a.z, 0.0, -1.0));
	int kind = int(c_.z / 64.0);
	if (kind == 0 || kind == 2 || kind == 3) {
		vec3 eye = bent(at) - CAMERA_POSITION_WORLD;
		float slant = max(0.10, length(cross(dir, normalize(eye))));
		float need = wide * (1.0 + mix(0.014, 0.034, few) * length(eye)) / slant;
		grown = max(grown, need * (kind == 0 ? mix(1.55, 1.9, few) : 1.7));
		ball_ = need / grown;
	}
	vec3 p = bent(at + dir * VERTEX.y * grown);
	half_ = vec2(wide, grown) * 0.5;
	vec3 side = normalize(cross(dir, p - CAMERA_POSITION_WORLD));
	float keep = 1.0 + mix(0.014, 0.034, few) * length(p - CAMERA_POSITION_WORLD);
	POSITION = PROJECTION_MATRIX * VIEW_MATRIX * vec4(p + side * VERTEX.x * wide * keep, 1.0);
}
void fragment() {
	vec2 q = (UV * 2.0 - 1.0) * half_;
	q.y = -q.y;                       // the front is up
	float thick = half_.x * 0.40;
	float len = max(0.02, half_.y * 2.0 - thick * 6.0);
	vec2 near_ = vec2(q.x, q.y - clamp(q.y, half_.y - thick * 3.0 - len, half_.y - thick * 3.0));
	near_.y *= 0.40;      // seen from above it would look cut off, so its ends are drawn longer
	float d = length(near_) / thick;
	float tail = smoothstep(-1.0, 0.5, q.y / half_.y);
	float core = (1.0 - smoothstep(0.72, 1.0, d / (0.45 + 0.55 * tail))) * (0.25 + 0.75 * tail);      // a solid round bolt
	float glow = exp(-max(0.0, d - 0.6) * 2.6) * (1.0 - smoothstep(0.8, 1.0, abs(UV.x * 2.0 - 1.0))) * smoothstep(-1.0, 0.2, q.y / half_.y);
	int shape = int(c_.z / 64.0);
	float heart0 = 1.0 - smoothstep(0.52, 0.94, d / (0.45 + 0.55 * tail));
	if (shape == 0) {      // a round, white-hot pellet that draws a short tail
		float round_ = half_.x * 0.62;
		float flat_ = half_.x / max(0.01, half_.y * ball_);      // seen from up here the path is short, so the ball is drawn longer
		float nose = half_.y - round_ / flat_ * 1.1;
		float long_ = max(0.0, (nose + half_.y * 0.72)) * (1.0 - few);      // the more there are, the longer and thinner: dashes in a line, with dark between them
		float dh = length(vec2(q.x, (q.y - clamp(q.y, nose - long_, nose)) * flat_)) / round_;
		float run = clamp((q.y + half_.y) / max(0.05, nose + half_.y), 0.0, 1.0);
		float wt = round_ * 0.80 * run;
		float tl = few * (1.0 - smoothstep(0.25, 1.0, abs(q.x) / max(0.004, wt))) * step(q.y, nose) * run * run;
		core = max(1.0 - smoothstep(0.80, 1.0, dh), 0.72 * tl);
		heart0 = max(1.0 - smoothstep(mix(0.62, 0.45, few), mix(0.80, 0.88, few), dh), 0.45 * tl * run);
		glow = (exp(-max(0.0, dh - 0.8) * 2.2) * mix(0.20, 1.15, few) + 0.35 * tl * mix(0.5, 1.0, few)) * (1.0 - smoothstep(0.75, 1.0, abs(UV.x * 2.0 - 1.0))) * smoothstep(1.0, 0.92, q.y / half_.y);
	}
	float u = UV.x * 2.0 - 1.0;
	float v = 1.0 - UV.y * 2.0;       // 1 at its nose
	float in_ = -1.0;                 // over 0 inside the shape, 1 at its heart
	float trail = 0.0;
	float shine = -1.0;               // a ball has its bright spot to one side
	float dark = 0.0;
	if (shape == 1) {                 // drill: a long lance with a thread that turns
		float w = 0.62 * smoothstep(1.0, 0.45, v) * smoothstep(-1.05, -0.55, v);
		in_ = (w - abs(u)) / max(0.05, w);
		dark = 0.55 * smoothstep(0.1, 0.5, sin(v * 15.0 + u * 2.6 + clock * 34.0));
	} else if (shape == 2 || shape == 3) {      // bore: a fat ball. cannon: an iron one that burns behind
		vec2 b = vec2(u, (v - 1.0 + ball_) / ball_);
		in_ = 1.0 - length(b);
		shine = 0.75 * smoothstep(0.62, 0.05, length(b - vec2(-0.24, 0.30)));
		float w = 0.62 * smoothstep(-1.0, 0.6, v) * (0.8 + 0.2 * sin(clock * 26.0 + v * 7.0 + seed_ * 9.0));
		trail = max(0.0, (w - abs(u)) / max(0.05, w)) * step(v, 1.0 - ball_);
		if (shape == 2) { dark = 0.0; shine = smoothstep(0.25, 0.85, in_ + 0.12 * (b.y - b.x)); }      // a drop of molten metal, white in the middle
		if (shape == 3) dark = 0.82 * smoothstep(0.10, 0.34, in_) * (1.0 - 0.7 * smoothstep(0.45, 0.0, length(b - vec2(-0.25, 0.30))));
	} else if (shape == 4) {          // halo: a ring
		float r = length(vec2(u, v));
		in_ = 1.0 - abs(r - 0.70) / 0.26;
	} else if (shape == 5) {          // fire: a tongue that licks
		float w = 0.80 * smoothstep(1.0, 0.25, v) * smoothstep(-1.0, 0.2, v);
		float lick = 0.30 * sin(v * 6.0 - clock * 22.0 + seed_ * 6.3) * smoothstep(0.4, -0.8, v);
		in_ = (w - abs(u - lick)) / max(0.05, w);
	} else if (shape == 6) {          // lightning: a jagged line
		float z_ = abs(fract(v * 1.4 + seed_ + floor(clock * 16.0) * 0.37) * 2.0 - 1.0) * 2.0 - 1.0;
		in_ = 1.0 - abs(u - z_ * 0.52) / (0.42 * smoothstep(-1.0, -0.4, v) * smoothstep(1.0, 0.7, v) + 0.02);
	} else if (shape == 7) {          // marks: three claws
		float c = abs(abs(u - 0.18 * v) - 0.62) < abs(u - 0.18 * v) ? abs(abs(u - 0.18 * v) - 0.62) : abs(u - 0.18 * v);
		float w = 0.24 * smoothstep(1.0, 0.2, v + 0.35 * abs(u)) * smoothstep(-1.0, 0.0, v);
		in_ = (w - c) / max(0.03, w);
	} else if (shape == 8) {          // glass: a shard
		in_ = 1.0 - abs(u) * 1.15 - abs(v - 0.15) * 1.05;
		dark = 0.30 * step(0.0, u);
	} else if (shape == 9) {          // rot: drops that hang together
		float b1 = 1.0 - length(vec2(u, (v - 0.5) * 2.0)) / 0.80;
		float b2 = 1.0 - length(vec2(u - 0.2 * sin(clock * 9.0 + seed_ * 6.0), (v + 0.10) * 2.2)) / 0.58;
		float b3 = 1.0 - length(vec2(u + 0.2 * sin(clock * 8.0 + seed_ * 4.0), (v + 0.62) * 2.4)) / 0.40;
		in_ = max(b1, max(b2, b3));
	} else if (shape == 10) {         // triple: brass cartridges, one behind the other
		float w = 0.66 * (v > 0.1 ? sqrt(max(0.0, 1.0 - (v - 0.1) * (v - 0.1) / 0.72)) : 1.0) * step(-0.86, v);
		in_ = (w - abs(u)) / max(0.05, w);
		dark = 0.70 * smoothstep(0.10, 0.04, abs(v + 0.10)) + 0.45 * smoothstep(0.08, 0.03, abs(v + 0.66));
	} else if (shape == 11) {         // side barrels: solid darts, pointed in front, cut off flat behind
		float w = 0.74 * clamp((0.92 - v) / 1.25, 0.0, 1.0) * step(-0.62, v);
		in_ = min((w - abs(u)) / 0.34, (v + 0.62) * 3.0);
		dark = 0.42 * step(0.0, u);
	}
	float gun = mod(mod(c_.z, 64.0), 8.0);
	vec3 col = gun < 0.5 ? vec3(1.0, 0.52, 0.12) : (gun < 1.5 ? vec3(1.0, 0.66, 0.16) : (gun < 2.5 ? vec3(1.0, 0.36, 0.20) : (gun < 3.5 ? vec3(1.0, 0.44, 0.08) : vec3(1.0, 0.80, 0.42))));
	int dyed = int(mod(c_.z, 64.0) / 8.0);      // what it carries: fire, rot, lightning, marks, glass, frost
	if (dyed == 1) col = vec3(1.0, 0.22, 0.03);
	else if (dyed == 2) col = vec3(0.35, 1.0, 0.16);
	else if (dyed == 3) col = vec3(0.25, 0.62, 1.0);
	else if (dyed == 4) col = vec3(0.80, 0.34, 1.0);
	else if (dyed == 5) col = vec3(0.20, 1.0, 0.86);
	else if (shape == 1) col = vec3(0.16, 0.86, 0.74);
	else if (shape == 4) col = vec3(1.0, 0.80, 0.30);
	else if (shape == 10) col = vec3(1.0, 0.76, 0.16);
	col = mix(col, vec3(0.55, 0.5, 1.0), c_.y * 0.7);
	if (c_.x > 0.5) col = vec3(1.0, 0.72, 0.25);
	// Each bolt covers what is behind it, so a hundred of them stay a hundred bolts and never melt into one white blob.
	float heart = heart0;
	if (shape > 0) {
		core = smoothstep(0.0, 0.16, in_);
		heart = shine >= 0.0 ? shine : smoothstep(0.30, 0.75, in_);
		glow = dim * max(0.45 * trail, 0.55 * smoothstep(shine >= 0.0 ? -0.22 : -0.55, 0.0, in_)) * (1.0 - smoothstep(0.82, 1.0, max(abs(u), abs(v))));
	}
	vec3 bolt = mix(col * mix(0.80, 1.02, few), mix(vec3(1.0, 0.97, 0.90) * 1.08, col, dyed > 0 ? (shape == 0 ? 0.06 : 0.22) : 0.0), heart);
	bolt *= 1.0 - dark;
	if (shape > 0) bolt *= mix(shape == 2 ? 0.62 : 0.30, 1.0, smoothstep(0.02, 0.34, in_));      // a dark rim, so a hundred of them stay a hundred
	float a = core * (0.62 + 0.38 * dim);
	ALBEDO = bolt * a + col * glow * (1.0 - core) * (0.10 + 0.55 * dim);
	ALPHA = a;
}
