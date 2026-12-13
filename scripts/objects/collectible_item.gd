class_name CollectibleItem
extends Area2D

signal collected(item_id: StringName)

@export var item_id: StringName = &"campus_item"
@export var bob_height: float = 8.0
@export var bob_speed: float = 3.2

var _base_y: float = 0.0
var _time: float = 0.0
var _picked_up: bool = false


func _ready() -> void:
	_base_y = position.y
	body_entered.connect(_on_body_entered)


func _process(delta: float) -> void:
	if _picked_up:
		return
	_time += delta
	position.y = _base_y + sin(_time * bob_speed) * bob_height


func _on_body_entered(body: Node) -> void:
	if _picked_up or not (body is PlayerYanto):
		return
	_picked_up = true
	set_deferred("monitoring", false)
	collected.emit(item_id)

	var tween := create_tween()
	tween.set_parallel(true)
	tween.tween_property(self, "scale", scale * 1.35, 0.18).set_ease(Tween.EASE_OUT)
	tween.tween_property(self, "modulate:a", 0.0, 0.18)
	tween.chain().tween_callback(queue_free)
