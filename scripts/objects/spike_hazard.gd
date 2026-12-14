class_name SpikeHazard
extends Area2D

@export var damage: int = 1


func _ready() -> void:
	body_entered.connect(_on_body_entered)


func _on_body_entered(body: Node) -> void:
	if body is PlayerYanto:
		var knock_dir := signf(body.global_position.x - global_position.x)
		if knock_dir == 0.0:
			knock_dir = -1.0
		body.take_damage(damage, knock_dir)
