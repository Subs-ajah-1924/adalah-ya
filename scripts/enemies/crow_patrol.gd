class_name CrowPatrol
extends Area2D

signal hit_player(player: Node)
signal stunned_changed(is_stunned: bool)

enum CrowState {
	FLYING,
	STUNNED_AIR,
	FALLING_STUNNED,
	GROUNDED_STUNNED,
}

@export_group("Patrol")
@export var move_speed: float = 135.0
@export var patrol_distance: float = 260.0
@export var start_direction: int = -1
@export var hover_amplitude: float = 12.0
@export var hover_speed: float = 4.2

@export_group("Combat & Respawn")
@export var damage: int = 1
@export var respawn_marker_path: NodePath
@export var default_stun_duration: float = 3.0

@export_group("Carried Bone")
@export var carried_bone_path: NodePath
@export var bone_beak_offset: Vector2 = Vector2(36.0, 10.0)
@export var fall_to_ground_on_stun: bool = false
@export var fall_ground_y: float = 472.0
@export var stun_fall_speed: float = 115.0

@export_group("Audio")
@export var enable_ambient_caw: bool = true

@onready var anim: AnimatedSprite2D = $AnimatedSprite2D

var is_stunned: bool = false
var state: CrowState = CrowState.FLYING

var _origin: Vector2
var _direction: int = -1
var _time: float = 0.0
var _stun_timer: float = 0.0
var _caw_timer: float = 3.5
var _fall_anchor_x: float = 0.0
var _carried_bone: Node2D
var _bone_dropped: bool = false
var _rng := RandomNumberGenerator.new()


func _ready() -> void:
	add_to_group(&"flash_stunnable")
	_rng.randomize()
	_caw_timer = _rng.randf_range(2.5, 5.5)
	_origin = global_position
	_direction = -1 if start_direction < 0 else 1
	body_entered.connect(_on_body_entered)

	if not carried_bone_path.is_empty():
		var b := get_node_or_null(carried_bone_path)
		if b is Node2D:
			_carried_bone = b

	_play_fly()
	_sync_carried_bone()


func _physics_process(delta: float) -> void:
	_time += delta

	match state:
		CrowState.FLYING:
			if enable_ambient_caw:
				_caw_timer -= delta
				if _caw_timer <= 0.0:
					AudioManager.play_sfx_at(&"crow_caw", global_position, -8.0, 0.10)
					_caw_timer = _rng.randf_range(4.5, 8.0)

			if patrol_distance > 0.0 and move_speed > 0.0:
				var half_dist := patrol_distance * 0.5
				global_position.x += _direction * move_speed * delta
				if global_position.x >= _origin.x + half_dist:
					global_position.x = _origin.x + half_dist
					_direction = -1
				elif global_position.x <= _origin.x - half_dist:
					global_position.x = _origin.x - half_dist
					_direction = 1
				if anim:
					anim.flip_h = _direction < 0

			if hover_amplitude > 0.0:
				global_position.y = _origin.y + sin(_time * hover_speed) * hover_amplitude

			_sync_carried_bone()

		CrowState.STUNNED_AIR:
			_stun_timer -= delta
			global_position.y = _origin.y + sin(_time * 9.0) * 5.0
			if _stun_timer <= 0.0:
				_end_stun()

		CrowState.FALLING_STUNNED:
			global_position.y = move_toward(global_position.y, fall_ground_y, stun_fall_speed * delta)
			global_position.x = _fall_anchor_x + sin(_time * 6.5) * 16.0
			if absf(global_position.y - fall_ground_y) <= 1.0:
				global_position.y = fall_ground_y
				state = CrowState.GROUNDED_STUNNED

		CrowState.GROUNDED_STUNNED:
			pass


func _sync_carried_bone() -> void:
	if _bone_dropped or not is_instance_valid(_carried_bone):
		return
	var facing_left := anim.flip_h if anim else (_direction < 0)
	var offset_x := -bone_beak_offset.x if facing_left else bone_beak_offset.x
	var beak_pos := global_position + Vector2(offset_x, bone_beak_offset.y)
	if _carried_bone.has_method("attach_to_beak"):
		_carried_bone.call("attach_to_beak", beak_pos, facing_left)
	else:
		_carried_bone.global_position = beak_pos


func apply_flash_stun(duration: float = -1.0) -> void:
	if state == CrowState.FALLING_STUNNED or state == CrowState.GROUNDED_STUNNED:
		return

	AudioManager.play_sfx(&"crow_caw", -2.0, 0.14)
	if anim and anim.sprite_frames and anim.sprite_frames.has_animation(&"stun"):
		anim.play(&"stun")

	if not is_stunned:
		is_stunned = true
		stunned_changed.emit(true)

	if fall_to_ground_on_stun:
		state = CrowState.FALLING_STUNNED
		_fall_anchor_x = global_position.x
		set_deferred("monitoring", false)
		_drop_carried_bone()
	else:
		state = CrowState.STUNNED_AIR
		_stun_timer = default_stun_duration if duration <= 0.0 else duration


func _drop_carried_bone() -> void:
	if _bone_dropped or not is_instance_valid(_carried_bone):
		return
	_bone_dropped = true
	var side_offset := -46.0 if (anim and anim.flip_h) else 46.0
	if _carried_bone.has_method("drop_to_ground"):
		_carried_bone.call("drop_to_ground", fall_ground_y + 4.0, side_offset)


func _end_stun() -> void:
	is_stunned = false
	_stun_timer = 0.0
	state = CrowState.FLYING
	stunned_changed.emit(false)
	_play_fly()


func _play_fly() -> void:
	if anim == null:
		return
	if anim.sprite_frames and anim.sprite_frames.has_animation(&"fly"):
		anim.play(&"fly")
	anim.flip_h = _direction < 0


func _on_body_entered(body: Node) -> void:
	if is_stunned or state != CrowState.FLYING or not (body is PlayerYanto):
		return
	if body.is_dead or body.is_invulnerable:
		return

	hit_player.emit(body)
	AudioManager.play_sfx(&"crow_caw", -2.0, 0.08)
	var knock_dir := signf(body.global_position.x - global_position.x)
	if knock_dir == 0.0:
		knock_dir = 1.0
	body.take_damage(damage, knock_dir)

	if not body.is_dead:
		var respawn_pos := _resolve_nearest_spawn_position(body.global_position)
		body.respawn_at(respawn_pos)


func _resolve_nearest_spawn_position(player_pos: Vector2) -> Vector2:
	if not respawn_marker_path.is_empty():
		var explicit := get_node_or_null(respawn_marker_path)
		if explicit is Node2D:
			return explicit.global_position

	var zones := _find_zones_node()
	if zones == null:
		return Vector2(140.0, 460.0)

	var best_passed_pos := Vector2.ZERO
	var best_passed_x := -INF
	var has_passed := false

	var closest_any_pos := Vector2(140.0, 460.0)
	var closest_any_dist := INF

	for child in zones.get_children():
		var marker := child as Marker2D
		if marker == null:
			continue
		var mpos := marker.global_position
		var dist := absf(mpos.x - player_pos.x)
		if dist < closest_any_dist:
			closest_any_dist = dist
			closest_any_pos = mpos
		if mpos.x <= player_pos.x and mpos.x > best_passed_x:
			best_passed_x = mpos.x
			best_passed_pos = mpos
			has_passed = true

	return best_passed_pos if has_passed else closest_any_pos


func _find_zones_node() -> Node:
	var n: Node = get_parent()
	while n != null:
		var z := n.get_node_or_null("Zones")
		if z != null:
			return z
		n = n.get_parent()
	return null
