shader_type canvas_item;
// What he sees through his camera: blurry at first. It only covers the frame, and
// not the whole screen, so it stays fast.

uniform sampler2D screen : hint_screen_texture, repeat_disable, filter_linear;
// In pixels of the screen.
uniform float blur = 0.0;

void fragment() {
	vec3 sum = texture(screen, SCREEN_UV).rgb;
	for (int i = 1; i < 20; i++) {
		float turn = float(i) * 2.39996;
		sum += texture(screen, SCREEN_UV + vec2(cos(turn), sin(turn)) * sqrt(float(i) / 20.0) * blur * SCREEN_PIXEL_SIZE).rgb;
	}
	COLOR = vec4(sum / 20.0 * 1.25, 1.0);
}
