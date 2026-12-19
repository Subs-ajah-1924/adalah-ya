class_name PlayerYanto
extends CharacterBody2D

signal damaged(remaining_lives: int)
signal died
signal action_used(action_name: StringName)
signal bone_changed(has_bone: bool)

@export_group("Movement")
@export var move_speed: float = 280.0
@export var slow_speed_multiplier: float = 0.5
@export var jump_velocity: float = -540.0
@export var gravity_scale: float = 1.15
@export var max_fall_speed: float = 860.0
@export var coyote_time: float = 0.12
@export var jump_buffer_time: float = 0.12

@export_group("Action & Combat")
@export var action_mode: StringName = &"flash"
@export var action_cooldown: float = 0.65
@export var flash_range_x: float = 360.0
@export var flash_range_y: float = 210.0
@export var flash_stun_duration: float = 3.0
@export var bag_attack_range_x: float = 136.0
@export var bag_attack_range_y: float = 100.0
@export var bag_attack_damage: int = 1
@export var bag_attack_hit_delay: float = 0.14
@export var bag_attack_hit_window: float = 0.24

@export_group("Health & Status")
@export var max_lives: int = 3
@export var invulnerable_duration: float = 1.5
@export var hurt_lock_duration: float = 0.42

@export_group("Camera Limits")
@export var camera_limit_left: int = 0
@export var camera_limit_right: int = 10000000

@onready var anim: AnimatedSprite2D = $AnimatedSprite2D
@onready var camera: Camera2D = get_node_or_null("Camera2D")

var lives: int = 3
var is_dead: bool = false
var is_hurt: bool = false
var is_invulnerable: bool = false
var slow_timer: float = 0.0
var has_bone: bool = false

# State bantu animasi & kontrol responsif
var _touch_direction: float = 0.0
var _touch_jump_queued: bool = false
var _touch_action_queued: bool = false
var _is_using_action: bool = false
var _action_cooldown_timer: float = 0.0
var _action_key_was_pressed: bool = false
var _attack_hit_delay_timer: float = 0.0
var _attack_hit_window_timer: float = 0.0
var _attack_hit_targets: Dictionary = {}
var _invuln_timer: float = 0.0
var _hurt_timer: float = 0.0
var _flash_accum: float = 0.0
var _coyote_timer: float = 0.0
var _jump_buffer_timer: float = 0.0
var _was_on_floor: bool = true
var _is_landing: bool = false
var _w_was_pressed: bool = false
var _step_timer: float = 0.0


func _ready() -> void:
	lives = max_lives
	floor_stop_on_slope = true
	floor_constant_speed = true
	floor_snap_length = maxf(floor_snap_length, 14.0)
	floor_max_angle = maxf(floor_max_angle, deg_to_rad(50.0))
	if camera:
		camera.limit_left = camera_limit_left
		camera.limit_right = camera_limit_right
		camera.make_current()
		camera.reset_smoothing()
		camera.reset_physics_interpolation()
	anim.animation_finished.connect(_on_animation_finished)
	if not anim.is_playing():
		anim.play(&"idle")


func _physics_process(delta: float) -> void:
	_update_timers(delta)

	if is_dead:
		velocity.x = move_toward(velocity.x, 0.0, move_speed * 4.0 * delta)
		if not is_on_floor():
			velocity += get_gravity() * gravity_scale * delta
		move_and_slide()
		return

	var on_floor_before := is_on_floor()
	if on_floor_before:
		_coyote_timer = coyote_time
	else:
		velocity += get_gravity() * gravity_scale * delta
		velocity.y = minf(velocity.y, max_fall_speed)

	if _consume_jump_pressed():
		_jump_buffer_timer = jump_buffer_time

	if _consume_action_pressed():
		_perform_action()

	# Input horizontal (Keyboard + Touch)
	var direction := _get_move_direction()
	var current_speed := move_speed * (slow_speed_multiplier if slow_timer > 0.0 else 1.0)

	if is_hurt:
		velocity.x = move_toward(velocity.x, 0.0, current_speed * 2.5 * delta)
	elif direction != 0.0:
		velocity.x = direction * current_speed
		anim.flip_h = direction < 0.0
		_is_landing = false  # bisa langsung jalan tanpa tertahan animasi land
	else:
		velocity.x = move_toward(velocity.x, 0.0, current_speed * 9.0 * delta)

	# Eksekusi lompat dengan coyote time + jump buffer
	if _jump_buffer_timer > 0.0 and _coyote_timer > 0.0 and not is_hurt:
		velocity.y = jump_velocity
		_jump_buffer_timer = 0.0
		_coyote_timer = 0.0
		_is_landing = false
		if not _is_using_action:
			anim.frame = 0
			anim.play(&"jump")
		AudioManager.play_sfx(&"jump", -2.0, 0.06)

	move_and_slide()

	# Deteksi momen mendarat dari udara
	var on_floor_now := is_on_floor()
	if on_floor_now and not _was_on_floor and not is_hurt:
		AudioManager.play_sfx(&"land", -3.0, 0.08)
		if not _is_using_action and absf(velocity.x) <= 10.0 and anim.sprite_frames.has_animation(&"land"):
			_is_landing = true
			anim.frame = 0
			anim.play(&"land")
	elif not on_floor_now:
		_is_landing = false
	_was_on_floor = on_floor_now

	# Suara langkah kaki ritmis saat berjalan di tanah
	if on_floor_now and absf(velocity.x) > 30.0 and not is_hurt:
		_step_timer -= delta
		if _step_timer <= 0.0:
			AudioManager.play_sfx(&"footstep_grass", -7.0, 0.12)
			_step_timer = 0.40 if slow_timer > 0.0 else 0.27
	else:
		_step_timer = 0.06

	_update_animation()


