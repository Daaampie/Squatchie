shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, shadows_disabled, fog_disabled, cull_disabled;
// A firefly: a tiny light with a soft glow, which wanders around its spot, blinks
// slowly, and flies up a bit when he comes close.

uniform vec3 color : source_color = vec3(0.78, 1.0, 0.3);

global uniform float night;
global uniform vec3 player_position;

varying flat float bright;

void vertex() {
	vec3 home = MODEL_MATRIX[3].xyz;
	float size = length(MODEL_MATRIX[0].xyz);
	float own = fract(sin(dot(home.xz, vec2(12.9898, 78.233))) * 43758.5453);
	float t = TIME * (0.35 + 0.3 * own) + own * 50.0;
	vec3 at = home + vec3(sin(t) + 0.5 * sin(t * 2.3), 0.35 * sin(t * 1.7), cos(t * 0.8) + 0.5 * sin(t * 1.9)) * 0.55;
	vec2 away = at.xz - player_position.xz;
	float shy = smoothstep(1.6, 0.3, length(away));
	at.xz += normalize(away + 0.001) * shy * 0.9;
	at.y += shy * 0.5;
	// On for a moment, then out.
	bright = smoothstep(0.1, 0.75, sin(TIME * (0.9 + own) + own * 40.0)) * smoothstep(0.45, 0.9, night) * step(0.01, size);
	vec3 middle = (VIEW_MATRIX * vec4(at, 1.0)).xyz;
	// One that is out is not drawn at all.
	POSITION = PROJECTION_MATRIX * vec4(middle + vec3(VERTEX.xy * size, 0.0) * step(0.01, bright), 1.0);
}

void fragment() {
	float glow = max(1.0 - length(UV - 0.5) * 2.0, 0.0);
	ALBEDO = mix(color, vec3(1.0, 1.0, 0.8), smoothstep(0.8, 0.95, glow));
	ALPHA = (glow * glow * 0.4 + smoothstep(0.78, 0.9, glow)) * bright;
}
