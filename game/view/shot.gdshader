shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled;
#include "common.gdshaderinc"
uniform float dim = 1.0;
uniform float few = 1.0;
varying vec3 metal;
varying vec2 polar;
varying float band;
varying flat float kind;
varying flat float giant;
varying flat float flight;
varying flat vec3 tint;

void vertex() {
	vec4 data = INSTANCE_CUSTOM;
	int shape = int(data.z / 64.0);
	kind = float(shape);
	giant = data.x;
	int dye = int(mod(data.z,64.0) / 8.0);
	vec3 hot = vec3(1.0,0.46,0.075);
	if (shape == 1 || shape == 8) hot = vec3(0.18,0.94,0.93);
	if (shape == 6) hot = vec3(0.34,0.70,1.0);
	if (shape == 10 || shape == 4) hot = vec3(1.0,0.72,0.12);
	if (dye == 1) hot = vec3(1.0,0.19,0.035);
	if (dye == 2) hot = vec3(0.44,1.0,0.16);
	if (dye == 3) hot = vec3(0.22,0.62,1.0);
	if (dye == 4) hot = vec3(0.84,0.30,1.0);
	if (dye == 5) hot = vec3(0.15,1.0,0.86);
	tint = mix(hot,vec3(0.65,0.48,1.0),data.y*0.75);
	vec3 origin = MODEL_MATRIX[3].xyz;
	float travel = data.w;
	flight = travel;
	float wide = clamp(MODEL_MATRIX[0].x * 0.54, 0.105, mix(0.155,0.24,few));
	float lane = MODEL_MATRIX[0].y;
	if (lane != 0.0) wide *= mix(0.68,0.83,1.0-few);
	wide *= 1.0 + 0.35*data.x;
	float len = clamp(MODEL_MATRIX[1].x * 0.8,wide*4.2,wide*6.6);
	float r = VERTEX.z;
	band = r;
	float radius = r < 0.5 ? 0.0 : r < 1.5 ? 0.66 : r < 2.5 ? 0.92 : r < 3.5 ? 0.94 : r < 4.5 ? 1.0 : r < 5.5 ? 1.0 : r < 6.5 ? 0.66 : r < 7.5 ? 0.47 : 0.0;
	float z = r < 0.5 ? -0.61 : r < 1.5 ? -0.49 : r < 2.5 ? -0.32 : r < 3.5 ? 0.03 : r < 4.5 ? 0.07 : r < 5.5 ? 0.19 : r < 6.5 ? 0.22 : r < 7.5 ? 0.48 : 1.45;
	float spin = travel*0.45;
	if (shape == 1 || shape == 8 || shape == 11) {
		if (r < 2.5) { radius *= 0.82; z -= (3.0-r)*0.1; }
		if (shape == 1) spin += r*0.65;
		if (shape == 8) radius *= 0.76 + 0.24*cos(5.0*atan(VERTEX.y,VERTEX.x));
	} else if (shape == 2 || shape == 3 || shape == 9) {
		len = wide*2.8;
		radius = r < 0.5 ? 0.0 : r < 1.5 ? 0.72 : r < 2.5 ? 0.98 : r < 3.5 ? 0.9 : r < 4.5 ? 0.80 : r < 5.5 ? 0.58 : r < 6.5 ? 0.41 : r < 7.5 ? 0.3 : 0.0;
	} else if (shape == 4) {
		if (r == 4.0 || r == 5.0) radius *= 1.6;
	} else if (shape == 5 || shape == 6 || shape == 7) {
		if (r > 6.0) z *= 1.3;
		radius *= 0.83+0.17*cos((shape == 7 ? 3.0 : 5.0)*atan(VERTEX.y,VERTEX.x));
	}
	if (giant > 0.5) {
		// Heavy shell with a raised rotating belt and a short exhaust cone.
		if (r == 4.0 || r == 5.0) radius = 1.06;
		if (r >= 7.0) z *= 1.22;
	}
	vec2 p = mat2(vec2(cos(spin),sin(spin)),vec2(-sin(spin),cos(spin))) * VERTEX.xy;
	polar = p;
	float yaw = MODEL_MATRIX[2].x;
	vec3 local = vec3(p*radius*wide,z*len);
	// Rotate rigid rounds along the tangent as they peel off from
	// the barrel. Once the fan opens each side lane is parallel.
	if (lane != 0.0) {
		float remaining = max(0.0,1.0-travel/2.8);
		lane *= MODEL_MATRIX[2].y;
		origin.x -= lane*remaining*remaining;
		yaw += (2.0/2.8)*lane*remaining;
		local *= mix(1.0,0.48,remaining*MODEL_MATRIX[2].y);
	}
	vec2 axis = normalize(vec2(1.0,yaw));
	local.xz = mat2(axis,vec2(-axis.y,axis.x))*local.xz;
	local.z = min(local.z,travel+0.025);
	vec3 at = bent(origin + local);
	POSITION = PROJECTION_MATRIX * VIEW_MATRIX * vec4(at,1.0);
	metal = mix(vec3(0.56,0.22,0.055),vec3(1.0,0.72,0.32),0.56+p.y*0.36);
	if (shape == 3) metal = vec3(0.19,0.165,0.20);
	if (shape == 8 || shape == 1 || shape == 6) metal = vec3(0.58,0.79,0.89);
}
void fragment() {
	vec2 p = normalize(polar+vec2(0.0001));
	float side = dot(p,vec2(-0.6,0.8));
	float flash = pow(max(side,0.0),13.0);
	vec3 color = metal*(0.61+side*0.41)+vec3(flash*0.68);
	if (band < 1.85) color = mix(tint,vec3(1.0,0.98,0.8),0.58+side*0.34);
	if (kind == 1.0 && band < 3.5) color *= 0.78+0.22*cos(15.0*band+atan(p.y,p.x)*2.0);
	if (band > 2.75 && band < 3.7) color *= 0.32;
	if (band > 3.7 && band < 5.1) color = tint*0.94+vec3(flash*0.63);
	if (band > 5.1 && band < 5.85) color = metal*0.36;
	if (band >= 5.85) {
		float core = 1.0-smoothstep(6.0,7.6,band);
		color = mix(tint*0.66,vec3(1.0,0.98,0.88),core);
		color *= 0.85+0.15*cos(4.0*band+flight*1.2);
	}
	if (giant > 0.5) {
		if (band > 3.7 && band < 5.1) {
			float notch = smoothstep(0.2,0.4,cos(6.0*atan(p.y,p.x)));
			color = mix(vec3(0.33,0.07,0.02),vec3(1.0,0.74,0.23),notch) + flash * 0.4;
		}
		if (band >= 5.85) color = mix(vec3(1.0,0.98,0.65),vec3(1.0,0.28,0.04),smoothstep(6.0,7.55,band));
	}
	ALBEDO = color * mix(0.82,1.05,dim);
}
