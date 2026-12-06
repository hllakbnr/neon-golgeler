// Çayır rengi: arazi ve çimen aynı fonksiyonu kullanır, böylece çimen biterken zeminle birleşir.
// Büyük yumuşak lekeler: gölgeli/serin yeşil ↔ güneşli sarımsı yeşil (LEGO Fortnite çayırları).
float c_hash(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float c_noise(vec2 p) {
	vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f);
	return mix(mix(c_hash(i), c_hash(i + vec2(1, 0)), f.x), mix(c_hash(i + vec2(0, 1)), c_hash(i + vec2(1, 1)), f.x), f.y);
}
float c_fbm(vec2 p) { return c_noise(p) * 0.55 + c_noise(p * 2.1 + 7.3) * 0.3 + c_noise(p * 4.3 + 2.1) * 0.15; }

vec3 cayir_renk(vec3 c, vec2 xz) {
	float l = clamp((c_fbm(xz * 0.011) - 0.5) * 2.4 + 0.5, 0.0, 1.0);
	float l2 = c_fbm(xz * 0.07 + 5.0);
	vec3 deep = c * vec3(0.60, 0.80, 0.80);
	vec3 warm = c * vec3(1.5, 1.28, 0.48);
	vec3 r = mix(deep, c, smoothstep(0.28, 0.5, l));
	r = mix(r, warm, smoothstep(0.5, 0.72, l) * 0.9);
	r *= mix(0.92, 1.07, l2);
	return r * vec3(0.92, 0.9, 0.86);
}

// kuru/turuncu uçlu ot lekeleri (0..1)
float cayir_kuru(vec2 xz) {
	return smoothstep(0.6, 0.74, c_fbm(xz * 0.045 + 31.0));
}
