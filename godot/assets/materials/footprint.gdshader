shader_type spatial;
render_mode unshaded, depth_draw_never, shadows_disabled, cull_disabled;
// The print of a boot: a sole and a heel with lines in them, pressed into the ground.
// The custom data is when it was made, how clear it is, and which foot it was.

uniform float now = 0.0;
// How long it stays, in seconds. The same as in scripts/footprints.gd.
uniform float stays = 24.0;
uniform vec3 pressed : source_color = vec3(0.07, 0.05, 0.05);

global uniform float dew;

varying flat float clear;

void vertex() {
	float age = now - INSTANCE_CUSTOM.x;
	// In the dew you see every step.
	clear = max(INSTANCE_CUSTOM.y, 0.9 * dew) * smoothstep(stays, stays * 0.4, age);
	VERTEX.x *= INSTANCE_CUSTOM.z;
}

void fragment() {
	// x to the outside of the foot, y to the toes, both about -1 to 1.
	vec2 at = vec2(UV.x * 2.0 - 1.0, UV.y * 2.0 - 1.0);
	float sole = length(vec2((at.x - 0.08 * at.y) / 0.72, (at.y - 0.34) / 0.6));
	float heel = length(vec2((at.x + 0.05) / 0.55, (at.y + 0.62) / 0.33));
	float print = smoothstep(1.0, 0.82, min(sole, heel));
	float lines = 0.75 + 0.25 * step(0.0, sin(at.y * 24.0));
	ALBEDO = pressed;
	ALPHA = print * lines * clear * 0.68;
}
