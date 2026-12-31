shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled;
// Low-poly flames that lick from side to side. The tips move most.

void vertex() {
	float h = VERTEX.y;
	float phase = VERTEX.x * 9.0 + VERTEX.z * 7.0;
	VERTEX.x += sin(TIME * 7.0 + h * 4.0 + phase) * 0.09 * h;
	VERTEX.z += cos(TIME * 5.3 + h * 5.0 + phase) * 0.07 * h;
	VERTEX.y *= 0.92 + 0.16 * sin(TIME * 9.0 + phase * 1.7);
}

void fragment() {
	ALBEDO = COLOR.rgb * 1.25;
}
