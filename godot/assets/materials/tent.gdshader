shader_type spatial;
render_mode cull_disabled, specular_disabled;
// The tent. At night a lamp inside shines through the canvas.

uniform vec3 lamp : source_color = vec3(1.0, 0.62, 0.26);

global uniform float night;

varying vec3 place;

void vertex() {
	place = VERTEX;
}

void fragment() {
	// Only the canvas, not the ropes, or the boots in front of it.
	float canvas = step(abs(place.x), 1.6) * step(place.z, 1.6);
	canvas *= 1.0 - step(1.17, place.z) * step(place.y, 0.4);
	// Brightest around the lamp. The ridge and the corners stay darker.
	float near = 1.0 - smoothstep(0.2, 1.9, distance(place, vec3(0.0, 0.7, 0.0)) - 0.4);
	ALBEDO = COLOR.rgb;
	EMISSION = COLOR.rgb * lamp * canvas * (0.12 + 0.95 * near) * night;
	ROUGHNESS = 1.0;
}
