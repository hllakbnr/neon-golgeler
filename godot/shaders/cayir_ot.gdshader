shader_type spatial;
// Oyuncuyu izleyen GPU çimeni: sabit bir ızgara (MultiMesh) kamerayla birlikte kayar; her otun yeri, yönü ve boyu
// dünya ızgara hücresinden türetilir (kayınca "yüzmez"). Yükseklik ve zemin türü dokudan okunur.
// Dipte zemin rengi, uçta açık/sarımsı; normaller yukarı bakar (zeminle aynı yumuşak ışık).
render_mode cull_disabled, world_vertex_coords;

#include "res://shaders/cayir.gdshaderinc"

uniform sampler2D hmap : filter_linear, repeat_disable;
uniform sampler2D ctex : filter_linear, repeat_disable;   // rgb = zemin rengi (sRGB), a = tür*16
uniform vec2 map_origin = vec2(-800.0);
uniform vec2 map_size = vec2(1600.0);
uniform vec2 texel = vec2(0.00125);
uniform float cell_m = 2.0;
uniform float spacing = 0.5;
uniform float radius = 50.0;
uniform float wind = 1.0;
uniform float boy = 1.0;

varying float hf;
varying vec3 root_c;
varying vec3 tip_c;

void vertex() {
	vec3 inst = MODEL_MATRIX[3].xyz;
	vec3 local = VERTEX - inst;
	vec2 cell = floor(inst.xz / spacing + 0.5);
	vec2 jit = vec2(c_hash(cell), c_hash(cell + 17.1)) - 0.5;
	vec2 wxz = (cell + jit * 0.95) * spacing;
	vec2 uv = (wxz - map_origin) / map_size;
	vec4 cc = texture(ctex, uv);
	float kind = floor(cc.a * 255.0 / 16.0 + 0.5);
	float h0 = texture(hmap, uv).r;
	float hx = texture(hmap, uv + vec2(texel.x, 0.0)).r;
	float hz = texture(hmap, uv + vec2(0.0, texel.y)).r;
	float slope = length(vec2(hx - h0, hz - h0)) / cell_m;
	float ok = (1.0 - step(1.5, kind)) * (1.0 - smoothstep(0.45, 0.7, slope));
	float d = distance(wxz, CAMERA_POSITION_WORLD.xz);
	float fade = 1.0 - smoothstep(radius * 0.55, radius, d);
	float patch = c_fbm(wxz * 0.035);
	float tall = mix(0.55, 1.3, smoothstep(0.25, 0.75, patch)) * mix(0.75, 1.2, c_hash(cell + 9.1));
	float s = ok * fade * tall * boy;
	float rot = c_hash(cell + 3.3) * 6.2831;
	float co = cos(rot), si = sin(rot);
	local.xz = vec2(co * local.x - si * local.z, si * local.x + co * local.z);
	hf = clamp(local.y / 0.6, 0.0, 1.0);
	local.y *= s;
	local.xz *= mix(0.0, 1.0, step(0.02, s)) * mix(0.8, 1.2, c_hash(cell + 5.5));
	// rüzgâr: büyük dalgalar + küçük titreme, uca doğru artar
	float w = c_fbm(wxz * 0.045 + vec2(TIME * 0.32, TIME * 0.21));
	float bend = (w - 0.35) * 0.55 + sin(TIME * 2.6 + wxz.x * 0.9 + wxz.y * 0.7) * 0.06;
	local.x += bend * hf * hf * wind * s;
	local.z += bend * 0.6 * hf * hf * wind * s;
	VERTEX = vec3(wxz.x, h0 - 0.03, wxz.y) + local;
	NORMAL = vec3(0.0, 1.0, 0.0);
	vec3 g = cayir_renk(pow(cc.rgb, vec3(2.2)), wxz);
	root_c = g * 0.42;
	float bv = c_hash(cell + 21.7);
	vec3 tip = g * mix(vec3(1.05, 1.08, 0.9), vec3(1.3, 1.22, 0.78), bv) + vec3(0.02, 0.02, 0.0);
	tip_c = mix(tip, vec3(0.62, 0.42, 0.12), cayir_kuru(wxz) * 0.7);
}

void fragment() {
	vec3 c = mix(root_c, tip_c, smoothstep(0.0, 1.0, hf));
	ALBEDO = c;
	ROUGHNESS = 0.92;
	SPECULAR = 0.12;
	BACKLIGHT = c * 0.45;
	AO = mix(0.55, 1.0, hf);
	AO_LIGHT_AFFECT = 0.4;
}
