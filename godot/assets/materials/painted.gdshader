shader_type spatial;
render_mode cull_disabled, specular_disabled;
// A building with hand-painted surfaces. `paint` is the picture with all surfaces
// and signs, and `shade` has the soft shadows in the corners. It fades while the
// player is behind it, like the other buildings.

uniform sampler2D paint : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D shade : source_color, filter_linear_mipmap, repeat_disable;
// Half the width and depth of the building, and its height, in meters.
uniform vec3 half_size = vec3(2.0, 3.0, 2.0);
uniform float most_faded : hint_range(0.0, 1.0) = 0.8;
// The porch in front: from the wall to the street, and how high its roof begins.
uniform vec2 porch = vec2(1.76, 3.9);
uniform float porch_roof = 2.2;
// 1 for lit windows and lamps.
uniform float lit : hint_range(0.0, 1.0) = 0.0;

global uniform vec3 player_position;

varying flat float hidden;
varying flat float on_porch;
varying vec3 at;

float dither(vec2 pixel) {
	return fract(52.9829189 * fract(dot(pixel, vec2(0.06711056, 0.00583715))));
}

void vertex() {
	vec3 to_player = player_position - MODEL_MATRIX[3].xyz;
	vec2 local = vec2(dot(to_player, normalize(MODEL_MATRIX[0].xyz)), dot(to_player, normalize(MODEL_MATRIX[2].xyz)));
	float beside = smoothstep(half_size.x + 0.9, half_size.x + 0.2, abs(local.x));
	float before = step(local.y, 0.0);
	// The camera looks down at 45 degrees: the back hides as much as it is tall.
	float behind = smoothstep(-half_size.z - half_size.y + 0.4, -half_size.z - half_size.y + 1.4, local.y);
	// On the porch only the roof above him fades.
	on_porch = smoothstep(half_size.x + 0.3, half_size.x - 0.4, abs(local.x)) * step(0.0, local.y) * smoothstep(porch.y + 0.3, porch.y - 0.2, local.y);
	at = VERTEX;
	hidden = beside * before * behind * most_faded;
}

void fragment() {
	float gone = max(hidden, on_porch * 0.93 * smoothstep(porch_roof, porch_roof + 0.25, at.y) * smoothstep(porch.x, porch.x + 0.19, at.z));
	if (!IN_SHADOW_PASS && gone > 0.01 && dither(FRAGCOORD.xy) < gone) {
		discard;
	}
	vec3 color = texture(paint, UV).rgb * COLOR.rgb * 2.0;
	ALBEDO = color * mix(0.35, 1.0, texture(shade, UV2).r) * (1.0 - lit);
	EMISSION = color * 1.15 * lit;
	ROUGHNESS = 1.0;
}
