shader_type spatial;
render_mode unshaded, cull_back, shadows_disabled;
// Hero, guns, bosses: color + sculpted detail (normal map) + gloss, lit by the hall's own lamps.
// skin: rgb paint, a = 1 - glow.  detail: rg = direction, b = gloss.
#include "common.gdshaderinc"
uniform sampler2D skin : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D detail : hint_default_black, filter_linear_mipmap_anisotropic, repeat_disable;
uniform float bright = 1.0;
uniform float shine = 1.0;
uniform float relief = 1.0;
uniform float edge = 0.6;            // cold moonlight round him
uniform vec4 coat : source_color = vec4(1.0, 1.0, 1.0, 0.0);
uniform float hit = 0.0;
uniform float worn = 0.0;
uniform float heat = 0.0;            // glow of the lit panes on top of the paint: 0 normal, 1 blazing
uniform float away_ = 0.0;            // 1: the keeper himself
uniform float studio = 0.0;          // 1: flat gray room, for judging against the art sheets
uniform float thin = 0.3;
varying vec3 v_w;
varying vec3 v_n;
varying vec3 v_t;
varying vec3 v_b;
varying vec3 v_move;

void vertex() {
	vec3 w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	v_w = w;
	v_n = normalize(mat3(MODEL_MATRIX) * NORMAL);
	v_t = normalize(mat3(MODEL_MATRIX) * TANGENT);
	v_b = normalize(mat3(MODEL_MATRIX) * BINORMAL);
	v_move = moving_light(w, v_n);
	POSITION = PROJECTION_MATRIX * VIEW_MATRIX * vec4(studio > 0.5 ? w : bent(w), 1.0);
}

float spec(vec3 n, vec3 v, vec3 l, float g) { float p = exp2(2.0 + g * 5.5); return pow(max(0.0, dot(n, normalize(l + v))), p) * (0.25 + g * g * 2.2); }

void fragment() {
	vec4 paint = texture(skin, UV);
	vec3 d = texture(detail, UV).rgb;
	float glow = 1.0 - paint.a;
	float gloss = d.b * shine;
	vec3 c = mix(paint.rgb, coat.rgb * (0.25 + 1.5 * dot(paint.rgb, vec3(0.5, 0.4, 0.1))), coat.a);
	vec2 q = (d.rg * 2.0 - 1.0) * relief;
	vec3 n0 = normalize(v_n);
	vec3 n = normalize(v_t * q.x + v_b * q.y + v_n * sqrt(max(0.05, 1.0 - dot(q, q))));
	vec3 to = (studio > 0.5 ? v_w : bent(v_w)) - CAMERA_POSITION_WORLD;
	float dist = length(to);
	vec3 v = -to / dist;
	float face = max(0.0, dot(n, v));
	vec3 metal = mix(vec3(1.0), c * 2.6, 0.85);
	vec3 o;
	if (studio > 0.5) {
		vec3 side = normalize(vec3(-v.z, 0.0, v.x));
		vec3 k = normalize(v * 0.75 + vec3(0.0, 0.85, 0.0) - side * 0.45);
		float l = 0.56 + 0.24 * n.y + 0.56 * max(0.0, dot(n, k));
		o = c * l + metal * spec(n, v, k, gloss) * 0.26;
		o += pow(1.0 - face, 3.0) * vec3(1.0, 0.75, 0.55) * 0.12 * (0.5 + 0.5 * n.y);
	} else {
		float sky = 0.5 + 0.5 * n.y;
		// lamps on both walls, the glow at the far end, the night above
		vec3 lamp = hall_light.rgb;
		float amp = 0.30 + 0.70 * lit;
		vec3 a = normalize(vec3(-0.85, 0.55, 0.15));
		vec3 b = normalize(vec3(0.85, 0.55, 0.15));
		vec3 f = normalize(vec3(0.0, 0.25, -1.0));
		vec3 up = normalize(vec3(-0.25, 1.0, 0.55));
		float wa = max(0.0, dot(n, a));
		float wb = max(0.0, dot(n, b));
		float wf = max(0.0, dot(n, f));
		float wu = max(0.0, dot(n, up));
		vec3 warm = mix(lamp, vec3(1.0, 0.86, 0.70), 0.45);
		vec3 night = mix(hall_night.rgb, vec3(dot(hall_night.rgb, vec3(0.4, 0.4, 0.2))), 0.45);
		vec3 l = night * (0.40 + 0.65 * sky) * mix(1.3, 0.8, lit) + warm * (0.04 + 0.42 * (wa * wa + 0.8 * wb * wb) + 0.70 * wf) * amp;
		l += vec3(1.0, 0.90, 0.80) * (0.13 + 0.40 * wu * wu);
		float turn = clamp(0.5 + 0.8 * dot(n - n0, normalize(vec3(0.0, 1.0, -0.4))), 0.0, 1.6);
		l += v_move * 0.42 * (0.35 + turn);
		o = c * l * bright;
		o += metal * (spec(n, v, up, gloss) * vec3(1.0, 0.90, 0.78) * 0.42 + (spec(n, v, a, gloss) + spec(n, v, b, gloss)) * warm * 0.55 * amp + spec(n, v, f, gloss * 0.7) * warm * 0.5 * amp);
		float rim = smoothstep(0.45, 0.95, 1.0 - face);
		o += rim * (vec3(0.16, 0.20, 0.42) + hall_night.rgb * 0.6) * edge * (0.25 + 0.75 * sky);
		o += rim * warm * wf * 0.9 * amp;
		// a cool edge in the color of the far end, so he is never lost on a floor of his own color
		o += smoothstep(0.38, 0.80, 1.0 - face) * (hall_far.rgb * 0.9 + vec3(0.36, 0.42, 0.48)) * (0.35 + 0.65 * sky) * away_ * mix(1.0, 0.35, smoothstep(0.35, 1.1, max(o.r, max(o.g, o.b))));      // bright steel needs no more light
		o += hall_light.rgb * bell_wave(v_w) * (0.15 + rim);
	}
	o = mix(o, paint.rgb * (1.25 + 0.5 * heat) + vec3(0.10, 0.05, 0.0), glow);
	float r1 = pow(1.0 - face, 1.6);
	o = mix(o, vec3(1.0, 0.30, 0.14) * (0.5 + o) + r1 * vec3(1.0, 0.55, 0.3), clamp(hit, 0.0, 1.0) * 0.55);
	if (studio < 0.5) o = mix(o, haze_color(-v), haze_amount(dist) * thin * (1.0 - glow * 0.7));
	ALBEDO = o;
}
