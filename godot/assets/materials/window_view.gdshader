shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled;
// The woods behind the windows of a room. It gets dark there too at night.

uniform sampler2D paint : source_color, filter_linear_mipmap, repeat_disable;

global uniform float night;

void fragment() {
	vec3 color = texture(paint, UV, -0.6).rgb;
	ALBEDO = color * mix(vec3(1.08, 1.06, 0.98), vec3(0.07, 0.13, 0.24), night);
}
