shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, shadows_disabled, fog_disabled, cull_disabled;
// A round glow that always faces the camera. By day it is gone.

uniform vec3 color : source_color = vec3(1.0, 0.62, 0.24);
uniform float strength = 0.4;

global uniform float night;

void vertex() {
	vec3 middle = (MODELVIEW_MATRIX * vec4(0.0, 0.0, 0.0, 1.0)).xyz;
	// Without any glow there is nothing to draw.
	POSITION = PROJECTION_MATRIX * vec4(middle + vec3(VERTEX.xy, 0.0) * step(0.02, night), 1.0);
}

void fragment() {
	float away = length(UV - 0.5) * 2.0;
	float glow = max(1.0 - away, 0.0);
	ALBEDO = color;
	ALPHA = glow * glow * strength * night;
}
