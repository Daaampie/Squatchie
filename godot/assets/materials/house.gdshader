shader_type spatial;
render_mode cull_disabled, specular_disabled;
// Buildings. They fade while the player is behind them or under their roof.
// Faces painted with alpha 0, such as lit windows, give light.

// Half the width and depth of the building, and its height, in meters.
uniform vec3 half_size = vec3(2.0, 3.0, 2.0);
uniform float most_faded : hint_range(0.0, 1.0) = 0.8;

global uniform vec3 player_position;

varying flat float hidden;

float dither(vec2 pixel) {
	return fract(52.9829189 * fract(dot(pixel, vec2(0.06711056, 0.00583715))));
}

void vertex() {
	vec3 to_player = player_position - MODEL_MATRIX[3].xyz;
	vec2 local = vec2(dot(to_player, normalize(MODEL_MATRIX[0].xyz)), dot(to_player, normalize(MODEL_MATRIX[2].xyz)));
	float beside = smoothstep(half_size.x + 0.9, half_size.x + 0.2, abs(local.x));
	float before = smoothstep(half_size.z + 0.3, half_size.z - 0.4, local.y);
	// The camera looks down at 45 degrees: the back hides as much as it is tall.
	float behind = smoothstep(-half_size.z - half_size.y + 0.4, -half_size.z - half_size.y + 1.4, local.y);
	hidden = beside * before * behind * most_faded;
}

void fragment() {
	if (!IN_SHADOW_PASS && hidden > 0.01 && dither(FRAGCOORD.xy) < hidden) {
		discard;
	}
	float lit = step(COLOR.a, 0.5);
	ALBEDO = COLOR.rgb * (1.0 - lit);
	EMISSION = COLOR.rgb * lit;
	ROUGHNESS = 1.0;
}
