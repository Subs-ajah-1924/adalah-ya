class_name GameMain
extends Node

## Scene pertama yang dijalankan saat tekan F5 jika SceneContainer masih kosong.
## Jika sudah ada scene di dalam SceneContainer, Main otomatis memakai scene tersebut.
@export var starting_scene: PackedScene
@export var enable_quick_restart_key: bool = true

@onready var scene_container: Node = $SceneContainer
@onready var hud_utama: CanvasLayer = get_node_or_null("HudUtama")

var _current_packed: PackedScene
var _current_instance: Node


func _ready() -> void:
	if scene_container.get_child_count() > 0:
		_current_instance = scene_container.get_child(0)
		if not _current_instance.scene_file_path.is_empty():
			_current_packed = load(_current_instance.scene_file_path)
		elif starting_scene:
			_current_packed = starting_scene
		_update_hud_visibility()
	elif starting_scene:
		change_scene(starting_scene)


func _unhandled_input(event: InputEvent) -> void:
	if not enable_quick_restart_key:
		return
	if _current_instance is MainMenu or get_tree().paused:
		return
	if event is InputEventKey and event.pressed and not event.echo and event.keycode == KEY_R:
		reload_current_scene()


func change_scene(scene: PackedScene) -> void:
	if not scene:
		return
	_current_packed = scene
	for child in scene_container.get_children():
		scene_container.remove_child(child)
		child.queue_free()
	_current_instance = scene.instantiate()
	scene_container.add_child(_current_instance)
	_update_hud_visibility()


func _update_hud_visibility() -> void:
	if hud_utama:
		hud_utama.visible = not (_current_instance is MainMenu)


func reload_current_scene() -> void:
	if _current_packed:
		change_scene(_current_packed)
