uniform float dim = 1.0;
uniform float few = 1.0;
// Extend the tapered tail and its jet together.
float nozzle_z(float lane, float heavy_flag) {
	return lane != 0.0 && heavy_flag < 0.5 ? 0.325 : 0.25;
}

// Shared by the shell, exhaust and light on the stones. Use travelled
// distance for motion so pausing also freezes the plume.
void round_frame(vec4 data, mat4 model, out vec3 origin, out vec2 axis,
		out float wide, out float len, out float profile, out vec3 glow) {
	int shape = int(data.z / 64.0);
	// Rune profiles take priority over the keeper's ordinary ammunition.
	int gun = int(mod(data.z,8.0));
	if (shape == 0 && gun > 0) shape = 11 + gun;
	profile = float(shape);
	int dye = int(mod(data.z,64.0) / 8.0);
	vec3 hot = vec3(1.0,0.46,0.075);
	if (shape == 1 || shape == 8) hot = vec3(0.18,0.94,0.93);
	if (shape == 6) hot = vec3(0.34,0.70,1.0);
	if (shape == 10 || shape == 4) hot = vec3(1.0,0.72,0.12);
	if (shape >= 11) {
		if (gun == 1) hot = vec3(1.0,0.27,0.055);
		if (gun == 2) hot = vec3(0.12,1.0,0.74);
		if (gun == 3) hot = vec3(1.0,0.12,0.035);
		if (gun == 4) hot = vec3(0.32,0.78,1.0);
	}
	if (dye == 1) hot = vec3(1.0,0.19,0.035);
	if (dye == 2) hot = vec3(0.44,1.0,0.16);
	if (dye == 3) hot = vec3(0.22,0.62,1.0);
	if (dye == 4) hot = vec3(0.84,0.30,1.0);
	if (dye == 5) hot = vec3(0.15,1.0,0.86);
	glow = mix(hot,vec3(0.65,0.48,1.0),data.y*0.75);
	origin = model[3].xyz;
	float travel = data.w;
	wide = clamp(model[0].x * 0.54, 0.105, mix(0.155,0.24,few));
	float lane = model[0].y;
	if (lane != 0.0) wide *= mix(0.68,0.83,1.0-few);
	wide *= 1.0 + 0.35*data.x;
	len = clamp(model[1].x * 0.8,wide*4.2,wide*6.6);
	float yaw = model[2].x;
	if (shape == 2 || shape == 3 || shape == 9) len = wide*2.8;
	if (shape == 12) wide *= 0.73;
	if (shape == 14) { wide *= 1.27; len = wide*4.2; }
	if (shape == 15) len *= 1.23;
	// Leave daylight between the closely spaced shells of a burst.
	float gap = model[1].z;
	if (gap > 0.0 && data.x < 0.5) {
		wide = min(wide, max(0.095, gap*0.155));
		len = min(len, gap*0.65);
	}
	// Leave a clear sight line through the outer ranks. Preserve length
	// so the side rounds read as darts as they leave the barrel.
	if (lane != 0.0 && data.x < 0.5) {
		wide *= mix(0.77,0.94,few);
		if (gap <= 0.0) len *= 1.18;
	}
	// Raise the main barrels clear of parallel side shots. Return to the
	// shared impact plane near a crowd or as the round reaches the boss.
	float barrel = model[1].y;
	if (barrel != 0.0) {
		float lift = smoothstep(0.0,2.0,travel)*(1.0-smoothstep(5.0,12.0,travel));
		origin.y += 0.36*lift*model[2].y;
		wide *= 0.72;
		len *= 0.86;
		lane = barrel;
	}
	// Rotate rigid rounds along the tangent as they peel off from
	// the barrel. Once the fan opens each side lane is parallel.
	if (lane != 0.0) {
		float remaining = max(0.0,1.0-travel/2.8);
		lane *= model[2].y;
		origin.x -= lane*remaining*remaining;
		yaw += (2.0/2.8)*lane*remaining;
		float scale = mix(1.0,0.48,remaining*model[2].y);
		wide *= scale;
		len *= scale;
	}
	axis = normalize(vec2(1.0,yaw));
}

// A rising round points nose up (-Z), with its jet below the nozzle.
vec3 orient_round(vec3 local, vec2 axis, float slope) {
	vec2 pitch = normalize(vec2(1.0, slope * axis.x));
	local.yz = mat2(pitch, vec2(-pitch.y,pitch.x)) * local.yz;
	local.xz = mat2(axis, vec2(-axis.y,axis.x)) * local.xz;
	return local;
}
