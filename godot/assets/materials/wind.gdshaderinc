// Gusts of wind that travel over the whole forest, from 0 to 1. The plants and the
// ground both use this, so you see the same gust pass through the grass.
float gust(vec2 at, float time) {
	return smoothstep(0.1, 1.0, sin(at.x * 0.3 + at.y * 0.14 - time * 1.15 + 1.4 * sin(at.y * 0.19 + time * 0.16)));
}
