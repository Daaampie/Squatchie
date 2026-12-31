shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, depth_draw_never, fog_disabled;
// Thin mist that drifts between the trunks and stays out of the camp.

uniform sampler2D noise : filter_linear, repeat_enable;
uniform sampler2D mask : filter_linear, repeat_disable;
uniform vec2 mask_from = vec2(0.0);
uniform vec2 mask_size = vec2(1.0);
uniform vec3 color : source_color = vec3(0.75, 0.84, 0.83);
uniform float strength : hint_range(0.0, 1.0) = 0.4;
uniform vec2 drift = vec2(0.012, 0.004);

global uniform vec3 player_position;

varying vec2 ground;

void vertex() {
	ground = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xz;
}

void fragment() {
	float a = texture(noise, ground / vec2(34.0, 21.0) + TIME * drift).r;
	float b = texture(noise, ground / vec2(17.0, 12.0) - TIME * drift * 1.7).r;
	float camp = (texture(mask, (ground - mask_from) / mask_size).g - 0.5) * 6.0;
	// Thinner close to the camera, so it never hides him or what is near him.
	float far = smoothstep(player_position.z + 3.0, player_position.z - 9.0, ground.y);
	far = mix(0.25, 1.0, far) * smoothstep(1.5, 6.0, distance(player_position.xz, ground));
	ALBEDO = color;
	ALPHA = smoothstep(0.38, 0.85, a * 0.65 + b * 0.35) * strength * smoothstep(1.5, -3.0, camp) * far;
}
