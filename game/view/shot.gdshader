shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled;
#include "common.gdshaderinc"
varying vec3 metal;
varying vec2 polar;
varying float band;
varying flat float kind;
varying flat float giant;
varying flat float flight;
varying flat vec3 tint;
varying flat float distance_fade;

#include "round.gdshaderinc"

void vertex() {
	vec3 origin;
	vec2 axis;
	float wide, len, profile;
	vec3 glow;
	round_frame(INSTANCE_CUSTOM, MODEL_MATRIX, origin, axis, wide, len, profile, glow);
	kind = profile;
	tint = glow;
	flight = INSTANCE_CUSTOM.w;
	giant = INSTANCE_CUSTOM.x;
	int shape = int(profile);
	float travel = flight;
	float r = VERTEX.z;
	band = r;
	float radius = r < 0.5 ? 0.0 : r < 1.5 ? 0.66 : r < 2.5 ? 0.92 : r < 3.5 ? 0.94 : r < 4.5 ? 1.0 : r < 5.5 ? 1.0 : r < 6.5 ? 0.66 : r < 7.5 ? 0.43 : 0.0;
	float z = r < 0.5 ? -0.61 : r < 1.5 ? -0.49 : r < 2.5 ? -0.32 : r < 3.5 ? 0.03 : r < 4.5 ? 0.07 : r < 5.5 ? 0.19 : r < 6.5 ? 0.22 : r < 7.5 ? 0.25 : 0.21;
	float spin = travel*0.65 + MODEL_MATRIX[0].y*2.7;
	// Reuse the same nine rings and closed ends at both mesh resolutions.
	if (shape == 12) {
		// Copper spindle with a flared ferrule.
		if (r <= 3.0) radius *= 0.68;
		if (r == 6.0) radius = 0.87;
		spin *= 1.7;
	} else if (shape == 13) {
		// Two swept vanes on the cantor's centre round.
		if (r >= 2.0 && r <= 5.0) radius *= 0.56 + VERTEX.x*VERTEX.x;
		spin *= 0.52;
	} else if (shape == 14) {
		// Blunt iron slug with a wide driving band and sunken port.
		if (r == 1.0) radius = 0.86;
		if (r == 4.0 || r == 5.0) radius = 1.12;
		if (r == 6.0) radius = 0.79;
		if (r == 7.0) radius = 0.46;
		spin *= 0.38;
	} else if (shape == 15) {
		// Long faceted crystal tapering back to a silver socket.
		if (r <= 2.0) radius *= 0.53;
		if (r == 3.0) { radius = 1.36; z = -0.09; }
		if (r >= 4.0) radius *= 0.74;
	} else if (shape == 1 || shape == 8 || shape == 11) {
		if (r < 2.5) { radius *= 0.82; z -= (3.0-r)*0.1; }
		if (shape == 1) spin += r*0.65;
		if (shape == 8) radius *= 0.76 + 0.24*cos(5.0*atan(VERTEX.y,VERTEX.x));
	} else if (shape == 2 || shape == 3 || shape == 9) {
		radius = r < 0.5 ? 0.0 : r < 1.5 ? 0.72 : r < 2.5 ? 0.98 : r < 3.5 ? 0.9 : r < 4.5 ? 0.80 : r < 5.5 ? 0.58 : r < 6.5 ? 0.41 : r < 7.5 ? 0.3 : 0.0;
	} else if (shape == 4) {
		if (r == 4.0 || r == 5.0) radius *= 1.6;
	} else if (shape == 5 || shape == 6 || shape == 7) {
		radius *= 0.83+0.17*cos((shape == 7 ? 3.0 : 5.0)*atan(VERTEX.y,VERTEX.x));
	}
	float nozzle = nozzle_z(MODEL_MATRIX[0].y, giant);
	if (nozzle > 0.25) {
		if (r > 4.5) radius *= 0.76;
		if (r > 5.5) z += nozzle - 0.25;
	}
	if (giant > 0.5) {
		// Heavy shell with a raised rotating belt and a recessed nozzle.
		if (r == 4.0 || r == 5.0) radius = 1.06;
	}
	vec2 p = mat2(vec2(cos(spin),sin(spin)),vec2(-sin(spin),cos(spin))) * VERTEX.xy;
	polar = p;
	vec3 local = vec3(p*radius*wide,z*len);
	local = orient_round(local, axis, MODEL_MATRIX[0].z);
	local.z = min(local.z,travel+0.025);
	vec3 at = bent(origin + local);
	POSITION = PROJECTION_MATRIX * VIEW_MATRIX * vec4(at,1.0);
	metal = mix(vec3(0.56,0.22,0.055),vec3(1.0,0.72,0.32),0.56+p.y*0.36);
	if (shape == 3) metal = vec3(0.19,0.165,0.20);
	if (shape == 8 || shape == 1 || shape == 6) metal = vec3(0.58,0.79,0.89);
	if (shape == 12) metal = vec3(0.94,0.34,0.14);
	if (shape == 13) metal = vec3(0.37,0.81,0.68);
	if (shape == 14) metal = r >= 6.0 ? vec3(0.97,0.45,0.16) : vec3(0.28,0.25,0.31);
	if (shape == 15) metal = mix(vec3(0.21,0.47,0.84),vec3(0.83,1.0,1.0),abs(VERTEX.x));
	// Match the eight-metre spacing of the wall lamps in world.gdshader.
	// The casing catches the nearer wall while the bore stays incandescent.
	float dz = abs(mod(origin.z - scroll + 5.0, 8.0) - 4.0);
	float lamp = 1.0 - smoothstep(0.0, 3.6, dz);
	float rim = max(0.0, p.y * 0.68 + p.x * clamp(origin.x * 0.38, -0.85, 0.85));
	metal *= mix(vec3(0.68,0.68,0.79), vec3(1.02,0.98,0.92), lamp);
	metal += hall_light.rgb * (0.20 + 0.34 * lamp) * rim * rim;
	distance_fade = smoothstep(8.0,35.0,-origin.z);
}
void fragment() {
	vec2 p = normalize(polar+vec2(0.0001));
	float side = dot(p,vec2(-0.6,0.8));
	float flash = pow(max(side,0.0),13.0);
	vec3 color = metal*(0.61+side*0.41)+vec3(flash*0.68);
	if (band < 1.85) color = mix(tint,vec3(1.0,0.98,0.8),0.58+side*0.34);
	if (kind == 1.0 && band < 3.5) color *= 0.78+0.22*cos(15.0*band+atan(p.y,p.x)*2.0);
	if (band > 2.75 && band < 3.7) color *= kind == 15.0 ? 1.4 : 0.32;
	if (band > 3.7 && band < 5.1) color = tint*0.94+vec3(flash*0.63);
	if (band > 5.1 && band < 5.85) color = metal*0.36;
	if (band >= 5.85) {
		// A bevel catches light above the recessed hot bore.
		float core = smoothstep(6.76,7.18,band);
		vec3 lip = metal*(0.79+side*0.59)+vec3(flash*0.71);
		color = mix(lip,mix(tint,vec3(1.0,0.98,0.88),0.74),core);
		color *= 0.94+0.06*cos(flight*1.2);
	}
	if (giant > 0.5) {
		if (band > 3.7 && band < 5.1) {
			float notch = smoothstep(0.2,0.4,cos(6.0*atan(p.y,p.x)));
			color = mix(vec3(0.33,0.07,0.02),vec3(1.0,0.74,0.23),notch) + flash * 0.4;
		}
		if (band >= 5.85) color = mix(vec3(1.0,0.98,0.65),vec3(1.0,0.28,0.04),smoothstep(6.0,7.55,band));
	}
	ALBEDO = mix(color, hall_far.rgb, distance_fade * 0.58) * mix(0.82,1.05,dim);
}
