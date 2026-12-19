class_name GuardDog
extends Area2D

signal chase_started
signal tamed
signal caught_player(player: Node)

enum DogState {
	SLEEPING,
	CHASE_CATCH,
	CHASE_FOR_BONE,
	TAMED,
}

@export_group("Chase & Tame")
@export var chase_speed_catch: float = 560.0
@export var chase_speed_tame: float = 340.0
@export var trigger_distance: float = 540.0
@export var trigger_x_override: float = 0.0
@export var tame_distance: float = 105.0
@export var catch_distance: float = 56.0
@export var damage: int = 1
@export var bark_interval: float = 1.05

@export_group("References")
@export var guarded_item_path: NodePath
@export var respawn_marker_path: NodePath

@onready var anim: AnimatedSprite2D = $AnimatedSprite2D
@onready var tame_bone_sprite: Sprite2D = get_node_or_null("TameBoneSprite")

var state: DogState = DogState.SLEEPING

var _origin: Vector2
var _player: PlayerYanto
var _bark_timer: float = 0.0
var _alert_hop_timer: float = 0.0


func _ready() -> void:
	_origin = global_position
	body_entered.connect(_on_body_entered)

	if tame_bone_sprite:
		tame_bone_sprite.visible = false

	_enter_sleep_pose()
	_resolve_references()


func _resolve_references() -> void:
	_player = _find_player(get_tree().current_scene)
	if not guarded_item_path.is_empty():
		var item := get_node_or_null(guarded_item_path)
		if item and item.has_signal("collected"):
			item.collected.connect(_on_guarded_item_collected)


func _find_player(root: Node) -> PlayerYanto:
	if root == null:
		return null
	if root is PlayerYanto:
		return root
	for child in root.get_children():
		var found := _find_player(child)
		if found:
			return found
	return null


func _physics_process(delta: float) -> void:
	if not is_instance_valid(_player):
		_player = _find_player(get_tree().current_scene)
		if _player == null:
			return

	# Lompatan kecil kaget saat baru bangun
	if _alert_hop_timer > 0.0:
		_alert_hop_timer = maxf(0.0, _alert_hop_timer - delta)
		var hop_t := 1.0 - (_alert_hop_timer / 0.20)
		global_position.y = _origin.y - sin(hop_t * PI) * 22.0
	else:
		global_position.y = _origin.y

	match state:
		DogState.SLEEPING:
			if _player.is_dead:
				return
			if _should_wake_up():
				_start_chase()

		DogState.CHASE_CATCH:
			if _player.is_dead:
				reset_to_sleep()
				return
			_tick_bark(delta)
			var dx := _player.global_position.x - global_position.x
			var dir := -1.0 if dx < 0.0 else 1.0
			global_position.x += dir * chase_speed_catch * delta
			if anim:
				anim.flip_h = dir < 0.0
			# Pastikan menangkap Yanto bahkan saat Yanto mencoba melompat di atasnya
			if absf(_player.global_position.x - global_position.x) <= catch_distance \
					and absf(_player.global_position.y - global_position.y) <= 135.0:
				_catch_player(_player)

		DogState.CHASE_FOR_BONE:
			if _player.is_dead:
				reset_to_sleep()
				return
			_tick_bark(delta)
			var dx := _player.global_position.x - global_position.x
			var dir := -1.0 if dx < 0.0 else 1.0
			global_position.x += dir * chase_speed_tame * delta
			if anim:
				anim.flip_h = dir < 0.0
			if absf(_player.global_position.x - global_position.x) <= tame_distance:
				_become_tamed()

		DogState.TAMED:
			pass


func _should_wake_up() -> bool:
	var vertical_ok := absf(_player.global_position.y - global_position.y) < 220.0
	if not vertical_ok:
		return false
	if trigger_x_override > 0.0:
		return _player.global_position.x >= trigger_x_override
	return absf(_player.global_position.x - global_position.x) <= trigger_distance


