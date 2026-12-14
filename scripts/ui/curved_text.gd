@tool
class_name CurvedText
extends Node2D

## Menggambar teks melengkung mengikuti busur pita/banner secara LIVE di Godot Editor & saat runtime.
## Cocok untuk Gold_Title_Banner.png / Purple_Title_Banner.png.
## - arc_radius > 0 : melengkung ke atas seperti pelangi / pita judul (default 620 pas untuk Gold_Title_Banner)
## - arc_radius < 0 : melengkung ke bawah seperti senyum
## - arc_radius = 0 : teks lurus biasa

@export var text: String = "Item Didapatkan":
	set(v):
		text = v
		queue_redraw()

@export var font: Font:
	set(v):
		font = v
		queue_redraw()

@export_range(8, 128, 1) var font_size: int = 30:
	set(v):
		font_size = v
		queue_redraw()

@export_range(-2000.0, 2000.0, 10.0) var arc_radius: float = 620.0:
	set(v):
		arc_radius = v
		queue_redraw()

@export_range(-10.0, 30.0, 0.5) var letter_spacing: float = 1.0:
	set(v):
		letter_spacing = v
		queue_redraw()

@export_group("Colors & Outline")
@export var font_color: Color = Color(1.0, 1.0, 1.0, 1.0):
	set(v):
		font_color = v
		queue_redraw()

@export var outline_color: Color = Color(0.32, 0.14, 0.05, 1.0):
	set(v):
		outline_color = v
		queue_redraw()

@export_range(0, 24, 1) var outline_size: int = 6:
	set(v):
		outline_size = v
		queue_redraw()

@export var shadow_color: Color = Color(0.18, 0.07, 0.02, 0.55):
	set(v):
		shadow_color = v
		queue_redraw()

@export var shadow_offset: Vector2 = Vector2(0.0, 3.0):
	set(v):
		shadow_offset = v
		queue_redraw()


func _draw() -> void:
	if text.is_empty():
		return

	var active_font := font if font != null else ThemeDB.fallback_font
	if active_font == null:
		return

	var count := text.length()
	var widths: PackedFloat32Array = PackedFloat32Array()
	widths.resize(count)

	var total_w := 0.0
	for i in count:
		var ch := text.substr(i, 1)
		var w := active_font.get_string_size(ch, HORIZONTAL_ALIGNMENT_LEFT, -1, font_size).x
		widths[i] = w
		total_w += w
		if i < count - 1:
			total_w += letter_spacing

	var ascent := active_font.get_ascent(font_size)
	var descent := active_font.get_descent(font_size)
	var baseline_y := (ascent - descent) * 0.5
	var rid := get_canvas_item()

	var cursor_x := -total_w * 0.5
	for i in count:
		var ch := text.substr(i, 1)
		var w := widths[i]
		var x_center := cursor_x + w * 0.5
		cursor_x += w + letter_spacing

		var pos := Vector2(x_center, 0.0)
		var angle := 0.0
		if absf(arc_radius) >= 1.0:
			angle = x_center / arc_radius
			pos = Vector2(sin(angle) * arc_radius, (1.0 - cos(angle)) * arc_radius)

		var draw_pos := Vector2(-w * 0.5, baseline_y)

		# 1. Bayangan lembut (opsional)
		if shadow_color.a > 0.001 and shadow_offset != Vector2.ZERO:
			draw_set_transform(pos + shadow_offset, angle)
			if outline_size > 0:
				active_font.draw_string_outline(rid, draw_pos, ch, HORIZONTAL_ALIGNMENT_LEFT, -1, font_size, outline_size, shadow_color)
			else:
				active_font.draw_string(rid, draw_pos, ch, HORIZONTAL_ALIGNMENT_LEFT, -1, font_size, shadow_color)

		# 2. Outline + teks utama mengikuti sudut busur
		draw_set_transform(pos, angle)
		if outline_size > 0 and outline_color.a > 0.001:
			active_font.draw_string_outline(rid, draw_pos, ch, HORIZONTAL_ALIGNMENT_LEFT, -1, font_size, outline_size, outline_color)
		active_font.draw_string(rid, draw_pos, ch, HORIZONTAL_ALIGNMENT_LEFT, -1, font_size, font_color)

	draw_set_transform(Vector2.ZERO, 0.0)
