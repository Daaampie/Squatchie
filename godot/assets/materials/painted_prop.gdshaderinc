// A small thing outdoors with the painted surfaces of the store. With FADES, what
// hangs on a tree fades together with that tree: give it the same numbers, and the same
// middle.

uniform sampler2D paint : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform float crown_radius = 1.7;
uniform float crown_height = 0.0;
uniform float most_faded : hint_range(0.0, 1.0) = 0.86;
// 1 for lamps.
uniform float lit : hint_range(0.0, 1.0) = 0.0;

global uniform vec3 player_position;
// 1 on a foggy morning.
global uniform float dew;

varying vec3 spot;

#ifdef FADES
varying flat float hidden;

float dither(vec2 pixel) {
	return fract(52.9829189 * fract(dot(pixel, vec2(0.06711056, 0.00583715))));
}

#endif

void vertex() {
	spot = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
#ifdef FADES
	// The same as in leaves.gdshaderinc.
	hidden = 0.0;
	if (crown_height > 0.0) {
		vec2 away = MODEL_MATRIX[3].xz - player_position.xz;
		float line = 0.7 + max(away.y, 0.0);
		float wide = crown_radius * clamp(1.15 - line / crown_height, 0.0, 1.0) + 1.1;
		float covers = smoothstep(wide + 0.9, wide, abs(away.x));
		covers *= smoothstep(0.0, 0.8, away.y) * smoothstep(crown_height + 0.6, crown_height - 0.6, line);
		hidden = max(covers * most_faded, smoothstep(2.8, 4.8, away.y));
	}
#endif
}

void fragment() {
#ifdef FADES
	if (!IN_SHADOW_PASS && hidden > 0.01 && dither(FRAGCOORD.xy) < hidden) {
		discard;
	}
#endif
	vec3 color = texture(paint, UV).rgb * COLOR.rgb * 2.0;
	// The sheet of morning mist lies at 0.3 meters. Just above it things already get pale,
	// so it doesn't cut them in two.
	float mist = 0.16 * dew * (1.0 - smoothstep(0.3, 0.75, spot.y)) * smoothstep(3.0, 9.0, distance(spot.xz, player_position.xz));
	mist *= step(0.3, spot.y);
	ALBEDO = color * (1.0 - lit) * (1.0 - mist);
	EMISSION = color * 1.15 * lit + vec3(0.55, 0.63, 0.62) * mist;
	ROUGHNESS = 1.0;
}
