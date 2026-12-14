class_name WaterPuddle
extends Area2D

@export var slow_duration: float = 1.0

var _player_inside: PlayerYanto
var _sfx_cooldown: float = 0.0


func _ready() -> void:
	body_entered.connect(_on_body_entered)
	body_exited.connect(_on_body_exited)


func _process(delta: float) -> void:
	if _sfx_cooldown > 0.0:
		_sfx_cooldown = maxf(0.0, _sfx_cooldown - delta)
	if is_instance_valid(_player_inside):
		_player_inside.apply_slow(slow_duration)


func _on_body_entered(body: Node) -> void:
	if body is PlayerYanto:
		_player_inside = body
		body.apply_slow(slow_duration)
		if _sfx_cooldown <= 0.0:
			AudioManager.play_sfx(&"puddle_squelch", -3.0, 0.08)
			_sfx_cooldown = 0.55


func _on_body_exited(body: Node) -> void:
	if body == _player_inside:
		_player_inside = null
