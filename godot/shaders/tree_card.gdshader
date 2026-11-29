shader_type spatial;
// Uzak ağaç kartı: kameraya (yalnız yatayda) dönen tek dörtgen; tür silüeti atlastan.
// Örnek verisi: INSTANCE_CUSTOM.x = tür sırası, .y = küçük ton farkı.
render_mode cull_disabled;
uniform sampler2D atlas : source_color, filter_linear_mipmap, repeat_disable;
uniform float count = 10.0;
varying float tint;

void vertex() {
	vec3 o = MODEL_MATRIX[3].xyz;
	float sx = length(MODEL_MATRIX[0].xyz);
	float sy = length(MODEL_MATRIX[1].xyz);
	vec3 camp = INV_VIEW_MATRIX[3].xyz;
	vec3 to = normalize(vec3(camp.x - o.x, 0.0, camp.z - o.z) + vec3(1e-4, 0.0, 0.0));
	vec3 right = vec3(to.z, 0.0, -to.x);
	vec3 wp = o + right * VERTEX.x * sx + vec3(0.0, VERTEX.y * sy, 0.0);
	POSITION = PROJECTION_MATRIX * VIEW_MATRIX * vec4(wp, 1.0);
	UV = vec2((INSTANCE_CUSTOM.x + UV.x) / count, UV.y);
	tint = INSTANCE_CUSTOM.y;
	NORMAL = normalize((VIEW_MATRIX * vec4(to * 0.4 + vec3(0.0, 0.9, 0.0), 0.0)).xyz);
}

void fragment() {
	vec4 t = texture(atlas, UV);
	ALBEDO = t.rgb * (0.9 + 0.2 * tint);
	ALPHA = t.a;
	ALPHA_SCISSOR_THRESHOLD = 0.5;
	ROUGHNESS = 0.9;
	SPECULAR = 0.2;
}
