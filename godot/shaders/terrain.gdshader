shader_type spatial;
// Kıta arazisi v2: 12 gerçek zemin dokusu (Poly Haven CC0) zemin türü haritasıyla karışır.
// Dizinin renkli tarzı korunur: doku ayrıntısı biyom rengine (köşe rengi) doğru boyanır.
// Dik yamaçlarda üç yönlü (triplanar) kaya; döşeme tekrarı uzaklıkla ikinci ölçek karışımıyla gizlenir.
// Dokular yoksa (has_tex=false) eski sade görünüme düşer.

uniform sampler2D w0 : filter_linear, repeat_disable;
uniform sampler2D w1 : filter_linear, repeat_disable;
uniform sampler2D w2 : filter_linear, repeat_disable;
uniform sampler2DArray alb : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2DArray nrm : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2DArray rgh : filter_linear_mipmap_anisotropic, repeat_enable;
uniform bool has_tex = false;
uniform vec3 mean_col[12];
uniform float tile[12];
uniform vec2 origin = vec2(-2800.0, -5200.0);
uniform vec2 gsize = vec2(10008.0, 11208.0);
uniform float tint_amt : hint_range(0.0, 1.0) = 0.6;
// LEGO Fortnite tarzı: foto doku yerine biyom rengi + yumuşak iki tonlu lekeler; dik yamaçlar tuğla katmanlı
uniform bool lego = true;
uniform float brick_h = 1.6;       // yamaç tuğla katmanı (m)
uniform vec3 rock_tone = vec3(0.22, 0.18, 0.14);  // doğrusal (sılak gri-kahve)

varying vec3 wpos;
varying vec3 wnrm;
varying vec4 vcol;

float hash(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float noise(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), f.x), f.y); }

void vertex() {
	wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	wnrm = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
	vcol = COLOR;
}

bool is_rock(int l) { return l == 6 || l == 9 || l == 10 || l == 11; }

// tek katman: renk, dünya normali, pürüz (yukarıdan izdüşüm; kaya katmanında üç yönlü)
void layer(int l, float dist, out vec3 c, out vec3 n, out float r) {
	float t = tile[l];
	float far = smoothstep(25.0, 140.0, dist);
	if (is_rock(l)) {
		vec3 bw = pow(abs(wnrm), vec3(4.0));
		bw /= (bw.x + bw.y + bw.z);
		vec2 uvx = wpos.zy / t, uvy = wpos.xz / t, uvz = wpos.xy / t;
		c = texture(alb, vec3(uvx, float(l))).rgb * bw.x + texture(alb, vec3(uvy, float(l))).rgb * bw.y + texture(alb, vec3(uvz, float(l))).rgb * bw.z;
		vec2 nx = texture(nrm, vec3(uvx, float(l))).rg * 2.0 - 1.0;
		vec2 ny = texture(nrm, vec3(uvy, float(l))).rg * 2.0 - 1.0;
		vec2 nz = texture(nrm, vec3(uvz, float(l))).rg * 2.0 - 1.0;
		// whiteout karışımı (Golus): her izdüşümün normali kendi eksenine döndürülür
		vec3 tnx = vec3(nx + wnrm.zy, sqrt(max(1.0 - dot(nx, nx), 0.0)) * wnrm.x);
		vec3 tny = vec3(ny + wnrm.xz, sqrt(max(1.0 - dot(ny, ny), 0.0)) * wnrm.y);
		vec3 tnz = vec3(nz + wnrm.xy, sqrt(max(1.0 - dot(nz, nz), 0.0)) * wnrm.z);
		n = normalize(tnx.zyx * bw.x + tny.xzy * bw.y + tnz.xyz * bw.z);
		r = texture(rgh, vec3(uvx, float(l))).r * bw.x + texture(rgh, vec3(uvy, float(l))).r * bw.y + texture(rgh, vec3(uvz, float(l))).r * bw.z;
		if (far > 0.0) {
			vec3 c2 = texture(alb, vec3(uvy * 0.21 + vec2(0.37), float(l))).rgb;
			c = mix(c, (c + c2) * 0.5, far * 0.6);
		}
	} else {
		vec2 uv = wpos.xz / t;
		c = texture(alb, vec3(uv, float(l))).rgb;
		vec2 tn = texture(nrm, vec3(uv, float(l))).rg * 2.0 - 1.0;
		vec3 t3 = vec3(tn + wnrm.xz, sqrt(max(1.0 - dot(tn, tn), 0.0)) * wnrm.y);
		n = normalize(t3.xzy);
		r = texture(rgh, vec3(uv, float(l))).r;
		if (far > 0.0) {
			// ikinci, döndürülmüş ve büyük ölçekli örnek: uzaktan bakınca döşeme deseni görünmesin
			vec2 uv2 = mat2(vec2(0.8, 0.6), vec2(-0.6, 0.8)) * uv * 0.23 + vec2(0.31, 0.77);
			vec3 c2 = texture(alb, vec3(uv2, float(l))).rgb;
			c = mix(c, (c + c2) * 0.5, far * 0.7);
			n = normalize(mix(n, wnrm, far * 0.5));
		}
	}
	// dizinin renkli tarzı: doku ayrıntısı korunur, renk biyom rengine çekilir
	vec3 tinted = c * (pow(vcol.rgb, vec3(2.2)) / max(mean_col[l], vec3(0.01)));
	c = mix(c, tinted, tint_amt);
}

