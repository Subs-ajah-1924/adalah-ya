class_name PatrolEnemy
extends Area2D

signal hit_player(player: Node)

@export_group("Patrol")
@export var move_speed: float = 85.0
@export var patrol_distance: float = 180.0
@export var start_direction: int = -1
@export var hover_amplitude: float = 0.0
@export var hover_speed: float = 3.0

@export_group("Animations")
@export var move_animation: StringName = &"move"
@export var idle_animation: StringName = &"idle"

@export_group("Audio")
@export var enable_ambient_whisper: bool = true

@onready var anim: AnimatedSprite2D = $AnimatedSprite2D

var _origin: Vector2
var _direction: int = -1
var _time: float = 0.0
var _is_locked: bool = false
var _whisper_timer: float = 5.0
var _rng := RandomNumberGenerator.new()


func _ready() -> void:
	_rng.randomize()
	_whisper_timer = _rng.randf_range(3.5, 8.5)
	_origin = global_position
	_direction = -1 if start_direction < 0 else 1
	body_entered.connect(_on_body_entered)
	_play_locomotion()


func _process(delta: float) -> void:
	if _is_locked:
		return

	_time += delta

	if enable_ambient_whisper:
		_whisper_timer -= delta
		if _whisper_timer <= 0.0:
			AudioManager.play_sfx_at(&"ghost_whisper", global_position, -14.0, 0.12)
			_whisper_timer = _rng.randf_range(6.5, 11.0)

	if patrol_distance > 0.0 and move_speed > 0.0:
		global_position.x += _direction * move_speed * delta
		if global_position.x >= _origin.x + patrol_distance * 0.5:
			_direction = -1
		elif global_position.x <= _origin.x - patrol_distance * 0.5:
			_direction = 1
		anim.flip_h = _direction < 0

	if hover_amplitude > 0.0:
		global_position.y = _origin.y + sin(_time * hover_speed) * hover_amplitude


func _play_locomotion() -> void:
	if patrol_distance > 0.0 and move_speed > 0.0 and anim.sprite_frames.has_animation(move_animation):
		anim.play(move_animation)
	elif anim.sprite_frames.has_animation(idle_animation):
		anim.play(idle_animation)
	anim.flip_h = _direction < 0


func play_attack() -> void:
	if not anim.sprite_frames.has_animation(&"attack"):
		return
	_is_locked = true
	anim.play(&"attack")
	await anim.animation_finished
	_is_locked = false
	_play_locomotion()


func play_hurt() -> void:
	if not anim.sprite_frames.has_animation(&"hurt"):
		return
	_is_locked = true
	anim.play(&"hurt")
	await anim.animation_finished
	_is_locked = false
	_play_locomotion()


func play_death() -> void:
	_is_locked = true
	monitoring = false
	if anim.sprite_frames.has_animation(&"death"):
		anim.play(&"death")
		await anim.animation_finished
	queue_free()


func _on_body_entered(body: Node) -> void:
	if body is PlayerYanto:
		if not body.is_dead and not body.is_invulnerable:
			AudioManager.play_sfx(&"ghost_attack", -1.5, 0.06)
		hit_player.emit(body)
		var knock_dir := signf(body.global_position.x - global_position.x)
		body.take_damage(1, knock_dir)
		if anim.sprite_frames.has_animation(&"attack"):
			play_attack()
