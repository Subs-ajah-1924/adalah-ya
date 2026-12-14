class_name WaterPuddle
extends Area2D

@export var slow_duration: float = 1.0

var _player_inside: PlayerYanto


func _ready() -> void:
	body_entered.connect(_on_body_entered)
	body_exited.connect(_on_body_exited)


func _process(_delta: float) -> void:
	if is_instance_valid(_player_inside):
		_player_inside.apply_slow(slow_duration)


func _on_body_entered(body: Node) -> void:
	if body is PlayerYanto:
		_player_inside = body
		body.apply_slow(slow_duration)


func _on_body_exited(body: Node) -> void:
	if body == _player_inside:
		_player_inside = null
