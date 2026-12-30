shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, depth_draw_never, shadows_disabled;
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
		power *= (0.065+0.27*few)*(1.0-smoothstep(1.2,3.0,origin.y));
	} else {
		float t = VERTEX.z * 0.5;
		float radius = wide * (t < 0.25 ? 0.38 : t < 0.75 ? 0.19 : 0.035);
		// Keep the nozzle and metal rim visible even with a full fan.
		// Both sides of the transparent jet contribute additive light.
		power *= lane == 0.0 ? 0.74 : mix(0.44,0.61,few);
		float trail = t * len * (1.14 + 0.27*sin(phase));
		if (MODEL_MATRIX[1].z > 0.0) trail *= 0.45;
		vec3 local = vec3(VERTEX.xy*radius,len*0.25 + trail);
		local = orient_round(local, axis, MODEL_MATRIX[0].z);
		// Follow the earlier fan position as the projectile straightens.
		float now = max(0.0,1.0-travel/2.8);
		float back = min(max(0.0,local.z),travel)/2.8;
		float past = max(0.0,1.0-travel/2.8+back);
		local.x -= lane * MODEL_MATRIX[2].y * (past*past-now*now-2.0*now*back);
		local.z = min(local.z,travel);
		world += local;
		uv_wake = vec2(t,0.0);
	}
	POSITION = PROJECTION_MATRIX * VIEW_MATRIX * vec4(bent(world),1.0);
}

void fragment() {
	if (floor_light > 0.5) {
		float falloff = max(0.0,1.0-dot(uv_wake,uv_wake));
		ALBEDO = tint * falloff * falloff * falloff;
	} else {
		float t = uv_wake.x;
		ALBEDO = mix(vec3(1.0,0.94,0.79),tint,smoothstep(0.0,0.4,t)) * (1.0-t)*(1.0-0.55*t)*0.68;
	}
	ALPHA = power;
}