func _get_move_direction() -> float:
	var kb_dir := 0.0
	if Input.is_action_pressed("ui_left") or Input.is_key_pressed(KEY_A):
		kb_dir -= 1.0
	if Input.is_action_pressed("ui_right") or Input.is_key_pressed(KEY_D):
		kb_dir += 1.0
	if kb_dir != 0.0:
		return kb_dir
	return clampf(_touch_direction, -1.0, 1.0)


func _consume_jump_pressed() -> bool:
	var w_now := Input.is_key_pressed(KEY_W)
	var w_just_pressed := w_now and not _w_was_pressed
	_w_was_pressed = w_now
	var pressed := (
		Input.is_action_just_pressed("ui_accept")
		or Input.is_action_just_pressed("ui_up")
		or w_just_pressed
		or _touch_jump_queued
	)
	_touch_jump_queued = false
	return pressed


func _consume_action_pressed() -> bool:
	var key_now := (
		Input.is_key_pressed(KEY_F)
		or Input.is_key_pressed(KEY_J)
		or Input.is_key_pressed(KEY_X)
	)
	var key_just_pressed := key_now and not _action_key_was_pressed
	_action_key_was_pressed = key_now
	var pressed := key_just_pressed or _touch_action_queued
	_touch_action_queued = false
	return pressed


func _perform_action() -> void:
	if is_dead or is_hurt or _is_using_action or _action_cooldown_timer > 0.0:
		return

	_is_using_action = true
	_is_landing = false
	_action_cooldown_timer = action_cooldown

	if action_mode == &"attack":
		if anim.sprite_frames and anim.sprite_frames.has_animation(&"attack"):
			anim.frame = 0
			anim.play(&"attack")
		else:
			_is_using_action = false
		_attack_hit_targets.clear()
		_attack_hit_delay_timer = bag_attack_hit_delay
		_attack_hit_window_timer = bag_attack_hit_window
		AudioManager.play_sfx(&"bag_attack", -1.0, 0.05)
		action_used.emit(&"attack")
	else:
		if anim.sprite_frames and anim.sprite_frames.has_animation(&"flash"):
			anim.frame = 0
			anim.play(&"flash")
		else:
			_is_using_action = false
		AudioManager.play_sfx(&"camera_flash", -1.0, 0.05)
		_emit_flash_pulse()
		action_used.emit(&"flash")


func _emit_bag_attack_hit() -> void:
	var facing_dir := -1.0 if anim.flip_h else 1.0
	var strike_origin := global_position + Vector2(0.0, -54.0)
	for node in get_tree().get_nodes_in_group(&"attackable_enemy"):
		if not is_instance_valid(node) or not (node is Node2D):
			continue
		var iid := node.get_instance_id()
		if _attack_hit_targets.has(iid):
			continue
		var target := node as Node2D
		var target_pos := target.global_position
		var col := target.get_node_or_null("CollisionShape2D") as Node2D
		if col:
			target_pos = col.global_position
		var dx := (target_pos.x - strike_origin.x) * facing_dir
		var dy := absf(target_pos.y - strike_origin.y)
		if dx >= -28.0 and dx <= bag_attack_range_x and dy <= bag_attack_range_y:
			_attack_hit_targets[iid] = true
			if target.has_method("take_damage"):
				target.call("take_damage", bag_attack_damage, facing_dir)


func _emit_flash_pulse() -> void:
	var facing_dir := -1.0 if anim.flip_h else 1.0
	var eye_origin := global_position + Vector2(0.0, -56.0)
	for node in get_tree().get_nodes_in_group(&"flash_stunnable"):
		if not is_instance_valid(node) or not (node is Node2D):
			continue
		var target := node as Node2D
		var dx := (target.global_position.x - eye_origin.x) * facing_dir
		var dy := absf(target.global_position.y - eye_origin.y)
		if dx >= -50.0 and dx <= flash_range_x and dy <= flash_range_y:
			if target.has_method("apply_flash_stun"):
				target.call("apply_flash_stun", flash_stun_duration)


