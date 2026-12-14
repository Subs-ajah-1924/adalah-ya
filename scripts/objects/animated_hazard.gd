class_name AnimatedHazard
extends Area2D

@export var damage: int = 1
@export var default_animation: StringName = &"grab"

@onready var anim: AnimatedSprite2D = $AnimatedSprite2D


func _ready() -> void:
	body_entered.connect(_on_body_entered)
	if anim.sprite_frames and anim.sprite_frames.has_animation(default_animation):
		anim.play(default_animation)


func _on_body_entered(body: Node) -> void:
	if body is PlayerYanto:
		if not body.is_dead and not body.is_invulnerable:
			AudioManager.play_sfx(&"spike_hit", -2.0, 0.06)
		var knock_dir := signf(body.global_position.x - global_position.x)
		body.take_damage(damage, knock_dir)
