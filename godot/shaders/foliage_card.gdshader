shader_type spatial;
// Yaprak kartları: yordamsal yaprak öbeği dokusu, alfa kesme (sıralama gerekmez), iki yüzlü, rüzgâr.
render_mode cull_disabled;
uniform sampler2D card_tex : source_color, filter_linear_mipmap, repeat_disable;
uniform float wind = 1.0;
varying float tint;

float hash(vec3 p) { return fract(sin(dot(p, vec3(127.1, 311.7, 74.7))) * 43758.5453); }

void vertex() {
	vec3 o = MODEL_MATRIX[3].xyz;
	tint = hash(floor(o));
	float h = VERTEX.y;
	float t = TIME * 1.3 + o.x * 0.05 + o.z * 0.07;
	VERTEX.x += sin(t) * 0.012 * h * h * wind + sin(TIME * 3.1 + VERTEX.y * 40.0) * 0.002 * wind;
	VERTEX.z += cos(t * 0.8) * 0.009 * h * h * wind;
}

void fragment() {
	vec4 tx = texture(card_tex, UV);
	ALBEDO = COLOR.rgb * tx.rgb * (0.88 + 0.24 * tint);
	ALPHA = tx.a;
	ALPHA_SCISSOR_THRESHOLD = 0.5;
	ROUGHNESS = 0.8;
	SPECULAR = 0.25;
	BACKLIGHT = ALBEDO * 0.4;
}
