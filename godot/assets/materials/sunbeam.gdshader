shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, shadows_disabled, fog_disabled, cull_disabled;
// A beam of light. The size of each beam is in the scale of its instance: how wide, how
// long and how bright.

uniform vec3 color = vec3(0.0);
// Where the sun is, seen from the ground.
uniform vec3 from = vec3(0.0, 1.0, 0.0);

global uniform vec3 player_position;

varying flat float bright;

vec2 on_screen(vec3 spot, mat4 view, mat4 projection) {
	vec4 at = projection * view * vec4(spot, 1.0);
	return at.xy / max(at.w, 0.1) * vec2(projection[1][1] / projection[0][0], 1.0);
}

void vertex() {
	vec3 foot = MODEL_MATRIX[3].xyz;
	vec2 size = vec2(length(MODEL_MATRIX[0].xyz), length(MODEL_MATRIX[1].xyz));
	vec3 side = normalize(cross(from, INV_VIEW_MATRIX[2].xyz));
	// Wider at the bottom than at the top.
	float up = VERTEX.y + 0.5;
	vec3 spot = foot + from * up * size.y + side * VERTEX.x * size.x * mix(1.25, 0.75, up);
	POSITION = PROJECTION_MATRIX * VIEW_MATRIX * vec4(spot, 1.0);
	// Softly gone before a beam comes or goes at the edge, so nothing pops.
	vec2 away = abs(foot.xz - player_position.xz - vec2(0.0, -1.5));
	bright = length(MODEL_MATRIX[2].xyz) * smoothstep(13.5, 10.0, away.x) * smoothstep(9.0, 6.5, away.y);
	// A beam that would lie over him is hardly there, so you always see him well.
	vec2 him = on_screen(player_position + vec3(0.0, 0.9, 0.0), VIEW_MATRIX, PROJECTION_MATRIX);
	vec2 low = on_screen(foot, VIEW_MATRIX, PROJECTION_MATRIX);
	vec2 line = on_screen(foot + from * size.y, VIEW_MATRIX, PROJECTION_MATRIX) - low;
	float there = clamp(dot(him - low, line) / max(dot(line, line), 0.001), 0.0, 1.0);
	bright *= mix(0.15, 1.0, smoothstep(0.12, 0.4, distance(him, low + line * there)));
	// Each one slowly comes and goes, in its own time.
	float own = fract(sin(dot(foot.xz, vec2(12.99, 78.23))) * 437.58);
	bright *= 0.2 + 0.8 * smoothstep(-0.7, 0.9, sin(TIME * mix(0.16, 0.42, own) + own * 50.0));
}

void fragment() {
	float across = 1.0 - abs(UV.x * 2.0 - 1.0);
	float streaks = 0.75 + 0.25 * sin(UV.x * 17.0 + bright * 40.0);
	float along = smoothstep(0.0, 0.5, UV.y) * smoothstep(1.0, 0.55, UV.y);
	ALBEDO = color * (bright * across * across * (3.0 - 2.0 * across) * streaks * along);
}
