shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled;
// The inside of a building. All light is already calculated (blender/make_store.py)
// and saved in `light`, so the phone only looks up two pictures.

uniform sampler2D paint : source_color, filter_linear_mipmap, repeat_disable;
uniform sampler2D light : source_color, filter_linear_mipmap, repeat_disable;
// 1 for things that give light themselves: the fire, the lamps and the fish tank.
uniform float lit : hint_range(0.0, 1.0) = 0.0;
// Where the fire burns, and the corners of the water in the fish tank, in the room.
uniform vec3 fire = vec3(0.0, 0.4, -3.0);
uniform vec4 water = vec4(-5.9, 0.56, -2.7, 1.94);

global uniform vec3 player_position;

varying vec3 at;
varying vec3 guy;
varying flat float flicker;
varying float in_water;

void vertex() {
	// Waves that don't fit together, so the fire never beats like a heart.
	flicker = sin(TIME * 7.3) * 0.4 + sin(TIME * 11.9 + 1.0) * 0.35 + sin(TIME * 17.7 + 2.0) * 0.25;
	in_water = 0.0;
	if (lit > 0.5) {
		vec3 away = VERTEX - fire;
		if (abs(away.x) < 0.7 && abs(away.z) < 0.6 && away.y < 0.9) {
			float high = max(away.y + 0.1, 0.0);
			VERTEX.x += high * 0.16 * sin(TIME * 6.1 + VERTEX.y * 4.0 + VERTEX.x * 9.0);
			VERTEX.y += high * 0.14 * sin(TIME * 8.7 + VERTEX.x * 13.0);
		}
		in_water = step(water.x, VERTEX.x) * step(VERTEX.x, water.z) * step(water.y, VERTEX.y) * step(VERTEX.y, water.w) * step(VERTEX.z, -2.9);
	}
	at = VERTEX;
	guy = player_position - MODEL_MATRIX[3].xyz; // The room is never turned.
}

void fragment() {
	vec2 uv = UV;
	if (in_water > 0.5) {
		uv += vec2(sin(TIME * 1.1 + at.y * 7.0 + at.x * 2.0), 0.6 * sin(TIME * 1.4 + at.x * 5.0)) * 0.0007;
	}
	vec3 color = texture(paint, uv, -0.6).rgb * COLOR.rgb * 2.0;
	if (lit > 0.5) {
		ALBEDO = color * 1.15;
	} else {
		vec3 shine = texture(light, UV2).rgb * 2.0;
		float near_fire = smoothstep(3.4, 0.6, distance(at, fire + vec3(0.0, 0.0, 0.8)));
		shine *= 1.0 + vec3(0.13, 0.08, 0.03) * flicker * near_fire;
		// His soft shadow on the floor.
		if (at.y < 0.12) {
			vec2 feet = (at.xz - guy.xz - vec2(0.06, -0.05)) / vec2(0.5, 0.38);
			shine *= 1.0 - 0.5 * smoothstep(1.0, 0.2, length(feet));
		}
		ALBEDO = color * shine;
	}
}
