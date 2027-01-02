// Trees and plants in brush strokes. `paint` is grey where the model gives the color,
// so the season is easy to change. They sway a little. With FADES, a tree fades while it
// stands between the camera and the player. The camera never turns, so "in front" is always
// +z. Fading costs a phone a lot for every tree, so scripts/forest.gd only gives it to
// the few trees that need it.

uniform sampler2D paint : source_color, filter_linear_mipmap, repeat_disable;
// How wide and tall the plant is before scaling. 0 tall means: never fade.
uniform float crown_radius = 1.7;
uniform float crown_height = 0.0;
uniform float sway = 0.012;
uniform float most_faded : hint_range(0.0, 1.0) = 0.86;

global uniform vec3 player_position;
global uniform float dew;

#ifdef FADES
varying flat float hidden;

float dither(vec2 pixel) {
	return fract(52.9829189 * fract(dot(pixel, vec2(0.06711056, 0.00583715))));
}
#endif

void vertex() {
	vec3 root = MODEL_MATRIX[3].xyz;
	float size = length(MODEL_MATRIX[1].xyz);
	float wave = sin(TIME * 1.3 + root.x * 0.7 + root.z * 0.5) + 0.5 * sin(TIME * 2.9 + root.x);
	VERTEX.x += wave * sway * VERTEX.y * VERTEX.y * 0.3;

#ifdef FADES
	hidden = 0.0;
	if (crown_height > 0.0) {
		vec2 away = root.xz - player_position.xz;
		// The view to the player rises about 1 meter for every meter closer.
		float line = 0.7 + max(away.y, 0.0);
		float tall = crown_height * size;
		float wide = crown_radius * size * clamp(1.15 - line / tall, 0.0, 1.0) + 1.1;
		float covers = smoothstep(wide + 0.9, wide, abs(away.x));
		covers *= smoothstep(0.0, 0.8, away.y) * smoothstep(tall + 0.6, tall - 0.6, line);
		hidden = covers * most_faded;
		// Trees below the edge of the screen would only stick their tops in view.
		hidden = max(hidden, smoothstep(2.8, 4.8, away.y));
	}
#endif
}

void fragment() {
#ifdef FADES
	if (!IN_SHADOW_PASS && hidden > 0.01 && dither(FRAGCOORD.xy) < hidden) {
		discard;
	}
#endif
	// A silvery layer of dew in the early morning, most on what is low.
	ALBEDO = mix(texture(paint, UV).rgb * COLOR.rgb * 2.0, vec3(0.5, 0.64, 0.6), dew * (crown_height > 0.0 ? 0.06 : 0.2));
	ROUGHNESS = 1.0;
}
