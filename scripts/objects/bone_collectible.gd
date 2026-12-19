class_name BoneCollectible
extends Area2D

signal picked_up(player: PlayerYanto)

enum BoneState {
	CARRIED,
	FALLING,
	COLLECTABLE,
	COLLECTED,
}

@export var start_carried: bool = true
@export var bob_height: float = 6.0
@export var bob_speed: float = 3.2
@export var fall_speed: float = 165.0

@onready var sprite: Sprite2D = get_node_or_null("Sprite2D")
@onready var collider: CollisionShape2D = get_node_or_null("CollisionShape2D")

var state: BoneState = BoneState.CARRIED
var _ground_y: float = 474.0
var _target_x: float = 0.0
var _base_pos: Vector2
var _time: float = 0.0
var _spin_dir: float = 1.0


func _ready() -> void:
	body_entered.connect(_on_body_entered)
	if start_carried:
		state = BoneState.CARRIED
		set_deferred("monitoring", false)
		if collider:
			collider.set_deferred("disabled", true)
	else:
		_become_collectable(global_position)


func attach_to_beak(world_pos: Vector2, facing_left: bool) -> void:
	if state != BoneState.CARRIED:
		return
	global_position = world_pos
	if sprite:
		sprite.flip_h = facing_left
		sprite.rotation_degrees = -14.0 if facing_left else 14.0


func drop_to_ground(ground_y: float, x_offset: float = 42.0) -> void:
	if state != BoneState.CARRIED:
		return
	state = BoneState.FALLING
	_ground_y = ground_y
	_target_x = global_position.x + x_offset
	_spin_dir = 1.0 if x_offset >= 0.0 else -1.0


func _physics_process(delta: float) -> void:
	_time += delta
	match state:
		BoneState.FALLING:
			global_position.x = move_toward(global_position.x, _target_x, 70.0 * delta)
			global_position.y = move_toward(global_position.y, _ground_y, fall_speed * delta)
			if sprite:
				sprite.rotation_degrees += _spin_dir * 160.0 * delta
			if absf(global_position.y - _ground_y) <= 1.0:
				global_position.y = _ground_y
				_become_collectable(global_position)
		BoneState.COLLECTABLE:
			global_position.y = _base_pos.y + sin(_time * bob_speed) * bob_height
			if sprite:
				sprite.rotation_degrees = sin(_time * 2.4) * 6.0


func _become_collectable(land_pos: Vector2) -> void:
	state = BoneState.COLLECTABLE
	_base_pos = land_pos
	_time = 0.0
	if sprite:
		sprite.flip_h = false
		sprite.rotation_degrees = 0.0
	set_deferred("monitoring", true)
	if collider:
		collider.set_deferred("disabled", false)
	# Pantulan kecil saat mendarat di tanah
	var tween := create_tween()
	tween.set_process_mode(Tween.TWEEN_PROCESS_PHYSICS)
	tween.tween_property(self, "global_position:y", _base_pos.y - 16.0, 0.14).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	tween.tween_property(self, "global_position:y", _base_pos.y, 0.16).set_trans(Tween.TRANS_BOUNCE).set_ease(Tween.EASE_OUT)


func _on_body_entered(body: Node) -> void:
	if state != BoneState.COLLECTABLE or not (body is PlayerYanto):
		return
	var player := body as PlayerYanto
	if player.is_dead:
		return

	state = BoneState.COLLECTED
	set_deferred("monitoring", false)
	if collider:
		collider.set_deferred("disabled", true)

	player.set_has_bone(true)
	AudioManager.play_sfx(&"pickup_item", -1.0, 0.05)
	picked_up.emit(player)

	# Tampilkan popup & banner cerita bila tersedia di level
	var level := get_parent()
	if level:
		var popup := level.get_node_or_null("ItemPopup")
		if popup and popup.has_method("show_item") and sprite:
			popup.call("show_item", sprite.texture, "Tulang", "Penjinak Anjing")
		var story_ui := level.get_node_or_null("StoryUI")
		if story_ui and story_ui.has_method("show_banner"):
			story_ui.call("show_banner", "Dapat Tulang! Sekarang dekati Anjing Penjaga di depan untuk menjinakkannya!", 4.2)

	visible = false
	queue_free()
