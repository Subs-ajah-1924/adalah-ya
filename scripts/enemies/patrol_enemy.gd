class_name PatrolEnemy
extends Area2D

signal hit_player(player: Node)
signal damaged(remaining_hp: int, max_hp: int)
signal defeated(enemy: PatrolEnemy, drop_pos: Vector2)

@export_group("Patrol")
@export var move_speed: float = 85.0
@export var patrol_distance: float = 180.0
@export var start_direction: int = -1
@export var hover_amplitude: float = 0.0
@export var hover_speed: float = 3.0

@export_group("Combat")
@export var max_hp: int = 3
@export var hurt_sfx_name: StringName = &"ghost_attack"
@export var knockback_distance: float = 28.0
@export var hp_bar_offset_y: float = -78.0

@export_group("Animations")
@export var move_animation: StringName = &"move"
@export var idle_animation: StringName = &"idle"

@export_group("Audio")
@export var enable_ambient_whisper: bool = true

@onready var anim: AnimatedSprite2D = $AnimatedSprite2D

var current_hp: int = 3
var is_dead: bool = false

var _origin: Vector2
var _direction: int = -1
var _time: float = 0.0
var _is_locked: bool = false
var _is_hurting: bool = false
var _whisper_timer: float = 5.0
var _rng := RandomNumberGenerator.new()


func _ready() -> void:
	add_to_group(&"attackable_enemy")
	current_hp = max_hp
	_rng.randomize()
	_whisper_timer = _rng.randf_range(3.5, 8.5)
	_origin = global_position
	_direction = -1 if start_direction < 0 else 1
	body_entered.connect(_on_body_entered)
	_play_locomotion()


func _physics_process(delta: float) -> void:
	if is_dead or _is_locked:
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


func _draw() -> void:
	if is_dead or max_hp <= 1 or current_hp >= max_hp:
		return
	var bar_w := 46.0
	var bar_h := 6.0
	var bx := -bar_w * 0.5
	var by := hp_bar_offset_y
	var ratio := clampf(float(current_hp) / float(max_hp), 0.0, 1.0)
	draw_rect(Rect2(bx - 1.5, by - 1.5, bar_w + 3.0, bar_h + 3.0), Color(0.11, 0.04, 0.20, 0.88))
	draw_rect(Rect2(bx, by, bar_w, bar_h), Color(0.24, 0.12, 0.34, 0.92))
	draw_rect(Rect2(bx, by, bar_w * ratio, bar_h), Color(0.86, 0.30, 0.96, 1.0))


func _play_locomotion() -> void:
	if is_dead or anim == null or anim.sprite_frames == null:
		return
	if patrol_distance > 0.0 and move_speed > 0.0 and anim.sprite_frames.has_animation(move_animation):
		anim.play(move_animation)
	elif anim.sprite_frames.has_animation(idle_animation):
		anim.play(idle_animation)
	anim.flip_h = _direction < 0


func take_damage(amount: int = 1, hit_dir: float = 0.0) -> void:
	if is_dead:
		return

	current_hp = maxi(0, current_hp - amount)
	damaged.emit(current_hp, max_hp)
	queue_redraw()

	if hurt_sfx_name != &"":
		AudioManager.play_sfx(hurt_sfx_name, -1.5, 0.06)

	# Knockback kecil searah ayunan tas + kilat merah-putih
	if hit_dir != 0.0 and knockback_distance > 0.0:
		var kb := signf(hit_dir) * knockback_distance
		var min_x := _origin.x - maxf(patrol_distance * 0.55, 60.0)
		var max_x := _origin.x + maxf(patrol_distance * 0.55, 60.0)
		var target_x := clampf(global_position.x + kb, min_x, max_x)
		var kb_tween := create_tween()
		kb_tween.set_process_mode(Tween.TWEEN_PROCESS_PHYSICS)
		kb_tween.tween_property(self, "global_position:x", target_x, 0.12).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)

	if anim:
		anim.modulate = Color(1.6, 0.72, 0.92, 1.0)
		var flash_tween := create_tween()
		flash_tween.tween_property(anim, "modulate", Color.WHITE, 0.18)

	if current_hp <= 0:
		is_dead = true
		_is_locked = true
		_is_hurting = false
		set_deferred("monitoring", false)
		queue_redraw()
		var drop_pos := global_position
		var col := get_node_or_null("CollisionShape2D") as Node2D
		if col:
			drop_pos = col.global_position
		defeated.emit(self, drop_pos)
		play_death()
		return

	play_hurt()


func play_attack() -> void:
	if is_dead or _is_hurting or anim == null or not anim.sprite_frames.has_animation(&"attack"):
		return
	_is_locked = true
	anim.play(&"attack")
	await anim.animation_finished
	if is_dead or _is_hurting:
		return
	_is_locked = false
	_play_locomotion()


func play_hurt() -> void:
	if is_dead or anim == null:
		return
	_is_locked = true
	_is_hurting = true
	if anim.sprite_frames and anim.sprite_frames.has_animation(&"hurt"):
		anim.stop()
		anim.play(&"hurt")
		await anim.animation_finished
	else:
		await get_tree().create_timer(0.24).timeout
	if is_dead:
		return
	_is_hurting = false
	_is_locked = false
	_play_locomotion()


func play_death() -> void:
	_is_locked = true
	set_deferred("monitoring", false)
	if anim and anim.sprite_frames and anim.sprite_frames.has_animation(&"death"):
		anim.stop()
		anim.play(&"death")
		await anim.animation_finished
	var fade := create_tween()
	fade.tween_property(self, "modulate:a", 0.0, 0.22)
	await fade.finished
	queue_free()


func _on_body_entered(body: Node) -> void:
	if is_dead or _is_hurting:
		return
	if body is PlayerYanto:
		if not body.is_dead and not body.is_invulnerable:
			AudioManager.play_sfx(&"ghost_attack", -1.5, 0.06)
		hit_player.emit(body)
		var knock_dir := signf(body.global_position.x - global_position.x)
		body.take_damage(1, knock_dir)
		if anim.sprite_frames.has_animation(&"attack"):
			play_attack()
