class_name SwayingTree
extends Node2D

@export_group("Tree Animation")
@export var sway_speed: float = 1.0
@export var bounce_on_land: bool = true
@export var bounce_strength: float = 0.06

@onready var anim: AnimatedSprite2D = $AnimatedSprite2D
@onready var land_detector: Area2D = $LandingDetector

var _base_scale: Vector2
var _bounce_tween: Tween


func _ready() -> void:
	_base_scale = anim.scale
	anim.speed_scale = sway_speed
	if anim.sprite_frames and anim.sprite_frames.has_animation(&"sway"):
		anim.play(&"sway")
	if land_detector:
		land_detector.body_entered.connect(_on_landing_detected)


func _on_landing_detected(body: Node) -> void:
	if not bounce_on_land or not (body is CharacterBody2D):
		return
	# Hanya memantul ketika karakter turun mendarat dari atas
	if body.velocity.y < -10.0:
		return
	trigger_bounce()


func trigger_bounce() -> void:
	AudioManager.play_sfx(&"tree_bounce", -3.0, 0.08)
	if _bounce_tween and _bounce_tween.is_running():
		_bounce_tween.kill()
	_bounce_tween = create_tween()
	var squashed := Vector2(_base_scale.x * (1.0 + bounce_strength), _base_scale.y * (1.0 - bounce_strength))
	_bounce_tween.tween_property(anim, "scale", squashed, 0.09).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	_bounce_tween.tween_property(anim, "scale", _base_scale, 0.32).set_trans(Tween.TRANS_ELASTIC).set_ease(Tween.EASE_OUT)
