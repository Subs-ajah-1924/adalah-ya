class_name ChickenChaser
extends Area2D

signal chase_started
signal chase_stopped
signal hit_player(player: Node)

enum State {
	IDLE,
	CHASE,
	STOPPED,
}

@export_group("Chase Settings")
@export var chase_speed: float = 215.0
@export var trigger_distance: float = 340.0
@export var min_chase_x: float = 5940.0
@export var max_chase_x: float = 7685.0
@export var stop_permanently_at_crate: bool = true
@export var damage: int = 1

@export_group("References")
@export var player_path: NodePath
@export var trigger_collectible_path: NodePath
@export var respawn_marker_path: NodePath
@export var reset_chicken_on_hit: bool = true

@onready var anim: AnimatedSprite2D = $AnimatedSprite2D

var state: State = State.IDLE
var _player: PlayerYanto
var _origin: Vector2
var _base_y: float = 0.0
var _alert_hop_timer: float = 0.0
var _stun_timer: float = 0.0


func _ready() -> void:
	add_to_group(&"flash_stunnable")
	_origin = global_position
	_base_y = global_position.y
	# Pastikan batas chase selalu mencakup posisi awal ayam agar tidak teleport jika dipindah
	if min_chase_x > _origin.x:
		min_chase_x = _origin.x - 450.0
	if max_chase_x < _origin.x:
		max_chase_x = _origin.x + 900.0
	body_entered.connect(_on_body_entered)

	# Mulai menghadap ke kiri (arah datangnya Yanto) sambil idle pelan
	anim.flip_h = true
	anim.speed_scale = 0.45
	if anim.sprite_frames and anim.sprite_frames.has_animation(&"walk"):
		anim.play(&"walk")

	_resolve_references()


func _resolve_references() -> void:
	if not player_path.is_empty():
		var p := get_node_or_null(player_path)
		if p is PlayerYanto:
			_player = p
	if _player == null:
		_player = _find_player(get_tree().current_scene)

	if not trigger_collectible_path.is_empty():
		var item := get_node_or_null(trigger_collectible_path)
		if item and item.has_signal("collected"):
			item.collected.connect(_on_trigger_item_collected)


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
	if _player == null:
		_player = _find_player(get_tree().current_scene)
		if _player == null:
			return

	# Jika terkena Flash HP, ayam kaget & berhenti mengejar sebentar
	if _stun_timer > 0.0:
		_stun_timer = maxf(0.0, _stun_timer - delta)
		anim.speed_scale = 0.25
		global_position.y = _base_y - absf(sin(_stun_timer * 18.0)) * 5.0
		if _stun_timer == 0.0:
			anim.modulate = Color.WHITE
		return

	# Lompatan kecil kaget saat baru mulai mengejar
	if _alert_hop_timer > 0.0:
		_alert_hop_timer = maxf(0.0, _alert_hop_timer - delta)
		var hop_t := 1.0 - (_alert_hop_timer / 0.22)
		global_position.y = _base_y - sin(hop_t * PI) * 26.0
	else:
		global_position.y = _base_y

	match state:
		State.IDLE:
			var dist := absf(_player.global_position.x - global_position.x)
			var vertical_ok := absf(_player.global_position.y - global_position.y) < 220.0
			if dist <= trigger_distance and vertical_ok:
				start_chase()

		State.CHASE:
			if _player.is_dead:
				_stop_at_crate()
				return

			var dx := _player.global_position.x - global_position.x
			# Jika ayam sudah sampai batas crate di depan WoodenCrates
			if global_position.x >= max_chase_x and _player.global_position.x >= max_chase_x:
				global_position.x = max_chase_x
				if stop_permanently_at_crate:
					_stop_at_crate()
				else:
					anim.speed_scale = 0.5
				return

			if absf(dx) > 6.0:
				var dir := signf(dx)
				var next_x := clampf(global_position.x + dir * chase_speed * delta, min_chase_x, max_chase_x)
				global_position.x = next_x
				anim.flip_h = dir < 0.0
				anim.speed_scale = 1.9

				if next_x >= max_chase_x and dir > 0.0 and stop_permanently_at_crate:
					_stop_at_crate()

		State.STOPPED:
			anim.speed_scale = 0.4


func start_chase() -> void:
	if state != State.IDLE:
		return
	state = State.CHASE
	_alert_hop_timer = 0.22
	anim.speed_scale = 1.9
	AudioManager.play_sfx(&"chicken_alert", -1.0, 0.06)
	chase_started.emit()


func _stop_at_crate() -> void:
	if state == State.STOPPED:
		return
	state = State.STOPPED
	anim.speed_scale = 0.4
	chase_stopped.emit()


func _on_trigger_item_collected(_item_id: StringName) -> void:
	start_chase()


func apply_flash_stun(duration: float = 1.5) -> void:
	if state == State.STOPPED:
		return
	_stun_timer = maxf(_stun_timer, minf(duration, 1.8))
	anim.modulate = Color(1.0, 0.96, 0.65, 1.0)
	AudioManager.play_sfx(&"chicken_alert", -2.5, 0.14)


func reset_to_origin() -> void:
	global_position = _origin
	reset_physics_interpolation()
	state = State.IDLE
	_alert_hop_timer = 0.0
	_stun_timer = 0.0
	anim.modulate = Color.WHITE
	anim.flip_h = true
	anim.speed_scale = 0.45


func _on_body_entered(body: Node) -> void:
	if _stun_timer > 0.0 or not (body is PlayerYanto):
		return
	if body.is_dead or body.is_invulnerable:
		return

	hit_player.emit(body)
	var knock_dir := signf(body.global_position.x - global_position.x)
	if knock_dir == 0.0:
		knock_dir = 1.0
	body.take_damage(damage, knock_dir)

	if not body.is_dead and not respawn_marker_path.is_empty():
		var marker := get_node_or_null(respawn_marker_path)
		if marker is Node2D:
			body.respawn_at(marker.global_position)
			if reset_chicken_on_hit:
				reset_to_origin()
