class_name JumpingFish
extends Area2D

signal hit_player(player: Node)

@export_group("Jump Pattern")
@export var jump_height: float = 375.0
@export var jump_duration: float = 1.35
@export var pause_underwater: float = 0.85
@export var start_delay: float = 0.0
@export var hide_while_waiting: bool = false

@export_group("Damage")
@export var damage: int = 1

@onready var anim: AnimatedSprite2D = $AnimatedSprite2D

var _origin: Vector2
var _timer: float = 0.0
var _in_pause: bool = true
var _initial_delay_left: float = 0.0


func _ready() -> void:
	_origin = global_position
	_initial_delay_left = maxf(0.0, start_delay)
	_in_pause = true
	_timer = 0.0
	body_entered.connect(_on_body_entered)
	_play_anim(&"swim")
	if hide_while_waiting:
		visible = false


func _physics_process(delta: float) -> void:
	if _initial_delay_left > 0.0:
		_initial_delay_left -= delta
		return

	_timer += delta
	if _in_pause:
		global_position = _origin
		_play_anim(&"swim")
		if hide_while_waiting:
			visible = false
		if _timer >= pause_underwater:
			_timer = 0.0
			_in_pause = false
			visible = true
			AudioManager.play_sfx_at(&"fish_leap", global_position, -4.0, 0.10)
		return

	var t := clampf(_timer / maxf(0.1, jump_duration), 0.0, 1.0)
	# Gerak parabola vertikal: melesat lurus ke atas lalu menukik lurus ke bawah
	var height_now := 4.0 * jump_height * t * (1.0 - t)
	global_position.y = _origin.y - height_now

	# Ganti animasi sesuai fase lompatan:
	# - Naik (t < 0.42)     : "swim" (menghadap ke atas)
	# - Puncak (0.42..0.56) : "turn" (berbalik di puncak)
	# - Jatuh (t > 0.56)    : "fall" (menghadap ke bawah)
	if t < 0.42:
		_play_anim(&"swim")
	elif t <= 0.56:
		_play_anim(&"turn")
	else:
		_play_anim(&"fall")

	if t >= 1.0:
		_timer = 0.0
		_in_pause = true
		global_position = _origin
		_play_anim(&"swim")
		AudioManager.play_sfx_at(&"water_splash", global_position, -7.0, 0.10)


func _play_anim(anim_name: StringName) -> void:
	if anim.sprite_frames and anim.sprite_frames.has_animation(anim_name):
		if anim.animation != anim_name:
			anim.play(anim_name)


func _on_body_entered(body: Node) -> void:
	if not visible:
		return
	if body is PlayerYanto:
		hit_player.emit(body)
		var knock_dir := signf(body.global_position.x - global_position.x)
		if knock_dir == 0.0:
			knock_dir = -1.0
		body.take_damage(damage, knock_dir)
