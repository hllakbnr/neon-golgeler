shader_type spatial;
// Pofuduk taç (LEGO Fortnite / Odyssey tarzı): yaprak kartları + taç merkezinden dışa bakan "küresel" normaller.
// Işık tek tek kartlara değil, tacın bütününe yumuşak bir top gibi vurur; kenarlar yaprak dokusuyla tırtıklı kalır.
render_mode cull_disabled;

uniform sampler2D leaf_tex : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform vec3 col_a : source_color = vec3(0.36, 0.62, 0.16);
uniform vec3 col_b : source_color = vec3(0.24, 0.50, 0.14);
uniform vec3 col_tip : source_color = vec3(0.72, 0.80, 0.30);
uniform float wind = 1.0;
uniform float translucency = 0.55;

varying vec3 wn;
varying float ao;
varying float tint;
varying float rim;

float hash3(vec3 p) { return fract(sin(dot(p, vec3(12.9898, 78.233, 37.719))) * 43758.5453); }

void vertex() {
	vec3 o = MODEL_MATRIX[3].xyz;
	tint = hash3(floor(o * 0.37));
	float h = max(VERTEX.y, 0.0);
	float t = TIME * 1.1 + o.x * 0.061 + o.z * 0.047;
	vec3 sway = vec3(sin(t), 0.0, cos(t * 0.83)) * 0.012 * h * wind;
	// yaprak titremesi (COLOR.g = kartın ne kadar serbest olduğu)
	float ph = VERTEX.x * 2.3 + VERTEX.z * 1.7 + VERTEX.y * 1.1;
	sway += vec3(sin(TIME * 3.7 + ph), 0.5 * sin(TIME * 3.1 + ph * 1.3), cos(TIME * 3.3 + ph)) * 0.05 * wind * COLOR.g;
	VERTEX += sway;
	wn = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
	ao = COLOR.r;
	rim = COLOR.b;
}

void fragment() {
	vec4 tx = texture(leaf_tex, UV);
	ALPHA = tx.a;
	ALPHA_SCISSOR_THRESHOLD = 0.5;
	NORMAL = normalize((VIEW_MATRIX * vec4(wn, 0.0)).xyz);
	vec3 base = mix(col_b, col_a, tint);
	// dış ve üst yapraklar açık/sarımsı uçlu, iç kısım koyu (yumuşak hacim)
	base = mix(base, col_tip, smoothstep(0.55, 1.0, rim) * 0.55);
	float lum = tx.r;
	ALBEDO = base * mix(0.42, 1.0, ao) * (0.72 + 0.4 * lum);
	ROUGHNESS = 0.88;
	SPECULAR = 0.18;
	BACKLIGHT = ALBEDO * translucency;
}
