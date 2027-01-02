shader_type spatial;
render_mode specular_disabled;
// The forest floor. The mask says how far every spot is from an edge, in the
// channels: path (r), camp clearing (g), road (b) and river (a). 0.5 is the edge.
// The river bed is part of the ground mesh. The water is a separate surface.

#include "wind.gdshaderinc"

uniform sampler2D mask : filter_linear, repeat_disable;
// Drops on the grass: where they are (r), and when each one twinkles (g).
uniform sampler2D dew_drops : filter_linear, repeat_enable;
// Painted strokes of grass (r), needles (g), earth (b) and moss (a).
uniform sampler2D paint : filter_linear_mipmap, repeat_enable;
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
uniform vec3 asphalt_dark : source_color = vec3(0.19, 0.21, 0.23);
uniform vec3 asphalt_light : source_color = vec3(0.36, 0.38, 0.38);
uniform vec3 puddle : source_color = vec3(0.36, 0.47, 0.52);
uniform vec3 sand_dark : source_color = vec3(0.36, 0.33, 0.23);
uniform vec3 sand_light : source_color = vec3(0.64, 0.6, 0.43);
uniform vec3 stone_dark : source_color = vec3(0.24, 0.27, 0.28);
uniform vec3 stone_light : source_color = vec3(0.56, 0.56, 0.5);
// The height of the water, in meters.
uniform float water_level = -1.4;

// 1 in the early morning, when the grass is wet.
global uniform float dew;

varying vec2 ground;
varying float height;
varying float flat_up;

// The ground in brush strokes. `inside` is how far this spot is inside the path, the
// camp and so on, in meters. The strokes of the paint also make the edges uneven.
vec3 painted_ground(vec4 inside, vec4 strokes, vec4 wide, float windy) {
	vec3 grass = mix(grass_dark, grass_light, strokes.r * 0.8 + wide.r * 0.5 - 0.15);
	// A gust turns the light side of the grass up.
	grass *= 1.0 + 0.3 * windy * strokes.r;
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

// The road, with puddles that reflect the sky.
vec3 painted_road(vec4 inside, vec4 strokes, vec4 wide) {
	vec3 color = mix(asphalt_dark, asphalt_light, min(strokes.b, 0.75) * 0.8 + wide.r * 0.5 - 0.1);
	vec2 bent = ground + 0.35 * vec2(sin(ground.y * 3.1), sin(ground.x * 2.3)) + 0.3 * strokes.r;
	float wet = sin(bent.x * 0.83 + 1.0) * sin(bent.y * 1.9 + bent.x * 0.4);
	wet -= 0.3 * smoothstep(1.3, 2.0, inside.b); // Not on the yellow line,
	wet -= 0.4 * smoothstep(-2.6, -1.4, inside.a); // and not at the bridge.
	color *= mix(1.0, 0.72, smoothstep(0.82, 0.88, wet));
	return mix(color, puddle * (0.8 + 0.4 * strokes.r), smoothstep(0.91, 0.925, wet) * step(0.35, inside.b));
}

// The slope to the river: grass, then sand near the water. Steep spots are earth with
// stones in them. `down` is 0 at the top and 1 at the water.
vec3 painted_bank(vec4 strokes, vec4 wide, float down) {
	vec3 grass = mix(grass_dark, grass_light, strokes.r * 0.8 + wide.r * 0.5 - 0.15);
	vec3 sand = mix(sand_dark, sand_light, min(strokes.b, 0.74) * 1.1 + wide.b * 0.5 - 0.25);
	sand = mix(sand, pebbles * (0.3 + 0.75 * strokes.b), smoothstep(0.78, 0.84, strokes.b));
	vec3 color = mix(grass, sand, smoothstep(0.62, 0.68, down + (strokes.r - 0.45) * 0.3));
	vec3 earth = mix(earth_dark, earth_light, strokes.b * 0.8 - 0.1);
	vec3 stone = mix(stone_dark, stone_light, strokes.r * 1.2 - 0.1);
	vec3 steep = mix(earth, stone, smoothstep(0.47, 0.51, wide.g + 0.35 * strokes.g));
	return mix(color, steep, smoothstep(0.92, 0.88, flat_up));
}

void fragment() {
	// Turns the 0 to 1 values into meters: above 0 is inside.
	vec4 inside = (texture(mask, (ground - mask_from) / mask_size) - 0.5) * 6.0;
	vec4 strokes = texture(paint, ground / 6.4);
	// The same picture, very big and turned, so you don't see that it repeats.
	vec4 wide = texture(paint, vec2(ground.y, -ground.x) / 37.0 + 0.3, 3.0);
	vec3 color = painted_ground(inside, strokes, wide, gust(ground, TIME));
	float road = inside.b + (strokes.b - 0.45) * 0.25;
	color = mix(color, mix(earth_dark, earth_light, strokes.b * 0.7), smoothstep(-0.34, -0.26, road));
	if (road > -0.03) {
		color = mix(color, painted_road(inside, strokes, wide), smoothstep(-0.03, 0.03, road));
	}
	if (height < -0.02) {
		float down = height / water_level;
		// The path goes on until it is almost at the water.
		float path = smoothstep(-0.05, 0.05, inside.r + (strokes.b - strokes.r) * 0.55) * step(down, 0.93);
		color = mix(painted_bank(strokes, wide, down), color, path);
		// Darker where it is wet.
		color *= mix(0.6, 1.0, smoothstep(water_level + 0.02, water_level + 0.13, height));
	}
	// Dew lies on the grass only, and gets less towards the earth and the road.
	float wet = dew * smoothstep(0.05, -0.75, inside.r + (strokes.b - strokes.r) * 0.55) * smoothstep(-0.3, -0.8, road);
	if (wet > 0.0 && height > -1.0) {
		// Silvery grass, with drops that twinkle one by one.
		color = mix(color, vec3(0.5, 0.64, 0.6), wet * (0.08 + 0.18 * strokes.r));
		vec2 drop = texture(dew_drops, ground / 4.8).rg;
		float twinkle = smoothstep(0.1, 1.0, sin(TIME * (0.8 + drop.g * 1.4) + drop.g * 90.0 + ground.x));
		EMISSION = vec3(0.8, 0.95, 1.0) * drop.r * (0.2 + 0.8 * twinkle) * wet;
	}
	ALBEDO = color;
	ROUGHNESS = 1.0;
}
