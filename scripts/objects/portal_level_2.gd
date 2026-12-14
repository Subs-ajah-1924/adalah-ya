class_name Level2Portal
extends Area2D

signal player_entered_open_portal
signal player_touched_locked_portal

@export var start_open: bool = false

@onready var anim: AnimatedSprite2D = $AnimatedSprite2D

var is_open: bool = false


func _ready() -> void:
	body_entered.connect(_on_body_entered)
	if start_open:
		open_portal(false)
	else:
		lock_portal()


func open_portal(play_sound: bool = true) -> void:
	var was_open := is_open
	is_open = true
	anim.play(&"open")
	if play_sound and not was_open:
		AudioManager.play_sfx(&"portal_open", -1.0, 0.0)


func lock_portal() -> void:
	is_open = false
	anim.play(&"locked")


func _on_body_entered(body: Node) -> void:
	if not (body is PlayerYanto):
		return
	if is_open:
		AudioManager.play_sfx(&"portal_enter", -1.0, 0.0)
		player_entered_open_portal.emit()
	else:
		AudioManager.play_sfx(&"gate_locked", -2.0, 0.04)
		player_touched_locked_portal.emit()
