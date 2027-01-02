shader_type spatial;
render_mode specular_disabled;
// The river: clear water over a painted bed. Nothing here is really see-through, because
// that costs a phone a lot. The stones on the bed are drawn on the water itself, a bit
// shifted, so they seem to lie deeper. The UVs follow the stream in meters.

// How far every spot is from the bank (a), just like for the ground.
uniform sampler2D mask : filter_linear, repeat_disable;
uniform vec2 mask_from = vec2(0.0);
uniform vec2 mask_size = vec2(1.0);
// Strokes that float along (r), the web of light (g) and the stones on the bed (b).
uniform sampler2D paint : filter_linear_mipmap, repeat_enable;
// Where the water breaks on rocks.
uniform sampler2D breaks : filter_linear, repeat_disable;
uniform vec3 deep_water : source_color = vec3(0.055, 0.31, 0.4);
uniform vec3 shallow_water : source_color = vec3(0.35, 0.62, 0.6);
uniform vec3 bed_dark : source_color = vec3(0.16, 0.17, 0.13);
uniform vec3 bed_light : source_color = vec3(0.86, 0.8, 0.6);
uniform vec3 shine : source_color = vec3(0.55, 0.76, 0.76);
uniform vec3 foam : source_color = vec3(0.86, 0.93, 0.9);
// How fast it flows, in meters per second.
uniform float speed = 0.55;

global uniform float night;

varying vec2 ground;

void vertex() {
	ground = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xz;
}

void fragment() {
	vec2 spot = (ground - mask_from) / mask_size;
	// Meters from the bank.
	float away = (texture(mask, spot).a - 0.5) * 6.0;
	float flow = UV.y - TIME * speed;
	// Two layers of strokes at different speeds, so it never looks like a moving picture.
	float slow = texture(paint, vec2(UV.x, flow) / vec2(4.3, 6.5)).r;
	float fast = texture(paint, vec2(UV.x + 1.7, flow * 1.0 - TIME * 0.35) / vec2(2.9, 5.0)).r;
	float ripple = slow + fast - 0.9;

	float depth = 0.5 * smoothstep(0.0, 1.1, away) + 0.45 * smoothstep(0.7, 2.9, away);
	// Deeper things shift when the camera moves, and ripples bend them.
	vec3 eye = (INV_VIEW_MATRIX * vec4(VIEW, 0.0)).xyz;
	vec2 bed_at = ground - eye.xz / max(eye.y, 0.35) * depth * 0.75 + vec2(ripple, -ripple) * 0.1 * depth;
	float stones = texture(paint, bed_at / 3.6).b;
	vec3 bed = mix(bed_dark, bed_light, stones);
	// The sun draws a slowly moving web on the bed.
	vec2 drift = vec2(sin(TIME * 0.5 + ground.y * 0.6), cos(TIME * 0.43 + ground.x * 0.6)) * 0.16;
	float web = texture(paint, bed_at / 4.4 + drift).g;
	bed *= 1.0 + 0.9 * web * (1.0 - night) * smoothstep(1.3, 0.2, depth);

	float murky = 1.0 - exp(-depth * 1.35);
	vec3 color = mix(bed * mix(vec3(1.0), shallow_water * 1.5, min(depth * 2.0, 1.0)), deep_water, murky);
	// Light strokes on the surface, and darker ones between them.
	color *= 1.0 + 0.22 * ripple;
	color = mix(color, shine, smoothstep(0.72, 1.0, slow * 0.55 + fast * 0.55) * (0.5 - 0.33 * night));

	// Foam laps against the bank in broken strokes, and breaks on the rocks.
	float lap = 0.04 + 0.05 * sin(ground.x * 1.3 + ground.y * 0.9 + TIME * 1.1) + 0.34 * (fast - 0.38);
	float broken = texture(breaks, spot).r;
	float white = max(smoothstep(0.05, -0.02, away - lap) * smoothstep(0.1, 0.5, slow + 0.25 * sin(ground.x * 0.8 - ground.y * 1.1 + TIME * 0.5)) * 0.85, smoothstep(0.42, 0.66, broken * (0.25 + 1.3 * fast)));
	ALBEDO = mix(color, foam, white * 0.75);
	// The moon glitters on the strokes.
	EMISSION = vec3(0.3, 0.5, 0.8) * night * smoothstep(0.75, 1.0, slow * 0.55 + fast * 0.55) * 0.2;
	ROUGHNESS = 1.0;
}
