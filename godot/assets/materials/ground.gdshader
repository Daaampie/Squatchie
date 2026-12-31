shader_type spatial;
render_mode specular_disabled;
// The forest floor. The mask says how far every spot is from an edge, in the
// channels: path (r), camp clearing (g), road (b) and water (a). 0.5 is the edge.

uniform sampler2D mask : filter_linear, repeat_disable;
uniform vec2 mask_from = vec2(0.0);
uniform vec2 mask_size = vec2(1.0);
uniform vec3 moss : source_color = vec3(0.2, 0.32, 0.27);
uniform vec3 needles : source_color = vec3(0.27, 0.3, 0.23);
uniform vec3 clearing : source_color = vec3(0.31, 0.45, 0.33);
uniform vec3 dirt : source_color = vec3(0.5, 0.41, 0.29);
uniform vec3 dirt_edge : source_color = vec3(0.35, 0.29, 0.22);
uniform vec3 asphalt : source_color = vec3(0.26, 0.29, 0.31);
uniform vec3 puddle : source_color = vec3(0.36, 0.47, 0.52);
uniform vec3 water : source_color = vec3(0.24, 0.45, 0.5);
uniform vec3 sand : source_color = vec3(0.47, 0.47, 0.36);

varying vec2 ground;

float hash(vec2 p) {
	p = fract(p * vec2(0.1031, 0.1137));
	p += dot(p, p.yx + 33.33);
	return fract((p.x + p.y) * p.x * 7.13);
}

// Uneven triangles, so flat ground still looks folded like the models.
float facet(vec2 p, float size) {
	p /= size;
	p += 0.35 * vec2(sin(p.y * 1.7 + 0.6 * sin(p.x * 1.1)), sin(p.x * 1.9 + 0.7 * sin(p.y * 0.9)));
	vec2 skewed = vec2(p.x + p.y * 0.5, p.y * 0.866);
	vec2 cell = floor(skewed);
	vec2 inside = skewed - cell;
	return hash(cell + (inside.x + inside.y > 1.0 ? vec2(57.0, 13.0) : vec2(0.0)));
}

void vertex() {
	ground = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xz;
}

void fragment() {
	// Turns the 0 to 1 values into meters: above 0 is inside.
	vec4 inside = (texture(mask, (ground - mask_from) / mask_size) - 0.5) * 6.0;
	float small = facet(ground, 0.9);
	float big = facet(ground + 40.0, 3.4);
	inside.rgb += (small - 0.5) * vec3(0.22, 0.7, 0.08);

	vec3 color = mix(moss, needles, step(0.62, big));
	color = mix(color, clearing, step(0.0, inside.g));
	color = mix(color, clearing * 1.13, step(1.5, inside.g) * step(0.35, big));
	color = mix(color, dirt_edge, step(-0.16, inside.r));
	color = mix(color, dirt, step(0.06, inside.r));
	color = mix(color, dirt_edge, step(-0.3, inside.b));
	float shade = 0.9 + 0.2 * small;
	if (inside.b > 0.0) {
		color = asphalt;
		shade = 0.96 + 0.08 * small;
		vec2 bent = ground + 0.35 * vec2(sin(ground.y * 3.1), sin(ground.x * 2.3)) + 0.16 * small;
		float wet = sin(bent.x * 0.83 + 1.0) * sin(bent.y * 1.9 + bent.x * 0.4);
		color = mix(color, asphalt * 0.72, step(0.86, wet));
		color = mix(color, puddle, step(0.92, wet) * step(0.35, inside.b));
	}
	bool road = inside.b > -0.3;
	color = mix(color, sand, road ? 0.0 : step(-0.9, inside.a));
	if (inside.a > 0.0 && !road) {
		float ripple = sin(ground.x * 1.6 + ground.y * 2.3 + sin(ground.y * 1.1 - TIME * 0.7) * 1.5 - TIME * 1.1);
		color = mix(water, water * 1.45, step(0.86, ripple));
		shade = 1.0 - 0.25 * smoothstep(0.0, 2.2, inside.a);
	}
	ALBEDO = color * shade;
	ROUGHNESS = 1.0;
}