func _update_timers(delta: float) -> void:
	if slow_timer > 0.0:
		slow_timer = maxf(0.0, slow_timer - delta)
	if _coyote_timer > 0.0:
		_coyote_timer = maxf(0.0, _coyote_timer - delta)
	if _jump_buffer_timer > 0.0:
		_jump_buffer_timer = maxf(0.0, _jump_buffer_timer - delta)
	if _action_cooldown_timer > 0.0:
		_action_cooldown_timer = maxf(0.0, _action_cooldown_timer - delta)

	if _attack_hit_delay_timer > 0.0:
		_attack_hit_delay_timer = maxf(0.0, _attack_hit_delay_timer - delta)
		if _attack_hit_delay_timer == 0.0 and _attack_hit_window_timer > 0.0:
			_emit_bag_attack_hit()
	elif _attack_hit_window_timer > 0.0:
		_attack_hit_window_timer = maxf(0.0, _attack_hit_window_timer - delta)
		if not is_dead and not is_hurt:
			_emit_bag_attack_hit()

	if _hurt_timer > 0.0:
		_hurt_timer = maxf(0.0, _hurt_timer - delta)
		if _hurt_timer == 0.0:
			is_hurt = false

	if _invuln_timer > 0.0:
		_invuln_timer = maxf(0.0, _invuln_timer - delta)
		_flash_accum += delta
		var alpha := 0.35 if int(_flash_accum * 16.0) % 2 == 0 else 1.0
		anim.modulate = Color(0.74, 0.90, 1.0, alpha) if slow_timer > 0.0 else Color(1.0, 1.0, 1.0, alpha)
		if _invuln_timer == 0.0:
			is_invulnerable = false
			anim.modulate = Color(0.74, 0.90, 1.0, 1.0) if slow_timer > 0.0 else Color(1.0, 1.0, 1.0, 1.0)
	else:
		anim.modulate = Color(0.74, 0.90, 1.0, 1.0) if slow_timer > 0.0 else Color(1.0, 1.0, 1.0, 1.0)


func _update_animation() -> void:
	if is_dead:
		if anim.animation != &"death":
			anim.play(&"death")
		return

	if is_hurt:
		if anim.animation != &"hurt":
			anim.play(&"hurt")
		return

	if _is_using_action:
		var playing_action := (anim.animation == &"flash" or anim.animation == &"attack") and anim.is_playing()
		if playing_action:
			return
		_is_using_action = false

	if not is_on_floor():
		_is_landing = false
		if velocity.y < 0.0:
			if anim.animation != &"jump":
				anim.frame = 0
				anim.play(&"jump")
		else:
			if anim.sprite_frames.has_animation(&"fall"):
				if anim.animation != &"fall" or not anim.is_playing():
					anim.play(&"fall")
			elif anim.animation != &"jump":
				anim.play(&"jump")
		return

	if _is_landing:
		if anim.animation == &"land" and anim.is_playing():
			return
		_is_landing = false

	if absf(velocity.x) > 10.0:
		if anim.animation != &"walk" or not anim.is_playing():
			anim.play(&"walk")
	else:
		if anim.animation != &"idle" or not anim.is_playing():
			anim.play(&"idle")


func _on_animation_finished() -> void:
	if anim.animation == &"land":
		_is_landing = false
	elif anim.animation == &"flash" or anim.animation == &"attack":
		_is_using_action = false


func set_touch_move(dir: float) -> void:
	_touch_direction = dir


func trigger_touch_jump() -> void:
	_touch_jump_queued = true


func trigger_touch_action() -> void:
	_touch_action_queued = true


func set_has_bone(value: bool) -> void:
	if has_bone == value:
		return
	has_bone = value
	bone_changed.emit(has_bone)


func apply_slow(duration: float = 1.5) -> void:
	slow_timer = maxf(slow_timer, duration)


func take_damage(amount: int = 1, knockback_dir: float = 0.0) -> void:
	if is_dead or is_invulnerable:
		return

	lives = maxi(0, lives - amount)
	damaged.emit(lives)

	if lives <= 0:
		is_dead = true
		is_hurt = false
		is_invulnerable = false
		_is_landing = false
		_is_using_action = false
		anim.modulate.a = 1.0
		anim.play(&"death")
		AudioManager.play_sfx(&"death", 0.0, 0.0)
		died.emit()
		return

	is_hurt = true
	_is_landing = false
	_is_using_action = false
	_attack_hit_delay_timer = 0.0
	_attack_hit_window_timer = 0.0
	_hurt_timer = hurt_lock_duration
	is_invulnerable = true
	_invuln_timer = invulnerable_duration
	_flash_accum = 0.0
	if knockback_dir != 0.0:
		velocity.x = signf(knockback_dir) * 180.0
		velocity.y = -220.0
	anim.play(&"hurt")
	AudioManager.play_sfx(&"hurt", -1.0, 0.05)


func respawn_at(target_position: Vector2) -> void:
	global_position = target_position
	velocity = Vector2.ZERO
	_is_landing = false
	_is_using_action = false
	_attack_hit_delay_timer = 0.0
	_attack_hit_window_timer = 0.0
	_was_on_floor = false
	reset_physics_interpolation()
	if camera:
		camera.reset_smoothing()
		camera.reset_physics_interpolation()
	if not is_dead:
		is_invulnerable = true
		_invuln_timer = invulnerable_duration
		_flash_accum = 0.0
		anim.play(&"idle")
		AudioManager.play_sfx(&"respawn", -3.0, 0.04)
