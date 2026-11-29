shader_type spatial;
// Kıta arazisi: renk köşe renginden (biyom: çimen/kum/çöl/kaya/kar), dünya-konumlu ayrıntı.
// a kanalı = kaya oranı; ayrıca dik yamaçlar piksel başına kayaya döner (katman çizgili).
// Geniş ölçekli açık/koyu lekeler çayırlara canlılık verir; kar yalnızca düz yerlere tutunur.
uniform sampler2D grass_tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform bool has_grass = false;
uniform sampler2D rock_tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform bool has_rock = false;
varying vec3 wpos;
varying vec4 vcol;
varying vec3 wnrm;

float hash(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float noise(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), f.x), f.y); }

void vertex() {
	wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	wnrm = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
	vcol = COLOR;
}

void fragment() {
	vec3 base = vcol.rgb;
	float l = dot(base, vec3(0.299, 0.587, 0.114));
	float sat = max(base.r, max(base.g, base.b)) - min(base.r, min(base.g, base.b));
	base = mix(vec3(l), base, 1.22);                               // biraz daha canlı
	float n1 = noise(wpos.xz * 0.010);
	float n2 = noise(wpos.xz * 0.055);
	float n3 = noise(wpos.xz * 0.45);
	float n4 = noise(wpos.xz * 2.3);
	float greenish = clamp((base.g - max(base.r, base.b)) * 6.0, 0.0, 1.0);
	float sandy = clamp((base.r - base.b) * 2.5, 0.0, 1.0) * (1.0 - greenish);
	// geniş ölçekli lekeler (çayırda açık-koyu yamalar)
	vec3 col = base * (0.80 + 0.26 * n1 + 0.14 * n2);
	// çimen ayrıntısı
	vec3 gd = vec3(0.86 + 0.26 * n3) * (0.92 + 0.14 * n4);
	if (has_grass) { gd = mix(gd, texture(grass_tex, wpos.xz * 0.12).rgb / vec3(0.32, 0.42, 0.2) * 0.55, 0.55); }
	col = mix(col, col * gd, greenish);
	// kum dalgacıkları
	col *= mix(1.0, 0.92 + 0.1 * sin(wpos.x * 0.32 + wpos.z * 0.21 + n2 * 6.0), sandy * 0.7);
	// kaya: köşe alfası ya da dik yamaç
	float slope = 1.0 - clamp(wnrm.y, 0.0, 1.0);
	float rk = clamp(max(vcol.a, smoothstep(0.30, 0.52, slope + (n3 - 0.5) * 0.08)), 0.0, 1.0);
	vec3 rockc = mix(vec3(0.46, 0.44, 0.42), base, clamp(vcol.a + sat * 1.5, 0.25, 0.9));
	float strata = 0.95 + 0.05 * sin(wpos.y * 0.6 + n2 * 9.0) * n1 + 0.18 * (noise(vec2(wpos.x + wpos.z, wpos.y * 1.5) * 0.18) - 0.5) + 0.1 * (n3 - 0.5);
	vec3 rockd = vec3(strata * (0.9 + 0.2 * n4));
	if (has_rock) { rockd *= texture(rock_tex, vec2(wpos.x + wpos.z, wpos.y) * 0.05).rgb * 1.5; }
	col = mix(col, rockc * rockd, rk * 0.88);
	// kar: parlak ve renksiz zemin; dik yamaçta kaya görünür
	float snow = smoothstep(0.80, 0.9, l) * (1.0 - smoothstep(0.08, 0.18, sat));
	col = mix(col, vec3(0.93, 0.95, 0.99) * (0.95 + 0.05 * n3), snow * (1.0 - smoothstep(0.38, 0.62, slope)));
	// ıslak kıyı
	float wet = 1.0 - smoothstep(-0.9, 0.4, wpos.y + (n2 - 0.5) * 0.4);
	col = mix(col, col * 0.62, wet);
	ALBEDO = col;
	ROUGHNESS = mix(mix(0.92, 0.82, rk), 0.35, wet);
	SPECULAR = mix(0.3, 0.5, snow);
}
