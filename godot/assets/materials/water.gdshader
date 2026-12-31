shader_type spatial;
render_mode specular_disabled;
// The river. It lies lower than the ground, so the banks show around it.
// The mask (a) says how far every spot is from the bank, just like for the ground.

uniform sampler2D mask : filter_linear, repeat_disable;
uniform vec2 mask_from = vec2(0.0);
uniform vec2 mask_size = vec2(1.0);
uniform vec3 water : source_color = vec3(0.24, 0.45, 0.5);
uniform vec3 foam : source_color = vec3(0.5, 0.68, 0.69);
// How far from the bank the water starts, in meters.
uniform float shore = 0.45;

varying vec2 ground;

void vertex() {
	ground = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xz;
}

void fragment() {
	float deep = (texture(mask, (ground - mask_from) / mask_size).a - 0.5) * 6.0 - shore;
	float ripple = sin(ground.x * 1.6 + ground.y * 2.3 + sin(ground.y * 1.1 - TIME * 0.7) * 1.5 - TIME * 1.1);
	vec3 color = mix(water, water * 1.45, step(0.86, ripple));
	color *= 1.0 - 0.28 * smoothstep(0.0, 2.0, deep);
	// A thin line of foam that laps against the bank.
	float lap = 0.09 + 0.05 * sin(ground.x * 2.7 + ground.y * 1.9 + TIME * 1.2) + 0.03 * sin(ground.x * 6.1 - ground.y * 4.7);
	ALBEDO = mix(color, foam, step(deep, lap));
	ROUGHNESS = 1.0;
}
