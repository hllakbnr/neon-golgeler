shader_type spatial;
// Yeni harita (LEGO Fortnite tarzı) arazisi: köşe rengi = zemin türü paleti (sRGB), alfa = tür kodu*16.
// Çimende yumuşak iki tonlu boya lekeleri, dik yamaçta yatay kaya katmanları, toprakta ince benek. Foto doku yok.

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
		float l = fbm(wpos.xz * 0.035);
		float s = noise(wpos.xz * 0.6);
		c *= mix(0.86, 1.12, smoothstep(0.35, 0.65, l));
		c *= mix(0.95, 1.04, s);
		c = mix(c, c * vec3(1.08, 1.06, 0.82), smoothstep(0.55, 0.8, l) * 0.5);
	}
	if (kind > 7.5) {                       // karlı zirve: hafif mavi gölgeli, yumuşak lekeli
		c = mix(vec3(0.78, 0.84, 0.92), vec3(0.95, 0.96, 0.98), smoothstep(0.3, 0.7, fbm(wpos.xz * 0.08)));
		rough = 0.7;
	}
	// dik yamaç: her türde kaya görünümü + yatay katman bantları (stilize tabakalar)
	float steep = 1.0 - smoothstep(0.55, 0.78, up);
	vec3 rock = pow(vec3(0.58, 0.5, 0.43), vec3(2.2));
	float bands = sin(wpos.y * 1.45 + fbm(wpos.xz * 0.05) * 6.0);
	rock *= mix(0.86, 1.1, smoothstep(-0.3, 0.3, bands));
	rock *= mix(0.92, 1.06, noise(vec2(wpos.x + wpos.z, wpos.y) * 0.35));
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
