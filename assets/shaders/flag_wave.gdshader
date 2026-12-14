shader_type canvas_item;

// Animasi kibaran bendera halus ditiup angin:
// Hanya bagian kain bendera (kanan tiang, atas batu) yang berkibar;
// tiang kayu dan batu di bawah tetap diam kokoh.

uniform float wave_speed : hint_range(0.5, 12.0) = 4.6;
uniform float wave_frequency : hint_range(2.0, 24.0) = 11.5;
uniform float wave_amplitude : hint_range(0.0, 0.08) = 0.032;
uniform float gust_strength : hint_range(0.0, 1.0) = 0.32;
uniform float shade_strength : hint_range(0.0, 0.3) = 0.11;
uniform float pole_uv_x : hint_range(0.0, 0.8) = 0.37;
uniform float ground_uv_y : hint_range(0.3, 1.0) = 0.68;
uniform float phase_offset = 0.0;

varying vec4 v_modulate;

void vertex() {
	v_modulate = COLOR;
}

void fragment() {
	float x_mask = smoothstep(pole_uv_x, pole_uv_x + 0.14, UV.x);
	float y_mask = 1.0 - smoothstep(ground_uv_y - 0.08, ground_uv_y + 0.04, UV.y);
	float cloth_mask = x_mask * y_mask;

	// Hembusan angin lembut agar kibaran terasa alami
	float gust = 1.0 + sin(TIME * 1.45 + phase_offset * 0.7) * gust_strength;
	float phase = TIME * wave_speed - UV.x * wave_frequency + phase_offset;

	// Gelombang utama + riak kecil di ujung kain
	float wave = sin(phase) + 0.25 * sin(phase * 2.1 + 0.6);
	float tip_weight = pow(clamp((UV.x - pole_uv_x) / max(0.01, 1.0 - pole_uv_x), 0.0, 1.0), 1.15);

	vec2 uv = UV;
	uv.y += wave * wave_amplitude * gust * cloth_mask * (0.35 + 0.65 * tip_weight);

	vec4 tex_color = texture(TEXTURE, clamp(uv, vec2(0.0), vec2(1.0)));

	// Bayangan & sorotan lipatan kain mengikuti arah gelombang
	float fold_light = cos(phase) * shade_strength * cloth_mask * tip_weight;
	tex_color.rgb = clamp(tex_color.rgb + vec3(fold_light), 0.0, 1.0);

	COLOR = tex_color * v_modulate;
}
