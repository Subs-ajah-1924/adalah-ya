class_name CollectibleItem
extends Area2D

signal collected(item_id: StringName)

enum AnimStyle {
	FLOAT_BOB,
	HANG_SWING,
}

@export var item_id: StringName = &"campus_item"
@export var display_name: String = ""
@export var anim_style: AnimStyle = AnimStyle.FLOAT_BOB

@export_group("Float Animation")
@export var bob_height: float = 7.0
@export var bob_speed: float = 3.2
@export var tilt_degrees: float = 5.0
@export var pulse_amount: float = 0.04

@export_group("Hanging Swing Animation")
@export var swing_degrees: float = 14.0
@export var swing_speed: float = 2.4

var _visual: Node2D
var _base_visual_pos: Vector2
var _base_visual_scale: Vector2
var _base_visual_rot: float
var _time: float = 0.0
var _picked_up: bool = false


func _ready() -> void:
	physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	_visual = get_node_or_null("Sprite2D")
	if _visual == null:
		_visual = get_node_or_null("AnimatedSprite2D")
	if _visual:
		_base_visual_pos = _visual.position
		_base_visual_scale = _visual.scale
		_base_visual_rot = _visual.rotation
	body_entered.connect(_on_body_entered)


func _process(delta: float) -> void:
	if _picked_up or _visual == null:
		return
	_time += delta

	match anim_style:
		AnimStyle.FLOAT_BOB:
			_visual.position.y = _base_visual_pos.y + sin(_time * bob_speed) * bob_height
			_visual.rotation = _base_visual_rot + deg_to_rad(sin(_time * bob_speed * 0.75) * tilt_degrees)
			var s := 1.0 + sin(_time * bob_speed * 1.5) * pulse_amount
			_visual.scale = _base_visual_scale * s
		AnimStyle.HANG_SWING:
			# Ayunan pendulum alami dengan hembusan angin kecil di tali atas
			var gust := sin(_time * swing_speed) + 0.22 * sin(_time * swing_speed * 2.1 + 0.8)
			_visual.rotation = _base_visual_rot + deg_to_rad(gust * swing_degrees)


func _on_body_entered(body: Node) -> void:
	if _picked_up or not (body is PlayerYanto):
		return
	_picked_up = true
	set_deferred("monitoring", false)
	var is_spirit := String(item_id).begins_with("spirit")
	AudioManager.play_sfx(&"pickup_spirit" if is_spirit else &"pickup_item", -1.0, 0.03)
	collected.emit(item_id)

	var tween := create_tween()
	tween.set_parallel(true)
	if _visual:
		tween.tween_property(_visual, "position:y", _visual.position.y - 26.0, 0.22).set_ease(Tween.EASE_OUT)
		tween.tween_property(_visual, "scale", _base_visual_scale * 1.35, 0.22).set_ease(Tween.EASE_OUT)
	tween.tween_property(self, "modulate:a", 0.0, 0.22)
	tween.chain().tween_callback(queue_free)


func get_item_texture() -> Texture2D:
	var sprite := get_node_or_null("Sprite2D") as Sprite2D
	if sprite and sprite.texture:
		return sprite.texture
	var anim_sprite := get_node_or_null("AnimatedSprite2D") as AnimatedSprite2D
	if anim_sprite and anim_sprite.sprite_frames:
		var anim_name := anim_sprite.animation
		if not anim_sprite.sprite_frames.has_animation(anim_name):
			var names := anim_sprite.sprite_frames.get_animation_names()
			if names.size() > 0:
				anim_name = names[0]
		if anim_sprite.sprite_frames.has_animation(anim_name) and anim_sprite.sprite_frames.get_frame_count(anim_name) > 0:
			return anim_sprite.sprite_frames.get_frame_texture(anim_name, 0)
	return null


func get_display_name() -> String:
	if not display_name.is_empty():
		return display_name
	match item_id:
		&"notebook":
			return "Buku Catatan"
		&"student_id":
			return "Kartu Mahasiswa"
		&"assignment_folder":
			return "Map Tugas"
		&"spirit_item", &"spirit_1", &"spirit_2", &"spirit_3":
			return "Spirit Item"
		_:
			return String(item_id).capitalize()
