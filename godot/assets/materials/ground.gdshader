shader_type spatial;
render_mode specular_disabled;
// The forest floor. The mask says how far every spot is from an edge, in the
// channels: path (r), camp clearing (g), road (b) and river (a). 0.5 is the edge.
// The river bed is part of the ground mesh. The water is a separate surface.

uniform sampler2D mask : filter_linear, repeat_disable;
// Drops on the grass: where they are (r), and when each one twinkles (g).
uniform sampler2D dew_drops : filter_linear, repeat_enable;
// Painted strokes of grass (r), needles (g), earth (b) and moss (a). Only for the
// corner of the map west and south of `painted_corner`, until the rest is painted too.
uniform sampler2D paint : filter_linear_mipmap, repeat_enable;
uniform vec2 painted_corner = vec2(-1000.0, 1000.0);
// The colors of the paint, from dark to light. Change these for another season.
uniform vec3 grass_dark : source_color = vec3(0.14, 0.28, 0.2);
uniform vec3 grass_light : source_color = vec3(0.42, 0.59, 0.34);
uniform vec3 floor_dark : source_color = vec3(0.09, 0.17, 0.14);
uniform vec3 floor_light : source_color = vec3(0.33, 0.42, 0.28);
uniform vec3 twigs : source_color = vec3(0.56, 0.34, 0.19);
uniform vec3 moss_dark : source_color = vec3(0.14, 0.25, 0.15);
uniform vec3 moss_light : source_color = vec3(0.41, 0.52, 0.26);
uniform vec3 earth_dark : source_color = vec3(0.3, 0.2, 0.14);
uniform vec3 earth_light : source_color = vec3(0.68, 0.52, 0.35);
uniform vec3 pebbles : source_color = vec3(0.68, 0.66, 0.58);
uniform vec2 mask_from = vec2(0.0);
uniform vec2 mask_size = vec2(1.0);
uniform vec3 moss : source_color = vec3(0.2, 0.32, 0.27);
uniform vec3 needles : source_color = vec3(0.27, 0.3, 0.23);
uniform vec3 clearing : source_color = vec3(0.31, 0.45, 0.33);
uniform vec3 dirt : source_color = vec3(0.5, 0.41, 0.29);
uniform vec3 dirt_edge : source_color = vec3(0.35, 0.29, 0.22);
uniform vec3 asphalt : source_color = vec3(0.26, 0.29, 0.31);
uniform vec3 puddle : source_color = vec3(0.36, 0.47, 0.52);
uniform vec3 sand : source_color = vec3(0.47, 0.47, 0.36);
uniform vec3 bank : source_color = vec3(0.37, 0.31, 0.24);
uniform vec3 bank_stone : source_color = vec3(0.42, 0.4, 0.35);
// The height of the water, in meters.
uniform float water_level = -1.4;

// 1 in the early morning, when the grass is wet.
global uniform float dew;

varying vec2 ground;
varying float height;
varying float flat_up;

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

// The ground in brush strokes. `inside` is how far this spot is inside the path, the
// camp and so on, in meters. The strokes of the paint also make the edges uneven.
vec3 painted_ground(vec4 inside, vec4 strokes, vec4 wide) {
	vec3 grass = mix(grass_dark, grass_light, strokes.r * 0.8 + wide.r * 0.5 - 0.15);
	vec3 under = mix(floor_dark, floor_light, strokes.g * 1.1 + wide.r * 0.4 - 0.1);
	under = mix(under, twigs, smoothstep(0.66, 0.8, strokes.g));
	float cushions = smoothstep(0.18, 0.3, strokes.a) * smoothstep(0.4, 0.5, wide.b + 0.25 * strokes.a);
	under = mix(under, mix(moss_dark, moss_light, strokes.a), cushions);
	vec3 color = mix(under, grass, smoothstep(-0.25, 0.25, inside.g + (strokes.r - 0.45) * 2.4));
	float path = inside.r + (strokes.b - strokes.r) * 0.55;
	color *= mix(1.0, 0.62, smoothstep(-0.42, -0.08, path));
	vec3 earth = mix(earth_dark, earth_light, min(strokes.b, 0.72) * 1.05 + wide.b * 0.5 - 0.2);
	earth = mix(earth, pebbles * (0.3 + 0.75 * strokes.b), smoothstep(0.78, 0.84, strokes.b));
	// Darker at the sides, where nobody walks.
	earth *= mix(0.68, 1.0, smoothstep(0.0, 0.5, path));
	return mix(color, earth, smoothstep(-0.05, 0.05, path));
}

void vertex() {
	ground = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xz;
	height = VERTEX.y;
	flat_up = NORMAL.y;
}

void fragment() {
	// Turns the 0 to 1 values into meters: above 0 is inside.
	vec4 inside = (texture(mask, (ground - mask_from) / mask_size) - 0.5) * 6.0;
	vec4 inside_mask = inside;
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
		wet -= 0.3 * smoothstep(1.3, 2.0, inside.b); // Not on the yellow line,
		wet -= 0.4 * smoothstep(-2.6, -1.4, inside.a); // and not at the bridge.
		color = mix(color, asphalt * 0.72, step(0.86, wet));
		color = mix(color, puddle, step(0.92, wet) * step(0.35, inside.b));
	}
	float painted = smoothstep(0.0, 3.0, min(painted_corner.x - ground.x, ground.y - painted_corner.y));
	vec4 strokes = texture(paint, ground / 6.4);
	// The same picture, very big and turned, so you don't see that it repeats.
	vec4 wide = texture(paint, vec2(ground.y, -ground.x) / 37.0 + 0.3, 3.0);
	if (painted > 0.0 && inside.b <= -0.3) {
		color = mix(color * shade, painted_ground(inside_mask, strokes, wide), painted);
		shade = 1.0;
	}
	if (height < -0.02) {
		// The slope to the river: grass, then sand near the water. Steep spots are
		// earth with stones in them. It all gets darker where it is wet.
		float down = height / water_level + (small - 0.5) * 0.16;
		bool path = inside.r > -0.16 && down < 0.93;
		float light = 0.9 + 0.2 * small;
		if (!path) {
			color = mix(clearing * mix(0.86, 1.0, step(0.4, big)), clearing * 1.12, step(0.3, down));
			color = mix(color, sand, step(0.66, down));
			if (flat_up < 0.9) {
				color = mix(bank, bank_stone, step(0.6, facet(ground + vec2(11.0, 2.2 * height), 0.8)));
				light = 0.86 + 0.28 * small;
			}
		}
		color *= mix(0.6, 1.0, smoothstep(water_level + 0.02, water_level + 0.13, height));
		shade = light;
	}
	if (dew > 0.0 && inside.r < -0.2 && inside.b < -0.35 && height > -1.0) {
		// Silvery grass, with drops that twinkle one by one.
		color = mix(color, vec3(0.5, 0.64, 0.6), dew * (0.1 + 0.12 * step(0.5, small)));
		vec2 drop = texture(dew_drops, ground / 4.8).rg;
		float twinkle = smoothstep(0.1, 1.0, sin(TIME * (0.8 + drop.g * 1.4) + drop.g * 90.0 + ground.x));
		EMISSION = vec3(0.8, 0.95, 1.0) * drop.r * (0.2 + 0.8 * twinkle) * dew;
	}
	ALBEDO = color * shade;
	ROUGHNESS = 1.0;
}
