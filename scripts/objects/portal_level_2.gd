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
		open_portal()
	else:
		lock_portal()


func open_portal() -> void:
	is_open = true
	anim.play(&"open")


func lock_portal() -> void:
	is_open = false
	anim.play(&"locked")


func _on_body_entered(body: Node) -> void:
	if not (body is PlayerYanto):
		return
	if is_open:
		player_entered_open_portal.emit()
	else:
		player_touched_locked_portal.emit()
