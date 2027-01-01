shader_type spatial;
render_mode cull_disabled, specular_disabled;
// A small thing outdoors with the painted surfaces of the store. What hangs on a
// tree fades together with that tree: give it the same numbers, and the same middle.

uniform sampler2D paint : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform float crown_radius = 1.7;
uniform float crown_height = 0.0;
uniform float most_faded : hint_range(0.0, 1.0) = 0.86;
// 1 for lamps.
uniform float lit : hint_range(0.0, 1.0) = 0.0;

global uniform vec3 player_position;

varying flat float hidden;

float dither(vec2 pixel) {
	return fract(52.9829189 * fract(dot(pixel, vec2(0.06711056, 0.00583715))));
}

// The same as in leaves.gdshader.
void vertex() {
	hidden = 0.0;
	if (crown_height > 0.0) {
		vec2 away = MODEL_MATRIX[3].xz - player_position.xz;
		float line = 0.7 + max(away.y, 0.0);
		float wide = crown_radius * clamp(1.15 - line / crown_height, 0.0, 1.0) + 1.1;
		float covers = smoothstep(wide + 0.9, wide, abs(away.x));
		covers *= smoothstep(0.0, 0.8, away.y) * smoothstep(crown_height + 0.6, crown_height - 0.6, line);
		hidden = max(covers * most_faded, smoothstep(2.8, 4.8, away.y));
	}
}

void fragment() {
	if (!IN_SHADOW_PASS && hidden > 0.01 && dither(FRAGCOORD.xy) < hidden) {
		discard;
	}
	vec3 color = texture(paint, UV).rgb * COLOR.rgb * 2.0;
	ALBEDO = color * (1.0 - lit);
	EMISSION = color * 1.15 * lit;
	ROUGHNESS = 1.0;
}