void fragment() {
	float dist = length(wpos - (INV_VIEW_MATRIX * vec4(0.0, 0.0, 0.0, 1.0)).xyz);
	float slope = 1.0 - clamp(wnrm.y, 0.0, 1.0);
	float n2 = noise(wpos.xz * 0.055);
	vec3 col;
	vec3 wn = wnrm;
	float rough = 0.9;
	if (lego) {
		vec3 base = pow(vcol.rgb, vec3(2.2));
		float p1 = noise(wpos.xz * 0.018 + vec2(3.1, 7.7));
		float p2 = noise(wpos.xz * 0.09);
		// iki tonlu yumuşak lekeler (çizgi film çimeni), çok ince ayrıntı yok
		col = base * (0.9 + 0.13 * smoothstep(0.46, 0.54, p1) + 0.05 * smoothstep(0.42, 0.58, p2));
		// dik yamaç: tuğla katmanları (yatay derzler + şaşırtmalı dikey derzler + katman başına ton)
		float rk = smoothstep(0.36, 0.52, slope + (n2 - 0.5) * 0.08);
		if (rk > 0.001) {
			float yb = wpos.y / brick_h;
			float fi = floor(yb), fr = fract(yb);
			// derz yönü: yüzeyin baktığı ana eksene dik yatay eksen (çapraz zikzak olmasın)
			float hcoord = abs(wnrm.x) > abs(wnrm.z) ? wpos.z : wpos.x;
			float u = hcoord / (brick_h * 3.3) + 0.5 * mod(fi, 2.0);
			float ui = floor(u), uf = fract(u);
			float tone = hash(vec2(fi, ui));
			vec3 rc = rock_tone * (0.78 + 0.34 * tone) * mix(vec3(1.0), base / max(max(base.r, base.g), max(base.b, 0.05)), 0.12);
			float seam_h = smoothstep(0.0, 0.035, fr) * smoothstep(1.0, 0.965, fr);
			float seam_v = smoothstep(0.0, 0.012, uf) * smoothstep(1.0, 0.988, uf);
			rc *= mix(0.35, 1.0, seam_h * seam_v);
			rc *= 0.92 + 0.14 * smoothstep(0.55, 0.95, fr);   // katman üst kenarı hafif açık (pah)
			col = mix(col, rc, rk);
		}
		rough = 0.82;
	} else if (has_tex) {
		vec2 guv = (wpos.xz - origin) / gsize;
		vec4 a = texture(w0, guv), b = texture(w1, guv), d = texture(w2, guv);
		float w[12] = float[12](a.r, a.g, a.b, a.a, b.r, b.g, b.b, b.a, d.r, d.g, d.b, d.a);
		// dik yamaçlar kayaya döner (kızıl/volkan/altın bölgelerde kendi kayaları)
		float rk = smoothstep(0.30, 0.50, slope + (n2 - 0.5) * 0.1);
		float o6 = w[6], o9 = w[9], o10 = w[10];
		float own = clamp(o6 + o9 + o10, 0.0, 1.0);
		for (int i = 0; i < 12; i++) { w[i] *= (1.0 - rk); }
		w[11] += rk * (1.0 - own);
		if (own > 0.001) { w[6] += rk * o6; w[9] += rk * o9; w[10] += rk * o10; }
		// en güçlü üç katman
		int i1 = 0, i2 = 1, i3 = 2;
		float b1 = -1.0, b2 = -1.0, b3 = -1.0;
		for (int i = 0; i < 12; i++) {
			float v = w[i];
			if (v > b1) { b3 = b2; i3 = i2; b2 = b1; i2 = i1; b1 = v; i1 = i; }
			else if (v > b2) { b3 = b2; i3 = i2; b2 = v; i2 = i; }
			else if (v > b3) { b3 = v; i3 = i; }
		}
		float s = max(b1 + b2 + b3, 1e-4);
		vec3 c1, c2, c3, nn1, nn2, nn3;
		float r1, r2, r3;
		layer(i1, dist, c1, nn1, r1);
		col = c1 * (b1 / s);
		wn = nn1 * (b1 / s);
		rough = r1 * (b1 / s);
		if (b2 > 0.02) { layer(i2, dist, c2, nn2, r2); col += c2 * (b2 / s); wn += nn2 * (b2 / s); rough += r2 * (b2 / s); }
		if (b3 > 0.02) { layer(i3, dist, c3, nn3, r3); col += c3 * (b3 / s); wn += nn3 * (b3 / s); rough += r3 * (b3 / s); }
		wn = normalize(wn);
		// büyük ölçekli açık/koyu lekeler: çayırlar düz tek renk görünmesin
		col *= 0.86 + 0.24 * noise(wpos.xz * 0.008) + 0.08 * n2;
	} else {
		vec3 base = vcol.rgb;
		col = base * (0.80 + 0.26 * noise(wpos.xz * 0.010) + 0.14 * n2);
		float rk2 = smoothstep(0.30, 0.52, slope);
		col = mix(col, vec3(0.46, 0.44, 0.42) * (0.9 + 0.2 * noise(wpos.xz * 2.3)), rk2 * 0.88);
	}
	// ıslak kıyı
	float wet = 1.0 - smoothstep(-0.9, 0.4, wpos.y + (n2 - 0.5) * 0.4);
	col = mix(col, col * 0.62, wet);
	ALBEDO = col;
	NORMAL = normalize((VIEW_MATRIX * vec4(wn, 0.0)).xyz);
	ROUGHNESS = mix(clamp(rough, 0.35, 1.0), 0.3, wet);
	SPECULAR = 0.35;
}
