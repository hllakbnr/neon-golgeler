shader_type spatial;
// Yeni harita (LEGO Fortnite tarzı) arazisi: köşe rengi = zemin türü paleti (sRGB), alfa = tür kodu*16.
// Çimende yumuşak iki tonlu boya lekeleri, dik yamaçta yatay kaya katmanları, toprakta ince benek. Foto doku yok.

#include "res://shaders/cayir.gdshaderinc"

varying vec3 wpos;
varying vec3 wnrm;
varying vec4 vcol;

float hash(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float noise(vec2 p) {
	vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), f.x), f.y);
}
float fbm(vec2 p) { return noise(p) * 0.55 + noise(p * 2.1 + 7.3) * 0.3 + noise(p * 4.3 + 2.1) * 0.15; }

void vertex() {
	wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	wnrm = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
	vcol = COLOR;
}

void fragment() {
	vec3 c = pow(vcol.rgb, vec3(2.2));
	float kind = floor(vcol.a * 255.0 / 16.0 + 0.5);
	float up = clamp(wnrm.y, 0.0, 1.0);
	float rough = 0.92;
	if (kind < 1.5) {
		// çimen: büyük yumuşak lekeler + küçük fırça izi, güneşe bakan yüzler hafif sarı
		c = cayir_renk(c, wpos.xz);
		// ince fırça izi: rüzgâr yönünde uzamış lekeler (boyalı çayır dokusu)
		float s = c_noise(vec2(wpos.x * 1.6 + wpos.z * 0.4, wpos.z * 0.45 - wpos.x * 0.2));
		c *= mix(0.93, 1.06, s);
		c = mix(c, c * vec3(1.18, 0.98, 0.62), cayir_kuru(wpos.xz) * 0.35);
	}
	if (kind > 7.5) {                       // karlı zirve: hafif mavi gölgeli, yumuşak lekeli
		c = mix(vec3(0.78, 0.84, 0.92), vec3(0.95, 0.96, 0.98), smoothstep(0.3, 0.7, fbm(wpos.xz * 0.08)));
		rough = 0.7;
	}
	// dik yamaç: her türde kaya görünümü + yatay katman bantları (stilize tabakalar)
	float steep = 1.0 - smoothstep(0.55, 0.78, up);
	// stilize kaya (Odyssey): sıcak gri-mor taban, dikey çatlak/yarık izleri, büyük açık-koyu yüzey lekeleri
	vec3 rock = pow(vec3(0.56, 0.50, 0.49), vec3(2.2));
	float big = fbm(vec2(wpos.x + wpos.z * 0.7, wpos.y * 1.6) * 0.03);
	rock *= mix(0.7, 1.15, big);
	float crack = noise(vec2((wpos.x - wpos.z) * 0.22, wpos.y * 0.035));
	rock *= mix(1.0, 0.62, smoothstep(0.62, 0.8, crack));
	float bands = sin(wpos.y * 0.6 + fbm(wpos.xz * 0.05) * 5.0);
	rock *= mix(0.9, 1.06, smoothstep(-0.4, 0.4, bands));
	rock *= mix(0.93, 1.05, noise(vec2(wpos.x + wpos.z, wpos.y) * 0.5));
	// yosunlu raflar: hafif yukarı bakan çıkıntılarda yeşil
	float moss = smoothstep(0.32, 0.5, up) * smoothstep(0.45, 0.7, fbm(wpos.xz * 0.09 + wpos.y * 0.05));
	rock = mix(rock, pow(vec3(0.36, 0.52, 0.2), vec3(2.2)), moss * 0.85);
	c = mix(c, rock, steep);
	if (kind > 1.5 && kind < 2.5) {        // toprak yol: benekler
		c *= mix(0.9, 1.06, noise(wpos.xz * 1.7));
	}
	if (kind > 6.5) {                       // taş avlu / köy meydanı: büyük kaldırım taşı deseni
		vec2 g = wpos.xz * 0.45;
		vec2 f = abs(fract(g + vec2(floor(g.y) * 0.5, 0.0)) - 0.5);
		float joint = smoothstep(0.47, 0.5, max(f.x, f.y));
		c *= mix(1.0, 0.72, joint) * mix(0.94, 1.05, hash(floor(g + vec2(floor(g.y) * 0.5, 0.0))));
		rough = 0.8;
	}
	ALBEDO = c;
	ROUGHNESS = rough;
	SPECULAR = 0.25;
}
