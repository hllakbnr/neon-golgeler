shader_type spatial;
// Ağaç tacı: kabarık öbekler, yaprak dokusu (nesne uzayında üç yönlü), tür rengi köşe renginden,
// her ağaca biraz farklı ton, rüzgârda yüksekliğe göre salınım, arkadan gelen ışıkta yaprak geçirgenliği.
render_mode cull_back;
uniform sampler2D leaf_tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform bool has_tex = false;
uniform float wind = 1.0;
varying vec3 opos;
varying vec3 onrm;
varying float tint;

float hash(vec3 p) { return fract(sin(dot(p, vec3(127.1, 311.7, 74.7))) * 43758.5453); }

void vertex() {
	opos = VERTEX * 18.0;
	onrm = NORMAL;
	vec3 o = MODEL_MATRIX[3].xyz;
	tint = hash(floor(o));
	float h = VERTEX.y;
	float t = TIME * 1.3 + o.x * 0.05 + o.z * 0.07;
	VERTEX.x += sin(t) * 0.012 * h * h * wind;
	VERTEX.z += cos(t * 0.8) * 0.009 * h * h * wind;
}

void fragment() {
	vec3 col = COLOR.rgb;
	col *= 0.88 + 0.24 * tint;
	if (has_tex) {
		vec3 bw = pow(abs(onrm), vec3(3.0));
		bw /= bw.x + bw.y + bw.z;
		vec3 lx = texture(leaf_tex, opos.zy).rgb;
		vec3 ly = texture(leaf_tex, opos.xz).rgb;
		vec3 lz = texture(leaf_tex, opos.xy).rgb;
		vec3 l = lx * bw.x + ly * bw.y + lz * bw.z;
		float lum = dot(l, vec3(0.3, 0.59, 0.11));
		col *= 0.55 + 1.1 * lum;      // yaprak deseni: doku parlaklığı tür rengini modüle eder
	}
	ALBEDO = col;
	ROUGHNESS = 0.82;
	SPECULAR = 0.25;
	BACKLIGHT = col * 0.35;
}
