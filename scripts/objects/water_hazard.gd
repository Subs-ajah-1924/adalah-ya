class_name WaterHazard
extends Area2D

signal player_fell_in_water(player: PlayerYanto)

@export var damage: int = 1
@export var respawn_marker_path: NodePath

@onready var anim: AnimatedSprite2D = get_node_or_null("AnimatedSprite2D")


func _ready() -> void:
	body_entered.connect(_on_body_entered)
	if anim and anim.sprite_frames and anim.sprite_frames.has_animation(&"flow"):
		anim.play(&"flow")


func _on_body_entered(body: Node) -> void:
	if not (body is PlayerYanto):
		return
	AudioManager.play_sfx(&"water_splash", -1.0, 0.05)
	player_fell_in_water.emit(body)
	body.take_damage(damage)
	if not respawn_marker_path.is_empty():
		var marker := get_node_or_null(respawn_marker_path)
		if marker is Node2D and not body.is_dead:
			body.respawn_at(marker.global_position)
