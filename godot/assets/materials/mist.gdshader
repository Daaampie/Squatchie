shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, depth_draw_never, fog_disabled;
// Thin mist that drifts between the trunks and stays out of the camp.

uniform sampler2D noise : filter_linear, repeat_enable;
uniform sampler2D mask : filter_linear, repeat_disable;
uniform vec2 mask_from = vec2(0.0);
uniform vec2 mask_size = vec2(1.0);
uniform vec3 color : source_color = vec3(0.75, 0.84, 0.83);
uniform float strength : hint_range(0.0, 1.0) = 0.4;
// The map itself: from x and z, to x and z. Outside it the mist gets thick.
uniform vec4 map_edge = vec4(1.0, 18.5, 84.0, 63.0);
// 1 on a foggy morning: thicker, and also in the camp.
uniform float haze : hint_range(0.0, 1.0) = 0.0;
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
	far = mix(mix(0.25, 0.45, haze), 1.0, far) * smoothstep(1.5, 6.0, distance(player_position.xz, ground));
	ALBEDO = color;
	vec2 out_by = max(map_edge.xy - ground, ground - map_edge.zw);
	float thick = smoothstep(-1.0, 9.0, max(out_by.x, out_by.y));
	float clouds = smoothstep(mix(0.38, 0.2, haze), mix(0.85, 0.75, haze), a * 0.65 + b * 0.35);
	float open = max(smoothstep(1.5, -3.0, camp), haze * 0.75);
	ALPHA = mix(clouds, 1.0, thick * 0.6) * mix(strength * (1.0 + 0.9 * haze), 0.65, thick) * open * far;
}
