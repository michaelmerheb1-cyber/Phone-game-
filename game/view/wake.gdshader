shader_type spatial;
render_mode unshaded, blend_premul_alpha, cull_disabled, depth_draw_never, shadows_disabled;
#include "common.gdshaderinc"
#include "round.gdshaderinc"

varying flat vec3 tint;
varying vec2 uv_wake;
varying flat float floor_light;
varying flat float power;

void vertex() {
	vec3 origin, glow;
	vec2 axis;
	float wide, len, profile;
	round_frame(INSTANCE_CUSTOM, MODEL_MATRIX, origin, axis, wide, len, profile, glow);
	float travel = INSTANCE_CUSTOM.w;
	float lane = MODEL_MATRIX[0].y;
	float phase = travel*1.45 + lane*8.0;
	vec3 world = origin;
	floor_light = float(VERTEX.z > 2.5);
	tint = glow;
	power = dim * smoothstep(0.0,1.15,travel);
	if (VERTEX.z > 2.5) {
		uv_wake = VERTEX.xy;
		world.y = 0.055;
		world.xz += VERTEX.xy * vec2(4.1,6.4)*wide;
		if (lane != 0.0) power *= 0.54;
		power *= 1.0-smoothstep(1.2,3.0,origin.y);
	} else {
		float t = VERTEX.z * 0.5;
		float radius = wide * (t < 0.25 ? 0.38 : t < 0.75 ? 0.19 : 0.035);
		// Keep the nozzle and metal rim visible even with a full fan.
		// Both sides of the transparent jet contribute additive light.
		power *= lane == 0.0 ? 0.74 : mix(0.44,0.61,few);
		float trail = t * len * (1.14 + 0.27*sin(phase));
		if (MODEL_MATRIX[1].z > 0.0) trail *= 0.45;
		float nozzle = nozzle_z(lane, INSTANCE_CUSTOM.x);
		if (nozzle > 0.25) {
			radius *= 1.35;
			power *= 1.4;
			trail *= 1.6;
			// A grouped burst needs daylight before the next nose.
			if (MODEL_MATRIX[1].z > 0.0) trail = min(trail, t * MODEL_MATRIX[1].z * 0.32);
		}
		vec3 local = vec3(VERTEX.xy*radius,len*nozzle + trail);
		local = orient_round(local, axis, MODEL_MATRIX[0].z);
		// Follow the earlier fan position as the projectile straightens.
		float now = max(0.0,1.0-travel/2.8);
		float back = min(max(0.0,local.z),travel)/2.8;
		float past = max(0.0,1.0-travel/2.8+back);
		local.x -= (lane + MODEL_MATRIX[1].y) * MODEL_MATRIX[2].y * (past*past-now*now-2.0*now*back);
		local.z = min(local.z,travel);
		world += local;
		uv_wake = vec2(t,0.0);
	}
	POSITION = PROJECTION_MATRIX * VIEW_MATRIX * vec4(bent(world),1.0);
}

void fragment() {
	if (floor_light > 0.5) {
		float falloff = max(0.0,1.0-dot(uv_wake,uv_wake));
		// One pass casts a narrow shadow under the casing and adds a
		// longer reflection under the jet, behind the moving shadow.
		vec2 under = (uv_wake + vec2(0.0,0.19)) * vec2(2.10,1.50);
		float shade = max(0.0,1.0-dot(under,under));
		vec2 behind = (uv_wake - vec2(0.0,0.36)) * vec2(1.75,1.58);
		float ember = max(0.0,1.0-dot(behind,behind));
		ALPHA = shade * shade * 0.40 * power * mix(0.56,1.0,few);
		ALBEDO = tint * power * (0.065 + 0.27*few) * (falloff*falloff*0.42 + 1.28*ember*ember);
	} else {
		float t = uv_wake.x;
		ALBEDO = mix(vec3(1.0,0.94,0.79),tint,smoothstep(0.0,0.4,t)) * (1.0-t)*(1.0-0.55*t)*0.68*power;
		ALPHA = 0.0;
	}
}