func _start_chase() -> void:
	if state != DogState.SLEEPING:
		return
	_alert_hop_timer = 0.20
	_bark_timer = bark_interval
	AudioManager.play_sfx(&"dog_bark_chase", -1.0, 0.05)

	if is_instance_valid(_player) and _player.has_bone:
		state = DogState.CHASE_FOR_BONE
	else:
		state = DogState.CHASE_CATCH
		_show_story_banner("Awas!! Anjing penjaga bangun! Cari tulang dari gagak dulu untuk menjinakkannya!", 3.8)

	if anim and anim.sprite_frames and anim.sprite_frames.has_animation(&"chase"):
		anim.play(&"chase")
		anim.speed_scale = 1.25 if state == DogState.CHASE_CATCH else 1.0
	chase_started.emit()


func _tick_bark(delta: float) -> void:
	_bark_timer -= delta
	if _bark_timer <= 0.0:
		AudioManager.play_sfx(&"dog_bark_chase", -2.0, 0.07)
		_bark_timer = bark_interval


func _become_tamed() -> void:
	state = DogState.TAMED
	if is_instance_valid(_player):
		_player.set_has_bone(false)
	_enter_sleep_pose(anim.flip_h if anim else true)

	if tame_bone_sprite:
		tame_bone_sprite.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
		var facing_left := anim.flip_h if anim else true
		var target_pos := Vector2(-56.0 if facing_left else 56.0, -14.0)
		tame_bone_sprite.position = target_pos + Vector2(0.0, -34.0)
		tame_bone_sprite.visible = true
		var tween := create_tween()
		tween.tween_property(tame_bone_sprite, "position", target_pos, 0.24) \
			.set_trans(Tween.TRANS_BOUNCE).set_ease(Tween.EASE_OUT)

	AudioManager.play_sfx(&"pickup_item", -3.0, 0.05)
	_show_story_banner("Yanto memberi tulang! Anjingnya langsung jinak & tertidur — sekarang aman ambil item!", 4.2)
	tamed.emit()


func _enter_sleep_pose(face_left: bool = true) -> void:
	if anim:
		anim.flip_h = face_left
		anim.speed_scale = 1.0
		if anim.sprite_frames and anim.sprite_frames.has_animation(&"sleep"):
			anim.play(&"sleep")


func reset_to_sleep() -> void:
	if state == DogState.TAMED:
		return
	global_position = _origin
	reset_physics_interpolation()
	state = DogState.SLEEPING
	_alert_hop_timer = 0.0
	_bark_timer = 0.0
	_enter_sleep_pose(true)


func _on_guarded_item_collected(_item_id: StringName) -> void:
	if state == DogState.SLEEPING:
		_start_chase()


func _on_body_entered(body: Node) -> void:
	if not (body is PlayerYanto):
		return
	var player := body as PlayerYanto
	if state == DogState.CHASE_FOR_BONE:
		_become_tamed()
		return
	if state == DogState.CHASE_CATCH:
		_catch_player(player)


func _catch_player(player: PlayerYanto) -> void:
	if player.is_dead:
		return
	caught_player.emit(player)
	var knock_dir := signf(player.global_position.x - global_position.x)
	if knock_dir == 0.0:
		knock_dir = -1.0

	# Paksa damage agar pasti tertangkap saat tidak membawa tulang
	player.is_invulnerable = false
	player.take_damage(damage, knock_dir)

	if not player.is_dead:
		var respawn_pos := _resolve_respawn_position(player.global_position)
		player.respawn_at(respawn_pos)
		reset_to_sleep()


func _resolve_respawn_position(player_pos: Vector2) -> Vector2:
	if not respawn_marker_path.is_empty():
		var explicit := get_node_or_null(respawn_marker_path)
		if explicit is Node2D:
			return explicit.global_position

	var n: Node = get_parent()
	while n != null:
		var zones := n.get_node_or_null("Zones")
		if zones != null:
			var best_pos := Vector2(140.0, 460.0)
			var best_x := -INF
			for child in zones.get_children():
				var marker := child as Marker2D
				if marker and marker.global_position.x <= player_pos.x and marker.global_position.x > best_x:
					best_x = marker.global_position.x
					best_pos = marker.global_position
			return best_pos
		n = n.get_parent()
	return Vector2(140.0, 460.0)


func _show_story_banner(text: String, duration: float = 3.8) -> void:
	var n: Node = get_parent()
	if n == null:
		return
	var story_ui := n.get_node_or_null("StoryUI")
	if story_ui and story_ui.has_method("show_banner"):
		story_ui.call("show_banner", text, duration)
