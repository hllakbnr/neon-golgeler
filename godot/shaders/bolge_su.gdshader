shader_type spatial;
render_mode blend_mix, depth_draw_opaque, cull_disabled;
// Yeni harita suyu (göl, nehir, pirinç tarlası): stilize turkuaz, kıyıya doğru açık, yumuşak dalga normali, parıltı.
uniform vec3 deep_col : source_color = vec3(0.16, 0.52, 0.66);
uniform vec3 shallow_col : source_color = vec3(0.42, 0.8, 0.82);
uniform float alpha_base = 0.82;
uniform float flow = 0.0;          // nehirde akış hızı (UV.x yönünde)
uniform sampler2D depth_tex : hint_depth_texture, filter_linear_mipmap;

global uniform float night;
varying vec3 wpos;

float hash(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float noise(vec2 p) {
	vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), f.x), f.y);
}

void vertex() {
	wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	float t = TIME;
	vec2 p = wpos.xz * 0.35 + vec2(t * 0.15, t * 0.07) + UV * vec2(flow * t, 0.0);
	float n1 = noise(p) - 0.5, n2 = noise(p * 1.9 + 3.1 - t * 0.1) - 0.5;
	NORMAL_MAP = normalize(vec3(n1 * 0.6 + 0.5, n2 * 0.6 + 0.5, 1.0));
	NORMAL_MAP_DEPTH = 0.6;
	// derinlik: arkadaki zemine uzaklık
	float d = texture(depth_tex, SCREEN_UV).r;
	vec4 world = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, d, 1.0);
	world.xyz /= world.w;
	float depth = clamp((-world.z - (-VERTEX.z)) * 0.35, 0.0, 1.0);
	vec3 c = mix(shallow_col, deep_col, depth);
	// köpük kıyı çizgisi
	float foam = 1.0 - smoothstep(0.0, 0.08, depth);
	c = mix(c, vec3(0.95, 0.98, 1.0), foam * 0.7);
	ALBEDO = c;
	EMISSION = c * vec3(0.35, 0.45, 0.8) * 0.12 * night;   // gece: ay ışığında hafif parlayan su (kapkara leke olmasın)
	ALPHA = mix(0.55, alpha_base, depth) + foam * 0.2;
	ROUGHNESS = 0.06;
	METALLIC = 0.0;
	SPECULAR = 0.6;
}
